#!/usr/bin/env python3
"""web_toolkit_reference.py - the Web Toolkit for FutureBasic's protocol, in Python, to test web.js here.

FB cannot run here, so this is a reference of src/WebToolkit's server side - sessions (cookie + token), widgets,
the HTML Web Render.incl writes, events and the updates that answer them, the page's lifecycle and bound forms -
serving the real web.js and web.css. --test drives a page in headless Chromium (Playwright) and checks that:

  - events go out asynchronously (AJAX) and the answers change the page in place, without a reload
  - every field's value travels with each event; events arrive in the order the user made them
  - typed (after a pause), entered, changed, selected, submitted, and clicks on action links
  - added, redrawn and removed widgets; enabled / visible / checked / focus; the theme
  - text a user types is never HTML (escaped by the server, set as text by web.js)
  - the lifecycle: shown (first / again), hidden, visible, leaving; a dirty bound form guards the page; an
    auto-saving one is saved when the page is hidden; an ended session reloads
  - an event without the session's token is refused; the page needs no inline script (Content-Security-Policy)

    python3 tools/web_toolkit_reference.py --test
    python3 tools/web_toolkit_reference.py --serve 8099     # look at the page yourself
"""
import html
import http.server
import json
import os
import secrets
import sys
import threading
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, 'src', 'WebToolkit', 'Resources')


def esc(v):
    if v is None:
        return ''
    if isinstance(v, bool):
        v = int(v)
    if isinstance(v, float) and v == int(v):
        v = int(v)
    return html.escape(str(v), quote=True).replace('&#x27;', '&#39;')


NOTE_SYMBOL = ('<svg class="fb-note-icon" viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M3.5 1.5h6l3 3v10h-9z M9.5 1.5v3h3 '
               'M5.5 7.5h5 M5.5 9.5h5 M5.5 11.5h3" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round" '
               'stroke-linecap="round"/></svg>')


