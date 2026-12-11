#!/usr/bin/env python3
"""
web_app_reference.py - reference for the generated web app (docs/features/WEB_APP_FEATURE.md).

App Builder's Generate Web App writes a Web Toolkit for FutureBasic app (src/WebToolkit) into <project>/WebApp/. Its
pages are data, not code: Web Pages.json (beside Model.json in the app's Resources) says which pages there are and what
each holds; src/Runtime/Web App Pages.incl builds them in the browser from it, with Model.json's fields. The same
runtime serves both editions:

    Lite           one page per table (a List and the Form of its row: the desktop Lite app's pages); SQLite and the
                   business rules in the web app itself (Web Binding.incl: LogicBank for FutureBasic)
    Professional   the pages designed in App Builder (Pages.json): their parts, how each follows another, the headers,
                   footers and text blocks; with a problem left in the pages (the designer's check), they are all left out
                   (as in the desktop app) and the app gets the Lite pages. The data is the API Logic Server's: the same function
                   names as Lite's data layer (DataFetch, LogicInsert ...), answered by src/Runtime/Web Data Professional.incl

Web Pages.json:
    { "title": "Northwind", "edition": "lite" | "professional",
      "pages": [ { "title": "Order Entry", "icon": "doc.text",
                   "parts": [ { "entity": "Orders", "display": "detail" | "list" | "listDetail",
                                "attributes": [ ... ] (absent: the entity's shown fields),
                                "follows": null | { "part": 0, "how": "children" | "parent" | "same",
                                                    "fks": [ ... ], "parentKeys": [ ... ] },
                                "editable": true | false, "edit": "form" | "grid" | null,
                                "header": "...", "footer": "..." } ],
                   "texts": [ { "id": "t1", "style": "label" | "paragraph", "text": "...", "at": 0 } ],
                   "inNav": true | false,
                   "links": [ { "fromPart": 2, "page": 1, "title": "Products", "how": "parent", "fks": [ ... ],
                                "parentKeys": [ ... ], "column": "ProductID" | null } ] } ] }
    Tiles are shown as a List on the web; a part linked "through" a join table, as one not linked (every record).
    "inNav": the page is in the navigation down the left (a start page, or one marked to stay: pages_reference
    in_navigation); a page another opens is reached through its link. "links": the page's ways to other pages (the
    designer's, pages_reference app_links): an Open <Page> button on the card of the part it starts from, and - a link to
    the parent's page through one key - a small button in that part's rows beside the key's column ("column"). The page
    opened shows the records the link gives for the record chosen; Back returns (author, 2026-12-11: "user can not
    navigate to Product from the Invoice Line. Navigation from page to Page should be a left hand navigation, not buttons
    along the top. The Product page navigation should not be visible when the link is associated with detail row item").

What this file is the reference for (the FB port: Web App Pages.incl, Web Generator.incl):
    web_pages( model, designed, edition, title )   the Web Pages.json the generator writes
    part_filter( part, source )                    a following part's records: the filter for its entity, given the
                                                   current record of the part it follows (None: no record, show none)
    new_child_values( part, source )               a new record in a following part: the values it takes from the
                                                   record it follows (a new line of the chosen order: its OrderID)
    widget_id( page, part, what )                  the widgets' ids: "p0_1_table", "p0_1_form", "p0_1_f3" ...
    widget_part( widget )                          the other way: (page, part, what) from an id
    field_widget( field )                          how a Model.json field is shown: (widget, input type)
    search_rows( rows, typed, names )              the driver's search: the rows with the text in a shown column
    part_header( part ) / part_footer( part )      a part's heading (its header, else "<Entity> Details" / "... List")
    grid_cell_input( field, part, keys )           an edited grid's cell: its input type, or None (not edited there)
    form_columns( entity, field_count )            a Form's columns, as the desktop Form's: Model.json formColumns, else
                                                   by the field count (1 up to 10, 2 up to 24, then 3); never more than
                                                   there are fields
    pager( total, max_rows, page )                 a List a page at a time (pages_reference.list_page): the label, the
                                                   page's rows, which of First / Previous / Next / Last apply
    page_rows( rows, max_rows, page )              the rows the table shows on that page
    cell_edited( value )                           the toolkit's "edited" event value -> (row, column, text)
    page_save( header, forms, grids )              the operations the page's Save sends (pages_reference.save_operations)
    navigation( spec )                             the pages in the left-hand navigation (their indices)
    link_filter( link, source )                    the records an Open <Page> shows: the filter on the page's driver for
                                                   the record chosen (None: no record chosen - "Choose a row first")
    row_link( spec, page, part, column_key )       the link a row's button opens: its column's key (the table's, "~Fk"
                                                   for a lookup shown by name) -> the link's index, or None

    python3 tools/web_app_reference.py --test     the tests (Northwind fixture)
Standard library only.
"""
import json, os, sqlite3, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sqlite_model import read_model, q                             # noqa: E402
import pages_reference as pr                                       # noqa: E402

WEB_DISPLAYS = ('detail', 'list', 'listDetail')
WEB_HOWS = ('children', 'parent', 'same', 'through')     # through a join table: author, 2026-12-11, "generically, the links in a app should work"
PART_KEYS = ('entity', 'display', 'attributes', 'follows', 'editable', 'header', 'footer')
WEB_EDITS = ('form', 'grid')

# Model.json field kinds (src/AppBuilder/Type Mapping.incl, _xibKind...)
KIND_TEXT, KIND_TEXTAREA, KIND_INTEGER, KIND_DECIMAL, KIND_DATE, KIND_CHECKBOX, KIND_READONLY, KIND_HIDDEN, \
    KIND_TIME, KIND_DATETIME, KIND_RADIO, KIND_DROPDOWN, KIND_AUTOCOMPLETE = range(1, 14)


