/*
 * web.js - Web Toolkit for FutureBasic: the browser's half
 *
 * The page is built by FutureBasic. This script sends what the user does to the FB app, asynchronously (AJAX:
 * fetch, JSON), and applies the changes the app answers with - in place, without reloading the page. Events are sent
 * one at a time, in the order they happened, so the FB code sees them as the user made them; the page stays usable
 * meanwhile. Every event carries the values of the page's fields, so FB always reads what the user sees.
 *
 * The page's lifecycle (Web Events.incl): shown (the FB app's answer to the page request), hidden / visible (tab or
 * window switched), leaving (closed or left), and a keep-alive while the page is visible. A page with unsaved changes
 * in a bound form asks before it is left, unless the form saves itself.
 *
 * A table's edited cells (a column with an "input": Web Render.incl) send "edited" when a cell's value changes (Return
 * or leaving the cell): { row, column, value }; the table is marked as having unsaved changes until FB redraws it.
 *
 * Nothing here builds HTML from what a user typed: the server escapes every text, and this script sets text with
 * textContent. No framework, no inline script (the page's Content-Security-Policy allows only this file).
 *
 * The phone's services (WebNativeButton in Web Widgets.incl; docs/design/iOS Design.md): a button with
 * data-fb-native asks for its service - in the iOS shell through window.webkit.messageHandlers.imagery, which the
 * shell answers by calling ImageryNative.done( id, result ); in a browser, location and photo use what the browser has.
 * The answer goes to the FB app as the button's "captured" event (JSON text), or "failed" with the reason.
 *
 * A map (WebMap: .fb-map, its points in data-fb-map) is drawn with Leaflet, loaded from the app (fbweb/leaflet.js and
 * leaflet.css) when a page first has one; its tiles are OpenStreetMap's unless the app names others (data-fb-tiles).
 * A pin clicked sends "selected" with its row; new points or a new choice move the pins in place, keeping the map.
 * A List scrolls in its own box (beside a map, or about eight rows), its header kept in view, and shows the row chosen
 * (listInView).
 *
 * MIT License. Copyright (c) 2026 Imagery Business Systems, LLC. See LICENSE.
 */