class Session:
    def __init__(self, build):
        self.id = secrets.token_hex(16)
        self.token = secrets.token_hex(16)
        self.widgets = {'page': {'id': 'page', 'kind': 'page', 'props': {}, 'children': [], 'events': {}}}
        self.updates, self.rendered, self.data, self.log, self.theme = [], False, {}, [], ''
        build(self)

    # --- Web Widgets.incl ---
    def queue(self, u):
        if self.rendered:
            self.updates.append(u)

    def add(self, parent, wid, kind, **props):
        w = {'id': wid, 'kind': kind, 'parent': parent, 'props': props, 'children': [], 'events': {}}
        self.widgets[wid] = w
        self.widgets[parent]['children'].append(wid)
        self.queue({'op': 'append', 'id': wid, 'parent': parent})
        return wid

    def on(self, wid, event, fn):
        self.widgets[wid]['events'][event] = fn
        if wid != 'page':
            self.queue({'op': 'redraw', 'id': wid})

    def change(self, wid, prop, value):
        self.widgets[wid]['props'][prop] = value
        self.queue({'op': prop, 'id': wid, 'value': value})

    def set_property(self, wid, prop, value):
        self.widgets[wid]['props'][prop] = value
        self.queue({'op': 'redraw', 'id': wid})

    def remove(self, wid):
        w = self.widgets.pop(wid)
        self.widgets[w['parent']]['children'].remove(wid)
        for c in list(w['children']):
            self.widgets.pop(c, None)
        self.queue({'op': 'remove', 'id': wid})

    def value(self, wid):
        return str(self.widgets[wid]['props'].get('value', ''))

    def fire(self, wid, event, value):
        fn = self.widgets.get(wid, {}).get('events', {}).get(event)
        if fn:
            fn(self, wid, value)
            return True
        return False

    # --- Web Render.incl ---
    def common(self, w):
        a = f' data-fb-id="{esc(w["id"])}" id="fb-{esc(w["id"])}"'
        if w['events']:
            a += f' data-fb-events="{esc(" ".join(w["events"]))}"'
        p = w['props']
        if p.get('visible') is False:
            a += ' hidden'
        if p.get('span'):
            a += f' data-fb-span="{p["span"]}"'
        if 'entity' in p and w['kind'] == 'container':
            a += ' data-fb-bound'
            if p.get('dirty'):
                a += ' data-fb-dirty'
            if p.get('autosave'):
                a += ' data-fb-autosave'
        return a

    def render(self, wid):
        w = self.widgets.get(wid)
        if not w:
            return ''
        p, c, k = w['props'], self.common(w), w['kind']
        dis = ' disabled' if p.get('enabled') is False else ''
        label = (f'<label class="form-label" for="fb-in-{esc(wid)}">{esc(p["label"])}</label>' if p.get('label') else '')
        if k == 'container':
            tag = 'form' if p['layout'] == 'form' else 'div'
            inner = ''.join(self.render(ch) for ch in w['children'])
            return f'<{tag} class="fb-container fb-{p["layout"]}"{c}{" novalidate" if tag == "form" else ""}>{inner}</{tag}>'
        if k == 'heading':
            return f'<h{p["level"]} class="fb-heading"{c}>{esc(p["text"])}</h{p["level"]}>'
        if k == 'text':
            return f'<p class="fb-text fb-{p.get("look", "")}"{c}>{esc(p["text"])}</p>'
        if k == 'link':
            return f'<a href="{esc(p.get("href") or "#")}"{c}>{esc(p["text"])}</a>'
        if k == 'message':
            empty = '' if p.get('text') else ' fb-empty'
            return f'<div class="alert alert-{p["role"]}{empty}" role="status" aria-live="polite"{c}>{esc(p.get("text"))}</div>'
        if k == 'button':
            native = f' data-fb-native="{esc(p["native"])}"' if p.get('native') else ''
            return f'<button type="button" class="btn btn-{p.get("role") or "secondary"}" data-fb-input{native}{c}{dis}>{esc(p["text"])}</button>'
        if k == 'field':
            return (f'<div class="mb-3 fb-field"{c}>{label}<input class="form-control" type="{p["type"]}" id="fb-in-{esc(wid)}" '
                    f'data-fb-input value="{esc(p.get("value"))}" placeholder="{esc(p.get("placeholder"))}"{dis}></div>')
        if k == 'checkbox':
            on = ' checked' if p.get('checked') else ''
            return (f'<div class="form-check mb-3 fb-check"{c}><input class="form-check-input" type="checkbox" id="fb-in-{esc(wid)}" '
                    f'data-fb-input{on}{dis}><label class="form-check-label" for="fb-in-{esc(wid)}">{esc(p["label"])}</label></div>')
        if k == 'select':
            opts = ''.join(f'<option value="{esc(o["code"])}"{" selected" if str(o["code"]) == str(p.get("value", "")) else ""}>{esc(o["title"])}</option>' for o in p['options'])
            return f'<div class="mb-3 fb-field"{c}>{label}<select class="form-select" id="fb-in-{esc(wid)}" data-fb-input{dis}>{opts}</select></div>'
        if k == 'table':
            cols = [col if isinstance(col, dict) else {'key': col, 'title': col} for col in p['columns']]
            edited = ' fb-edited' if any(col.get('input') for col in cols) else ''

            def cell(i, j, col, value):
                content = cell_content(i, j, col, value)
                if not col.get('link'):
                    return content
                t = esc(col['link'])
                return (f'<span class="fb-cell-linked">{content}<button type="button" class="btn btn-sm fb-cell-link" '
                        f'data-fb-link="{esc(col["key"])}" title="{t}" aria-label="{t}">&#8599;</button></span>')

            def cell_content(i, j, col, value):
                kind = col.get('input')
                if col.get('note'):                    # a notes column: a small symbol holding the text (Web Render.incl)
                    text = '' if value is None else str(value)
                    if not text and not kind:
                        return ''
                    look = ' fb-note-empty' if not text else ''
                    edit = ' data-fb-note-edit' if kind and not dis else ''
                    t = esc(col['title'])
                    return (f'<button type="button" class="fb-note{look}" data-fb-note="{esc(col["key"])}" data-fb-note-text="{esc(text)}"{edit} '
                            f'title="{t}" aria-label="{t}" aria-haspopup="dialog">{NOTE_SYMBOL}</button>')
                if not kind:
                    return esc(value)
                ident = f'id="fb-{esc(wid)}-{i}-{j}" data-fb-cell="{esc(col["key"])}" aria-label="{esc(col["title"])}"'
                if kind == 'checkbox':
                    on = ' checked' if str(value) not in ('', '0', 'None', 'false') else ''
                    return f'<input class="form-check-input fb-cell" type="checkbox" {ident}{on}{dis}>'
                step = ' step="any"' if kind == 'number' else ''
                return f'<input class="form-control form-control-sm fb-cell" type="{esc(kind)}" {ident} value="{esc(value)}"{step}{dis}>'
            head = ''.join(f'<th scope="col">{esc(col["title"])}</th>' for col in cols)
            rows = ''.join(
                f'<tr data-fb-row="{i}" tabindex="0"{" class=\"table-active\" aria-selected=\"true\"" if i == p.get("selected", -1) else ""}>'
                + ''.join(f'<td data-label="{esc(col["title"])}">{cell(i, j, col, r.get(col["key"]))}</td>' for j, col in enumerate(cols)) + '</tr>'
                for i, r in enumerate(p['rows']))
            return f'<div class="table-responsive fb-table{edited}"{c}><table class="table table-hover align-middle"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>'
        if k == 'map':
            return (f'<div class="fb-map" role="region" aria-label="Map" data-fb-map="{esc(json.dumps(p.get("points") or []))}" '
                    f'data-fb-selected="{p.get("selected", -1)}"{c}></div>')
        raise ValueError(k)

    def page(self):
        theme = f' data-fb-theme="{self.theme}"' if self.theme else ''
        body = ''.join(self.render(ch) for ch in self.widgets['page']['children'])
        self.rendered, self.updates = True, []
        return (f'<!doctype html><html lang="en"{theme}><head><meta charset="utf-8">'
                '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><title>Reference</title>'
                '<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">'
                f'<meta name="fb-token" content="{self.token}"><meta name="fb-base" content="/">'
                '<link rel="stylesheet" href="/fbweb/web.css"><script src="/fbweb/web.js" defer></script></head>'
                f'<body><main class="fb-page container" data-fb-id="page" id="fb-page">{body}</main><div class="fb-busy" aria-hidden="true"></div></body></html>')

    def take_updates(self):
        out = []
        for u in self.updates:
            u = dict(u)
            if u['op'] in ('append', 'redraw'):
                if u['id'] not in self.widgets:
                    continue
                u['html'] = self.render(u['id'])
            out.append(u)
        self.updates = []
        return out

    # --- Web Binding.incl (the dirty / auto-save part) ---
    def field_edited(self, wid):
        form = self.widgets[wid]['props'].get('form')
        if form and not self.widgets[form]['props'].get('dirty'):
            self.widgets[form]['props']['dirty'] = True
            self.queue({'op': 'dirty', 'id': form, 'value': True})

    def form_save(self, form):
        f = self.widgets[form]['props']
        saved = {self.widgets[w]['props']['attribute']: self.value(w) for w in f['fields']}
        STORE.setdefault(f['entity'], []).append(saved)
        f['dirty'] = False
        self.queue({'op': 'dirty', 'id': form, 'value': False})
        self.fire(form, 'saved', '')

    def save_dirty(self):
        for w in list(self.widgets.values()):
            if w['props'].get('autosave') and w['props'].get('dirty'):
                self.form_save(w['id'])

    # --- Web Events.incl ---
    def apply_values(self, values):
        for wid, v in values.items():
            w = self.widgets.get(wid)
            if not w:
                continue
            if w['kind'] == 'checkbox':
                if bool(w['props'].get('checked')) != bool(v):
                    w['props']['checked'] = bool(v)
                    self.field_edited(wid)
            elif str(w['props'].get('value', '')) != str(v):
                w['props']['value'] = str(v)
                self.field_edited(wid)

    def lifecycle(self, phase, detail):
        if phase in ('hidden', 'leaving', 'ended'):
            self.save_dirty()
        self.fire('page', phase, detail)


SESSIONS, STORE, EVENTS = {}, {}, []