def web_part(part):
    """a designed part as the web app needs it: Tiles shown as a List, a Map kept (its map over its List); a part linked through a join table carries the
    table and its keys ("through"); a Detail of a set gets the record navigator ("navigator": pages_reference
    part_navigates, the page passes it in)"""
    out = {k: part[k] for k in PART_KEYS if k in part and part[k] is not None}
    if out.get('display') == 'tiles':                   # the web app shows Tiles as a List; a Map stays (Leaflet: WebMap)
        out['display'] = 'list'
    follows = part.get('follows')
    if follows and follows.get('how') in WEB_HOWS:
        out['follows'] = {'part': follows['part'], 'how': follows['how'],
                          'fks': list(follows.get('fks') or []), 'parentKeys': list(follows.get('parentKeys') or [])}
        if follows['how'] == 'through':
            out['follows']['through'] = follows.get('through')
    else:
        out['follows'] = None
    return out


def web_links(page, numbers):
    """the page's links as the web app needs them: to a page made (numbers: title -> web page index), parent, children
    or same, at most ten (the desktop's app_links); with the row button's column (pages_reference row_link_column)"""
    out = []
    for link in page.get('links') or [] if isinstance(page.get('links'), list) else []:
        if not isinstance(link, dict) or link.get('how') not in WEB_HOWS or link.get('page') not in numbers:
            continue
        if len(out) == 10:
            break
        from_part = link.get('fromPart', 0)
        if not isinstance(from_part, int) or isinstance(from_part, bool):
            from_part = 0
        if link['how'] == 'through' and not isinstance(link.get('through'), dict):
            continue
        out.append({'fromPart': from_part, 'page': numbers[link['page']], 'title': link['page'], 'how': link['how'],
                    'fks': list(link.get('fks') or []), 'parentKeys': list(link.get('parentKeys') or []),
                    'through': link.get('through') if link['how'] == 'through' else None,
                    'column': pr.row_link_column(link, from_part)})
    return out


def web_page(page):
    parts = []
    for i, part in enumerate(page.get('parts', [])):
        p = web_part(part)
        p['editable'] = pr.part_editable(page, i)
        p['edit'] = pr.part_edit_mode(page, i)        # form, grid or None (read-only): an extension of the driver too
        p['navigator'] = pr.part_navigates(page, i)
        parts.append(p)
    out = {'title': page.get('title', ''), 'icon': page.get('icon'), 'parts': parts}
    texts = [{'id': t.get('id'), 'style': t.get('style'), 'text': t.get('text'), 'at': t.get('at')}
             for t in pr.page_texts(page) if isinstance(t, dict)]
    if texts:
        out['texts'] = texts
    return out


def brand(tagline='', copyright='', year=None):
    """the header's and footer's words (Web Generator.incl WebGenBrand): Project Settings' tag-line and copyright,
    and Imagery's line in the footer"""
    import datetime
    year = year or datetime.date.today().year
    return {'tagline': tagline or '', 'copyright': copyright or '', 'imagery': f'\u00a9 {year} Imagery Business Systems, LLC.'}


def web_pages(model, designed, edition, title, branding=None):
    """Lite: one page per table. Professional: the designed pages when they pass the designer's check (all of them:
    the Studio checks Pages.json as a whole, Project Actions.incl ProjectPagesIntoDictionary), else Lite's. "brand":
    the header's and footer's words (brand())"""
    pages = []
    if edition == 'professional' and designed and pr.check_pages(model, designed) == []:
        made = [(i, page) for i, page in enumerate(designed.get('pages', [])) if page.get('parts')]
        numbers = {page.get('title'): k for k, (i, page) in enumerate(made)}
        for i, page in made:
            out = web_page(page)
            out['inNav'] = pr.in_navigation(designed, i)
            out['links'] = web_links(page, numbers)
            pages.append(out)
        if pages and not any(p['inNav'] for p in pages):
            pages[0]['inNav'] = True                  # a way in, whatever the links (a page left out had the start)
    if not pages:
        pages = [web_page(p) for p in pr.default_pages(model)['pages']]
        for p in pages:
            p['inNav'], p['links'] = True, []
    return {'title': title, 'edition': edition, 'pages': pages, 'brand': branding or brand()}


def navigation(spec):
    """the pages listed down the left"""
    return [i for i, p in enumerate(spec['pages']) if p.get('inNav', True)]


def link_filter(link, source, keys=None):
    """the filter on the opened page's driver for the record chosen in the part the link starts from (keys: the
    target's keys, for "same"; through a join table: not a filter - link_rows)"""
    return part_filter({'follows': link}, source, keys)


def link_rows(db, entity, link, source, keys=None):
    """the records a link (or a following part's "follows") gives, read as the web app reads them: a filter on the
    entity; through a join table, the join table's rows for the source (fromFks = its fromKeys), then each one's
    record of the entity (toKeys = its toFks), once each, in the join rows' order"""
    if source is None:
        return []
    if link.get('how') == 'through':
        t = link.get('through') or {}
        joined = fetch(db, t['table'], {f: source.get(k) for f, k in zip(t['fromFks'], t['fromKeys'])})
        out, seen = [], set()
        for j in joined:
            for r in fetch(db, entity, {k: j.get(f) for f, k in zip(t['toFks'], t['toKeys'])}):
                mark = json.dumps(r, sort_keys=True, default=str)
                if mark not in seen:
                    seen.add(mark)
                    out.append(r)
        return out
    return fetch(db, entity, link_filter(link, source, keys))


def row_link(spec, page, part, column_key):
    """the link whose button is in part's rows, in the column column_key ("~ProductID" when shown by name)"""
    for k, link in enumerate(spec['pages'][page].get('links') or []):
        if link['fromPart'] == part and link.get('column') and column_key in (link['column'], '~' + link['column']):
            return k
    return None