(function () {
  'use strict';

  const meta = (name) => (document.querySelector('meta[name="' + name + '"]') || {}).content || '';
  const token = meta('fb-token');
  const base = meta('fb-base') || '/';
  const eventURL = base + 'fbweb/event';
  const TYPING_PAUSE = 400;          // ms after the last key before "typed" is sent
  const KEEP_ALIVE = 4 * 60 * 1000;  // while the page is visible
  const BUSY_AFTER = 250;            // ms before the busy bar shows

  let queue = Promise.resolve();
  let pending = 0;
  let busyTimer = null;
  let expired = false;
  const typingTimers = new Map();

  const widgetOf = (el) => (el && el.closest ? el.closest('[data-fb-id]') : null);
  const byId = (id) => document.querySelector('[data-fb-id="' + CSS.escape(id) + '"]');
  const listens = (w, name) => !!w && (' ' + (w.getAttribute('data-fb-events') || '') + ' ').includes(' ' + name + ' ');
  const inputOf = (w) => (w.hasAttribute('data-fb-input') ? w : w.querySelector('[data-fb-input]'));

  // the values of every field on the page: { widgetId: value }
  function values() {
    const out = {};
    document.querySelectorAll('[data-fb-input]').forEach((el) => {
      const w = widgetOf(el);
      if (!w || el.tagName === 'BUTTON') return;
      const id = w.getAttribute('data-fb-id');
      if (el.hasAttribute('data-fb-radio')) {
        const on = el.querySelector('input[type=radio]:checked');
        out[id] = on ? on.value : '';
      } else if (el.type === 'checkbox') {
        out[id] = el.checked;
      } else {
        out[id] = el.value;
      }
    });
    return out;
  }

  function busy(on) {
    pending += on ? 1 : -1;
    if (pending > 0 && !busyTimer) {
      busyTimer = setTimeout(() => document.documentElement.classList.add('fb-is-busy'), BUSY_AFTER);
    } else if (pending <= 0) {
      pending = 0;
      clearTimeout(busyTimer);
      busyTimer = null;
      document.documentElement.classList.remove('fb-is-busy');
    }
  }

  function banner(text, role) {
    let b = document.querySelector('.fb-banner');
    if (!b) {
      b = document.createElement('div');
      b.className = 'fb-banner';
      b.setAttribute('role', 'status');
      document.body.appendChild(b);
    }
    b.textContent = text;
    b.className = 'fb-banner alert alert-' + (role || 'info');
    b.hidden = !text;
  }

  function sessionEnded() {
    if (expired) return;
    expired = true;
    banner('This page has been idle too long and starts again.', 'warning');
    setTimeout(() => window.location.reload(), 1500);
  }

  // one event, after those before it; answers with the FB app's updates applied
  function send(widget, event, value) {
    const body = JSON.stringify({ token, widget, event, value: value == null ? '' : String(value), values: values() });
    busy(true);
    queue = queue.then(() =>
      fetch(eventURL, { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body })
        .then((r) => {
          if (!r.ok) throw new Error('HTTP ' + r.status);
          return r.json();
        })
        .then((answer) => {
          banner('');
          if (answer.expired) sessionEnded();
          else apply(answer.updates || []);
        })
        .catch(() => banner('The server did not answer. Check the connection and try again.', 'danger'))
        .finally(() => busy(false)));
    return queue;
  }
  window.fbSend = send;   // for an app's own script, if it has one

  // the lifecycle's last word: the browser does not wait for an answer
  function sendLast(event) {
    const body = JSON.stringify({ token, widget: 'page', event, value: '', values: values() });
    const blob = new Blob([body], { type: 'application/json' });
    if (!(navigator.sendBeacon && navigator.sendBeacon(eventURL, blob))) {
      fetch(eventURL, { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body, keepalive: true }).catch(() => {});
    }
  }

  function fromHTML(html) {
    const t = document.createElement('template');
    t.innerHTML = html;
    return t.content;
  }

  function setText(w, text) {
    if (w.classList.contains('alert')) {
      w.textContent = text;
      w.classList.toggle('fb-empty', !text);
    } else if (w.matches('.fb-field, .fb-check, .fb-radio')) {
      const label = w.querySelector('label, legend');
      if (label) label.textContent = text;
    } else {
      w.textContent = text;
    }
  }

  function setValue(w, value) {
    const el = inputOf(w);
    if (!el) return;
    if (el.hasAttribute('data-fb-radio')) {
      el.querySelectorAll('input[type=radio]').forEach((r) => { r.checked = r.value === value; });
    } else if (el !== document.activeElement || el.value !== value) {
      el.value = value;
    }
  }

  function setEnabled(w, on) {
    const targets = w.matches('button, input, select, textarea') ? [w] : w.querySelectorAll('button, input, select, textarea');
    targets.forEach((el) => { el.disabled = !on; });
    w.classList.toggle('fb-disabled', !on);
  }

  function apply(updates) {
    for (const u of updates) {
      if (u.op === 'navigate') { window.location.assign(u.value); continue; }
      if (u.op === 'theme') {
        if (u.value) document.documentElement.setAttribute('data-fb-theme', u.value);
        else document.documentElement.removeAttribute('data-fb-theme');
        continue;
      }
      if (u.op === 'append') {
        const parent = byId(u.parent);
        if (parent && u.html && !byId(u.id)) {
          const box = parent.matches('.fb-field, .fb-table, .fb-list') ? parent.parentNode : parent;
          box.appendChild(fromHTML(u.html));
          const added = byId(u.id);
          if (added) { mapsIn(added); listInView(added, 0); }
        }
        continue;
      }
      const w = byId(u.id);
      if (!w) continue;
      switch (u.op) {
        case 'text': setText(w, u.value == null ? '' : String(u.value)); break;
        case 'value': setValue(w, u.value == null ? '' : String(u.value)); break;
        case 'checked': { const el = inputOf(w); if (el) el.checked = !!u.value; break; }
        case 'enabled': setEnabled(w, !!u.value); break;
        case 'visible': w.hidden = !u.value; if (u.value) mapsIn(w); break;
        case 'dirty': w.toggleAttribute('data-fb-dirty', !!u.value); break;
        case 'remove': w.remove(); break;
        case 'focus': { const el = inputOf(w) || w; el.focus(); break; }
        case 'redraw': {
          if (!u.html) break;
          if (w.classList.contains('fb-map')) { mapRedraw(w, fromHTML(u.html).firstElementChild); break; }
          const focusedId = document.activeElement && document.activeElement.id;
          const scrolled = w.scrollTop;
          const fresh = fromHTML(u.html);
          const drawn = fresh.firstElementChild;
          w.replaceWith(fresh);
          if (drawn) { mapsIn(drawn); listInView(drawn, scrolled); }   // a map inside it is drawn again
          if (focusedId) { const again = document.getElementById(focusedId); if (again) again.focus({ preventScroll: true }); }
          break;
        }
      }
    }
  }

  // a List scrolls in its own box (web.css: about eight rows; beside a map, what the map leaves), so the Form or the map
  // stays in view (author, 2026-12-11 and 2026-12-12): drawn again, the box keeps where it was, then moves just enough
  // to show the row chosen (a pin clicked, a row chosen elsewhere, Next) under its header
  function listInView(box, top) {
    if (!box.classList || !box.classList.contains('fb-table')) return;
    box.scrollTop = top || 0;
    if (box.scrollHeight <= box.clientHeight) return;
    const row = box.querySelector('tbody tr[aria-selected="true"]');
    if (!row) return;
    const head = box.querySelector('thead');
    const under = box.getBoundingClientRect().top + (head ? head.offsetHeight : 0);
    const r = row.getBoundingClientRect(), bottom = box.getBoundingClientRect().bottom;
    if (r.top < under) box.scrollTop -= under - r.top;
    else if (r.bottom > bottom) box.scrollTop += r.bottom - bottom;
  }

  // a bound form shows its unsaved changes at once (the FB app learns of them with the next event)
  function edited(el) {
    const form = el.closest('[data-fb-bound]');
    if (form) form.setAttribute('data-fb-dirty', '');
  }

  // --- the phone's services ---

  const PHOTO_SIZE = 1280;           // a photo's long side, in pixels (an event carries at most 1 MB)
  const waiting = new Map();
  let nextRequest = 1;
  const inShell = () => !!(window.webkit && window.webkit.messageHandlers && window.webkit.messageHandlers.imagery);

  function onlyInApp() { return Promise.reject(new Error('Only in the app')); }

  // a photo from the browser's own picker (the camera on a phone), scaled down and sent as JPEG
  function browserPhoto() {
    return new Promise((resolve, reject) => {
      const input = document.createElement('input');
      input.type = 'file';
      input.accept = 'image/*';
      input.setAttribute('capture', 'environment');
      input.addEventListener('cancel', () => reject(new Error('No photo was taken.')));
      input.addEventListener('change', () => {
        const file = input.files && input.files[0];
        if (!file) { reject(new Error('No photo was taken.')); return; }
        // decoded in memory: no blob: or data: URL, which the page's Content-Security-Policy would refuse
        createImageBitmap(file).then((bitmap) => {
          const scale = Math.min(1, PHOTO_SIZE / Math.max(bitmap.width, bitmap.height));
          const canvas = document.createElement('canvas');
          canvas.width = Math.round(bitmap.width * scale);
          canvas.height = Math.round(bitmap.height * scale);
          canvas.getContext('2d').drawImage(bitmap, 0, 0, canvas.width, canvas.height);
          bitmap.close();
          const jpeg = canvas.toDataURL('image/jpeg', 0.8).split(',')[1];
          resolve({ jpeg, width: canvas.width, height: canvas.height, type: 'image/jpeg' });
        }).catch(() => reject(new Error('The photo could not be read.')));
      });
      input.click();
    });
  }

  function browserService(service) {
    switch (service) {
      case 'location':
        if (!navigator.geolocation) return Promise.reject(new Error('This browser cannot tell where it is.'));
        return new Promise((resolve, reject) => navigator.geolocation.getCurrentPosition(
          (p) => resolve({ latitude: p.coords.latitude, longitude: p.coords.longitude, accuracy: p.coords.accuracy }),
          (err) => reject(new Error(err.code === 1 ? 'The location was not allowed.' : 'The location could not be found.')),
          { enableHighAccuracy: true, timeout: 15000, maximumAge: 0 }));
      case 'photo':
        return browserPhoto();
      case 'share':
        if (!navigator.share) return onlyInApp();
        return navigator.share({ title: document.title, url: window.location.href }).then(() => ({ ok: true }));
      case 'haptic':
        if (navigator.vibrate) navigator.vibrate(15);
        return Promise.resolve({});
      default:
        return onlyInApp();
    }
  }

  // ask the phone (the shell) or the browser for a service; a promise of the answer
  function request(service, args) {
    if (!inShell()) return browserService(service);
    return new Promise((resolve, reject) => {
      const id = nextRequest++;
      waiting.set(id, { resolve, reject });
      window.webkit.messageHandlers.imagery.postMessage({ id, service, args: args || {} });
    });
  }

  // the shell's answer: { ok: true, value: {...} } or { ok: false, error: "..." }
  function done(id, result) {
    const w = waiting.get(id);
    if (!w) return;
    waiting.delete(id);
    if (result && result.ok) w.resolve(result.value || {});
    else w.reject(new Error((result && result.error) || 'The phone did not answer.'));
  }
  window.ImageryNative = Object.freeze({ inShell, request, done });

  function nativeClick(button) {
    const id = button.getAttribute('data-fb-id');
    const service = button.getAttribute('data-fb-native');
    button.classList.add('fb-waiting');
    request(service, {})
      .then((value) => { if (listens(button, 'captured')) send(id, 'captured', JSON.stringify(value)); })
      .catch((err) => { if (listens(button, 'failed')) send(id, 'failed', err.message || String(err)); })
      .finally(() => button.classList.remove('fb-waiting'));
  }

  // --- maps (WebMap): Leaflet, loaded once, when a page first shows a map ---

  const OSM_TILES = 'https://tile.openstreetmap.org/{z}/{x}/{y}.png';
  const OSM_CREDIT = '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors';
  const maps = new WeakMap();        // element -> { map, pins, shown }
  let leafletLoad = null;

  function leaflet() {
    if (window.L) return Promise.resolve(window.L);
    if (!leafletLoad) {
      leafletLoad = new Promise((resolve, reject) => {
        const css = document.createElement('link');
        css.rel = 'stylesheet';
        css.href = base + 'fbweb/leaflet.css';
        const ours = document.querySelector('link[href$="fbweb/web.css"]');   // before web.css, so the themes win
        document.head.insertBefore(css, ours || null);
        const script = document.createElement('script');
        script.src = base + 'fbweb/leaflet.js';
        script.onload = () => (window.L ? resolve(window.L) : reject(new Error('no Leaflet')));
        script.onerror = () => reject(new Error('no Leaflet'));
        document.head.appendChild(script);
      });
    }
    return leafletLoad;
  }

  // a map is drawn when it has a size: one on a page not shown yet waits until it is
  const mapSizes = 'ResizeObserver' in window
    ? new ResizeObserver((entries) => entries.forEach((e) => { if (e.contentRect.width > 0) mapShow(e.target); }))
    : null;
  const watched = new WeakSet();

  function mapsIn(root) {
    const found = root.matches && root.matches('.fb-map') ? [root] : [...root.querySelectorAll('.fb-map')];
    found.forEach((el) => {
      if (mapSizes && !watched.has(el)) { watched.add(el); mapSizes.observe(el); }
      mapShow(el);
    });
  }

  function mapPoints(el) {
    try { const p = JSON.parse(el.getAttribute('data-fb-map') || '[]'); return Array.isArray(p) ? p : []; } catch (e) { return []; }
  }

  function themeColour(el, name, otherwise) {
    return getComputedStyle(el).getPropertyValue(name).trim() || otherwise;
  }

  // a pin's label: its title, and its detail under it - as text, never HTML
  function pinLabel(p) {
    const label = document.createElement('div');
    const title = document.createElement('strong');
    title.textContent = p.title == null ? '' : String(p.title);
    label.appendChild(title);
    if (p.detail != null && String(p.detail) !== '') {
      const detail = document.createElement('div');
      detail.textContent = String(p.detail);
      label.appendChild(detail);
    }
    return label;
  }

  function mapShow(el) {
    if (!el.isConnected || el.offsetWidth === 0) return;
    leaflet().then((L) => {
      let m = maps.get(el);
      if (!m) {
        const map = L.map(el, { scrollWheelZoom: false, worldCopyJump: true });
        L.tileLayer(el.getAttribute('data-fb-tiles') || OSM_TILES, {
          maxZoom: 19,
          attribution: el.getAttribute('data-fb-credit') || OSM_CREDIT,
          referrerPolicy: 'strict-origin-when-cross-origin',   // the tile server asks for the site's address
        }).addTo(map);
        m = { map, pins: L.layerGroup().addTo(map), shown: null };
        maps.set(el, m);
      }
      m.map.invalidateSize();
      const data = el.getAttribute('data-fb-map') || '[]';
      const chosen = el.getAttribute('data-fb-selected') || '-1';
      const pin = themeColour(el, '--fb-map-pin', '#0a63c9');
      const pinChosen = themeColour(el, '--fb-map-pin-chosen', '#e8590c');
      const where = [];
      let chosenAt = null;
      m.pins.clearLayers();
      mapPoints(el).forEach((p, i) => {
        if (!p || typeof p !== 'object') return;
        const lat = parseFloat(p.lat);
        const lng = parseFloat(p.lng);
        if (!Number.isFinite(lat) || !Number.isFinite(lng) || Math.abs(lat) > 90 || Math.abs(lng) > 180) return;
        const row = p.row == null ? i : p.row;
        const on = String(row) === chosen;
        const marker = L.circleMarker([lat, lng], { radius: on ? 10 : 7, weight: 2, color: '#ffffff', fillColor: on ? pinChosen : pin, fillOpacity: 0.95 });
        marker.bindTooltip(pinLabel(p), { direction: 'top', offset: [0, -6] });
        marker.on('click', () => { if (listens(el, 'selected')) send(el.getAttribute('data-fb-id'), 'selected', row); });
        marker.addTo(m.pins);
        if (on) { marker.bringToFront(); chosenAt = [lat, lng]; }
        where.push([lat, lng]);
      });
      if (data !== m.shown) {   // new points: every pin in view
        m.shown = data;
        if (where.length === 1) m.map.setView(where[0], 12);
        else if (where.length > 1) m.map.fitBounds(where, { padding: [24, 24], maxZoom: 14 });
        else m.map.setView([20, 0], 2);
      }
      if (chosenAt && !m.map.getBounds().contains(chosenAt)) m.map.panTo(chosenAt);
    }).catch(() => {
      if (!el.querySelector('.fb-map-missing')) {
        const note = document.createElement('p');
        note.className = 'fb-map-missing';
        note.textContent = 'The map cannot be shown (leaflet.js is not in the app).';
        el.appendChild(note);
      }
    });
  }

  // the app changed a map's points or its choice: the same map, its pins moved
  function mapRedraw(el, fresh) {
    if (!fresh) return;
    ['data-fb-map', 'data-fb-selected', 'data-fb-events', 'data-fb-tiles', 'data-fb-credit'].forEach((name) => {
      if (fresh.hasAttribute(name)) el.setAttribute(name, fresh.getAttribute(name)); else el.removeAttribute(name);
    });
    el.hidden = fresh.hidden;
    mapShow(el);
  }

  // --- what the user does ---

  // --- a note (a notes column's symbol): its text in an overlay beside the symbol, with Done ---
  // (author, 2026-12-12: "put an ICON (Symbol) for a note and have it popup an overlay near the icon that contains the
  // note text and a done button"). An edited cell's overlay is a text box: Done sends "edited" when the text changed.
  let notePop = null;

  function noteClose(keepFocus) {
    if (!notePop) return;
    const el = notePop.el, symbol = noteSymbolNow() || notePop.symbol;
    notePop = null;
    el.remove();
    symbol.removeAttribute('aria-expanded');
    if (keepFocus && symbol.isConnected) symbol.focus({ preventScroll: true });
  }

  function noteDone() {
    if (!notePop) return;
    const symbol = noteSymbolNow() || notePop.symbol;
    const { box } = notePop;
    if (box && box.value !== symbol.getAttribute('data-fb-note-text')) {
      symbol.setAttribute('data-fb-note-text', box.value);
      symbol.classList.toggle('fb-note-empty', box.value === '');
      const w = widgetOf(symbol);
      const row = symbol.closest('[data-fb-row]');
      if (w && row) {
        w.setAttribute('data-fb-dirty', '');
        if (listens(w, 'edited')) send(w.getAttribute('data-fb-id'), 'edited', JSON.stringify({ row: Number(row.getAttribute('data-fb-row')), column: symbol.getAttribute('data-fb-note'), value: box.value }));
      }
    }
    noteClose(true);
  }

  // beside the symbol: below it, or above when the window has no room below; never past the window's sides
  function notePlace(el, symbol) {
    const r = symbol.getBoundingClientRect();
    const gap = 6, margin = 8;
    const width = el.offsetWidth, height = el.offsetHeight;
    let top = r.bottom + gap;
    if (top + height > window.innerHeight - margin && r.top - gap - height >= margin) top = r.top - gap - height;
    let left = Math.min(r.left, window.innerWidth - margin - width);
    el.style.top = Math.max(margin, top) + 'px';
    el.style.left = Math.max(margin, left) + 'px';
  }

  function noteOpen(symbol) {
    const again = notePop && notePop.symbol === symbol;
    noteClose(false);
    if (again) return;                                          // a second click on the same symbol closes it
    const title = symbol.getAttribute('title') || 'Note';
    const text = symbol.getAttribute('data-fb-note-text') || '';
    const editable = symbol.hasAttribute('data-fb-note-edit');
    const el = document.createElement('div');
    el.className = 'fb-note-pop';
    el.setAttribute('role', 'dialog');
    el.setAttribute('aria-label', title);
    const head = document.createElement('div');
    head.className = 'fb-note-pop-title';
    head.textContent = title;
    el.appendChild(head);
    let box = null;
    if (editable) {
      box = document.createElement('textarea');
      box.className = 'form-control fb-note-pop-box';
      box.rows = 8;
      box.value = text;
      box.setAttribute('aria-label', title);
      el.appendChild(box);
    } else {
      const body = document.createElement('div');
      body.className = 'fb-note-pop-text';
      body.textContent = text;                                  // text, never HTML
      body.tabIndex = 0;
      el.appendChild(body);
    }
    const actions = document.createElement('div');
    actions.className = 'fb-note-pop-actions';
    const done = document.createElement('button');
    done.type = 'button';
    done.className = 'btn btn-sm btn-primary fb-note-done';
    done.textContent = 'Done';
    done.addEventListener('click', (ev) => { ev.stopPropagation(); noteDone(); });
    actions.appendChild(done);
    el.appendChild(actions);
    document.body.appendChild(el);
    const w = widgetOf(symbol), r = symbol.closest('[data-fb-row]');
    notePop = { el, symbol, box, tableId: w ? w.getAttribute('data-fb-id') : '', row: r ? r.getAttribute('data-fb-row') : '', column: symbol.getAttribute('data-fb-note') };
    symbol.setAttribute('aria-expanded', 'true');
    notePlace(el, symbol);
    (box || done).focus({ preventScroll: true });
  }

  document.addEventListener('keydown', (e) => {
    if (notePop && e.key === 'Escape') { e.preventDefault(); noteClose(true); }
  }, true);
  // the symbol now: the same one, or its row's after FB redrew the table (choosing the row can)
  function noteSymbolNow() {
    if (!notePop) return null;
    if (notePop.symbol.isConnected) return notePop.symbol;
    const { tableId, row, column } = notePop;
    const fresh = document.querySelector('[data-fb-id="' + CSS.escape(tableId) + '"] [data-fb-row="' + row + '"] [data-fb-note="' + CSS.escape(column) + '"]');
    if (fresh) { notePop.symbol = fresh; fresh.setAttribute('aria-expanded', 'true'); }
    return fresh;
  }

  // the page or a List scrolled (the row chosen is scrolled into view), or the window changed: the overlay follows its
  // symbol, and closes once the symbol is out of sight
  function noteFollow() {
    if (!notePop) return;
    const symbol = noteSymbolNow();
    if (!symbol) { noteClose(false); return; }
    const r = symbol.getBoundingClientRect();
    if (r.bottom < 0 || r.top > window.innerHeight || (r.width === 0 && r.height === 0)) { noteClose(false); return; }
    notePlace(notePop.el, symbol);
  }
  document.addEventListener('scroll', (e) => { if (notePop && !notePop.el.contains(e.target)) noteFollow(); }, true);
  window.addEventListener('resize', noteFollow);

  document.addEventListener('click', (e) => {
    if (notePop && notePop.el.contains(e.target)) return;       // inside the overlay
    const noteSymbol = e.target.closest('[data-fb-note]');
    if (noteSymbol) {
      const noteRow = noteSymbol.closest('[data-fb-row]');
      if (noteRow && noteRow.getAttribute('aria-selected') !== 'true') chooseRow(noteRow);   // the row's record chosen too
      noteOpen(noteSymbol);
      return;
    }
    if (notePop) noteClose(false);                              // a click anywhere else closes it
    const nativeButton = e.target.closest('[data-fb-native]');
    if (nativeButton && !nativeButton.disabled) { nativeClick(nativeButton); return; }
    // a cell's link button: "linked" with { row, column } (the row on the page shown, the column's key) - another page
    const linkButton = e.target.closest('[data-fb-link]');
    if (linkButton) {
      const linkRow = linkButton.closest('[data-fb-row]');
      const lw = widgetOf(linkButton);
      if (linkRow && lw && listens(lw, 'linked')) send(lw.getAttribute('data-fb-id'), 'linked', JSON.stringify({ row: Number(linkRow.getAttribute('data-fb-row')), column: linkButton.getAttribute('data-fb-link'), value: '' }));
      return;
    }
    const row = e.target.closest('[data-fb-row]');
    if (row) {
      // a click in an edited cell chooses its row once (typing in the row chosen sends nothing until the change)
      if (!e.target.hasAttribute('data-fb-cell') || row.getAttribute('aria-selected') !== 'true') chooseRow(row);
      return;
    }
    const w = widgetOf(e.target);
    if (!w) return;
    if (w.tagName === 'A' && w.getAttribute('href') === '#') e.preventDefault();
    if (w.matches('button') || w.tagName === 'A' || listens(w, 'clicked')) {
      if (listens(w, 'clicked')) send(w.getAttribute('data-fb-id'), 'clicked', '');
    }
  });

  function chooseRow(row) {
    const w = widgetOf(row);
    if (!w) return;
    w.querySelectorAll('[data-fb-row]').forEach((r) => {
      const on = r === row;
      r.classList.toggle(r.tagName === 'TR' ? 'table-active' : 'active', on);
      if (on) r.setAttribute('aria-selected', 'true'); else r.removeAttribute('aria-selected');
    });
    send(w.getAttribute('data-fb-id'), 'selected', row.getAttribute('data-fb-row'));
  }

  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Enter') return;
    if (notePop && notePop.el.contains(e.target)) return;      // Return in a note is a new line
    if (e.target.hasAttribute && e.target.hasAttribute('data-fb-cell')) { e.preventDefault(); e.target.blur(); return; }   // Return ends the cell: its change is sent
    const row = e.target.closest && e.target.closest('[data-fb-row]');
    if (row) { e.preventDefault(); chooseRow(row); return; }
    const w = widgetOf(e.target);
    if (w && e.target.tagName === 'INPUT' && listens(w, 'entered')) {
      e.preventDefault();
      send(w.getAttribute('data-fb-id'), 'entered', e.target.value);
    }
  });

  // an edited cell of a table: "edited" with { row, column, value } (the row on the page shown, the column's key)
  function cellEdited(cell) {
    const w = widgetOf(cell);
    const row = cell.closest('[data-fb-row]');
    if (!w || !row) return;
    w.setAttribute('data-fb-dirty', '');
    if (!listens(w, 'edited')) return;
    const value = cell.type === 'checkbox' ? (cell.checked ? '1' : '0') : cell.value;
    send(w.getAttribute('data-fb-id'), 'edited', JSON.stringify({ row: Number(row.getAttribute('data-fb-row')), column: cell.getAttribute('data-fb-cell'), value }));
  }

  document.addEventListener('input', (e) => {
    if (e.target.hasAttribute && e.target.hasAttribute('data-fb-cell')) return;
    edited(e.target);
    const w = widgetOf(e.target);
    if (!w || !listens(w, 'typed')) return;
    const id = w.getAttribute('data-fb-id');
    clearTimeout(typingTimers.get(id));
    typingTimers.set(id, setTimeout(() => send(id, 'typed', e.target.value), TYPING_PAUSE));
  });

  document.addEventListener('change', (e) => {
    if (e.target.hasAttribute && e.target.hasAttribute('data-fb-cell')) { cellEdited(e.target); return; }
    edited(e.target);
    const w = widgetOf(e.target);
    if (!w || !listens(w, 'changed')) return;
    const v = e.target.type === 'checkbox' ? e.target.checked : e.target.value;
    send(w.getAttribute('data-fb-id'), 'changed', v);
  });

  document.addEventListener('submit', (e) => {
    e.preventDefault();
    const w = widgetOf(e.target);
    if (w && listens(w, 'submitted')) send(w.getAttribute('data-fb-id'), 'submitted', '');
  });

  // --- the page's lifecycle ---

  let keepAlive = null;
  function startKeepAlive() {
    clearInterval(keepAlive);
    keepAlive = setInterval(() => send('page', 'alive', ''), KEEP_ALIVE);
  }

  document.addEventListener('visibilitychange', () => {
    if (expired) return;
    if (document.visibilityState === 'hidden') {
      clearInterval(keepAlive);
      sendLast('hidden');
    } else {
      startKeepAlive();
      send('page', 'visible', '');
    }
  });

  window.addEventListener('pagehide', () => { if (!expired) sendLast('leaving'); });

  // unsaved changes in a form that does not save itself: the browser asks before the page is left
  window.addEventListener('beforeunload', (e) => {
    if (!expired && document.querySelector('[data-fb-bound][data-fb-dirty]:not([data-fb-autosave]), .fb-table[data-fb-dirty]')) {
      e.preventDefault();
      e.returnValue = '';
    }
  });

  startKeepAlive();
  mapsIn(document);
})();