def build_test_page(s):
    """The page the test drives: one of everything web.js must handle."""
    s.add('page', 'title', 'heading', text='Reference', level=1)
    s.add('page', 'count', 'text', text='0', look='')
    s.add('page', 'add', 'button', text='Add One', role='primary')
    s.add('page', 'nameField', 'field', label='Name', type='text', placeholder='', value='')
    s.add('page', 'greet', 'button', text='Greet', role='secondary')
    s.add('page', 'greeting', 'message', text='', role='info')
    s.add('page', 'echo', 'text', text='', look='muted')
    s.add('page', 'agree', 'checkbox', label='I agree', checked=False)
    s.add('page', 'colour', 'select', label='Colour', options=[{'code': '', 'title': 'None'}, {'code': 'r', 'title': 'Red'}, {'code': 'g', 'title': 'Green'}], value='')
    s.add('page', 'people', 'table', columns=['Name', 'Town'], rows=[{'Name': 'Alice', 'Town': 'Hamilton'}, {'Name': 'Bob', 'Town': "St. George's"}], selected=-1)
    s.add('page', 'grid', 'table', columns=[{'key': 'Product', 'title': 'Product', 'link': 'Open Product'}, {'key': 'Qty', 'title': 'Qty', 'input': 'number'},
                                            {'key': 'Ok', 'title': 'Ok', 'input': 'checkbox'}],
          rows=[{'Product': 'Chai', 'Qty': 12, 'Ok': 1}, {'Product': 'Tofu', 'Qty': 3, 'Ok': 0}], selected=-1)
    # notes (long text): a small symbol in the cell, the text in an overlay beside it; an edited grid's note is typed there
    s.add('page', 'notes', 'table', columns=['Name', {'key': 'Notes', 'title': 'Notes', 'note': True}],
          rows=[{'Name': 'Nancy', 'Notes': 'Education includes a BA in psychology.\nShe is a member of <b>Toastmasters</b>.'},
                {'Name': 'Andrew', 'Notes': ''}], selected=-1)
    s.add('page', 'noteGrid', 'table', columns=['Name', {'key': 'Memo', 'title': 'Memo', 'note': True, 'input': 'text'}],
          rows=[{'Name': 'Chai', 'Memo': 'Ten boxes'}, {'Name': 'Tofu', 'Memo': ''}], selected=-1)
    s.add('page', 'more', 'link', text='Add a line', href='')
    s.add('page', 'lines', 'container', layout='column')
    s.add('page', 'itemForm', 'container', layout='form', entity='Item', fields=['product'], dirty=False, autosave=True)
    s.add('itemForm', 'product', 'field', label='Product', type='text', placeholder='', value='', attribute='Product', form='itemForm')
    s.add('page', 'noteForm', 'container', layout='form', entity='Note', fields=['note'], dirty=False, autosave=False)
    s.add('noteForm', 'note', 'field', label='Note', type='text', placeholder='', value='', attribute='Note', form='noteForm')
    s.add('page', 'theme', 'select', label='Theme', options=[{'code': '', 'title': 'System'}, {'code': 'dark', 'title': 'Dark'}], value='')
    s.add('page', 'phone', 'container', layout='toolbar')
    for wid, title, service in (('whereBtn', 'Where am I?', 'location'), ('photoBtn', 'Take a Photo', 'photo'), ('scanBtn', 'Scan a Code', 'scan')):
        s.add('phone', wid, 'button', text=title, role='secondary', native=service)
    s.add('page', 'phoneAnswer', 'text', text='', look='muted')
    # a map (WebMap): three suppliers, one without a location (no pin); a title that looks like HTML stays text
    s.add('page', 'where', 'map', selected=-1, points=[
        {'lat': '51.5072', 'lng': '-0.1276', 'title': '<b>Exotic Liquids</b>', 'detail': 'London', 'row': 0},
        {'lat': '', 'lng': '', 'title': 'New Orleans Cajun Delights', 'detail': 'New Orleans', 'row': 1},
        {'lat': 42.28, 'lng': -83.74, 'title': "Grandma Kelly's Homestead", 'detail': 'Ann Arbor', 'row': 2}])
    # the List under the map: forty rows, scrolled in its own box so the map stays in view
    s.add('page', 'suppliers', 'table', columns=['Company', 'City'],
          rows=[{'Company': f'Supplier {i + 1}', 'City': 'Town'} for i in range(40)], selected=-1)

    def add(s, w, v):
        n = int(s.widgets['count']['props']['text']) + 1
        s.change('count', 'text', str(n))
        if n == 3:
            s.change('add', 'enabled', False)

    def greet(s, w, v):
        name = s.value('nameField')
        s.set_property('greeting', 'text', f'Hello, {name}' if name else 'Type a name first.')
        if not name:
            s.queue({'op': 'focus', 'id': 'nameField'})

    def record(s, w, v):
        EVENTS.append((w, v))
        s.change('echo', 'text', f'{w}:{v}')

    def more(s, w, v):
        n = len(s.widgets['lines']['children'])
        s.add('lines', f'line{n}', 'text', text=f'line {n}', look='')
        if n == 1:
            s.remove('line0')

    def theme(s, w, v):
        s.theme = v
        s.queue({'op': 'theme', 'id': 'page', 'value': v})

    s.on('add', 'clicked', add)
    s.on('greet', 'clicked', greet)
    s.on('nameField', 'entered', greet)
    s.on('nameField', 'typed', record)
    s.on('agree', 'changed', record)
    s.on('colour', 'changed', record)
    s.on('people', 'selected', record)
    s.on('grid', 'selected', record)
    s.on('grid', 'edited', record)
    s.on('grid', 'linked', record)
    s.on('notes', 'selected', record)
    s.on('noteGrid', 'selected', record)
    s.on('noteGrid', 'edited', record)
    s.on('more', 'clicked', more)
    s.on('theme', 'changed', theme)

    def pin(s, w, v):
        record(s, w, v)
        s.set_property('where', 'selected', int(v))
        s.set_property('suppliers', 'selected', 35)   # its row, far down the List
    s.on('where', 'selected', pin)
    def captured(s, w, v):
        EVENTS.append((w, 'captured', v))
        s.change('phoneAnswer', 'text', f'{w} captured')

    def failed(s, w, v):
        EVENTS.append((w, 'failed', v))
        s.change('phoneAnswer', 'text', f'{w} failed: {v}')

    for wid in ('whereBtn', 'photoBtn', 'scanBtn'):
        s.on(wid, 'captured', captured)
        s.on(wid, 'failed', failed)
    s.on('itemForm', 'saved', lambda s, w, v: EVENTS.append(('saved', s.widgets['product']['props']['value'])))
    for phase in ('shown', 'hidden', 'visible', 'leaving'):
        s.on('page', phase, lambda s, w, v, phase=phase: EVENTS.append(('page', phase, v)))


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, status, ctype, body, headers=()):
        data = body.encode()
        self.send_response(status)
        self.send_header('Content-Type', ctype + '; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        # the FB app's policy (Web Events.incl WebPageAnswer): images from https too - a map's tiles
        self.send_header('Content-Security-Policy', "default-src 'self'; img-src 'self' data: https:; style-src 'self' https://cdn.jsdelivr.net; script-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        for k, v in headers:
            self.send_header(k, v)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def session(self):
        for part in (self.headers.get('Cookie') or '').split(';'):
            k, _, v = part.strip().partition('=')
            if k == 'fbweb' and v in SESSIONS:
                return SESSIONS[v]
        return None

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        if path == '/__state':          # the test reads what the server saw
            return self.send(200, 'application/json', json.dumps({'events': EVENTS, 'store': STORE}))
        if path == '/__end_sessions':   # the test ends every session, as the idle timer would
            SESSIONS.clear()
            return self.send(200, 'application/json', '{}')
        if path == '/':
            s, headers, detail = self.session(), [], 'again'
            if not s:
                s = Session(build_test_page)
                SESSIONS[s.id] = s
                headers.append(('Set-Cookie', f'fbweb={s.id}; Path=/; HttpOnly; SameSite=Strict'))
                detail = 'first'
            s.lifecycle('shown', detail)
            return self.send(200, 'text/html', s.page(), headers)
        if path in ('/fbweb/web.js', '/fbweb/web.css', '/fbweb/leaflet.js', '/fbweb/leaflet.css'):
            name = os.path.basename(path)
            return self.send(200, 'text/javascript' if name.endswith('.js') else 'text/css', open(os.path.join(RES, name)).read())
        self.send(404, 'text/plain', 'not found')

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get('Content-Length') or 0)).decode()
        if self.path != '/fbweb/event':
            return self.send(404, 'text/plain', 'not found')
        s = self.session()
        ev = json.loads(body or '{}')
        if not s or ev.get('token') != s.token:
            return self.send(200, 'application/json', json.dumps({'expired': True, 'updates': []}))
        s.apply_values(ev.get('values') or {})
        w, e, v = ev.get('widget', ''), ev.get('event', ''), ev.get('value', '')
        if w == 'page':
            if e != 'alive':
                s.lifecycle(e, v)
        else:
            if e == 'selected':
                s.widgets[w]['props']['selected'] = int(v)
            s.fire(w, e, v)
        self.send(200, 'application/json', json.dumps({'updates': s.take_updates()}))