def card_links(spec, page, part):
    """the links that get an Open <Page> button on the part's card: those with no button in its rows - a row button
    when the part shows a table and the link's key column among its attributes (author, 2026-12-11: "We do not also
    need the Open Product button as a separate button, because it's redundant")"""
    p = spec['pages'][page]['parts'][part]
    table = p.get('display') in ('list', 'listDetail')
    shown = p.get('attributes')
    out = []
    for k, link in enumerate(spec['pages'][page].get('links') or []):
        if link['fromPart'] != part:
            continue
        if table and link.get('column') and (not shown or link['column'] in shown):
            continue
        out.append(k)
    return out


# a title's recommended icon (author, 2026-12-11: "Title: Invoice Details needs an ICON (recommended), and title :
# Invoice need an icon as well"): by words in the entity's name, the first that matches; else by the part's display
ICON_WORDS = [('receipt', ('invoice', 'order', 'bill', 'receipt', 'sale', 'payment')),
              ('person', ('customer', 'client', 'contact', 'employee', 'person', 'user', 'member', 'staff', 'student')),
              ('box', ('product', 'item', 'inventory', 'stock')),
              ('truck', ('supplier', 'shipper', 'vendor', 'shipment', 'delivery', 'carrier')),
              ('tag', ('categor', 'type', 'tag', 'class', 'group')),
              ('pin', ('region', 'territor', 'location', 'address', 'country', 'city'))]


def recommended_icon(entity, display):
    low = (entity or '').lower()
    for icon, words in ICON_WORDS:
        if any(w in low for w in words):
            return icon
    return 'form' if display == 'detail' else 'list'


def part_filter(part, source, keys=None):
    """the filter on the part's entity for the current record of the part it follows; {} for a part that follows
    none; None when it follows one with no record (it shows nothing)"""
    follows = part.get('follows')
    if not follows:
        return {}
    if source is None:
        return None
    if follows['how'] == 'children':                  # this part's fks = the source's parentKeys
        return {fk: source.get(pk) for fk, pk in zip(follows['fks'], follows['parentKeys'])}
    if follows['how'] == 'parent':                    # the source's fks = this part's parentKeys
        return {pk: source.get(fk) for fk, pk in zip(follows['fks'], follows['parentKeys'])}
    if keys:                                          # same: the record itself, picked by its keys (DataKeyValues)
        return {k: source.get(k) for k in keys}
    return dict(source)


def new_child_values(part, source):
    """a new record in a part listing the children of source: the keys it takes from it"""
    follows = part.get('follows')
    if not follows or follows['how'] != 'children' or source is None:
        return {}
    return part_filter(part, source)


def widget_id(page, part, what):
    return f'p{page}_{part}_{what}'


def widget_part(widget):
    """(page, part, what) for a part's widget id; None for another"""
    bits = widget.split('_', 2)
    if len(bits) != 3 or not bits[0].startswith('p') or not bits[0][1:].isdigit() or not bits[1].isdigit():
        return None
    return int(bits[0][1:]), int(bits[1]), bits[2]


def field_widget(field):
    """(widget, input type) for a Model.json field: None for a hidden one"""
    kind = field.get('kind', KIND_TEXT)
    if field.get('hidden') or kind == KIND_HIDDEN:
        return None
    if kind == KIND_TEXTAREA:
        return ('textarea', '')
    if kind == KIND_CHECKBOX:
        return ('checkbox', '')
    if kind in (KIND_DROPDOWN, KIND_AUTOCOMPLETE) and (field.get('lookup') or field.get('values')):
        return ('select', '')
    if kind == KIND_RADIO and field.get('values'):
        return ('radio', '')
    if kind in (KIND_INTEGER, KIND_DECIMAL):
        return ('field', 'number')
    if kind == KIND_DATE:
        return ('field', 'date')
    if kind == KIND_TIME:
        return ('field', 'time')
    if kind == KIND_DATETIME:
        return ('field', 'datetime-local')
    if kind == KIND_READONLY or field.get('derived'):
        return ('field', 'readonly')
    return ('field', 'text')


def form_columns(entity, field_count):
    """the web Form's columns (Web App Pages.incl WebAppFormColumns; the desktop's: Type Mapping.incl TypeMapFormColumns)"""
    columns = 3 if field_count > 24 else 2 if field_count > 10 else 1
    chosen = (entity or {}).get('formColumns')
    if isinstance(chosen, int) and 1 <= chosen <= 3:
        columns = chosen
    return max(1, min(columns, field_count))


def shown(value):
    """a value as the page shows it (Web Toolkit's WebValueText): numbers without trailing zeros"""
    if value is None:
        return ''
    if isinstance(value, bool):
        return '1' if value else '0'
    if isinstance(value, (int, float)):
        if float(value) == int(value) and abs(value) < 1e15:
            return str(int(value))
        return f'{value:.10g}'
    return str(value)


def search_rows(rows, typed, names):
    """the rows with what was typed in one of the shown columns, any case; all of them for nothing typed"""
    typed = (typed or '').strip().lower()
    if not typed:
        return list(rows)
    return [r for r in rows if any(typed in shown(r.get(n)).lower() for n in names)]


def part_header(part):
    if part.get('header'):
        return part['header']
    return f"{part['entity']} {'Details' if part['display'] == 'detail' else 'List'}"


def part_footer(part):
    return part.get('footer') or ''


# --- paging and edited grids ---