def serve(port):
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', port), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


BROWSER_TEST = r"""
const { chromium } = require('playwright');
const url = process.argv[2];
let failures = 0;
const check = (name, ok) => { console.log((ok ? 'PASS ' : 'FAIL ') + name); if (!ok) failures++; };
const state = async () => (await fetch(url + '__state')).json();
const has = (events, e) => events.some(x => JSON.stringify(x) === JSON.stringify(e));
const beforeUnloadGuarded = (page) => page.evaluate(() => { const e = new Event('beforeunload', { cancelable: true }); window.dispatchEvent(e); return e.defaultPrevented; });
const setVisibility = (page, v) => page.evaluate((v) => { Object.defineProperty(document, 'visibilityState', { value: v, configurable: true }); document.dispatchEvent(new Event('visibilitychange')); }, v);
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  // the map's tiles: a blank one here (no network to OpenStreetMap in the test), and every tile asked for counted
  const tiles = [];
  await page.route('https://tile.openstreetmap.org/**', (r) => { tiles.push(r.request()); r.fulfill({ status: 200, contentType: 'image/png',
    body: Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=', 'base64') }); });
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.goto(url);
  await page.waitForLoadState('networkidle');
  const cookies = await page.context().cookies();
  check('the page: a session cookie, HttpOnly', cookies.some(c => c.name === 'fbweb' && c.httpOnly));
  check('lifecycle: shown (first)', has((await state()).events, ['page', 'shown', 'first']));
  await page.evaluate(() => { window.__loads = 1; });

  await page.click('#fb-add');
  await page.waitForFunction(() => document.querySelector('#fb-count').textContent === '1');
  await page.click('#fb-add');
  await page.click('#fb-add');
  await page.waitForFunction(() => document.querySelector('#fb-count').textContent === '3');
  check('clicks answered in place, in order (1, 2, 3)', (await page.textContent('#fb-count')) === '3');
  check('enabled: the FB app turned the button off', await page.isDisabled('#fb-add'));
  check('no reload: the page is the same document', (await page.evaluate(() => window.__loads)) === 1);

  // the map (WebMap): Leaflet loaded from the app, a pin for each point with a location, OpenStreetMap's tiles
  await page.waitForFunction(() => document.querySelectorAll('#fb-where path.leaflet-interactive').length === 2, null, { timeout: 15000 });
  check('map: Leaflet loaded from the app (fbweb/leaflet.js), its stylesheet before web.css', await page.evaluate(() =>
    !!window.L && [...document.scripts].some(s => s.src.endsWith('/fbweb/leaflet.js'))
    && [...document.querySelectorAll('link[rel=stylesheet]')].map(l => l.getAttribute('href')).join(' ').indexOf('leaflet.css') < [...document.querySelectorAll('link[rel=stylesheet]')].map(l => l.getAttribute('href')).join(' ').indexOf('web.css')));
  check('map: two pins (the point without a location has none)', (await page.locator('#fb-where path.leaflet-interactive').count()) === 2);
  check('map: OpenStreetMap\'s tiles, asked with the site\'s address, and its credit shown', tiles.length > 0
    && tiles.every(t => t.headers()['referer'] !== undefined)
    && (await page.textContent('#fb-where .leaflet-control-attribution')).includes('OpenStreetMap contributors'));
  await page.evaluate(() => { window.__pane = document.querySelector('#fb-where .leaflet-map-pane'); });
  await page.locator('#fb-where path.leaflet-interactive').nth(0).hover();
  await page.waitForSelector('#fb-where .leaflet-tooltip');
  check('map: a pin\'s label is text (a title that looks like HTML is shown as typed), its detail under it',
    await page.evaluate(() => { const t = document.querySelector('#fb-where .leaflet-tooltip'); return t.textContent.includes('<b>Exotic Liquids</b>') && !t.querySelector('b') && t.textContent.includes('London'); }));
  await page.evaluate(() => document.querySelector('#fb-where').scrollIntoView({ block: 'center' }));   // Leaflet focuses its map on a click
  await page.evaluate(() => { addEventListener('pointerdown', () => { window.__mapTop = document.querySelector('#fb-where').getBoundingClientRect().top; }, { capture: true, once: true }); });
  await page.locator('#fb-where path.leaflet-interactive').nth(1).click({ force: true });
  await page.waitForFunction(() => document.querySelector('#fb-echo').textContent === 'where:2');
  await page.waitForFunction(() => !!document.querySelector('#fb-suppliers tr[data-fb-row="35"][aria-selected="true"]'));
  check('map: the List under it scrolls in its own box (the page does not), its header kept in view', await page.evaluate(() => {
    const box = document.querySelector('#fb-suppliers'), css = getComputedStyle(box);
    return css.overflowY === 'auto' && box.scrollHeight > box.clientHeight
      && getComputedStyle(box.querySelector('thead th')).position === 'sticky'
      && getComputedStyle(document.querySelector('#fb-people')).maxHeight !== getComputedStyle(box).maxHeight; }));
  check('map: the row chosen far down the List is scrolled into view inside its box, under the header; the map stays where it was on screen',
    await page.evaluate(() => {
      const box = document.querySelector('#fb-suppliers'), b = box.getBoundingClientRect();
      const r = box.querySelector('tr[data-fb-row="35"]').getBoundingClientRect();
      const under = b.top + box.querySelector('thead').offsetHeight;
      return box.scrollTop > 0 && r.top >= under - 1 && r.bottom <= b.bottom + 1 && Math.abs(document.querySelector('#fb-where').getBoundingClientRect().top - window.__mapTop) < 1; }));
  check('map: a pin clicked sends "selected" with its row (2: the third point, the second pin)', has((await state()).events, ['where', '2']));
  await page.waitForFunction(() => document.querySelector('#fb-where').getAttribute('data-fb-selected') === '2');
  check('map: the app\'s choice drawn in place - the same map (not drawn again), still two pins',
    await page.evaluate(() => document.querySelector('#fb-where .leaflet-map-pane') === window.__pane
      && document.querySelectorAll('#fb-where path.leaflet-interactive').length === 2));
  check('map: a List in another card of the map\'s page takes the height the map leaves; on a page without a map, a List is about eight rows high (author, 2026-12-12), its header kept in view',
    await page.evaluate(() => {
      const make = (withMap) => { const p = document.createElement('div'); p.innerHTML = (withMap ? '<div class="fb-container fb-card"><div class="fb-map"></div></div>' : '')
        + '<div class="fb-container fb-card"><div class="table-responsive fb-table"><table class="table"><thead><tr><th>A</th></tr></thead><tbody></tbody></table></div></div>';
        document.body.appendChild(p); const t = p.querySelector('.fb-table'), css = getComputedStyle(t), out = [css.maxHeight, getComputedStyle(t.querySelector('th')).position]; p.remove(); return out; };
      const [on, off] = [make(true), make(false)];
      const rows = parseFloat(off[0]) / (2.7 * parseFloat(getComputedStyle(document.body).fontSize));
      return on[0] !== 'none' && on[1] === 'sticky' && on[0] !== off[0] && off[1] === 'sticky' && rows > 8 && rows < 10; }));
  check('map: the pin chosen in the theme\'s chosen colour, the other in its pin colour', await page.evaluate(() => {
    const fills = [...document.querySelectorAll('#fb-where path.leaflet-interactive')].map(p => p.getAttribute('fill'));
    const css = getComputedStyle(document.querySelector('#fb-where'));
    return fills.length === 2 && fills.includes(css.getPropertyValue('--fb-map-pin-chosen').trim()) && fills.includes(css.getPropertyValue('--fb-map-pin').trim()); }));

  await page.click('#fb-greet');
  await page.waitForFunction(() => document.querySelector('#fb-greeting').textContent.startsWith('Type'));
  check('redraw: a message band shown', !(await page.evaluate(() => document.querySelector('#fb-greeting').classList.contains('fb-empty'))));
  await page.waitForFunction(() => document.activeElement && document.activeElement.id === 'fb-in-nameField');
  check('focus: the FB app moved the focus', true);

  const evil = '<img src=x onerror="window.__xss=1">';
  await page.fill('#fb-in-nameField', evil);
  await page.press('#fb-in-nameField', 'Enter');
  await page.waitForFunction(() => document.querySelector('#fb-greeting').textContent.startsWith('Hello'));
  check('entered + values: the field value reached FB with the event', (await page.textContent('#fb-greeting')) === 'Hello, ' + evil);
  check('escaping: typed HTML stays text', (await page.evaluate(() => window.__xss)) === undefined && (await page.$('#fb-greeting img')) === null);
  await page.waitForFunction(() => document.querySelector('#fb-echo').textContent.startsWith('nameField:'));
  check('typed: sent after a pause, with the text', (await page.textContent('#fb-echo')) === 'nameField:' + evil);

  await page.check('#fb-in-agree');
  await page.waitForFunction(() => document.querySelector('#fb-echo').textContent === 'agree:true');
  check('changed: a check box', true);
  await page.selectOption('#fb-in-colour', 'g');
  await page.waitForFunction(() => document.querySelector('#fb-echo').textContent === 'colour:g');
  check('changed: a drop-down', true);
  await page.click('#fb-people tr[data-fb-row="1"]');
  await page.waitForFunction(() => document.querySelector('#fb-echo').textContent === 'people:1');
  check('selected: a table row, marked at once', (await page.getAttribute('#fb-people tr[data-fb-row="1"]', 'aria-selected')) === 'true');

  // an edited table: a cell's change sends "edited" { row, column, value }; Return ends the cell
  await page.fill('#fb-grid-1-1', '7');
  await page.press('#fb-grid-1-1', 'Enter');
  await page.waitForFunction(() => document.querySelector('#fb-echo').textContent.startsWith('grid:{'));
  check('edited: a cell typed in, Return: row, column and value', (await page.textContent('#fb-echo')) === 'grid:' + JSON.stringify({ row: 1, column: 'Qty', value: '7' }));
  check('edited: the table shows unsaved changes, the page asks before it is left', await page.evaluate(() => document.querySelector('#fb-grid').hasAttribute('data-fb-dirty')) && await beforeUnloadGuarded(page));
  await page.click('#fb-grid-0-2');
  await page.waitForFunction(() => document.querySelector('#fb-echo').textContent.includes('"Ok"'));
  check('edited: a check box cell sends 0 or 1', (await page.textContent('#fb-echo')) === 'grid:' + JSON.stringify({ row: 0, column: 'Ok', value: '0' }));
  let gridSelected = (await state()).events.filter(e => e[0] === 'grid' && e[1] === '0').length;
  check('a click in a cell chooses its row', gridSelected === 1);
  await page.click('#fb-grid-0-1');
  await page.waitForTimeout(300);
  check('...once: another click in the row chosen sends nothing', (await state()).events.filter(e => e[0] === 'grid' && e[1] === '0').length === 1);
  // a column with a link: a small button in each cell sends "linked" { row, column } (a row's way to another page)
  await page.click('#fb-grid tr[data-fb-row="1"] [data-fb-link]');
  await page.waitForFunction(() => document.querySelector('#fb-echo').textContent.includes('"Product"'));
  check('linked: a cell\'s link button sends its row and column', (await page.textContent('#fb-echo')) === 'grid:' + JSON.stringify({ row: 1, column: 'Product', value: '' }));
  check('linked: the button does not also choose the row', (await state()).events.filter(e => e[0] === 'grid' && e[1] === '1').length === 0);
  await page.evaluate(() => document.querySelector('#fb-grid').removeAttribute('data-fb-dirty'));

  // notes: a small symbol in the cell, not the text, not a button with a word; the text in an overlay beside it, with Done
  const noteCell = await page.evaluate(() => {
    const td = document.querySelector('#fb-notes tr[data-fb-row="0"] td:nth-child(2)');
    const b = td.querySelector('[data-fb-note]');
    return { text: td.textContent.trim(), svg: !!(b && b.querySelector('svg')), w: b ? b.getBoundingClientRect().width : 0,
             border: b ? getComputedStyle(b).borderTopWidth : '', empty: document.querySelector('#fb-notes tr[data-fb-row="1"] td:nth-child(2)').innerHTML };
  });
  check('notes: the cell shows a small symbol, not the text or a word', noteCell.text === '' && noteCell.svg && noteCell.w > 0 && noteCell.w <= 28 && noteCell.border === '0px');
  check('notes: no note, no symbol', noteCell.empty === '');
  await page.click('#fb-notes tr[data-fb-row="0"] [data-fb-note]');
  await page.waitForSelector('.fb-note-pop');
  const pop = await page.evaluate(() => {
    const el = document.querySelector('.fb-note-pop'), sym = document.querySelector('#fb-notes tr[data-fb-row="0"] [data-fb-note]');
    const r = el.getBoundingClientRect(), s = sym.getBoundingClientRect();
    return { title: el.querySelector('.fb-note-pop-title').textContent, text: el.querySelector('.fb-note-pop-text').textContent,
             html: el.querySelector('.fb-note-pop-text').innerHTML, done: el.querySelector('.fb-note-done').textContent,
             near: Math.abs(r.top - s.bottom) < 20 || Math.abs(s.top - r.bottom) < 20, inView: r.left >= 0 && r.right <= innerWidth,
             focused: document.activeElement && document.activeElement.classList.contains('fb-note-done'), expanded: sym.getAttribute('aria-expanded') };
  });
  check('notes: the symbol opens an overlay beside it with the column title, the whole text and Done',
        pop.title === 'Notes' && pop.text === 'Education includes a BA in psychology.\nShe is a member of <b>Toastmasters</b>.' && pop.done === 'Done' && pop.near && pop.inView && pop.focused && pop.expanded === 'true');
  check('notes: the text is shown as text, never as HTML', !pop.html.includes('<b>'));
  await page.waitForFunction(() => document.querySelector('#fb-echo').textContent === 'notes:0');
  check('notes: the symbol chooses its row too', true);
  await page.click('.fb-note-done');
  await page.waitForFunction(() => !document.querySelector('.fb-note-pop'));
  check('notes: Done closes it, the symbol has the focus again', await page.evaluate(() => document.activeElement.hasAttribute('data-fb-note') && !document.activeElement.hasAttribute('aria-expanded')));
  await page.click('#fb-notes tr[data-fb-row="0"] [data-fb-note]');
  await page.waitForSelector('.fb-note-pop');
  await page.keyboard.press('Escape');
  await page.waitForFunction(() => !document.querySelector('.fb-note-pop'));
  await page.click('#fb-notes tr[data-fb-row="0"] [data-fb-note]');
  await page.waitForSelector('.fb-note-pop');
  await page.click('#fb-title');
  await page.waitForFunction(() => !document.querySelector('.fb-note-pop'));
  check('notes: Escape or a click elsewhere closes it too', true);
  // an edited grid's note: a faint symbol where there is none; the overlay is a text box and Done sends "edited"
  check('notes: an edited grid shows a faint symbol to write a note', await page.evaluate(() => !!document.querySelector('#fb-noteGrid tr[data-fb-row="1"] .fb-note.fb-note-empty[data-fb-note-edit]')));
  await page.click('#fb-noteGrid tr[data-fb-row="0"] [data-fb-note]');
  await page.waitForSelector('.fb-note-pop textarea');
  check('notes: an edited note opens in a text box', (await page.inputValue('.fb-note-pop textarea')) === 'Ten boxes');
  await page.fill('.fb-note-pop textarea', 'Ten boxes\nKeep cold');
  await page.click('.fb-note-done');
  await page.waitForFunction(() => document.querySelector('#fb-echo').textContent.includes('"Memo"'));
  check('notes: Done sends the changed note as "edited"', (await page.textContent('#fb-echo')) === 'noteGrid:' + JSON.stringify({ row: 0, column: 'Memo', value: 'Ten boxes\nKeep cold' })
        && await page.evaluate(() => document.querySelector('#fb-noteGrid').hasAttribute('data-fb-dirty')));
  await page.evaluate(() => document.querySelector('#fb-noteGrid').removeAttribute('data-fb-dirty'));

  await page.click('#fb-more');
  await page.waitForSelector('#fb-line0');
  await page.click('#fb-more');
  await page.waitForSelector('#fb-line1');
  await page.waitForFunction(() => !document.querySelector('#fb-line0'));
  check('append and remove: widgets added and taken away', (await page.textContent('#fb-line1')) === 'line 1');
  check('an action link does not navigate', page.url() === url);

  await page.selectOption('#fb-in-theme', 'dark');
  await page.waitForFunction(() => document.documentElement.getAttribute('data-fb-theme') === 'dark');
  check('theme: dark from FB, its colours applied', (await page.evaluate(() => getComputedStyle(document.body).backgroundColor)) === 'rgb(22, 22, 24)');

  await page.fill('#fb-in-note', 'remember the milk');
  check('dirty: a bound form shows unsaved changes at once', await page.evaluate(() => document.querySelector('#fb-noteForm').hasAttribute('data-fb-dirty')));
  check('the page asks before it is left with unsaved changes', await beforeUnloadGuarded(page));
  await page.fill('#fb-in-note', '');
  await page.evaluate(() => document.querySelector('#fb-noteForm').removeAttribute('data-fb-dirty'));
  await page.fill('#fb-in-product', 'Widget');
  check('an auto-saving form does not hold the page', !(await beforeUnloadGuarded(page)));
  await setVisibility(page, 'hidden');
  await page.waitForTimeout(600);
  let st = await state();
  check('hidden: the auto-saving form was saved by the lifecycle', JSON.stringify(st.store.Item) === JSON.stringify([{ Product: 'Widget' }]) && has(st.events, ['saved', 'Widget']));
  check('lifecycle: hidden', has(st.events, ['page', 'hidden', '']));
  await setVisibility(page, 'visible');
  await page.waitForTimeout(600);
  check('lifecycle: visible', has((await state()).events, ['page', 'visible', '']));

  await page.reload();
  await page.waitForLoadState('networkidle');
  check('lifecycle: shown (again) - the same session', has((await state()).events, ['page', 'shown', 'again']) && (await page.textContent('#fb-count')) === '3');
  check('the reloaded page shows the session as it was (theme, fields)', (await page.evaluate(() => document.documentElement.getAttribute('data-fb-theme'))) === 'dark' && (await page.inputValue('#fb-in-colour')) === 'g');
  check('no inline script needed (the CSP allows only web.js)', await page.evaluate(() => [...document.scripts].every(s => s.src)));

  const forged = await page.evaluate(() => fetch('/fbweb/event', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ token: 'x', widget: 'add', event: 'clicked', value: '', values: {} }) }).then(r => r.json()));
  check('an event without the token is refused', forged.expired === true);

  await fetch(url + '__end_sessions');
  await page.click('#fb-greet');
  await page.waitForSelector('.fb-banner:not([hidden])');
  check('an ended session: the page says so', true);
  await page.waitForFunction(() => document.querySelector('#fb-count') && document.querySelector('#fb-count').textContent === '0', null, { timeout: 8000 });
  check('... and starts again with a fresh session', true);

  const leavingBefore = (await state()).events.filter(e => e[0] === 'page' && e[1] === 'leaving').length;
  await page.goto('about:blank');
  await new Promise(r => setTimeout(r, 600));
  check('lifecycle: leaving (a beacon as the page goes)', (await state()).events.filter(e => e[0] === 'page' && e[1] === 'leaving').length > leavingBefore);
  check('no script errors', errors.length === 0);
  if (errors.length) console.log(errors.join('\n'));
  await browser.close();
  console.log('web toolkit: ' + (failures ? failures + ' failed' : 'all passed'));
  process.exit(failures ? 1 : 0);
})().catch((e) => { console.log('FAIL ' + e); process.exit(1); });
"""