def grid_cell_input(field, part, keys):
    """how an edited grid's cell is typed in: 'text', 'number', 'date', 'time', 'datetime-local', 'checkbox', 'lookup' (the
    parent's name, found again as its key: pages_reference.lookup_find); None: not edited in the grid - the entity's
    keys, the foreign keys the part follows by, an attribute a rule computes, a read-only or hidden field (the desktop's
    XibPartReadOnlyColumns)"""
    name = field.get('name')
    follows = part.get('follows') or {}
    if name in keys or (follows.get('how') == 'children' and name in (follows.get('fks') or [])):
        return None
    if field.get('derived'):
        return None
    if field.get('lookup'):
        return 'lookup'
    widget = field_widget(field)
    if widget is None or widget == ('field', 'readonly'):
        return None
    if widget[0] == 'checkbox':
        return 'checkbox'
    if widget[0] == 'field':
        return widget[1]
    return 'text'                                     # a text area, a drop-down of values, radio buttons: typed in


def pager(total, max_rows, page):
    return pr.list_page(total, max_rows, page)


def page_rows(rows, max_rows, page):
    p = pager(len(rows), max_rows, page)
    return rows[p['offset']:p['offset'] + p['count']]


def cell_edited(value):
    """the "edited" event's value: {"row": n (on the page), "column": key, "value": text}"""
    try:
        d = json.loads(value)
        return int(d['row']), str(d['column']), '' if d.get('value') is None else str(d['value'])
    except (ValueError, KeyError, TypeError):
        return None


def button_part(page):
    """the part whose card carries the page's one set of New / Save / Delete: its first edited Form (None: no Form is
    edited). A page has one set, never one per part (author, 2026-12-11: Product and its Supplier on one page "gives two
    (2) sets of buttons ... we only need, and only want one set of buttons")"""
    for i, part in enumerate(page['parts']):
        if part.get('edit') == 'form':
            return i
    return None


def saves_as_one(page):
    """does the page's Save send every change in one transaction (an edited grid, or more than one edited Form)?"""
    edits = [p.get('edit') for p in page['parts']]
    return 'grid' in edits[1:] or edits.count('form') > 1


def map_points(field_names, keys, shown, rows):
    """a Map part's pins (Web App Pages.incl WebAppMapPoints): every row of its List with its row number; the label is
    the first field the part shows that is not a key or the location, the next one under it. field_names: the entity's
    fields (the location found among them, pages_reference location_keys); shown: the part's fields; rows: the List's
    rows, a lookup's name under "~<field>". None when the entity has no location (the List alone)"""
    location = pr.location_keys(field_names)
    if not location:
        return None
    labels = [n for n in shown if n not in keys and n not in location]
    title, detail = (labels + [None, None])[:2]

    def text(row, name):
        if name is None:
            return ''
        value = row.get('~' + name, row.get(name))
        return shown_text(value)
    return [{'lat': shown_text(r.get(location[0])), 'lng': shown_text(r.get(location[1])),
             'title': text(r, title), 'detail': text(r, detail), 'row': n} for n, r in enumerate(rows)]


def shown_text(value):
    """WebValueText: "" for none, numbers without trailing zeros"""
    if value is None:
        return ''
    if isinstance(value, bool):
        return '1' if value else '0'
    if isinstance(value, (int, float)):
        return str(int(value)) if float(value).is_integer() and abs(value) < 1e15 else ('%.10g' % value)
    return str(value)


def page_save(header, forms, grids):
    return pr.save_operations(header, grids, forms)


# --- tests ---

def fetch(db, entity, flt):
    if flt is None:
        return []
    where = ' AND '.join(f'{q(c)} = ?' for c in flt)
    sql = f'SELECT * FROM {q(entity)}' + (f' WHERE {where}' if where else '')
    db.row_factory = sqlite3.Row
    return [dict(r) for r in db.execute(sql, list(flt.values()))]


def run_tests():
    failed = 0

    def check(what, ok, detail=''):
        nonlocal failed
        print(('PASS  ' if ok else 'FAIL  ') + what + ('' if ok else f'   [{detail}]'))
        if not ok:
            failed += 1

    path = pr.northwind_db()
    model = read_model(path)
    db = sqlite3.connect(path)

    lite = web_pages(model, None, 'lite', 'Northwind')
    check('Lite: one page per table (13), each a List with detail that follows nothing',
          len(lite['pages']) == 13 and all(p['parts'] == [{'entity': p['title'], 'display': 'listDetail',
                                                              'follows': None, 'editable': True, 'edit': 'form', 'navigator': False}] for p in lite['pages']),
          lite['pages'][0])
    check('Lite: the title and edition', lite['title'] == 'Northwind' and lite['edition'] == 'lite')

    page = {'title': 'Order Entry', 'icon': 'doc.text', 'parts': []}
    for entity, display in (('Orders', 'detail'), ('Customers', 'detail'), ('Order Details', 'list'), ('Products', 'detail')):
        pr.drop(model, page, entity, display)
    page['parts'][2]['header'] = 'The lines'
    page['parts'][2]['footer'] = 'Prices are per unit'
    page['parts'][2]['x'] = 40
    page['texts'] = [{'id': 't1', 'style': 'label', 'text': 'Order Entry', 'at': 0, 'look': {'size': 20}}]
    tiles = {'title': 'Products', 'parts': [{'entity': 'Products', 'display': 'tiles', 'follows': None}]}
    broken = {'title': 'Broken', 'parts': [{'entity': 'Nowhere', 'display': 'detail', 'follows': None}]}
    designed = {'pages': [page, tiles]}

    pro = web_pages(model, designed, 'professional', 'Northwind')
    titles = [p['title'] for p in pro['pages']]
    check('Professional: the designed pages', titles == ['Order Entry', 'Products'], titles)
    left = web_pages(model, {'pages': [page, tiles, broken]}, 'professional', 'Northwind')
    check('...a problem in the pages: all left out, the Lite pages (the Studio checks Pages.json as a whole)', len(left['pages']) == 13)
    op = pro['pages'][0]
    check('...a part keeps its entity, display, follows, header and footer; the canvas places are not carried',
          op['parts'][2] == {'entity': 'Order Details', 'display': 'list', 'header': 'The lines', 'footer': 'Prices are per unit',
                             'follows': {'part': 0, 'how': 'children', 'fks': ['OrderID'], 'parentKeys': ['OrderID']},
                             'editable': False, 'edit': None, 'navigator': False}, op['parts'][2])
    check('...the driver editable, the others read-only unless ticked', [p['editable'] for p in op['parts']] == [True, False, False, False])
    check('...the text blocks, without their looks', op['texts'] == [{'id': 't1', 'style': 'label', 'text': 'Order Entry', 'at': 0}], op.get('texts'))
    check('...Tiles shown as a List', pro['pages'][1]['parts'][0]['display'] == 'list')
    import copy
    geo = copy.deepcopy(model)
    geo['Suppliers']['attributes'] += [{'name': 'Latitude', 'type': 'REAL', 'notnull': False, 'default': None, 'pk': 0},
                                       {'name': 'Longitude', 'type': 'REAL', 'notnull': False, 'default': None, 'pk': 0}]
    mapped = web_pages(geo, {'pages': [{'title': 'Suppliers', 'parts': [{'entity': 'Suppliers', 'display': 'map', 'follows': None}]}]}, 'professional', 'N')
    check('...a Map kept as a Map (its map over its List: WebMap, Leaflet)', mapped['pages'][0]['parts'][0]['display'] == 'map', mapped['pages'][0]['parts'][0])
    supplier_fields = ['SupplierID', 'CompanyName', 'City', 'Country', 'Latitude', 'Longitude']
    pins = map_points(supplier_fields, ['SupplierID'], ['SupplierID', 'CompanyName', 'City', 'Latitude', 'Longitude'],
                      [{'SupplierID': 1, 'CompanyName': 'Exotic Liquids', 'City': 'London', 'Latitude': 51.5072, 'Longitude': -0.1276},
                       {'SupplierID': 2, 'CompanyName': 'New Orleans Cajun Delights', 'City': 'New Orleans', 'Latitude': None, 'Longitude': None},
                       {'SupplierID': 3, 'CompanyName': 'Grandma Kelly', '~City': 'Ann Arbor (shown)', 'City': 'AA', 'Latitude': '42.28', 'Longitude': '-83.74'}])
    check('Map pins: every row with its row number, the location as text, title and detail the first two shown fields',
          pins == [{'lat': '51.5072', 'lng': '-0.1276', 'title': 'Exotic Liquids', 'detail': 'London', 'row': 0},
                   {'lat': '', 'lng': '', 'title': 'New Orleans Cajun Delights', 'detail': 'New Orleans', 'row': 1},
                   {'lat': '42.28', 'lng': '-83.74', 'title': 'Grandma Kelly', 'detail': 'Ann Arbor (shown)', 'row': 2}], pins)
    check('...no location: no map (the List alone)', map_points(['ShipperID', 'CompanyName'], ['ShipperID'], ['CompanyName'], [{}]) is None)
    check('...Lat / Lng names found too', map_points(['Id', 'Name', 'Lat', 'Lng'], ['Id'], ['Name'], [{'Name': 'x', 'Lat': 1, 'Lng': 2}])[0]['lat'] == '1')
    check('Professional with no designed page: the Lite pages', len(web_pages(model, {'pages': []}, 'professional', 'N')['pages']) == 13)
    check('Lite ignores designed pages', len(web_pages(model, designed, 'lite', 'N')['pages']) == 13)
    check('Web Pages.json is JSON', json.loads(json.dumps(pro)) == pro)

    # following parts: the same records as the page resolved from the database
    order = fetch(db, 'Orders', {'OrderID': 10248})[0]
    resolved = pr.resolve_page(db, model, page, order)
    current = [order]
    same = True
    for i, part in enumerate(op['parts'][1:], start=1):
        source = current[part['follows']['part']]
        rows = fetch(db, part['entity'], part_filter(part, source))
        if [dict(r) for r in rows] != [dict(r) for r in resolved[i]['records']]:
            same = False
        current.append(rows[0] if rows else None)
    check('order 10248: the customer, the lines and the first line\'s product, as resolve_page gives', same)
    check('a part that follows a part with no record shows none', part_filter(op['parts'][2], None) is None)
    check('a part that follows none: every record', part_filter({'entity': 'Region'}, None) == {})
    check('a new line takes the order\'s key', new_child_values(op['parts'][2], order) == {'OrderID': 10248})
    check('...a parent part gives none', new_child_values(op['parts'][1], order) == {})

    check('widget ids', widget_id(0, 2, 'table') == 'p0_2_table' and widget_part('p0_2_table') == (0, 2, 'table')
          and widget_part('p12_3_f_Unit_Price') == (12, 3, 'f_Unit_Price') and widget_part('nav3') is None
          and widget_part('p0_search') is None)

    check('form columns: by the field count (10 -> 1, 11 -> 2, 24 -> 2, 25 -> 3), the designer\'s choice, never more than the fields',
          [form_columns({}, n) for n in (10, 11, 24, 25)] == [1, 2, 2, 3] and form_columns({'formColumns': 3}, 8) == 3
          and form_columns({'formColumns': 3}, 2) == 2 and form_columns({'formColumns': 9}, 30) == 3)
    checks = [({'kind': KIND_TEXT}, ('field', 'text')), ({'kind': KIND_TEXTAREA}, ('textarea', '')),
              ({'kind': KIND_INTEGER}, ('field', 'number')), ({'kind': KIND_DECIMAL}, ('field', 'number')),
              ({'kind': KIND_DATE}, ('field', 'date')), ({'kind': KIND_CHECKBOX}, ('checkbox', '')),
              ({'kind': KIND_READONLY}, ('field', 'readonly')), ({'kind': KIND_HIDDEN}, None),
              ({'kind': KIND_TEXT, 'hidden': True}, None), ({'kind': KIND_TIME}, ('field', 'time')),
              ({'kind': KIND_DATETIME}, ('field', 'datetime-local')), ({'kind': KIND_RADIO, 'values': ['a']}, ('radio', '')),
              ({'kind': KIND_DROPDOWN, 'lookup': {'entity': 'Customers'}}, ('select', '')),
              ({'kind': KIND_AUTOCOMPLETE, 'lookup': {'entity': 'Customers'}}, ('select', '')),
              ({'kind': KIND_DROPDOWN}, ('field', 'text')), ({'kind': KIND_TEXT, 'derived': True}, ('field', 'readonly'))]
    bad = [(f, field_widget(f), w) for f, w in checks if field_widget(f) != w]
    check('each field kind has its widget', bad == [], bad)

    rows = fetch(db, 'Customers', {})
    found = search_rows(rows, '  aLfRed ', ['CompanyName', 'City'])
    check('search: any case, trimmed, in a shown column', [r['CustomerID'] for r in found] == ['ALFKI'], found)
    check('search: nothing typed, every row', len(search_rows(rows, '', ['CompanyName'])) == len(rows))
    check('search: a number as shown', len(search_rows(fetch(db, 'Products', {}), '18', ['UnitPrice'])) >= 1)
    check('shown values', [shown(v) for v in (None, 18.0, 18.5, 7, 'x', True)] == ['', '18', '18.5', '7', 'x', '1'])

    check('headers: the header, else the default', part_header(op['parts'][2]) == 'The lines'
          and part_header(op['parts'][0]) == 'Orders Details' and part_header({'entity': 'Region', 'display': 'listDetail'}) == 'Region List')
    check('footer', part_footer(op['parts'][2]) == 'Prices are per unit' and part_footer(op['parts'][0]) == '')

    # paging
    p = pager(830, 50, 0)
    check('pager: Rows 1-50 of 830, Next and Last only', p['label'] == 'Rows 1-50 of 830' and not p['first'] and p['next'] and p['last'], p)
    p = pager(830, 50, 99)
    check('...past the end: the last page, Rows 801-830', p['page'] == 16 and p['label'] == 'Rows 801-830 of 830' and not p['next'], p)
    check('...Max rows 0 or more than the rows: one page', pager(12, 0, 3)['label'] == '12 rows' and pager(12, 50, 1)['page'] == 0)
    check('...the rows on page 2 of 25 a page', page_rows(list(range(60)), 25, 1) == list(range(25, 50)))
    check('...Max rows typed: empty 0, letters keep, capped', [pr.max_rows_value(t, 50) for t in ('', 'abc', '20', '5000')] == [0, 50, 20, 1000])

    # edited grids
    gp = {'title': 'Order Entry', 'parts': []}
    for entity, display in (('Orders', 'detail'), ('Order Details', 'list'), ('Orders', 'detail')):
        pr.drop(model, gp, entity, display)
    gp['parts'][1]['editable'] = True
    gw = web_page(gp)
    check('edit modes: the driver\'s Form, the lines\' grid, the extension in the Form', [x['edit'] for x in gw['parts']] == ['form', 'grid', 'form'],
          [x['edit'] for x in gw['parts']])
    check('...a read-only part: none', web_page(page)['parts'][2]['edit'] is None)
    check('...Lite pages: the Form', all(x['parts'][0]['edit'] == 'form' for x in lite['pages']))
    check('one set of buttons: on the first edited Form (the driver), the grid and the extension have none',
          button_part(gw) == 0 and saves_as_one(gw), (button_part(gw), saves_as_one(gw)))
    two = {'parts': [{'edit': 'form'}, {'edit': 'form'}]}               # Product and its Supplier, both Forms
    check('...two Forms (Product, its Supplier): one set, on Product\'s card; Save saves both as one',
          button_part(two) == 0 and saves_as_one(two))
    check('...a read-only List driving an edited Form: the set on the Form; one Form saves alone',
          button_part({'parts': [{'edit': None}, {'edit': 'form'}]}) == 1 and not saves_as_one({'parts': [{'edit': None}, {'edit': 'form'}]}))
    check('...nothing edited: no buttons', button_part({'parts': [{'edit': None}, {'edit': None}]}) is None)
    check('...Lite pages: one Form, its own Save', all(button_part(x) == 0 and not saves_as_one(x) for x in lite['pages']))
    lines = gw['parts'][1]
    keys = ['OrderID', 'ProductID']
    inputs = {n: grid_cell_input(f, lines, keys) for n, f in [
        ('OrderID', {'name': 'OrderID', 'kind': KIND_INTEGER}), ('ProductID', {'name': 'ProductID', 'kind': KIND_INTEGER}),
        ('Quantity', {'name': 'Quantity', 'kind': KIND_INTEGER}), ('UnitPrice', {'name': 'UnitPrice', 'kind': KIND_DECIMAL, 'derived': True}),
        ('Discount', {'name': 'Discount', 'kind': KIND_DECIMAL}), ('Note', {'name': 'Note', 'kind': KIND_TEXTAREA}),
        ('Shipped', {'name': 'Shipped', 'kind': KIND_CHECKBOX}), ('Product', {'name': 'Product', 'kind': KIND_DROPDOWN, 'lookup': {'entity': 'Products'}}),
        ('Code', {'name': 'Code', 'kind': KIND_READONLY})]}
    check('grid cells: keys, the followed key, derived and read-only are not edited; a lookup by name',
          inputs == {'OrderID': None, 'ProductID': None, 'Quantity': 'number', 'UnitPrice': None, 'Discount': 'number',
                     'Note': 'text', 'Shipped': 'checkbox', 'Product': 'lookup', 'Code': None}, inputs)
    check('the edited event', cell_edited('{"row":3,"column":"Quantity","value":"12"}') == (3, 'Quantity', '12')
          and cell_edited('nonsense') is None)
    edits = pr.edits_new('Order Details', [{'OrderID': 10248, 'ProductID': 11, 'Quantity': 12}, {'OrderID': 10248, 'ProductID': 42, 'Quantity': 10}], keys)
    row, column, text = cell_edited('{"row":0,"column":"Quantity","value":"5"}')
    pr.edit_cell(edits, 25 * 0 + row, column, int(text))
    pr.delete_row(edits, 1)
    pr.add_row(edits, 'children', ['OrderID'], ['OrderID'], order)
    ops = page_save(None, [], [edits])
    check('the page\'s Save: a changed row, the new row with the order\'s key, the deleted row',
          [(o['op'], o['key']) for o in ops] == [('upsert', {'OrderID': 10248, 'ProductID': 11}), ('upsert', None),
                                                  ('delete', {'OrderID': 10248, 'ProductID': 42})]
          and ops[1]['attributes'] == {'OrderID': 10248}, ops)

    # links between pages (author, 2026-12-11): Order Entry's lines open the product's page; that page is not listed
    linked = {'pages': [json.loads(json.dumps(page)), {'title': 'Product', 'parts': [{'entity': 'Products', 'display': 'listDetail', 'follows': None}]}]}
    pr.set_opened_from(linked, 'Product', 'Order Entry', pr.next_page_offer(model, linked['pages'][0], 'Products', 'Product')[0])
    spec = web_pages(model, linked, 'professional', 'Northwind')
    check('links: the page a line opens is not in the navigation down the left; the page it is opened from is',
          navigation(spec) == [0] and spec['pages'][1]['inNav'] is False, [p['inNav'] for p in spec['pages']])
    check('links: Order Entry\'s link - from the lines (part 2) to page 1, its row button beside ProductID',
          spec['pages'][0]['links'] == [{'fromPart': 2, 'page': 1, 'title': 'Product', 'how': 'parent', 'fks': ['ProductID'],
                                         'parentKeys': ['ProductID'], 'through': None, 'column': 'ProductID'}] and spec['pages'][1]['links'] == [],
          spec['pages'][0]['links'])
    line = fetch(db, 'Order Details', {'OrderID': 10248})[0]
    flt = link_filter(spec['pages'][0]['links'][0], line)
    check('links: a line\'s button opens its product (one record); no row chosen - nothing opens',
          flt == {'ProductID': line['ProductID']} and len(fetch(db, 'Products', flt)) == 1
          and link_filter(spec['pages'][0]['links'][0], None) is None, flt)
    check('links: the row button is found by its column, by name ("~ProductID") or by key; another column has none',
          row_link(spec, 0, 2, '~ProductID') == 0 and row_link(spec, 0, 2, 'ProductID') == 0
          and row_link(spec, 0, 2, '~OrderID') is None and row_link(spec, 0, 1, '~ProductID') is None)
    to_child = {'pages': [{'title': 'Customers', 'parts': [{'entity': 'Customers', 'display': 'listDetail', 'follows': None}]},
                          {'title': 'Their Orders', 'parts': [{'entity': 'Orders', 'display': 'listDetail', 'follows': None}]}]}
    pr.set_opened_from(to_child, 'Their Orders', 'Customers', pr.next_page_offer(model, to_child['pages'][0], 'Orders', 'Their Orders')[0])
    spec2 = web_pages(model, to_child, 'professional', 'Northwind')
    check('links: to the children\'s page - a card button only (no row column), the customer\'s orders',
          spec2['pages'][0]['links'][0]['column'] is None
          and link_filter(spec2['pages'][0]['links'][0], {'CustomerID': 'VINET'}) == {'CustomerID': 'VINET'}
          and len(fetch(db, 'Orders', {'CustomerID': 'VINET'})) > 0, spec2['pages'][0]['links'])
    check('links: Lite - every page listed, no links', navigation(lite) == list(range(13)) and all(p['links'] == [] for p in lite['pages']))

    # every link in an app works (author, 2026-12-11: "not just the links I talked about, Order, OrderDetail and Product,
    # but generically, the links in a app should work"): for every two tables, every link the designer offers from the
    # first's page to a page of the second, the web app's records for five records of the first are the ones SQL joins
    tables = [e for e in model if model[e]['kind'] == 'table']
    tried, wrong, unreachable, hows = 0, [], [], set()
    for a in tables:
        rows_a = fetch(db, a, {})[:5]
        for b in tables:
            src = {'title': 'A', 'parts': [{'entity': a, 'display': 'listDetail', 'follows': None}]}
            for offer in pr.next_page_offer(model, src, b, 'B'):
                pages = {'pages': [json.loads(json.dumps(src)), {'title': 'B', 'parts': [{'entity': b, 'display': 'detail', 'follows': None}]}]}
                pr.set_opened_from(pages, 'B', 'A', offer)
                spec = web_pages(model, pages, 'professional', 'Northwind')
                links = spec['pages'][0]['links'] if len(spec['pages']) == 2 else []
                if not links or (1 not in navigation(spec) and links[0]['page'] != 1):
                    unreachable.append((a, b, offer['how']))
                    continue
                hows.add(offer['how'])
                for row in rows_a:
                    tried += 1
                    want = sorted(json.dumps(r, sort_keys=True, default=str) for r in pr.resolve_link(db, offer, row, b))
                    got = sorted(json.dumps(r, sort_keys=True, default=str) for r in link_rows(db, b, links[0], row, model[b]['keys']))
                    if want != got:
                        wrong.append((a, b, offer['how'], row))
    check(f'every link the designer offers between two tables is made and reached ({len(hows)} kinds)', not unreachable
          and hows == {'parent', 'children', 'same', 'through'}, (unreachable[:5], hows))
    check(f'...and gives the records SQL joins, for five records each ({tried} followed)', tried >= 100 and not wrong, wrong[:3])
    sup = [l for l in pr.next_page_offer(model, {'title': 'A', 'parts': [{'entity': 'Products', 'display': 'list'}]}, 'Suppliers', 'B')]
    check('Supplier, Shipper, Employee: a product\'s supplier, an order\'s shipper (ShipVia), its employee - each a parent link with its row button',
          sup[0]['how'] == 'parent' and pr.row_link_column(sup[0], 0) == 'SupplierID'
          and [pr.row_link_column(l, 0) for l in pr.next_page_offer(model, {'title': 'A', 'parts': [{'entity': 'Orders', 'display': 'list'}]}, 'Shippers', 'B')][:1] == ['ShipVia']
          and [pr.row_link_column(l, 0) for l in pr.next_page_offer(model, {'title': 'A', 'parts': [{'entity': 'Orders', 'display': 'list'}]}, 'Employees', 'B')][:1] == ['EmployeeID'])
    staff = pr.next_page_offer(model, {'title': 'A', 'parts': [{'entity': 'Employees', 'display': 'list'}]}, 'Employees', 'B')
    fuller = fetch(db, 'Employees', {'EmployeeID': 2})[0]
    davolio = [e for e in fetch(db, 'Employees', {}) if e.get('ReportsTo') == 2][0]   # one who reports to Fuller
    by_how = {l['how']: l for l in staff}
    check('an employee\'s manager and staff (a self-relationship): the manager of one who reports to Fuller is Fuller, Fuller\'s staff report to him',
          [r['EmployeeID'] for r in link_rows(db, 'Employees', by_how['parent'], davolio)] == [davolio['ReportsTo']]
          and {r['EmployeeID'] for r in link_rows(db, 'Employees', by_how['children'], fuller)}
          == {r['EmployeeID'] for r in fetch(db, 'Employees', {'ReportsTo': 2})}, staff)
    m2m = {'pages': [{'title': 'Orders', 'parts': [{'entity': 'Orders', 'display': 'listDetail', 'follows': None}]},
                     {'title': 'Its Products', 'parts': [{'entity': 'Products', 'display': 'detail', 'follows': None}]}]}
    offer = [l for l in pr.next_page_offer(model, m2m['pages'][0], 'Products', 'Its Products') if l['how'] == 'through'][0]
    pr.set_opened_from(m2m, 'Its Products', 'Orders', offer)
    spec3 = web_pages(model, m2m, 'professional', 'Northwind')
    its_products = link_rows(db, 'Products', spec3['pages'][0]['links'][0], fetch(db, 'Orders', {'OrderID': 10248})[0])
    check('many to many, the page a Form: order 10248\'s products, the navigator over them (author: "navigation over record set")',
          spec3['pages'][1]['parts'][0]['navigator'] is True and len(its_products) == len(fetch(db, 'Order Details', {'OrderID': 10248})) > 1
          and spec3['pages'][0]['links'][0]['through']['table'] == 'Order Details', its_products)

    orphan = {'title': 'Orders', 'parts': [{'entity': 'Orders', 'display': 'listDetail', 'follows': None}],
              'links': [{'fromPart': 0, 'page': 'Customer Page', 'how': 'parent', 'fks': ['CustomerID'], 'parentKeys': ['CustomerID']}]}
    check('a link only to a page made (author: "if that target page is not present in Page Designer, no need to show the link'
          ' navigation"): none, no Open button, no row button; the key is still a dropdown or auto-complete with its values',
          web_links(orphan, {'Orders': 0}) == [] and web_links(orphan, {'Orders': 0, 'Customer Page': 1})[0]['column'] == 'CustomerID'
          and pr.app_links({'pages': [orphan]}) == [[]]
          and field_widget({'name': 'CustomerID', 'kind': KIND_DROPDOWN, 'lookup': {'entity': 'Customers'}}) == ('select', '')
          and field_widget({'name': 'CustomerID', 'kind': KIND_AUTOCOMPLETE, 'lookup': {'entity': 'Customers'}}) == ('select', ''))

    # the card's buttons and icons (author, 2026-12-11)
    check('card links: a parent link shown in the rows has no card button; one not shown, or to children, has',
          card_links({'pages': [{'parts': [{'display': 'list'}], 'links': [{'fromPart': 0, 'column': 'ProductID'}]}]}, 0, 0) == []
          and card_links({'pages': [{'parts': [{'display': 'list', 'attributes': ['ProductID']}],
                                     'links': [{'fromPart': 0, 'column': 'ProductID'}]}]}, 0, 0) == []
          and card_links(spec2, 0, 0) == [0]
          and card_links({'pages': [{'parts': [{'display': 'list', 'attributes': ['OrderID']}],
                                     'links': [{'fromPart': 0, 'column': 'ProductID'}]}]}, 0, 0) == [0]
          and card_links({'pages': [{'parts': [{'display': 'detail'}], 'links': [{'fromPart': 0, 'column': 'ProductID'}]}]}, 0, 0) == [0],
          card_links(spec2, 0, 0))
    check('recommended icons: Invoice and Order Details a receipt, Customers a person, Products a box, Shippers a truck, '
          'Categories a tag, Region a pin; else a form (Detail) or a list',
          [recommended_icon(e, d) for e, d in (('Invoice', 'listDetail'), ('OrderDetail', 'list'), ('Customers', 'list'),
                                                ('Product', 'detail'), ('Shippers', 'list'), ('Categories', 'list'),
                                                ('Region', 'list'), ('Note', 'detail'), ('Note', 'list'))]
          == ['receipt', 'receipt', 'person', 'box', 'truck', 'tag', 'pin', 'form', 'list'])

    print(f'web_app_reference: {failed} failed')
    return failed


if __name__ == '__main__':
    if sys.argv[1:] == ['--test']:
        sys.exit(1 if run_tests() else 0)
    print(__doc__)