# phones and tablets: the layout at an iPhone's and an iPad's size, and the phone's services (WebNativeButton) - with a
# stand-in for the iOS shell's bridge, and with the browser's own location and photo picker outside it
PHONE_TEST = r"""
const { chromium } = require('playwright');
const url = process.argv[2];
let failures = 0;
const check = (name, ok) => { console.log((ok ? 'PASS ' : 'FAIL ') + name); if (!ok) failures++; };
const state = async () => (await fetch(url + '__state')).json();
const lastEvent = async (w) => (await state()).events.filter(e => e[0] === w).pop();
const answered = (page, text) => page.waitForFunction((t) => document.querySelector('#fb-phoneAnswer').textContent.startsWith(t), text);
(async () => {
  const browser = await chromium.launch();
  const errors = [];
  const open = async (options, init) => {
    const context = await browser.newContext(options);
    await context.route('https://tile.openstreetmap.org/**', (r) => r.fulfill({ status: 204 }));   // the map's tiles: none here
    const page = await context.newPage();
    page.on('pageerror', (e) => errors.push(String(e)));
    if (init) await page.addInitScript(init);
    await page.goto(url);
    await page.waitForLoadState('networkidle');
    return page;
  };

  // an iPhone: one column, finger-sized controls, the table's rows as cards, nothing wider than the screen
  let page = await open({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 3 });
  check('iPhone: the page never scrolls sideways', await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth));
  check('iPhone: buttons are at least 44 points tall', await page.evaluate(() => document.querySelector('#fb-add').getBoundingClientRect().height >= 44));
  check('iPhone: fields use 16px text (Safari does not zoom in)', await page.evaluate(() => getComputedStyle(document.querySelector('#fb-in-nameField')).fontSize === '16px'));
  check('iPhone: the table\'s rows are cards, each value beside its column\'s title', await page.evaluate(() => {
    const td = document.querySelector('#fb-people tbody tr td');
    return getComputedStyle(td).display === 'flex' && getComputedStyle(td, '::before').content === '"Name"'
      && document.querySelector('#fb-people thead').getBoundingClientRect().height <= 1;
  }));
  check('iPhone: the head carries viewport-fit=cover and the Home Screen tags', await page.evaluate(() =>
    document.querySelector('meta[name=viewport]').content.includes('viewport-fit=cover') && !!document.querySelector('meta[name=apple-mobile-web-app-capable]')));
  await page.context().close();

  // an iPad: the table keeps its columns
  page = await open({ viewport: { width: 820, height: 1180 }, isMobile: true, hasTouch: true });
  check('iPad: the table keeps its heading and columns', await page.evaluate(() =>
    getComputedStyle(document.querySelector('#fb-people tbody td')).display === 'table-cell' && document.querySelector('#fb-people thead').getBoundingClientRect().height > 10));
  check('iPad: nothing wider than the screen', await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth));
  await page.context().close();

  // inside the iOS shell (a stand-in for its bridge): the request goes to the shell; its answer comes back as an event
  const shell = (answer) => `window.__asked = []; window.webkit = { messageHandlers: { imagery: { postMessage: (m) => {
      window.__asked.push(m); setTimeout(() => window.ImageryNative.done(m.id, ${answer}), 20); } } } };`;
  page = await open({}, shell("{ ok: true, value: { text: 'ABC-123', kind: 'qr' } }"));
  await page.click('#fb-scanBtn');
  await answered(page, 'scanBtn captured');
  const asked = await page.evaluate(() => window.__asked);
  check('shell: the scan request went to the shell ({ id, service, args })', asked.length === 1 && asked[0].service === 'scan' && typeof asked[0].id === 'number');
  let ev = await lastEvent('scanBtn');
  check('shell: the answer reached FB as "captured", JSON text', ev && ev[1] === 'captured' && JSON.parse(ev[2]).text === 'ABC-123');
  check('shell: ImageryNative says it is in the shell', await page.evaluate(() => window.ImageryNative.inShell()));
  check('shell: an answer for an unknown request is ignored', await page.evaluate(() => { window.ImageryNative.done(999, { ok: true }); return true; }));
  await page.context().close();

  page = await open({}, shell("{ ok: false, error: 'The user did not allow the camera.' }"));
  await page.click('#fb-photoBtn');
  await answered(page, 'photoBtn failed');
  ev = await lastEvent('photoBtn');
  check('shell: a refusal reaches FB as "failed", with the reason', ev && ev[1] === 'failed' && ev[2] === 'The user did not allow the camera.');
  await page.context().close();

  // a browser, outside the shell: its own location; a photo from its picker, scaled; no scanner
  page = await open({ permissions: ['geolocation'], geolocation: { latitude: 32.2949, longitude: -64.7814, accuracy: 25 } });
  check('browser: not in the shell', !(await page.evaluate(() => window.ImageryNative.inShell())));
  await page.click('#fb-whereBtn');
  await answered(page, 'whereBtn captured');
  ev = await lastEvent('whereBtn');
  const place = ev && JSON.parse(ev[2]);
  check('browser: the location from the browser (latitude, longitude, accuracy)', place && Math.abs(place.latitude - 32.2949) < 1e-6 && Math.abs(place.longitude + 64.7814) < 1e-6 && place.accuracy === 25);

  const png = await page.evaluate(() => { const c = document.createElement('canvas'); c.width = 2000; c.height = 1000;
    const g = c.getContext('2d'); g.fillStyle = '#2f5d8a'; g.fillRect(0, 0, 2000, 1000); return c.toDataURL('image/png').split(',')[1]; });
  const [chooser] = await Promise.all([page.waitForEvent('filechooser'), page.click('#fb-photoBtn')]);
  check('browser: the photo button opens the picker, camera first', (await chooser.element().getAttribute('capture')) === 'environment');
  await chooser.setFiles({ name: 'photo.png', mimeType: 'image/png', buffer: Buffer.from(png, 'base64') });
  await answered(page, 'photoBtn captured');
  ev = await lastEvent('photoBtn');
  const photo = ev && JSON.parse(ev[2]);
  check('browser: the photo arrives as JPEG, scaled to 1280 on its long side', photo && photo.width === 1280 && photo.height === 640
    && photo.type === 'image/jpeg' && Buffer.from(photo.jpeg, 'base64').slice(0, 2).toString('hex') === 'ffd8');
  check('browser: the photo fits in one event (under 1 MB)', ev && ev[2].length < 1000000);

  await page.click('#fb-scanBtn');
  await answered(page, 'scanBtn failed');
  ev = await lastEvent('scanBtn');
  check('browser: a service only the app has fails politely', ev && ev[1] === 'failed' && ev[2] === 'Only in the app');
  await page.context().close();

  page = await open({ permissions: [], geolocation: { latitude: 1, longitude: 1 } });
  await page.click('#fb-whereBtn');
  await answered(page, 'whereBtn failed');
  check('browser: location refused - "failed" with the reason', (await lastEvent('whereBtn'))[2] === 'The location was not allowed.');
  await page.context().close();

  check('no script errors', errors.length === 0);
  if (errors.length) console.log(errors.join('\n'));
  await browser.close();
  console.log('web toolkit, phones: ' + (failures ? failures + ' failed' : 'all passed'));
  process.exit(failures ? 1 : 0);
})().catch((e) => { console.log('FAIL ' + e); process.exit(1); });
"""


def run_tests():
    import shutil
    import subprocess
    import tempfile
    node = shutil.which('node')
    if not node or subprocess.run([node, '-e', "require('playwright')"], capture_output=True).returncode != 0:
        print('SKIP  web.js in a browser (no node + playwright here)')
        return True
    srv = serve(0)
    url = f'http://127.0.0.1:{srv.server_address[1]}/'
    with tempfile.TemporaryDirectory() as tmp:
        ok = True
        for name, test in (('web_toolkit_test.js', BROWSER_TEST), ('web_toolkit_phone_test.js', PHONE_TEST)):
            script = os.path.join(tmp, name)
            open(script, 'w').write(test)
            run = subprocess.run([node, script, url], capture_output=True, text=True, timeout=180)
            print(run.stdout.rstrip())
            if run.returncode != 0 and run.stderr:
                print(run.stderr.rstrip())
            ok = ok and run.returncode == 0
    srv.shutdown()
    return ok


if __name__ == '__main__':
    if '--serve' in sys.argv:
        port = int(sys.argv[sys.argv.index('--serve') + 1])
        serve(port)
        print(f'http://127.0.0.1:{port}/  (Ctrl-C to stop)')
        threading.Event().wait()
    sys.exit(0 if run_tests() else 1)
