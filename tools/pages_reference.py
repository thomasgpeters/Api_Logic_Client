#!/usr/bin/env python3
"""
pages_reference.py - reference for the page designer (docs/design/Page Designer Design.md), Professional edition.

A project's pages are kept in <project>/Pages.json:

    { "pages": [ { "title": "Order Entry", "icon": "doc.text",
                   "parts": [ { "entity": "Orders", "display": "detail", "follows": null },
                              { "entity": "Customers", "display": "detail",
                                "follows": { "part": 0, "how": "parent", "relationship": "Customers",
                                             "fks": ["CustomerID"], "parentKeys": ["CustomerID"] } },
                              ... ],
                   "links": [ { "page": "Customer Orders", "fromPart": 1, "how": "parent", "relationship": "Customers",
                                "name": "Customers to Customer Orders", "cardinality": "oneToMany",
                                "fks": ["CustomerID"], "parentKeys": ["CustomerID"], "through": null } ] } ] }

    display   detail (one record: the author's "scalar") | list | tiles (the records as cards: the author's "grid",
              2026-12-05) | listDetail (a List and the Form of its row) | map (the records as pins on a map, 2026-12-11:
              an entity with location columns - location_keys; read-only, like tiles)
    attributes  (2026-12-05) the attributes the part shows, in the model's order; absent: all (the designer's hidden ones
              aside). The entity's key is always among them (the check reports it left out).
    navigator (2026-12-05) a Detail with the record navigator (first, previous, next, last); absent: false
    editable  (2026-12-07, PD-5) the part is editable (true) or read-only (false): the page's one Save, one
              transaction (Lite: SQLite; Professional: the endpoint POST /api/imagery/save-all), takes the changes of
              every editable part (author: "Entities on a page will be set to read-only, or editable, in which case they
              will participate in the transaction for that page"). Its Form (a Detail; the driver's Form) is saved as an
              upsert; its grid (a List, or a List with detail that follows) has its rows changed, added and deleted, a
              row double-clicked in a dialog. Tiles are read-only. absent: the driver editable, the other parts read-only
    follows   null for the page's driver (part 0: the navigator and the search move it) or a part that is not linked;
              else the earlier part it follows and how:
                children  this part lists the children of that part's current record (its fks = their parentKeys)
                parent    this part shows the parent of that part's current record (their fks = its parentKeys)
                same      the same entity: the row chosen in that part (a List)
                through   many to many, through a join table (Employees and Territories, through EmployeeTerritories)

    Associations (author, 2026-11-27): a part's follows and a page's links are the same object - a name (proposed,
    the developer's to change), the direction (from the part or page it starts at, to the one that receives), the
    cardinality and the relationship it rides on:
                oneToMany   children (a customer's orders)
                manyToOne   parent (an order's customer)
                oneToOne    the same record, or a key that is the child's whole primary key
                manyToMany  through a join table

    inNavigation  (2026-12-10) a page opened from another is in the app's navigation bar too (true); absent: it is
              reached only through its link, with Back (the design's default: the bar lists the start pages)
    links     (author, 2026-11-27) drill-in from this page to another: a page dragged onto another in the designer shows
              the relationships between the two pages' entities; the one chosen becomes a link. At run time the
              current record of the part fromPart opens the other page, whose driver shows, for it:
                children  its children (Customers -> Orders: that customer's orders)
                parent    its parent (Orders -> Customers: the order's customer)
                same      the same record (a Customers part -> the Customers page)

What this file is the reference for (the FB port lives in the Studio and the generated app):
    proposed_links( model, parts, entity )   the links offered when an entity is dropped on a page (first = proposed)
    default_pages( model )                   one page per table, List with detail (the Lite edition's pages, always)
    page_associations( model, a, b )         the links a page dragged onto another can have (first = proposed)
    check_pages( model, pages )              what is wrong with a Pages.json ([] when nothing)
    resolve_link( db, link, record )         the other page's driver records, for the current record of fromPart
    resolve_page( db, model, page, driver )  each part's records for a driver record, as the generated app shows them
    part_editable( page, index )             is the part editable: does it take part in the page's Save (PD-5)
    part_edit_mode( page, index )            what of it is edited: 'form', 'grid' or None (read-only)
    edits_new / edit_cell / add_row / delete_row / save_operations   a page's edits and the operations its Save sends:
                                             each an upsert (key: update, or insert with it; none: insert) or a
                                             delete, in the endpoint's format (src/Professional/als-extensions); the
                                             generated app's src/Runtime/Page Edits.incl
    page_link_records( records, current, how, fks, parentKeys )   the same, picked from the entity's records in memory,
                                             as the generated app does (src/Runtime/Page Links.incl, PageLinkRecords)
    page_flow_svg( pages )                   the page flow diagram: pages, their parts, the associations between them
    assign_tags( pages ) / part_tags( part ) each part's tags (below)
    part_name( page, index )                 a part's name in code: "OrderEntryOrders" (its Model Tags constants)
    part_nibs( page, index )                 its XIBs: { "form": "Order Entry - Orders Form", "list": ... } (phase 3)
    part_constants( model, page, index )     its lines in Model Tags.incl: [ (name, tag), ... ]
    canvas_place( page, index )              the designer's canvas (2026-12-05): where a part's card is (x, y, w, h)
    page_place( pages, index )               ...and a page's card on the canvas (its parts listed as rows)
    free_place( pages, height, canvas_h )    where a new card goes: from the top left, down a column, then the next
    place_unplaced( pages, canvas_h )        every page without x, y given its free place, in order (the number placed)
    part_row_hit( card, page, x, y )         the part's row under a point in a page's card (-1: none)
    opened_from( pages, title )              the links that open a page: [ (source page index, link index) ]
    next_page_offer( model, source, entity, title )   how a new page could be opened from source (first = proposed)
    set_opened_from( pages, title, source, link )     the page opened from source along link (None: a start page)
    page_role( pages, index )                'start' (search, filter, navigation) or 'opened' (from another page)
    in_navigation( pages, index )            is the page's button in the app's navigation bar (start pages; an opened
                                             page only when marked "inNavigation"; the first page when none would be)
    app_page_order( pages )                  the app's page numbers: the pages in the navigation bar first, then the
                                             pages reached only through a link, each group in Pages.json's order
    app_links( pages )                       per app page, its links as the generated app follows them: an Open
                                             <Page> button on the card of part fromPart (65000 + page * 10 + n), the
                                             target's app page number (a link to a page that is not there is left
                                             out; one through a join table is made: page_link_records)
    open_link( trail, page, keys, link, ... ) / trail_back( trail )   following a link and Back (below)
    part_row_links( page, index )            PD-1b: a part's row link columns ("link<Fk>"): its links to a parent's
                                             page through one key, a small button in each row beside that key
    row_link_tag( link_tag, row ) / row_link_decode( tag )   a row's button tag: 2000000 + (link - 65000) * 10000 + row
    back_from_cache( records, driver, part_entities )   Back shows the page from the records already read when the
                                             driver's and every part's entity have theirs (no request, no lookups)
    smart_anchors( a, b )                    where a connector meets two cards: the closest of 8 x 8 anchors (VCP's)
    canvas_hit( rects, x, y )                the card under a point (the last drawn is on top)
    relate( model, page, source, target )    a connector drawn from one part to another: the follows it gets
    page_rows( page ) / row_hit( card, page, x, y )   a page card's rows: its parts and its text blocks, in page order
    text_positions( page ) / add_text( page, style, text, at )   a text block placed on a page (Add Text...)
    texts_after_part_removed( page, index )  the text blocks below a removed part move up with the parts
    part_cards( page, index, title )         a part's cards in the generated app: their titles (the header) and footer

Headers, footers and text blocks (author, 2026-12-08: "A section on a page needs a Header and footer. Header typically
will be a Label and footer will typically be caption text. We also need to be able to add static label and paragraph to
a page that behaves independent of other sections"):
    a part's "header" replaces its card's title ("Customers Details"); its "footer" is a caption at the card's foot. A List
    with detail has two cards: the header goes on the first (the List), the footer on the last (the Form).
    A page's "texts" are its text blocks: [ { "id": "t1", "style": "label" | "paragraph", "text": ..., "at": n } ], "at"
    the number of parts above it (0: the top of the page). They are kept apart from the parts, so the parts' numbers -
    the driver, follows, tags, the Save - never change for a text block; a part removed moves the blocks below it up.
    Each has an id of its own, and each text (header, footer, block) may have a "look" ("headerLook", "footerLook"):
    { "font", "size", "bold", "italic", "align": left | center | right, "colour": label | secondary | accent | title }
    - none yet from the designer (the app's own look); the page mockup to come (handles on the sections, fonts, text
    attributes, positioning; author, 2026-12-08) edits the same values, by id.

The canvas (author, 2026-12-05: "a very similar look to Visual Control Plane's designer ... tiles or cards that can be
moved around ... the connections between each card represent the relationship"): a part's card is placed at its "x",
"y" (Pages.json, the canvas's points from the top left); one never moved is placed for it, the driver at the top left
and each part below the last, one column to the right per part it follows down the chain. A page's card (All Pages)
likewise, three across. A connector joins the anchors of two cards that are closest (each card has eight: 25, 50 and
75 % along its top and bottom, the middle of each side; middles first on a tie), so it follows the cards wherever they are dragged.

Tags (author, 2026-11-28: "let the system auto assign the tag numbers ... but allow the developer to change it"):
    each part has a "tagBase", a block of 100 tags of its own, so the same entity can be on several pages. The part's
    Form is at tagBase and its fields after it (tagBase + 1 ...), in the model's attribute order, as an entity's are;
    its List at tagBase + 20000 (+1 the scroll view, +2 the table). Bases run 10000 to 19900 in hundreds - clear of
    the entities' own tags (Forms below 10000, Lists from 20000, lookup info buttons from 40000) and keeping the radio
    buttons' tags (100000 + tag * 10 + n) below the cards' (part + 500000): room for 100 parts. assign_tags gives
    every part without one the lowest free base (after each change in the designer, and in the default pages); the
    developer may type another, and check_pages reports one out of range, not in hundreds, or used twice.

Parts in the generated app (phase 3, author 2026-11-28: "XIBs should be smaller components such as the individual
layouts in multi-entity pages"): every part has its own XIBs and its own constants, so the same entity can be on
several pages. A part's name is its page's title and its entity in PascalCase ("Order Entry" + "Orders" ->
"OrderEntryOrders"; a character that cannot be in an FB name is left out, a name starting with a digit gets "Page"
before it); an entity a second time on the same page (a List and the Detail of its row, "same") is "OrderEntryOrders2".
Its XIBs are "<Page> - <Entity>[ n] Form.xib" (detail, listDetail) and "... List.xib" (list, listDetail), "/" and ":"
in the title made "-". Its constants follow the entity's own (XIB Generator.incl): _<part>View = tagBase, each shown
attribute _<part><Attribute> = tagBase + its place in the model + 1 (a hidden one keeps its place, with no constant),
_<part>List / ListScroll / ListTable = tagBase + 20000 / + 20001 / + 20002. The binding is the entity's, given the
part's Form and table tags (<Entity>RecordToFormAt( aRecord, formTag ), <Entity>RecordsToListAt( records, tableTag )).
The check reports two parts whose names are the same.

    python3 tools/pages_reference.py db.sqlite                 the default pages, and the links between every two entities
    python3 tools/pages_reference.py --flow Pages.json         the page flow diagram (SVG) of a project's pages
    python3 tools/pages_reference.py --flow-example            the example in docs/design/Page Flow Example.svg
    python3 tools/pages_reference.py --test                    the tests (Northwind fixture, the samples)
Standard library only.
"""
import json, os, sqlite3, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sqlite_model import read_model, q   # noqa: E402

DISPLAYS = ('detail', 'list', 'tiles', 'listDetail', 'map')
LISTS = ('list', 'tiles', 'listDetail', 'map')         # the displays that list records
EDITABLE_DISPLAYS = ('detail', 'list', 'listDetail')   # what can be editable (PD-5): not tiles, not a map


def location_keys(attributes):
    """An entity's location columns (author, 2026-12-11: the App Builder suggests Map "when it finds geolocation data in
    that entity"), found by name: (latitude, longitude) - Latitude, Lat or a name ending in Latitude; Longitude, Long,
    Lng, Lon or a name ending in Longitude - or None when either is missing. attributes: names, in the model's order."""
    lat = next((a for a in attributes if a.lower() == 'lat' or a.lower().endswith('latitude')), None)
    lon = next((a for a in attributes if a.lower() in ('long', 'lng', 'lon') or a.lower().endswith('longitude')), None)
    return (lat, lon) if lat and lon else None


def suggested_display(attributes, otherwise='list'):
    """How a new part of the entity is first shown in the Page Editor: Map when it has a location, else otherwise"""
    return 'map' if location_keys(attributes) else otherwise
TAG_FIRST, TAG_LAST, TAG_STEP, LIST_OFFSET = 10000, 19900, 100, 20000


def tables(model):
    return sorted(n for n, r in model.items() if r['kind'] == 'table')


def join_tables(model):
    """Tables that only join two others (EmployeeTerritories, CustomerCustomerDemo): two foreign keys to two different
    tables whose columns are, together, the table's whole primary key. {table: (relationship to A, to B)}."""
    found = {}
    for name in tables(model):
        r = model[name]
        rels = [x for x in r['relationships'] if x['direction'] == 'toone']
        if len(rels) != 2 or rels[0]['resource'] == rels[1]['resource']:
            continue
        if set(rels[0]['fks'] + rels[1]['fks']) == set(r['keys']) and r['keys']:
            found[name] = (rels[0], rels[1])
    return found


def cardinality(model, how, source, target, fks):
    """An association's cardinality, from the source's current record to the target's records."""
    if how == 'same':
        return 'oneToOne'
    if how == 'through':
        return 'manyToMany'
    if how == 'children':                              # target holds the foreign key: one source, many targets ...
        return 'oneToOne' if set(fks) == set(model[target]['keys']) else 'oneToMany'   # ... unless it is its whole key
    return 'oneToOne' if set(fks) == set(model[source]['keys']) else 'manyToOne'      # parent: the source holds it


def association_name(source, target, how, relationship, fks=(), parent_keys=()):
    if how == 'same':
        return f'{source}, the same record'
    name = f'{source} to {target}'
    if how in ('parent', 'children') and len(fks) == 1 and parent_keys and fks[0] != parent_keys[0]:
        name += f' ({fks[0]})'                         # a role: Orders.ShipVia -> Shippers.ShipperID
    if how == 'through':
        name += f' (through {relationship})'
    if source == target and how == 'children' and len(fks) == 1:
        name = f'{source} to {target} (whose {fks[0]} it is)'   # an employee's staff; parent: the manager (ReportsTo)
    return name


def proposed_links(model, parts, entity):
    """The links an entity dropped on a page can have with the parts already there, the proposed one first.
    Order: the parts in page order (the driver first); for each part, the same entity (a Detail of the row chosen in a
    List), then the model's relationships in its order; then, after every direct one, many to many through a join
    table (Order Details joins Orders and Products: "the orders that include this product").
    Each link is an association: { part, name, how, cardinality, relationship, fks, parentKeys, through }.
    An empty list: no link (the part is not linked)."""
    links, indirect = [], []
    rels = model[entity]['relationships']
    joins = join_tables(model)

    def add(index, other, how, relationship, fks, parent_keys, through=None):
        (indirect if how == 'through' else links).append({'part': index, 'name': association_name(other, entity, how, relationship, fks, parent_keys), 'how': how,
                      'cardinality': cardinality(model, how, other, entity, fks), 'relationship': relationship,
                      'fks': fks, 'parentKeys': parent_keys, 'through': through})

    for index, part in enumerate(parts):
        other = part['entity']
        if other == entity:
            if part['display'] in LISTS or part['display'] == 'detail':
                add(index, other, 'same', None, [], [])  # a List's row; a Detail's record in another layout (2026-12-08)
            # then a self-relationship, as any other (author, 2026-12-11: "generically, the links in a app should
            # work"): an employee's manager (parent, through ReportsTo) and the employees who report to them (children)
        for rel in rels:
            if rel['resource'] == other:
                add(index, other, 'children' if rel['direction'] == 'toone' else 'parent', rel['name'],
                    rel['fks'], rel['parentKeys'])
        for join, (r1, r2) in joins.items():
            for from_rel, to_rel in ((r1, r2), (r2, r1)):
                if from_rel['resource'] == other and to_rel['resource'] == entity:
                    add(index, other, 'through', join, [], [],
                        {'table': join, 'fromFks': from_rel['fks'], 'fromKeys': from_rel['parentKeys'],
                         'toFks': to_rel['fks'], 'toKeys': to_rel['parentKeys']})
    return links + indirect                           # direct relationships first, then many to many


def page_associations(model, source, target):
    """The associations from page source to page target (a page dragged onto another): the relationships between any
    part of source and target's driver (the part that receives the record), the proposed one first - source's parts
    in page order, then as proposed_links orders them. Each: { name, fromPart, page, how, cardinality, relationship,
    fks, parentKeys, through }. Empty: the two pages have nothing in common."""
    found = []
    receiver = target['parts'][0]['entity'] if target.get('parts') else None
    if receiver is None:
        return found
    for index, part in enumerate(source.get('parts', [])):
        for l in proposed_links(model, [{'entity': part['entity'], 'display': 'list'}], receiver):
            a = dict(l)
            del a['part']
            a.update({'fromPart': index, 'page': target['title']})
            found.append(a)
    return sorted(found, key=lambda a: a['how'] == 'through')   # direct ones first (stable: page order kept)


def _parts(pages):
    return [part for page in pages.get('pages', []) for part in page.get('parts', [])]


def _is_base(value):
    return isinstance(value, int) and not isinstance(value, bool)


def next_tag_base(pages):
    """The lowest base no part uses, or None when all 100 are taken."""
    used = {part.get('tagBase') for part in _parts(pages)}
    return next((b for b in range(TAG_FIRST, TAG_LAST + 1, TAG_STEP) if b not in used), None)


def assign_tags(pages):
    """Every part without a base gets the lowest free one; a base the developer chose is kept. Returns how many."""
    assigned = 0
    for part in _parts(pages):
        if not _is_base(part.get('tagBase')):
            base = next_tag_base(pages)
            if base is None:
                break
            part['tagBase'] = base
            assigned += 1
    return assigned


def part_tags(part):
    """A part's tags: its Form, its first field, its List (and the List's scroll view and table)."""
    b = part['tagBase']
    return {'form': b, 'firstField': b + 1, 'list': b + LIST_OFFSET, 'scroll': b + LIST_OFFSET + 1, 'table': b + LIST_OFFSET + 2}


def _pascal_words(text):
    """"Order Entry" -> "OrderEntry", "order_details" -> "OrderDetails": each word's first letter made capital, the rest
    kept; anything but a letter or a digit separates words."""
    words, word = [], ''
    for ch in text or '':
        if ch.isascii() and ch.isalnum():
            word += ch
        else:
            if word:
                words.append(word)
            word = ''
    if word:
        words.append(word)
    return ''.join(w[0].upper() + w[1:] for w in words)


def part_name(page, index):
    """A part's name in code: the page's title and the part's entity, "OrderEntryOrders"; "...2" for the entity's second
    part on the page, and so on."""
    parts = page.get('parts', [])
    entity = parts[index].get('entity') or ''
    n = sum(1 for p in parts[:index + 1] if p.get('entity') == entity)
    name = _pascal_words(page.get('title')) + _pascal_words(entity)
    if name[:1].isdigit():
        name = 'Page' + name
    return name + (str(n) if n > 1 else '')


def part_nibs(page, index):
    """The part's XIBs (nib names, without .xib): its Form when it shows one record, its List when it lists them."""
    part = page['parts'][index]
    entity = part.get('entity') or ''
    n = sum(1 for p in page['parts'][:index + 1] if p.get('entity') == entity)
    stem = '%s - %s%s' % ((page.get('title') or '').replace('/', '-').replace(':', '-'), entity, ' %d' % n if n > 1 else '')
    nibs = {}
    if part.get('display') in ('detail', 'listDetail'):
        nibs['form'] = stem + ' Form'
    if part.get('display') in LISTS:
        nibs['list'] = stem + ' List'                  # Tiles too: the List's records, shown as cards
    return nibs


def part_shows(model, part, name):
    """Does the part show this attribute? Its attributes list (when it has one) says; the key always shows."""
    chosen = part.get('attributes')
    return chosen is None or name in chosen or name in model[part['entity']]['keys']


def part_constants(model, page, index, hidden=()):
    """The part's lines in Model Tags.incl, as XIB Generator.incl writes an entity's: (constant, tag). An attribute the
    part does not show (or the designer hid) keeps its tag's place, with no constant."""
    part = page['parts'][index]
    name = part_name(page, index)
    prefix = name[0].lower() + name[1:]
    base = part['tagBase']
    nibs = part_nibs(page, index)
    lines = []
    if 'form' in nibs:
        lines.append(('_%sView' % prefix, base))
        for i, a in enumerate(model[part['entity']]['attributes']):
            if a['name'] not in hidden and part_shows(model, part, a['name']):
                lines.append(('_%s_%s' % (prefix, _pascal_words(a['name'].replace(' ', '_'))), base + i + 1))   # "_" apart: no entity's name
    if 'list' in nibs:
        lines += [('_%sList' % prefix, base + LIST_OFFSET), ('_%sListScroll' % prefix, base + LIST_OFFSET + 1),
                  ('_%sListTable' % prefix, base + LIST_OFFSET + 2)]
    return lines


def default_pages(model):
    pages = {'pages': [{'title': name, 'icon': None,
                        'parts': [{'entity': name, 'display': 'listDetail', 'follows': None}]} for name in tables(model)]}
    assign_tags(pages)
    return pages


TEXT_STYLES = ('label', 'paragraph')
LOOK_ALIGNS = ('left', 'center', 'right')
LOOK_COLOURS = ('label', 'secondary', 'accent', 'title')
LOOK_SIZES = (8, 48)
HEADER_MOST, FOOTER_MOST, TEXT_MOST = 80, 160, 2000


def _str(value):
    return value if isinstance(value, str) else ''


def page_texts(page):
    texts = page.get('texts')
    return texts if isinstance(texts, list) else []


def _text_at(text, parts):
    at = text.get('at')
    if not isinstance(at, int) or isinstance(at, bool):
        return parts
    return max(0, min(parts, at))


def page_rows(page):
    """The page's rows, as its card on the canvas lists them and the generated app stacks them: each part, with the
    text blocks placed above it ("at" the number of parts above), in their order; the blocks at the foot last."""
    parts = len(page.get('parts') or [])
    texts = page_texts(page)
    rows = []
    for i in range(parts + 1):
        rows += [('text', t) for t in range(len(texts)) if _text_at(texts[t], parts) == i]
        if i < parts:
            rows.append(('part', i))
    return rows


def text_positions(page):
    """Where a text block can go (the sheet's Position): 0 "Top of the page", n "After <entity of part n - 1>"."""
    parts = page.get('parts') or []
    names = ['Top of the page']
    for i, part in enumerate(parts):
        entity = part.get('entity') or 'part'
        same = sum(1 for p in parts[:i + 1] if p.get('entity') == entity)
        names.append(f'After {entity}' + (f' ({same})' if same > 1 else ''))
    return names


def new_text_id(page):
    used = {t.get('id') for t in page_texts(page)}
    n = 1
    while f't{n}' in used:
        n += 1
    return f't{n}'


def add_text(page, style, text, at):
    """A text block placed on the page (Add Text...), after the blocks already there at that place."""
    block = {'id': new_text_id(page), 'style': style, 'text': text, 'at': at}
    page.setdefault('texts', []).append(block)
    return block


def texts_after_part_removed(page, index):
    """Part index removed: the blocks below it move up with the parts (a block right after it stays in its place)."""
    for t in page_texts(page):
        if isinstance(t.get('at'), int) and t['at'] > index:
            t['at'] -= 1


def check_look(look, at):
    """A text's look (the page mockup sets it): what is wrong with it."""
    if look is None:
        return []
    if not isinstance(look, dict):
        return [f'{at}: its look is not a dictionary']
    problems = []
    for key, value in look.items():
        if key == 'font':
            ok = isinstance(value, str) and value.strip() != ''
        elif key == 'size':
            ok = isinstance(value, (int, float)) and not isinstance(value, bool) and LOOK_SIZES[0] <= value <= LOOK_SIZES[1]
        elif key in ('bold', 'italic'):
            ok = isinstance(value, bool)
        elif key == 'align':
            ok = value in LOOK_ALIGNS
        elif key == 'colour':
            ok = value in LOOK_COLOURS
        else:
            problems.append(f'{at}: its look has {key!r}, which is not a font, size, bold, italic, align or colour')
            continue
        if not ok:
            problems.append(f'{at}: its look\'s {key} is {value!r}')
    return problems


def check_texts(page, where):
    problems = []
    parts = len(page.get('parts') or [])
    if 'texts' in page and not isinstance(page['texts'], list):
        return [f'{where}: its texts are not a list']
    ids = set()
    for t, text in enumerate(page_texts(page)):
        at = f'{where}, text {t + 1}'
        if not isinstance(text, dict):
            problems.append(f'{at}: not a text block')
            continue
        tid = text.get('id')
        if not isinstance(tid, str) or not tid:
            problems.append(f'{at}: no id')
        elif tid in ids:
            problems.append(f'{at}: its id {tid!r} is used twice')
        ids.add(tid)
        if text.get('style') not in TEXT_STYLES:
            problems.append(f'{at}: style {text.get("style")!r} (a label or a paragraph)')
        words = text.get('text')
        if not isinstance(words, str) or not words.strip():
            problems.append(f'{at}: no text')
        elif len(words) > TEXT_MOST:
            problems.append(f'{at}: its text is longer than {TEXT_MOST} characters')
        elif text.get('style') == 'label' and '\n' in words:
            problems.append(f'{at}: a label is one line')
        place = text.get('at')
        if not isinstance(place, int) or isinstance(place, bool) or place < 0 or place > parts:
            problems.append(f'{at}: its place {place!r} is not 0 to {parts} (the parts above it)')
        problems += check_look(text.get('look'), at)
    return problems


def check_header_footer(part, at):
    problems = []
    for key, most in (('header', HEADER_MOST), ('footer', FOOTER_MOST)):
        value = part.get(key)
        if value is None:
            continue
        if not isinstance(value, str):
            problems.append(f'{at}: its {key} is not text')
        elif len(value) > most:
            problems.append(f'{at}: its {key} is longer than {most} characters')
        elif '\n' in value:
            problems.append(f'{at}: its {key} is one line')
        problems += check_look(part.get(key + 'Look'), f'{at}, {key}')
    return problems


def part_cards(page, index, title):
    """A part's cards in the generated app, top to bottom: [ (kind, title, footer) ]; title is the entity's (its
    Title). The header, when there is one, is the first card's title, the footer the last card's caption."""
    part = page['parts'][index]
    display = part.get('display')
    kinds = {'detail': ['form'], 'list': ['list'], 'tiles': ['list'], 'listDetail': ['list', 'form'], 'map': ['list']}.get(display, ['form'])
    cards = [[k, f'{title} List' if k == 'list' else f'{title} Details', ''] for k in kinds]
    header, footer = _str(part.get('header')).strip(), _str(part.get('footer')).strip()
    if header:
        cards[0][1] = header
    if footer:
        cards[-1][2] = footer
    return [tuple(c) for c in cards]


def check_pages(model, pages):
    problems = []
    titles = set()
    bases = {}                                         # tag base -> where it is first used
    names = {}                                         # a part's name in code -> where it is first used
    for p, page in enumerate(pages.get('pages', [])):
        where = f'page {p + 1} ({page.get("title")!r})'
        if not page.get('title'):
            problems.append(f'{where}: no title')
        elif page['title'] in titles:
            problems.append(f'{where}: the title is used twice')
        titles.add(page.get('title'))
        parts = page.get('parts', [])
        if not parts:
            problems.append(f'{where}: no parts')
        for i, part in enumerate(parts):
            at = f'{where}, part {i + 1}'
            entity = part.get('entity')
            if entity not in model or model[entity]['kind'] != 'table':
                problems.append(f'{at}: {entity!r} is not a table of the model')
                continue
            if part.get('display') not in DISPLAYS:
                problems.append(f'{at}: display {part.get("display")!r}')
            elif part.get('display') == 'map' and not location_keys([a['name'] for a in model[entity]['attributes']]):
                problems.append(f'{at}: Map needs a Latitude and a Longitude in {entity}')
            chosen = part.get('attributes')
            if chosen is not None:
                attr_names = [a['name'] for a in model[entity]['attributes']]
                for a in chosen:
                    if a not in attr_names:
                        problems.append(f'{at}: {entity} has no attribute {a!r}')
                for k in model[entity]['keys']:
                    if k not in chosen and not part_extends_driver(page, i):   # an extension shows the driver's record
                        problems.append(f'{at}: its key {k!r} is left out (a part always shows its key)')
            if page.get('title'):
                name = part_name(page, i)
                if name in names:
                    problems.append(f'{at}: its name in code, {name}, is already {names[name]}\'s')
                else:
                    names[name] = at
            base = part.get('tagBase')
            if base is not None:                       # none yet: assign_tags gives it one
                if not _is_base(base) or base < TAG_FIRST or base > TAG_LAST or base % TAG_STEP:
                    problems.append(f'{at}: tags from {base!r}: they must be {TAG_FIRST} to {TAG_LAST}, in hundreds')
                elif base in bases:
                    problems.append(f'{at}: tags from {base} are already {bases[base]}\'s')
                else:
                    bases[base] = at
            problems += check_header_footer(part, at)
            editable = part.get('editable')
            if editable is not None and not isinstance(editable, bool):
                problems.append(f'{at}: editable is {editable!r}, not true or false')
            elif editable and part.get('display') not in EDITABLE_DISPLAYS:
                problems.append(f'{at}: ' + ('A Map is read-only' if part.get('display') == 'map' else 'Tiles are read-only') + ': it cannot be editable')
            follows = part.get('follows')
            if follows is None:
                continue
            if i == 0:
                problems.append(f'{at}: the driver follows nothing')
                continue
            target = follows.get('part')
            if not isinstance(target, int) or target < 0 or target >= i:
                problems.append(f'{at}: it follows part {target}, which is not an earlier part')
                continue
            offered = proposed_links(model, parts[:target + 1], entity)
            match = [l for l in offered if l['part'] == target and l['how'] == follows.get('how')
                     and l['relationship'] == follows.get('relationship')]
            if not match:
                problems.append(f'{at}: no relationship "{follows.get("relationship")}" ({follows.get("how")}) '
                                f'between {entity} and {parts[target]["entity"]}')
        problems += check_texts(page, where)
        by_title = {pg.get('title'): pg for pg in pages.get('pages', [])}
        for k, link in enumerate(page.get('links', [])):
            at = f'{where}, link {k + 1}'
            target = by_title.get(link.get('page'))
            if target is None:
                problems.append(f'{at}: no page {link.get("page")!r}')
                continue
            if target is page:
                problems.append(f'{at}: a link to its own page')
                continue
            ok = [l for l in page_associations(model, page, target) if l['fromPart'] == link.get('fromPart')
                  and l['how'] == link.get('how') and l['relationship'] == link.get('relationship')]
            if not ok:
                problems.append(f'{at}: no relationship "{link.get("relationship")}" ({link.get("how")}) from part '
                                f'{link.get("fromPart")} to {link.get("page")!r}')
    return problems


def _rows(db, sql, args):
    cur = db.execute(sql, args)
    names = [d[0] for d in cur.description]
    return [dict(zip(names, r)) for r in cur.fetchall()]


def resolve_page(db, model, page, driver):
    """Each part's records, given the driver's current record (a dict): the driver itself; a part that follows
    another shows, for that part's current record, its children, its parent or the same record. A List's current
    record is its first row (the generated app starts on it), so the parts following it show that row's.
    Returns [ { entity, display, records } ] in page order."""
    out = []
    current = []
    for i, part in enumerate(page['parts']):
        entity = part['entity']
        follows = part.get('follows')
        if i == 0:
            records = [driver] if driver is not None else []
        elif follows is None:
            records = _rows(db, f'SELECT * FROM {q(entity)}', ())
        else:
            source = current[follows['part']]
            if source is None:
                records = []
            elif follows['how'] == 'same':
                records = [source]
            elif follows['how'] == 'through':
                records = _through(db, entity, follows['through'], source)
            elif follows['how'] == 'children':          # this part's fks = the source's parentKeys
                where = ' AND '.join(f'{q(c)} = ?' for c in follows['fks'])
                records = _rows(db, f'SELECT * FROM {q(entity)} WHERE {where}',
                                [source[k] for k in follows['parentKeys']])
            else:                                        # parent: the source's fks = this part's parentKeys
                where = ' AND '.join(f'{q(c)} = ?' for c in follows['parentKeys'])
                records = _rows(db, f'SELECT * FROM {q(entity)} WHERE {where}', [source[k] for k in follows['fks']])
        out.append({'entity': entity, 'display': part['display'], 'records': records})
        current.append(records[0] if records else None)
    return out


def _same_text(a, b):
    """two key values are the same: both there (not None) and the same as text (a number read as text matches)"""
    if a is None or b is None:
        return False
    def text(v):
        return str(int(v)) if isinstance(v, float) and v == int(v) else str(v)
    return text(a) == text(b)


def page_link_records(records, current, how, fks, parentKeys, through=None, join_records=None):
    """The records a following part shows for current (the followed part's record), picked from every record of its
    entity: the generated app's way (App Data lists the entity; Page Links.incl picks). children: their fks hold
    current's parentKeys; parent: their parentKeys hold current's fks; same: current; through a join table (many to
    many: an order's products through Order Details): the join table's rows whose fromFks hold current's fromKeys, then
    the records whose toKeys hold one of those rows' toFks, in the records' order (join_records: the join table's
    records). No current record, or keys that do not pair up: none. all (a part not linked): every record."""
    if how == 'all':
        return list(records)
    if not current:
        return []
    if how == 'same':
        return [current]
    if how == 'through':
        t = through or {}
        from_fks, from_keys, to_fks, to_keys = (list(t.get(k) or []) for k in ('fromFks', 'fromKeys', 'toFks', 'toKeys'))
        if not from_fks or len(from_fks) != len(from_keys) or not to_fks or len(to_fks) != len(to_keys):
            return []
        joined = [j for j in join_records or [] if all(_same_text(j.get(f), current.get(k)) for f, k in zip(from_fks, from_keys))]
        return [r for r in records if any(all(_same_text(r.get(k), j.get(f)) for f, k in zip(to_fks, to_keys)) for j in joined)]
    if how not in ('children', 'parent') or not fks or len(fks) != len(parentKeys or []):
        return []
    if how == 'children':
        return [r for r in records if all(_same_text(r.get(f), current.get(k)) for f, k in zip(fks, parentKeys))]
    return [r for r in records if all(_same_text(r.get(k), current.get(f)) for f, k in zip(fks, parentKeys))]


# --- a page's edits (PD-5): rows changed in a grid, added, deleted; the operations a Save sends -------------------------

def part_editable(page, index):
    """is the part editable - does it take part in the page's Save: its own editable, else the driver yes and the other
    parts no; Tiles never"""
    parts = page.get('parts', [])
    if index < 0 or index >= len(parts):
        return False
    part = parts[index]
    editable = part.get('editable')
    if not isinstance(editable, bool):
        editable = index == 0
    return editable and part.get('display') in EDITABLE_DISPLAYS


def part_extends_driver(page, index):
    """does the part extend the driver - the same entity's record in another layout (author, 2026-12-08: an Invoice
    header and an invoice footer, different attributes in each; "they should be considered one entity, but separate UI
    layouts ... The second and third layouts are extensions of the first")? A Detail of the driver's entity that follows
    the driver by 'same', directly or through another extension. It is edited when the driver is, and its changes go
    in the driver's one operation; it reads nothing of its own (the driver's record)."""
    parts = page.get('parts', [])
    seen = set()
    while 0 < index < len(parts) and index not in seen:
        seen.add(index)
        part = parts[index]
        follows = part.get('follows')
        if part.get('entity') != parts[0].get('entity') or part.get('display') != 'detail':
            return False
        if not isinstance(follows, dict) or follows.get('how') != 'same' or not isinstance(follows.get('part'), int):
            return False
        index = follows['part']
    return index == 0 and len(parts) > 0 and len(seen) > 0


def part_mirrors_driver(page, index):
    """is the part a Map of the driver's records (author, 2026-12-11: "a list and a map below. Map has all the points,
    but highlights the selected item in the list - list or tiles linked with Map")? A Map of the driver's entity that
    follows the driver by 'same': it shows every record the driver shows, not only the one chosen, and its selected pin
    is the driver's record; a pin clicked chooses that record in the driver, as its row or tile would. Any other Map
    following by 'same' shows the record chosen, as a List of one would."""
    parts = page.get('parts', [])
    if not 0 < index < len(parts):
        return False
    part, follows = parts[index], parts[index].get('follows')
    return (part.get('display') == 'map' and part.get('entity') == parts[0].get('entity')
            and isinstance(follows, dict) and follows.get('how') == 'same' and follows.get('part') == 0)


def map_shown(page, index, driver_records, chosen, part_records):
    """what a Map part shows: (its pins' records, the record selected). A Map of the driver's records: all of them, the
    driver's chosen one selected; any other: the records its link gives, none selected until one is chosen there."""
    if part_mirrors_driver(page, index):
        return driver_records, chosen
    return part_records, None


SET_HOWS = ('children', 'through')                    # a link that gives a set of records (parent, same: one)


def part_navigates(page, index):
    """Does a Detail part move over a set of records with the record navigator (First / Previous / n of N / Next /
    Last)? The page's driver; and a Detail that follows another part through a join table or as its children - the
    set the link gives (author, 2026-12-11: "if many to many target is a form, then have navigation over record set of
    target entity list, if target is a list or tiles, or mapView, then show those target related items in that view").
    A List, Tiles or Map shows the set in its own view; a Detail of the parent or the same record shows its one record."""
    parts = page.get('parts') or []
    if index < 0 or index >= len(parts) or parts[index].get('display') != 'detail':
        return False
    if index == 0:
        return True
    follows = parts[index].get('follows')
    return isinstance(follows, dict) and follows.get('how') in SET_HOWS


def part_edit_mode(page, index):
    """what of an editable part is edited: 'form' (a Detail; the driver's Form - its List is the navigator), 'grid' (a
    List, or a List with detail that follows: its rows, the Form showing the row chosen), None (read-only). An extension
    of the driver is edited in its Form when the driver is editable, whatever it says itself."""
    if part_extends_driver(page, index):
        return 'form' if part_editable(page, 0) else None
    if not part_editable(page, index):
        return None
    display = page['parts'][index].get('display')
    if display == 'detail' or (index == 0 and display == 'listDetail'):
        return 'form'
    return 'grid' if index > 0 else None


def edits_new(entity, records, key_names):
    """a part's edits, for the records it shows: each row a copy of its record, its stored key (None: a new row),
    whether it changed; the keys of the rows deleted"""
    return {'entity': entity, 'keyNames': list(key_names),
            'rows': [{'record': dict(r), 'key': {k: r.get(k) for k in key_names}, 'changed': False} for r in records],
            'removed': []}


def edit_cell(edits, row, attribute, value):
    """a cell typed over: the row's record takes the value; the same value as before changes nothing"""
    entry = edits['rows'][row]
    if entry['record'].get(attribute) == value:
        return False
    entry['record'][attribute] = value
    entry['changed'] = True
    return True


def add_row(edits, how, fks, parent_keys, current, current_operation=None):
    """a new row for the record the part follows (current): a child takes its foreign key from it (OrderDetail.OrderId =
    the Order's Id). current not saved yet (no key: a new header in the same Save): a ref to the operation that inserts
    it, current_operation (0: the header goes first). Only children can be added: a parent or the same record cannot."""
    if how != 'children' or not fks or len(fks) != len(parent_keys or []):
        return None
    record = {}
    for fk, pk in zip(fks, parent_keys):
        value = (current or {}).get(pk)
        if value is None:
            if current_operation is None:
                return None
            value = {'ref': current_operation, 'attribute': pk}
        record[fk] = value
    edits['rows'].append({'record': record, 'key': None, 'changed': True})
    return len(edits['rows']) - 1


def delete_row(edits, row):
    """a row deleted: a stored one is deleted on Save, a new one is simply dropped"""
    entry = edits['rows'].pop(row)
    if entry['key'] is not None:
        edits['removed'].append(entry['key'])


def edits_pending(edits):
    return bool(edits['removed']) or any(e['changed'] for e in edits['rows'])


def save_operations(header, parts_edits, forms=()):
    """the operations a page's Save sends, in order: the header first (an editable driver whose Form has a change or is
    new: {'entity', 'record', 'key' (None: new), 'checksum'}), then the Forms of the other editable parts that have a
    change (an order's customer: the same shape), then each editable grid's rows - the changed and new ones as upserts,
    the deleted ones as deletes. Read-only parts send nothing. The same list runs in one transaction in Lite and on
    the server.
    One record, one operation (author, 2026-12-08): a Form of an extension of the driver ('driver': True) goes into the
    header's operation - a new record's too; a Form whose entity and key are an earlier upsert's goes into that one. Its
    attributes are added to that operation's (each layout reads back only its own fields), so the record is written once,
    with its S_CheckSum once."""
    ops = []
    for n, form in enumerate(([header] if header is not None else []) + list(forms)):
        target = None
        if header is not None and n > 0 and form.get('driver'):
            target = ops[0]
        elif form.get('key') is not None:
            target = next((o for o in ops if o['entity'] == form['entity'] and o['key'] == form['key']), None)
        if target is not None:
            target['attributes'].update(form['record'])
            continue
        ops.append({'entity': form['entity'], 'op': 'upsert', 'key': form.get('key'), 'attributes': dict(form['record'])})
        if form.get('checksum') is not None:
            ops[-1]['checksum'] = form['checksum']
    for edits in parts_edits:
        for entry in edits['rows']:
            if not entry['changed']:
                continue
            attributes = {k: v for k, v in entry['record'].items() if k != 'S_CheckSum'}
            op = {'entity': edits['entity'], 'op': 'upsert', 'key': entry['key'], 'attributes': attributes}
            if entry['key'] is not None and entry['record'].get('S_CheckSum') is not None:
                op['checksum'] = entry['record']['S_CheckSum']
            ops.append(op)
        for key in edits['removed']:
            ops.append({'entity': edits['entity'], 'op': 'delete', 'key': key})
    return ops


def _text(value):
    """a value as the List shows it (BindingString): a whole number without .0, null as empty"""
    if value is None:
        return ''
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


PERSON_KEYS = ('firstname', 'lastname', 'givenname', 'surname', 'familyname')
ROLE_KEYS = ('title', 'jobtitle', 'role', 'position')


def _name_key(key):
    return str(key).replace('_', '').lower()


def lookup_name(row, display):
    """a parent's name as a lookup shows it (author, 2026-12-11: "Employee should have title or role that says who that
    person is"): the display column, and a person's title or role beside it - "Fuller - Vice President, Sales". A
    person: the row has a first or last name; the role: Title, JobTitle, Role or Position (any case, "_" or not; that
    order), when it is not the display column itself and has a value (Display Formats.incl DisplayLookupName)"""
    name = _text(row.get(display))
    if name == '':
        return name
    if not any(_name_key(k) in PERSON_KEYS for k in row):
        return name
    role_key = None
    for candidate in ROLE_KEYS:
        for k in row:
            if role_key is None and _name_key(k) == candidate:
                role_key = k
    if role_key is None or role_key == display:
        return name
    role = _text(row.get(role_key)).strip()
    return '%s - %s' % (name, role) if role else name


def lookup_text(rows, key, display, value):
    """a foreign key as a List shows it (author, 2026-12-08: "related Foreign key references should some-how display a
    value from the related record"): the parent's display column (Order Detail's ProductID 11 -> "Queso Cabrales"); the
    key itself while the parent's rows are not there, or when no parent has it"""
    for row in rows or []:
        if _text(row.get(key)) == _text(value) and _text(value) != '':
            shown = lookup_name(row, display)
            return shown if shown else _text(value)
    return _text(value)


def lookup_find(rows, key, display, typed, entity='record'):
    """a name typed over a foreign key's cell (or in the Row Editor) -> the parent's key, the way the user means it:
    empty clears it; the name exactly (any case); the key itself; else the one name that starts with it, else the one
    that contains it. None of them, or more than one: no key, and a message that says so (with up to five names).
    Returns {'key': text or None, 'cleared': bool, 'message': text or None}"""
    t = (typed or '').strip()
    if t == '':
        return {'key': None, 'cleared': True, 'message': None}
    low = t.lower()
    rows = rows or []
    # the name as shown (with a person's title: what the cell showed, typed back) or the name alone
    for test in (lambda r: lookup_name(r, display).lower() == low or _text(r.get(display)).lower() == low,):
        hits = [r for r in rows if test(r)]
        if len(hits) == 1:
            return {'key': _text(hits[0].get(key)), 'cleared': False, 'message': None}
    for r in rows:
        if _text(r.get(key)) == t:
            return {'key': t, 'cleared': False, 'message': None}
    hits = []
    for test in (lambda n: n.lower().startswith(low), lambda n: low in n.lower()):
        hits = [r for r in rows if test(lookup_name(r, display))]
        if len(hits) == 1:
            return {'key': _text(hits[0].get(key)), 'cleared': False, 'message': None}
        if len(hits) > 1:
            break
    if not hits:
        return {'key': None, 'cleared': False, 'message': 'No %s matches "%s".' % (entity, t)}
    names = ', '.join(lookup_name(r, display) for r in hits[:5]) + (', ...' if len(hits) > 5 else '')
    return {'key': None, 'cleared': False, 'message': '"%s" matches %s: type more of the name.' % (t, names)}


LIST_DEFAULT_MAX_ROWS = 50
LIST_MOST_MAX_ROWS = 1000


def max_rows_value(typed, before):
    """the List's Max rows field (author, 2026-12-08: "enable paging, exposes a field called max rows"): a number of rows
    a page (at most 1000); empty or 0: every row on one page; anything else: the value before it"""
    t = (typed or '').strip()
    if t == '':
        return 0
    if not t.isdigit():
        return before
    return min(int(t), LIST_MOST_MAX_ROWS)


def list_page(total, max_rows, page):
    """a List's page (author, 2026-12-08: "We should be able to page longer lists of data within a list"): the page
    shown (kept within the pages there are), the first row's index, how many rows, the label under the List, and which
    of First / Previous / Next / Last apply"""
    if max_rows <= 0 or total <= max_rows:
        pages, page, offset, count = 1, 0, 0, total
    else:
        pages = (total + max_rows - 1) // max_rows
        page = max(0, min(page, pages - 1))
        offset = page * max_rows
        count = min(max_rows, total - offset)
    if total == 0:
        label = 'No rows'
    elif pages == 1:
        label = '1 row' if total == 1 else '%d rows' % total
    else:
        label = 'Rows %d-%d of %d' % (offset + 1, offset + count, total)
    return {'page': page, 'pages': pages, 'offset': offset, 'count': count, 'label': label,
            'first': page > 0, 'previous': page > 0, 'next': page < pages - 1, 'last': page < pages - 1}


def page_of_row(row, max_rows):
    """the page a record's row is on (the record navigator goes to a record on another page)"""
    return row // max_rows if max_rows > 0 and row >= 0 else 0


def cascade_deletes(page, records_by_entity, record, key_names):
    """a page's Delete (author, 2026-12-08: "it should cascade delete the related rows as well"): the driver's record
    and, first, the rows of the parts that follow it as children - an order's lines, and their own children in turn -
    as one list of deletes, the deepest first, for the page's one transaction. A part that follows as a parent (an
    order's customer) or the same record (a footer) is not deleted. records_by_entity: each entity's records as the page
    has them; key_names: entity -> its key's names."""
    parts = page.get('parts', [])
    ops = []

    def delete(index, entity, row):
        for child_index, part in enumerate(parts):
            follows = part.get('follows')
            if child_index == index or not isinstance(follows, dict) or follows.get('part') != index:
                continue
            if follows.get('how') != 'children':
                continue
            for child in page_link_records(records_by_entity.get(part['entity'], []), row, 'children',
                                           follows.get('fks', []), follows.get('parentKeys', [])):
                delete(child_index, part['entity'], child)
        ops.append({'entity': entity, 'op': 'delete', 'key': {k: row.get(k) for k in key_names[entity]}})

    if parts and record:
        delete(0, parts[0]['entity'], record)
    return ops


def _through(db, entity, t, record):
    """many to many: the entity's rows joined to record through the join table"""
    on = ' AND '.join(f'j.{q(f)} = e.{q(k)}' for f, k in zip(t['toFks'], t['toKeys']))
    where = ' AND '.join(f'j.{q(f)} = ?' for f in t['fromFks'])
    return _rows(db, f'SELECT e.* FROM {q(entity)} e JOIN {q(t["table"])} j ON {on} WHERE {where}',
                 [record[k] for k in t['fromKeys']])


def resolve_link(db, link, record, receiver):
    """The other page's driver records when the link is followed from record (the current record of fromPart)."""
    if link['how'] == 'same':
        return [record]                                 # the same entity: the same row
    if link['how'] == 'through':
        return _through(db, receiver, link['through'], record)
    if link['how'] == 'children':
        where = ' AND '.join(f'{q(c)} = ?' for c in link['fks'])
        return _rows(db, f'SELECT * FROM {q(receiver)} WHERE {where}', [record[k] for k in link['parentKeys']])
    where = ' AND '.join(f'{q(c)} = ?' for c in link['parentKeys'])
    return _rows(db, f'SELECT * FROM {q(receiver)} WHERE {where}', [record[k] for k in link['fks']])


def drop(model, page, entity, display):
    """What the designer does on a drop: the part added with the proposed link (or none)."""
    links = proposed_links(model, page['parts'], entity)
    if display != 'detail':        # the same record in another layout is a Detail; a List of one record is not offered
        links = [l for l in links if not (l['how'] == 'same' and page['parts'][l['part']]['display'] == 'detail')]
    else:                          # another section of a record already on the page, wherever it is (author, 2026-12-08:
        # "two or more sections of the same entity ... do not need to be consecutive"): that record, not a link to it
        same = [l for l in links if l['how'] == 'same' and page['parts'][l['part']]['display'] == 'detail']
        links = same[:1] + [l for l in links if l not in same[:1]]
    follows = None
    if page['parts'] and links:
        l = links[0]
        follows = {k: l[k] for k in ('part', 'name', 'how', 'cardinality', 'relationship', 'fks', 'parentKeys', 'through')}
    page['parts'].append({'entity': entity, 'display': display, 'follows': follows})
    return links


# ------------------------------------------------------------------------------------------------- the page flow

CARD_NOTATION = {'oneToMany': '1 : n', 'manyToOne': 'n : 1', 'oneToOne': '1 : 1', 'manyToMany': 'n : n'}
DISPLAY_NAMES = {'detail': 'Detail', 'list': 'List', 'tiles': 'Tiles', 'listDetail': 'List with detail', 'map': 'Map'}


CARD_W, CARD_H, CANVAS_MARGIN, CARD_STEP_X, CARD_STEP_Y = 220, 72, 24, 260, 112
PAGE_CARD_W, PAGE_CARD_HEAD, PAGE_CARD_ROW, PAGE_CARD_FOOT = 260, 46, 22, 16
PAGE_STEP_X, PAGE_GAP_Y = 340, 56
CANVAS_GRID = 20                     # the canvas's dots; a card's x and y lie on them


def _number(value):
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) else None


def _depth(parts, index):
    """How many parts down the follows chain a part is (the driver: 0); a chain that loops stops."""
    depth, seen = 0, set()
    while 0 <= index < len(parts) and index not in seen:
        seen.add(index)
        follows = parts[index].get('follows')
        if not isinstance(follows, dict) or not isinstance(follows.get('part'), int) or follows['part'] >= index:
            break
        index = follows['part']
        depth += 1
    return depth


def canvas_place(page, index):
    """The part's card: its own x, y, else placed for it."""
    part = page['parts'][index]
    x, y = _number(part.get('x')), _number(part.get('y'))
    if x is None or y is None:
        x = CANVAS_MARGIN + _depth(page['parts'], index) * CARD_STEP_X
        y = CANVAS_MARGIN + index * CARD_STEP_Y
    return (x, y, CARD_W, CARD_H)


def page_card_height(page):
    """A page's card: its title and how it is opened (the head), a row per part and per text block, room for its
    circle (the foot)."""
    return PAGE_CARD_HEAD + PAGE_CARD_ROW * len(page_rows(page)) + PAGE_CARD_FOOT


def on_grid(value):
    """The nearest grid line (a card dropped or placed lines up on the canvas's dots)."""
    v = max(0, int(value + CANVAS_GRID / 2))
    return v - v % CANVAS_GRID


def _placed_rects(pages, but=None):
    rects = []
    for i, p in enumerate(pages['pages']):
        x, y = _number(p.get('x')), _number(p.get('y'))
        if i != but and x is not None and y is not None:
            rects.append((x, y, PAGE_CARD_W, page_card_height(p)))
    return rects


def _overlaps(a, b, gap):
    return (a[0] < b[0] + b[2] + gap and b[0] < a[0] + a[2] + gap and
            a[1] < b[1] + b[3] + gap and b[1] < a[1] + a[3] + gap)


def free_place(pages, height, canvas_h, but=None):
    """Where a new card of this height goes (author, 2026-12-06: "start adding tiles to the top left and then down and
    right"): the first column's first free place from the top, a card's gap clear of every card placed; when the column
    is full (the card would pass the canvas's visible height), the next column to the right. On the grid."""
    rects = _placed_rects(pages, but)
    gap = CANVAS_GRID
    column = 0
    while True:
        x = on_grid(CANVAS_MARGIN + column * PAGE_STEP_X)
        y = on_grid(CANVAS_MARGIN)
        while True:
            card = (x, y, PAGE_CARD_W, height)
            blocking = [r for r in rects if _overlaps(card, r, gap)]
            if not blocking:
                break
            y = on_grid(max(r[1] + r[3] for r in blocking) + gap + CANVAS_GRID / 2)
        if y + height <= canvas_h - CANVAS_MARGIN or y == on_grid(CANVAS_MARGIN) or column >= 50:
            return (x, y)
        column += 1


def place_unplaced(pages, canvas_h):
    """Every page with no place yet gets its free place, in order, so adding or removing a page moves no other card.
    The number placed."""
    placed = 0
    for i, p in enumerate(pages['pages']):
        if _number(p.get('x')) is None or _number(p.get('y')) is None:
            p['x'], p['y'] = free_place(pages, page_card_height(p), canvas_h, but=i)
            placed += 1
    return placed


def page_place(pages, index):
    """A page's card on the canvas (author, 2026-12-06: "the items in the canvas are the pages"): its own x, y; a page
    not placed yet (place_unplaced places it before the canvas draws) at the first free place."""
    page = pages['pages'][index]
    h = page_card_height(page)
    x, y = _number(page.get('x')), _number(page.get('y'))
    if x is None or y is None:
        x, y = free_place(pages, h, 10 ** 6, but=index)
    return (x, y, PAGE_CARD_W, h)


def part_row_rect(card, k):
    """Part k's row in a page's card."""
    x, y, w, _ = card
    return (x + 8, y + PAGE_CARD_HEAD + PAGE_CARD_ROW * k, w - 16, PAGE_CARD_ROW)


def row_hit(card, page, x, y):
    """The row under the point in the page's card: ('part', i), ('text', t) or None (the head, the foot, outside)."""
    rows = page_rows(page)
    for k in range(len(rows)):
        rx, ry, rw, rh = part_row_rect(card, k)
        if rx <= x <= rx + rw and ry <= y < ry + rh:
            return rows[k]
    return None


def part_row_hit(card, page, x, y):
    """The part whose row is under the point in the page's card; -1: none (a text block, the head, the foot)."""
    hit = row_hit(card, page, x, y)
    return hit[1] if hit and hit[0] == 'part' else -1


def text_row_hit(card, page, x, y):
    """The text block whose row is under the point; -1: none."""
    hit = row_hit(card, page, x, y)
    return hit[1] if hit and hit[0] == 'text' else -1


def page_handle(card):
    """The small circle at the foot of a page's card that a link to the next page is drawn from: (x, y, w, h)."""
    x, y, w, h = card
    return (x + w / 2 - 6, y + h - 6, 12, 12)


def opened_from(pages, title):
    """The links that open the page titled title: [ (source page index, link index) ], in page order."""
    found = []
    for i, page in enumerate(pages.get('pages', [])):
        for j, link in enumerate(page.get('links') or []):
            if link.get('page') == title and page.get('title') != title:
                found.append((i, j))
    return found


def page_role(pages, index):
    """'start': no page opens it - its driver gets the search, the filter and the navigator in the generated app;
    'opened': another page opens it (a page transition), its driver showing the record(s) passed (author, 2026-12-06)."""
    return 'opened' if opened_from(pages, pages['pages'][index]['title']) else 'start'


def next_page_offer(model, source, entity, title):
    """How a new page titled title, entity its primary entity, could be opened from the page source: the model's
    relationships from source's parts to entity, the proposed one first (page_associations)."""
    return page_associations(model, source, {'title': title, 'parts': [{'entity': entity}]})


def set_opened_from(pages, title, source, link):
    """The page titled title is opened from the page titled source along link (an association from next_page_offer
    or page_associations); source None: a start page. The designer keeps one way into a page: other links to it go."""
    for page in pages.get('pages', []):
        page['links'] = [l for l in (page.get('links') or []) if l.get('page') != title]
    if source is None or link is None:
        return
    for page in pages['pages']:
        if page['title'] == source:
            chosen = dict(link)
            chosen['page'] = title
            page['links'].append(chosen)


# The links in the generated app (PD-1, author 2026-12-10: Invoice -> its Order Details -> the Product page "does not
# have a link available to make the navigation"): the card of the part a link starts from gets an Open <Page> button;
# it opens the other page on the records the link gives for that part's current record (open_link), and that page gets
# Back, which returns to the page and the record it was opened from. The navigation bar lists the start pages; a page
# opened from another only when it is marked to stay ("inNavigation"). The first page is always there, so a project whose
# pages all open each other still has a way in.
LINK_HOWS = ('parent', 'children', 'same', 'through')
LINK_TAG_BASE = 65000                                   # App Shell.incl: _shellLinkBase + page * 10 + n


def in_navigation(pages, index):
    """Is page index's button in the app's navigation bar?"""
    page = pages['pages'][index]
    if page_role(pages, index) == 'start' or page.get('inNavigation') is True:
        return True
    if index == 0:
        return not any(page_role(pages, i) == 'start' or p.get('inNavigation') is True
                       for i, p in enumerate(pages['pages']))
    return False


def app_page_order(pages):
    """The Pages.json indices in the app's page order: the navigation bar's pages first, then the linked-only ones."""
    n = range(len(pages.get('pages', [])))
    return [i for i in n if in_navigation(pages, i)] + [i for i in n if not in_navigation(pages, i)]


def app_links(pages):
    """Per app page (in app_page_order): [ { tag, fromPart, page (the target's app page number), title, how, fks,
    parentKeys, through } ] - the Open <Page> buttons the generated app makes, at most ten a page. Every kind of link
    the designer offers is made (a link through a join table too: author, 2026-12-11, "generically, the links in a app
    should work"); through is None but for a link through a join table."""
    order = app_page_order(pages)
    number = {pages['pages'][i]['title']: k for k, i in enumerate(order)}
    out = []
    for k, i in enumerate(order):
        found = []
        for link in pages['pages'][i].get('links') or []:
            if link.get('how') not in LINK_HOWS or link.get('page') not in number:
                continue
            if link['how'] == 'through' and not isinstance(link.get('through'), dict):
                continue                                # a link through a join table names its table and keys
            if len(found) == 10:
                break
            found.append({'tag': LINK_TAG_BASE + k * 10 + len(found), 'fromPart': link.get('fromPart', 0),
                          'page': number[link['page']], 'title': link['page'], 'how': link['how'],
                          'fks': list(link.get('fks') or []), 'parentKeys': list(link.get('parentKeys') or []),
                          'through': link.get('through') if link['how'] == 'through' else None})
        out.append(found)
    return out


def open_link(trail, page, keys, current_link, link, records, current, part=0, row=-1, join_records=None):
    """The Open <Page> button: the page on screen (page, its driver's keys, the link that opened it, the part the link
    starts from and the record row chosen in it - PD-1b: Back chooses it again) goes on the trail for Back; the other
    page shows the records the link gives for the part's current record. current None (no row chosen): nothing opens -
    (None, message)."""
    if not current:
        return None, 'Choose a row first: the page opens on it.'
    empty = empty_key_message(link, current)
    if empty:
        return None, empty
    trail.append({'page': page, 'keys': keys, 'link': current_link, 'part': part, 'row': row if part > 0 else -1})
    return page_link_records(records, current, link['how'], link['fks'], link['parentKeys'], link.get('through'), join_records), None


def empty_key_message(link, current, self_link=None):
    """A link to the parent's page from a record whose foreign key is empty: nothing opens, and the message says why.
    A self-relationship (an employee's manager): the record is at the top - author, 2026-12-11: "When a Person
    (Employee) has no manager, he is the Leader (CEO) maybe". self_link: the link joins an entity to itself (None: the
    link's own "self", which the generator writes). None when the link opens."""
    if link.get('how') != 'parent' or not current:
        return None
    empty = [fk for fk in link.get('fks') or [] if current.get(fk) in (None, '')]
    if not empty:
        return None
    if self_link is None:
        self_link = bool(link.get('self'))
    if self_link:
        return f'No {link["page"]}: its {empty[0]} is empty - it is at the top (the leader).'
    return f'No {link["page"]}: its {empty[0]} is empty.'


ROW_LINK_TAG_BASE = 2000000                             # App Shell.incl: _shellRowLinkBase
ROW_LINK_ROWS = 10000                                   # _shellRowLinkRows


def row_link_column(link, part):
    """PD-1b (author, 2026-12-11: "a small button next to the product name"): the link's column in part's List - its one
    foreign key - when the link starts from that part and opens the parent's page through one key; else None."""
    if not isinstance(link, dict):
        return None
    from_part = link.get('fromPart', 0)
    if not isinstance(from_part, int) or isinstance(from_part, bool):
        from_part = 0
    fks = link.get('fks')
    if from_part != part or link.get('how') != 'parent' or not isinstance(fks, list) or len(fks) != 1 or not isinstance(fks[0], str):
        return None
    return fks[0]


def part_row_links(page, index):
    """The part's row link columns, in the page's link order, each key once (XIB Generator.incl puts "link<Fk>" right
    after the key's column, at the end when the part does not show the key)."""
    out = []
    for link in page.get('links') or [] if isinstance(page.get('links'), list) else []:
        column = row_link_column(link, index)
        if column and column not in out:
            out.append(column)
    return out


def row_link_tag(link_tag, row):
    """A row's link button's tag, set as the row is drawn: the link's and the table row's (the app's DoDialog is
    given no sender)."""
    return ROW_LINK_TAG_BASE + (link_tag - LINK_TAG_BASE) * ROW_LINK_ROWS + row


def row_link_decode(tag):
    """(link tag, table row) of a row's link button; (0, -1) for any other tag."""
    if tag < ROW_LINK_TAG_BASE or tag >= ROW_LINK_TAG_BASE + 1000 * ROW_LINK_ROWS:
        return 0, -1
    return LINK_TAG_BASE + (tag - ROW_LINK_TAG_BASE) // ROW_LINK_ROWS, (tag - ROW_LINK_TAG_BASE) % ROW_LINK_ROWS


def back_from_cache(records, driver, part_entities):
    """PD-1b (author, 2026-12-11: "when going back, the system should not re-query the API, because the content is
    already there"): Back shows the page from the records read when its driver's entity and every part's have them."""
    return driver in records and all(e in records for e in part_entities)


def trail_back(trail):
    """Back: the page, the record and the link it was shown with (None: no Back - a page from the navigation bar)."""
    return trail.pop() if trail else None


def _anchors(r):
    x, y, w, h = r
    return [(x + w * f, y) for f in (0.5, 0.25, 0.75)] + [(x + w * f, y + h) for f in (0.5, 0.25, 0.75)] + \
        [(x, y + h / 2), (x + w, y + h / 2)]


def smart_anchors(a, b):
    """The anchor pair, one on each card, that is closest: ((sx, sy), (tx, ty)); the first found wins a tie (the
    middles come first, so cards in line meet in the middle)."""
    best, pair = None, None
    for s in _anchors(a):
        for t in _anchors(b):
            d = (s[0] - t[0]) ** 2 + (s[1] - t[1]) ** 2
            if best is None or d < best:
                best, pair = d, (s, t)
    return pair


def canvas_hit(rects, x, y):
    """The index of the card under the point, the last drawn first (it is on top); -1: none."""
    for i in range(len(rects) - 1, -1, -1):
        rx, ry, rw, rh = rects[i]
        if rx <= x <= rx + rw and ry <= y <= ry + rh:
            return i
    return -1


def relate(model, page, source, target):
    """A connector drawn from part source to part target: (follows, None) - the model's link from source, the
    proposed one first - or (None, why not)."""
    parts = page['parts']
    if source == target:
        return None, 'a part cannot follow itself'
    if target < source:
        return None, f'{parts[target]["entity"]} comes before {parts[source]["entity"]} on the page: a part follows one above it'
    for link in proposed_links(model, parts[:target], parts[target]['entity']):
        if link['part'] == source:
            return {k: link[k] for k in ('part', 'name', 'how', 'cardinality', 'relationship', 'fks', 'parentKeys', 'through')}, None
    return None, f'{parts[source]["entity"]} and {parts[target]["entity"]} are not related in the model'


def _esc(t):
    return (str(t).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;'))


def page_flow_svg(pages):
    """The page flow diagram (author, 2026-11-27: "Show Page Flow Diagram"): each page a card - its title, then its
    parts (entity, display, what each follows); an arrow for each link between pages, from the part it starts at to
    the page it opens, labelled with the association's name and cardinality. Pages in columns by how far they are
    from the first page along the links; pages no link reaches in the last column. Light and dark (the viewer's)."""
    plist = pages.get('pages', [])
    index = {pg['title']: i for i, pg in enumerate(plist)}
    level = {}
    if plist:
        queue = [0]
        level[0] = 0
        while queue:
            i = queue.pop(0)
            for link in plist[i].get('links', []):
                j = index.get(link['page'])
                if j is not None and j not in level:
                    level[j] = level[i] + 1
                    queue.append(j)
        last = max(level.values()) + 1 if level else 0
        for i in range(len(plist)):
            level.setdefault(i, last)                     # no link reaches it: the last column
    W, HEAD, ROW, PAD, GAPX, GAPY, M = 250, 32, 20, 10, 190, 36, 40
    boxes, col_y = {}, {}
    for i, pg in enumerate(plist):
        col = level[i]
        h = HEAD + ROW * max(1, len(pg.get('parts', []))) + PAD
        x = M + col * (W + GAPX)
        y = col_y.get(col, M + 30)
        boxes[i] = (x, y, W, h)
        col_y[col] = y + h + GAPY
    # the arrows: forward ones (to a later column) from the part's row to the page's left edge, the ends spread out;
    # the others in lanes under the cards, one lane each, up into the page's bottom edge
    flows = []
    for i, pg in enumerate(plist):
        for link in pg.get('links', []):
            j = index.get(link['page'])
            if j is not None:
                flows.append((i, j, link))
    incoming = {}
    for i, j, link in flows:
        if boxes[j][0] > boxes[i][0]:
            incoming.setdefault(j, []).append(id(link))
    back = [(i, j, link) for i, j, link in flows if boxes[j][0] <= boxes[i][0]]
    cards_bottom = max((b[1] + b[3] for b in boxes.values()), default=M)
    LANE0, LANE = cards_bottom + 46, 34
    width = max((b[0] + b[2] for b in boxes.values()), default=M) + M
    height = (LANE0 + LANE * len(back) if back else cards_bottom) + M + 30
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
           f'font-family="-apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif">',
           '<style>'
           '.bg{fill:#f5f6f8}.card{fill:#fff;stroke:rgba(0,0,0,.12)}.head{fill:#113;}.title{fill:#fff;font-weight:600;font-size:14px}'
           '.part{fill:#333;font-size:12px}.note{fill:#777;font-size:11px}.link{fill:none;stroke:#2f6fde;stroke-width:1.6}'
           '.label,.card-n{paint-order:stroke;stroke:#f5f6f8;stroke-width:5px;stroke-linejoin:round}'
           '.label{fill:#2f6fde;font-size:11px;font-weight:600}.card-n{fill:#555;font-size:11px}.heading{fill:#222;font-size:16px;font-weight:600}'
           '@media (prefers-color-scheme: dark){.bg{fill:#1e1f22}.card{fill:#2b2c30;stroke:rgba(255,255,255,.12)}.head{fill:#0b1a3a}'
           '.part{fill:#ddd}.note{fill:#999}.link{stroke:#6aa0ff}.label{fill:#6aa0ff}.card-n{fill:#aaa}.heading{fill:#eee}'
           '.label,.card-n{stroke:#1e1f22}#arrow path{fill:#6aa0ff}}'
           '</style>',
           '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
           '<path d="M0,0 L10,5 L0,10 z" fill="#2f6fde"/></marker></defs>',
           f'<rect class="bg" x="0" y="0" width="{width}" height="{height}"/>',
           f'<text class="heading" x="{M}" y="{M}">Page flow</text>']
    paths = []
    lane = 0
    for i, j, link in flows:
        sx, sy, sw, sh = boxes[i]
        tx, ty, tw, th = boxes[j]
        y1 = sy + HEAD + ROW * link.get('fromPart', 0) + 10
        if tx > sx:                                       # forward
            ends = incoming[j]
            k = ends.index(id(link))
            y2 = ty + 12 + k * (min(18, (th - 20) / max(1, len(ends))))
            x1, x2 = sx + sw, tx
            mid = (x1 + x2) / 2
            d = f'M{x1},{y1} C{mid},{y1} {mid},{y2} {x2},{y2}'
            lx, ly = mid, min(y1, y2) + abs(y2 - y1) / 2 - 8
        else:                                             # back, or the same column: a lane under the cards
            ly_lane = LANE0 + LANE * lane
            lane += 1
            x1 = sx + sw * 0.75
            x2 = tx + tw * 0.25 + (8 * lane if tx == sx else 0)
            r = 8
            down = sy + sh
            d = (f'M{x1},{down} V{ly_lane - r} Q{x1},{ly_lane} {x1 - r},{ly_lane} H{x2 + r} '
                 f'Q{x2},{ly_lane} {x2},{ly_lane - r} V{ty + th}')
            lx, ly = (x1 + x2) / 2, ly_lane - 6
        paths.append(f'<g class="flow" data-from="{_esc(plist[i]["title"])}" data-to="{_esc(link["page"])}">'
                     f'<path class="link" d="{d}" marker-end="url(#arrow)"/>'
                     f'<text class="label" x="{lx}" y="{ly}" text-anchor="middle">{_esc(link.get("name", ""))}'
                     f'<tspan class="card-n" dx="6">{CARD_NOTATION.get(link.get("cardinality"), "")}</tspan></text></g>')
    for i, pg in enumerate(plist):
        x, y, w, h = boxes[i]
        out.append(f'<g class="page" data-page="{_esc(pg["title"])}">')
        out.append(f'<rect class="card" x="{x}" y="{y}" width="{w}" height="{h}" rx="10"/>')
        out.append(f'<path class="head" d="M{x},{y + HEAD} v-{HEAD - 10} a10,10 0 0 1 10,-10 h{w - 20} a10,10 0 0 1 10,10 v{HEAD - 10} z"/>')
        out.append(f'<text class="title" x="{x + 12}" y="{y + 21}">{_esc(pg["title"])}</text>')
        for k, part in enumerate(pg.get('parts', [])):
            ty = y + HEAD + ROW * k + 15
            f = part.get('follows')
            note = 'driver' if k == 0 else (f'{CARD_NOTATION.get(f.get("cardinality"), "")} from {pg["parts"][f["part"]]["entity"]}'
                                             if f else 'not linked')
            out.append(f'<text class="part" x="{x + 12}" y="{ty}">{_esc(part["entity"])} '
                       f'<tspan class="note">{_esc(DISPLAY_NAMES.get(part["display"], part["display"]))} · {_esc(note)}</tspan></text>')
        out.append('</g>')
    out.extend(paths)                                     # the arrows over the cards' edges, their labels readable
    out.append(f'<text class="note" x="{M}" y="{height - 16}">1 : n one to many · n : 1 many to one · 1 : 1 one to one · '
               f'n : n many to many (through a join table)</text>')
    out.append('</svg>')
    return '\n'.join(out)


# ------------------------------------------------------------------------------------------------------------ tests

def northwind_db():
    path = os.path.join(tempfile.mkdtemp(), 'northwind.sqlite')
    db = sqlite3.connect(path)
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fixtures', 'northwind.sql'), encoding='utf-8') as f:
        db.executescript(f.read())
    db.commit()
    db.close()
    return path


def run_tests():
    failed = 0

    def check(what, ok, detail=''):
        nonlocal failed
        print(('PASS  ' if ok else 'FAIL  ') + what + ('' if ok else f'   [{detail}]'))
        if not ok:
            failed += 1

    path = northwind_db()
    model = read_model(path)
    db = sqlite3.connect(path)

    # the default pages: one per table, List with detail - the Lite edition's, and the designer's start
    pages = default_pages(model)
    check('default pages: one per table (13), List with detail', len(pages['pages']) == 13
          and all(p['parts'][0]['display'] == 'listDetail' for p in pages['pages']), len(pages['pages']))
    check('default pages pass the check', check_pages(model, pages) == [], check_pages(model, pages))

    # the invoice page, as the designer builds it from drops
    page = {'title': 'Order Entry', 'icon': 'doc.text', 'parts': []}
    links = drop(model, page, 'Orders', 'detail')
    check('Orders dropped on an empty page: the driver, no link', page['parts'][0]['follows'] is None and links == [])
    links = drop(model, page, 'Customers', 'detail')
    f = page['parts'][1]['follows']
    check('Customers on Orders: the parent of the order (Orders.CustomerID)', f and f['part'] == 0 and f['how'] == 'parent'
          and f['fks'] == ['CustomerID'] and len(links) == 1, f)
    drop(model, page, 'Order Details', 'list')
    f = page['parts'][2]['follows']
    check('Order Details on Orders: the order\'s lines', f and f['part'] == 0 and f['how'] == 'children'
          and f['fks'] == ['OrderID'], f)
    links = drop(model, page, 'Products', 'detail')
    f = page['parts'][3]['follows']
    check('Products on that page: the product of the line chosen (direct, proposed first)',
          f and f['part'] == 2 and f['how'] == 'parent' and f['fks'] == ['ProductID'] and f['cardinality'] == 'manyToOne', links)
    check('... and, offered after it, the order\'s products through Order Details (many to many)',
          [(l['part'], l['how'], l['cardinality']) for l in links] == [(2, 'parent', 'manyToOne'), (0, 'through', 'manyToMany')], links)
    drop(model, page, 'Employees', 'detail')
    f = page['parts'][4]['follows']
    check('Employees on that page: the employee who took the order', f and f['part'] == 0 and f['how'] == 'parent'
          and f['fks'] == ['EmployeeID'], f)
    drop(model, page, 'Shippers', 'detail')
    f = page['parts'][5]['follows']
    check('Shippers: through Orders.ShipVia (a key whose name is not the parent\'s)', f and f['part'] == 0
          and f['how'] == 'parent' and f['fks'] == ['ShipVia'] and f['parentKeys'] == ['ShipperID'], f)
    links = drop(model, page, 'Region', 'list')
    check('Region on that page: no link (nothing relates it)', page['parts'][6]['follows'] is None and links == [])
    check('the invoice page passes the check', check_pages(model, {'pages': [page]}) == [],
          check_pages(model, {'pages': [page]}))

    # the page at run time: order 10248
    order = _rows(db, 'SELECT * FROM "Orders" WHERE "OrderID" = 10248', ())[0]
    shown = resolve_page(db, model, page, order)
    check('10248: its customer is Vins et alcools Chevalier', shown[1]['records'][0]['CompanyName'] == 'Vins et alcools Chevalier')
    check('10248: three lines', len(shown[2]['records']) == 3, len(shown[2]['records']))
    check('10248: the first line\'s product is Queso Cabrales', shown[3]['records'][0]['ProductName'] == 'Queso Cabrales',
          shown[3]['records'])
    check('10248: taken by Buchanan, shipped by Federal Shipping', shown[4]['records'][0]['LastName'] == 'Buchanan'
          and shown[5]['records'][0]['CompanyName'] == 'Federal Shipping')
    order = _rows(db, 'SELECT * FROM "Orders" WHERE "OrderID" = 10249', ())[0]
    shown = resolve_page(db, model, page, order)
    check('10249: a line whose product is missing shows no product (not an error)', shown[3]['records'] == []
          and len(shown[2]['records']) == 2)

    # the generated app picks the same records in memory, from every record of each part's entity (Page Links.incl)
    for number in (10248, 10249):
        order = _rows(db, f'SELECT * FROM "Orders" WHERE "OrderID" = {number}', ())[0]
        shown = resolve_page(db, model, page, order)
        current, same = [order], True
        for i, part in enumerate(page['parts'][1:], 1):
            f = part['follows'] or {'part': 0, 'how': 'all', 'fks': [], 'parentKeys': []}   # not linked: every record
            if f['how'] == 'through':
                continue
            picked = page_link_records(_rows(db, f'SELECT * FROM {q(part["entity"])}', ()), current[f['part']],
                                       f['how'], f['fks'], f['parentKeys'])
            same = same and picked == shown[i]['records']
            current.append(picked[0] if picked else None)
        check(f'{number}: the parts picked in memory are the ones the database gives', same)
    check('page_link_records: no current record, no records', page_link_records([{'a': 1}], None, 'children', ['a'], ['a']) == [])
    check('page_link_records: a key as a number matches the same key as text',
          page_link_records([{'OrderID': '10248'}, {'OrderID': 10249}], {'OrderID': 10248}, 'children', ['OrderID'], ['OrderID'])
          == [{'OrderID': '10248'}])
    via = {'table': 'Order Details', 'fromFks': ['OrderID'], 'fromKeys': ['OrderID'], 'toFks': ['ProductID'], 'toKeys': ['ProductID']}
    all_products = _rows(db, 'SELECT * FROM "Products"', ())
    all_lines = _rows(db, 'SELECT * FROM "Order Details"', ())
    order_10248 = _rows(db, 'SELECT * FROM "Orders" WHERE "OrderID" = 10248', ())[0]
    picked = page_link_records(all_products, order_10248, 'through', [], [], via, all_lines)
    check('page_link_records: through a join table - order 10248\'s products, as SQL joins them, in the products\' order',
          [r['ProductID'] for r in picked] == sorted(r['ProductID'] for r in _through(db, 'Products', via, order_10248)) and picked, picked)
    nav_page = {'parts': [{'entity': 'Orders', 'display': 'detail', 'follows': None},
                          {'entity': 'Products', 'display': 'detail', 'follows': {'part': 0, 'how': 'through', 'through': via}},
                          {'entity': 'Products', 'display': 'list', 'follows': {'part': 0, 'how': 'through', 'through': via}},
                          {'entity': 'Customers', 'display': 'detail', 'follows': {'part': 0, 'how': 'parent'}},
                          {'entity': 'Order Details', 'display': 'detail', 'follows': {'part': 0, 'how': 'children'}},
                          {'entity': 'Orders', 'display': 'detail', 'follows': {'part': 0, 'how': 'same'}}]}
    check('the record navigator: the driver; a Detail of a set (through, children); not a List, a parent or the same record',
          [part_navigates(nav_page, i) for i in range(7)] == [True, True, False, False, True, False, False])
    check('page_link_records: through, without the join table\'s records or its keys: none',
          page_link_records(all_products, order_10248, 'through', [], [], via, None) == []
          and page_link_records(all_products, order_10248, 'through', [], [], {}, all_lines) == [])

    # other pages
    page2 = {'title': 'Customer Orders', 'icon': None, 'parts': []}
    drop(model, page2, 'Customers', 'detail')
    drop(model, page2, 'Orders', 'listDetail')
    drop(model, page2, 'Order Details', 'list')
    f1, f2 = page2['parts'][1]['follows'], page2['parts'][2]['follows']
    check('Customers then Orders: the customer\'s orders', f1['how'] == 'children' and f1['part'] == 0, f1)
    check('then Order Details: the lines of the order chosen in that list', f2['how'] == 'children' and f2['part'] == 1, f2)
    shown = resolve_page(db, model, page2, _rows(db, 'SELECT * FROM "Customers" WHERE "CustomerID" = \'VINET\'', ())[0])
    check('VINET: one order, 10248, and its three lines', [r['OrderID'] for r in shown[1]['records']] == [10248]
          and len(shown[2]['records']) == 3)

    page3 = {'title': 'Orders', 'icon': None, 'parts': []}
    drop(model, page3, 'Orders', 'list')
    links = drop(model, page3, 'Orders', 'detail')
    f = page3['parts'][1]['follows']
    check('Orders (Detail) on Orders (List): the row chosen', f and f['how'] == 'same' and f['part'] == 0, f)

    page4 = {'title': 'Territories', 'icon': None, 'parts': []}
    drop(model, page4, 'Region', 'detail')
    drop(model, page4, 'Territories', 'list')
    links = drop(model, page4, 'Employees', 'list')
    check('Region, Territories: the region\'s territories', page4['parts'][1]['follows']['how'] == 'children')
    f = page4['parts'][2]['follows']
    check('Employees there: the territory\'s employees, through EmployeeTerritories (many to many)',
          f and f['how'] == 'through' and f['part'] == 1 and f['cardinality'] == 'manyToMany'
          and f['through']['table'] == 'EmployeeTerritories', f)
    shown = resolve_page(db, model, page4, _rows(db, 'SELECT * FROM "Region" WHERE "RegionID" = 1', ())[0])
    check('Eastern: Westboro, and its employee Buchanan', [r['TerritoryDescription'] for r in shown[1]['records']] == ['Westboro']
          and [r['LastName'] for r in shown[2]['records']] == ['Buchanan'], shown)

    page5 = {'title': 'Staff', 'icon': None, 'parts': []}
    drop(model, page5, 'Employees', 'detail')
    links = drop(model, page5, 'Employees', 'list')
    check('Employees twice (a manager and their staff): the staff, then the manager (a self-relationship)',
          [(l['how'], l['fks']) for l in links] == [('children', ['ReportsTo']), ('parent', ['ReportsTo'])]
          and page5['parts'][1]['follows']['how'] == 'children'
          and links[0]['name'] == 'Employees to Employees (whose ReportsTo it is)' and links[1]['name'] == 'Employees to Employees (ReportsTo)', links)
    staff = resolve_page(db, model, page5, _rows(db, 'SELECT * FROM "Employees" WHERE "EmployeeID" = 2', ())[0])
    check('Fuller\'s staff: the employees who report to him', sorted(r['EmployeeID'] for r in staff[1]['records'])
          == sorted(r['EmployeeID'] for r in _rows(db, 'SELECT * FROM "Employees" WHERE "ReportsTo" = 2', ())) and staff[1]['records'], staff[1])

    fuller = _rows(db, 'SELECT * FROM "Employees" WHERE "EmployeeID" = 2', ())[0]
    manager = {'page': 'Manager', 'how': 'parent', 'fks': ['ReportsTo'], 'parentKeys': ['EmployeeID']}
    reports = [r for r in _rows(db, 'SELECT * FROM "Employees"', ()) if r['ReportsTo'] == 2][0]
    check('Fuller (Vice President, Sales) has no manager: Open Manager says he is at the top, the leader, and opens nothing'
          ' (author: "When a Person (Employee) has no manager, he is the Leader (CEO) maybe")',
          fuller['ReportsTo'] is None and fuller['Title'] == 'Vice President, Sales'
          and open_link([], 0, {}, None, dict(manager, self=True), [], fuller, 0, 0)
          == (None, 'No Manager: its ReportsTo is empty - it is at the top (the leader).')
          and open_link([], 0, {}, None, manager, [], fuller, 0, 0) == (None, 'No Manager: its ReportsTo is empty.')
          and empty_key_message(manager, reports, True) is None
          and empty_key_message({'page': 'Shipper', 'how': 'parent', 'fks': ['ShipVia'], 'parentKeys': ['ShipperID']}, {'ShipVia': None}) == 'No Shipper: its ShipVia is empty.')

    # links between pages: a page dragged onto another shows the relationships between them
    customers = {'title': 'Customers', 'icon': None, 'parts': [{'entity': 'Customers', 'display': 'listDetail', 'follows': None}]}
    orders = {'title': 'Orders', 'icon': None, 'parts': [{'entity': 'Orders', 'display': 'listDetail', 'follows': None}]}
    products = {'title': 'Products', 'icon': None, 'parts': [{'entity': 'Products', 'display': 'listDetail', 'follows': None}]}
    categories = {'title': 'Categories', 'icon': None, 'parts': [{'entity': 'Categories', 'display': 'listDetail', 'follows': None}]}
    links = page_associations(model, customers, orders)
    check('Customers -> Orders: the customer\'s orders, one to many, named', len(links) == 1 and links[0]['how'] == 'children'
          and links[0]['fks'] == ['CustomerID'] and links[0]['cardinality'] == 'oneToMany'
          and links[0]['name'] == 'Customers to Orders', links)
    vinet = _rows(db, 'SELECT * FROM "Customers" WHERE "CustomerID" = \'VINET\'', ())[0]
    check('followed from VINET: order 10248', [r['OrderID'] for r in resolve_link(db, links[0], vinet, 'Orders')] == [10248])
    links = page_associations(model, orders, customers)
    check('Orders -> Customers: the order\'s customer, many to one', len(links) == 1 and links[0]['how'] == 'parent'
          and links[0]['cardinality'] == 'manyToOne', links)
    shippers = {'title': 'Shippers', 'icon': None, 'parts': [{'entity': 'Shippers', 'display': 'listDetail', 'follows': None}]}
    slinks = page_associations(model, orders, shippers)
    check('Orders -> Shippers: named with its role', slinks and slinks[0]['name'] == 'Orders to Shippers (ShipVia)', slinks)
    order = _rows(db, 'SELECT * FROM "Orders" WHERE "OrderID" = 10249', ())[0]
    check('followed from 10249: Toms Spezialitäten', [r['CompanyName'] for r in resolve_link(db, links[0], order, 'Customers')]
          == ['Toms Spezialitäten'])
    links = page_associations(model, page, customers)       # the invoice page -> Customers
    check('Order Entry -> Customers: from the order (its customer) and from its Customers part (the same record)',
          [(l['fromPart'], l['how']) for l in links] == [(0, 'parent'), (1, 'same')], links)
    links = page_associations(model, page, products)
    check('Order Entry -> Products: from the line chosen, its Products part, then the order\'s products (many to many)',
          [(l['fromPart'], l['how'], l['cardinality']) for l in links] == [(2, 'parent', 'manyToOne'), (3, 'same', 'oneToOne'),
                                                                          (0, 'through', 'manyToMany')], links)
    links = page_associations(model, products, page)
    check('Products -> Order Entry: the orders that include the product (many to many, through Order Details)',
          len(links) == 1 and links[0]['how'] == 'through' and links[0]['name'] == 'Products to Orders (through Order Details)', links)
    queso = _rows(db, 'SELECT * FROM "Products" WHERE "ProductID" = 11', ())[0]
    check('followed from Queso Cabrales: order 10248', [r['OrderID'] for r in resolve_link(db, links[0], queso, 'Orders')] == [10248])
    links = page_associations(model, categories, products)
    check('Categories -> Products: the category\'s products', len(links) == 1 and links[0]['how'] == 'children', links)
    check('Categories -> Orders: nothing in common', page_associations(model, categories, orders) == [])
    customers['links'] = [page_associations(model, customers, orders)[0]]
    page['links'] = [page_associations(model, page, products)[0]]
    allp = {'pages': [customers, orders, products, page]}
    check('pages with links pass the check', check_pages(model, allp) == [], check_pages(model, allp))
    orders['links'] = [{'page': 'Nowhere', 'fromPart': 0, 'how': 'parent', 'relationship': 'Customers'},
                       {'page': 'Orders', 'fromPart': 0, 'how': 'same', 'relationship': None},
                       {'page': 'Products', 'fromPart': 0, 'how': 'parent', 'relationship': 'Products'}]
    problems = check_pages(model, allp)
    for needle in ("no page 'Nowhere'", 'a link to its own page', 'no relationship "Products" (parent) from part 0'):
        check(f'the check reports: {needle}', any(needle in p for p in problems), problems)
    del orders['links'], customers['links'], page['links']

    # the page flow diagram
    import xml.etree.ElementTree as ET
    flow_pages = {'pages': [customers, orders, page, products]}
    customers['links'] = [page_associations(model, customers, orders)[0]]
    orders['links'] = [page_associations(model, orders, page)[0]] if page_associations(model, orders, page) else []
    page['links'] = [page_associations(model, page, customers)[0], page_associations(model, page, products)[0]]
    products['links'] = [page_associations(model, products, page)[0]]
    svg = page_flow_svg(flow_pages)
    try:
        root_el = ET.fromstring(svg)
        ok = True
    except ET.ParseError as e:
        ok, root_el = False, None
    check('page flow: well-formed SVG', ok)
    ns = '{http://www.w3.org/2000/svg}'
    groups = root_el.findall(f'{ns}g') if root_el is not None else []
    titles = [g.get('data-page') for g in groups if g.get('class') == 'page']
    flows = [(g.get('data-from'), g.get('data-to')) for g in groups if g.get('class') == 'flow']
    check('page flow: a card for each page', titles == ['Customers', 'Orders', 'Order Entry', 'Products'], titles)
    check('page flow: an arrow for each link, from page to page', sorted(flows) == sorted(
        [('Customers', 'Orders'), ('Order Entry', 'Customers'), ('Order Entry', 'Products'), ('Products', 'Order Entry')]
        + ([('Orders', 'Order Entry')] if orders['links'] else [])), flows)
    check('page flow: each arrow labelled with its name and cardinality', 'Customers to Orders' in svg and '1 : n' in svg
          and 'n : 1' in svg and 'n : n' in svg)
    check('page flow: the parts with what they follow', 'Customers <tspan class="note">Detail · n : 1 from Orders' in svg, svg[:0])
    with open(os.path.join(tempfile.gettempdir(), 'page_flow_test.svg'), 'w') as f:
        f.write(svg)
    for pg in (customers, orders, page, products):
        pg.pop('links', None)

    # the check finds what is wrong
    bad = {'pages': [{'title': 'X', 'parts': [
        {'entity': 'Orders', 'display': 'detail', 'follows': None},
        {'entity': 'Nothing', 'display': 'list', 'follows': None},
        {'entity': 'Customers', 'display': 'card', 'follows': {'part': 3, 'how': 'parent', 'relationship': 'Customers'}},
        {'entity': 'Region', 'display': 'list', 'follows': {'part': 0, 'how': 'children', 'relationship': 'Region'}}]},
        {'title': 'X', 'parts': []}]}
    problems = check_pages(model, bad)
    for needle in ("'Nothing' is not a table", "display 'card'", 'not an earlier part', 'no relationship "Region"',
                   'the title is used twice', 'no parts'):
        check(f'the check reports: {needle}', any(needle in p for p in problems), problems)

    # every relationship of every sample model links both ways
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    samples = [('Northwind', path)] + [(n, os.path.join(root, 'samples', n, f)) for n, f in
                                       (('Customs', 'customs.sqlite'), ('FlightPlanner', 'flightplanner.sqlite'),
                                        ('Telecom', 'telecom.sqlite'))]
    for name, db_path in samples:
        if not os.path.exists(db_path):
            check(f'{name}: the sample database is there', False, db_path)
            continue
        m = read_model(db_path)
        pairs = bad_pairs = 0
        for child in tables(m):
            for rel in m[child]['relationships']:
                if rel['direction'] != 'toone' or rel['resource'] == child or rel['resource'] not in m:
                    continue
                parent = rel['resource']
                pairs += 1
                down = proposed_links(m, [{'entity': parent, 'display': 'detail'}], child)
                up = proposed_links(m, [{'entity': child, 'display': 'detail'}], parent)
                if not any(l['how'] == 'children' and l['relationship'] == rel['name'] for l in down) or \
                   not any(l['how'] == 'parent' and l['fks'] == rel['fks'] for l in up):
                    bad_pairs += 1
        check(f'{name}: every relationship ({pairs}) is offered both ways', pairs > 0 and bad_pairs == 0,
              f'{bad_pairs} of {pairs}')
        check(f'{name}: the default pages pass the check', check_pages(m, default_pages(m)) == [])

    # tags: assigned, kept when chosen, checked
    pages = default_pages(model)
    got = [p['parts'][0]['tagBase'] for p in pages['pages']]
    check('default pages: each part its own tags, 10000 up in hundreds', got == list(range(10000, 10000 + 100 * len(got), 100)), got)
    t = part_tags(pages['pages'][1]['parts'][0])
    check('a part\'s tags: the Form at its base, the fields after it, the List 20000 above',
          t == {'form': 10100, 'firstField': 10101, 'list': 30100, 'scroll': 30101, 'table': 30102}, t)
    mixed = {'pages': [{'title': 'A', 'parts': [{'entity': 'Orders', 'display': 'detail', 'follows': None},
                                                 {'entity': 'Customers', 'display': 'list', 'follows': None, 'tagBase': 10000}]},
                       {'title': 'B', 'parts': [{'entity': 'Products', 'display': 'list', 'follows': None}]}]}
    n = assign_tags(mixed)
    check('assign_tags: the chosen base kept, the others the lowest free (10100, 10200)',
          n == 2 and [p.get('tagBase') for p in _parts(mixed)] == [10100, 10000, 10200], [p.get('tagBase') for p in _parts(mixed)])
    check('... and the check passes', check_pages(model, mixed) == [], check_pages(model, mixed))
    mixed['pages'][1]['parts'][0]['tagBase'] = 10000
    mixed['pages'][0]['parts'][0]['tagBase'] = 12345
    problems = check_pages(model, mixed)
    check('the check reports tags used twice', any('already' in p for p in problems), problems)
    check('the check reports tags out of range or not in hundreds', any('in hundreds' in p for p in problems), problems)
    full = {'pages': [{'title': f'P{i}', 'parts': [{'entity': 'Orders', 'display': 'list', 'follows': None}]} for i in range(101)]}
    check('101 parts: 100 get tags, the last none (all taken)', assign_tags(full) == 100 and next_tag_base(full) is None
          and 'tagBase' not in full['pages'][100]['parts'][0])

    # parts in the generated app: names, XIBs, constants (phase 3)
    entry = {'title': 'Order Entry', 'parts': [
        {'entity': 'Orders', 'display': 'list', 'follows': None, 'tagBase': 10300},
        {'entity': 'Orders', 'display': 'detail', 'follows': {'part': 0, 'how': 'same', 'relationship': None}, 'tagBase': 10400},
        {'entity': 'Order Details', 'display': 'listDetail', 'follows': {'part': 1, 'how': 'children'}, 'tagBase': 10500}]}
    check('a part\'s name: the page and the entity in PascalCase, a second one numbered',
          [part_name(entry, i) for i in range(3)] == ['OrderEntryOrders', 'OrderEntryOrders2', 'OrderEntryOrderDetails'],
          [part_name(entry, i) for i in range(3)])
    check('a name never starts with a digit, and keeps only letters and digits',
          part_name({'title': '2026 Q4: Sales & Returns', 'parts': [{'entity': 'Orders'}]}, 0) == 'Page2026Q4SalesReturnsOrders',
          part_name({'title': '2026 Q4: Sales & Returns', 'parts': [{'entity': 'Orders'}]}, 0))
    check('a part\'s XIBs: a List, a Form, both for List with detail',
          [part_nibs(entry, i) for i in range(3)] == [{'list': 'Order Entry - Orders List'}, {'form': 'Order Entry - Orders 2 Form'},
                                                    {'form': 'Order Entry - Order Details Form', 'list': 'Order Entry - Order Details List'}],
          [part_nibs(entry, i) for i in range(3)])
    check('"/" and ":" in a title are not in a file name',
          part_nibs({'title': 'In/Out: Today', 'parts': [{'entity': 'Orders', 'display': 'detail'}]}, 0) == {'form': 'In-Out- Today - Orders Form'})
    c = part_constants(model, entry, 1)
    attrs = [a['name'] for a in model['Orders']['attributes']]
    check('a Detail\'s constants: its view at the base, each attribute at its place in the model + 1',
          c[0] == ('_orderEntryOrders2View', 10400) and c[1] == ('_orderEntryOrders2_' + attrs[0], 10401)
          and c[len(attrs)] == ('_orderEntryOrders2_' + attrs[-1], 10400 + len(attrs)) and len(c) == len(attrs) + 1, c[:3])
    c = part_constants(model, entry, 1, hidden={attrs[1]})
    check('a hidden attribute keeps its place, without a constant',
          len(c) == len(attrs) and c[2] == ('_orderEntryOrders2_' + attrs[2], 10403), c[:3])
    check('a List\'s constants: 20000 above the base, then its scroll view and table',
          part_constants(model, entry, 0) == [('_orderEntryOrdersList', 30300), ('_orderEntryOrdersListScroll', 30301),
                                             ('_orderEntryOrdersListTable', 30302)])
    od = part_constants(model, entry, 2)
    check('List with detail: the Form\'s constants, then the List\'s; an attribute with a space in PascalCase',
          od[0] == ('_orderEntryOrderDetailsView', 10500) and od[-1] == ('_orderEntryOrderDetailsListTable', 30502)
          and ('_orderEntryOrderDetails_UnitPrice', 10500 + 1 + [a['name'] for a in model['Order Details']['attributes']].index('UnitPrice')) in od, od)
    # author, 2026-12-11, "Constant can't be redefined ... productSupplierId": the Product page's Supplier part and its Id
    # ran together into the Product entity's constant for SupplierId; with "_" between part and attribute they cannot
    ps = {'title': 'Product', 'parts': [{'entity': 'Products', 'display': 'listDetail', 'follows': None, 'tagBase': 10200},
                                        {'entity': 'Suppliers', 'display': 'detail', 'follows': None, 'tagBase': 10300}]}
    names_ps = [n for n, _ in part_constants(model, ps, 0) + part_constants(model, ps, 1)]
    check('a part\'s attribute constants keep "_" between the part and the attribute ("_productSuppliers_SupplierID"), so '
          'no entity\'s constant ("_product" + "SuppliersSupplierID"...) can be spelled the same',
          '_productSuppliers_SupplierID' in names_ps and all(n.endswith(('View', 'List', 'ListScroll', 'ListTable')) or '_' in n[1:] for n in names_ps), names_ps)
    clash = {'pages': [{'title': 'Order Entry', 'parts': [{'entity': 'Orders', 'display': 'detail', 'follows': None, 'tagBase': 10000}]},
                       {'title': 'Order-Entry', 'parts': [{'entity': 'Orders', 'display': 'detail', 'follows': None, 'tagBase': 10100}]}]}
    check('the check reports two parts with the same name in code',
          any('OrderEntryOrders, is already' in p for p in check_pages(model, clash)), check_pages(model, clash))
    # PD-5 (2026-12-07): an editable part - its rows changed, added, deleted; the operations one Save sends
    lines = {'title': 'Order Lines', 'parts': [{'entity': 'Orders', 'display': 'detail', 'follows': None},
             {'entity': 'Order Details', 'display': 'list', 'editable': True,
              'follows': {'part': 0, 'how': 'children', 'relationship': 'Orders', 'fks': ['OrderID'], 'parentKeys': ['OrderID']}}]}
    check('an editable List that follows the driver passes the check', check_pages(model, {'pages': [lines]}) == [],
          check_pages(model, {'pages': [lines]}))
    check('...its rows are edited in the grid; the driver (editable by default) in its Form',
          part_edit_mode(lines, 1) == 'grid' and part_edit_mode(lines, 0) == 'form')
    up = [l for l in proposed_links(model, lines['parts'], 'Customers') if l['how'] == 'parent'][0]
    cust = {'entity': 'Customers', 'display': 'detail',
            'follows': {k: up[k] for k in ('part', 'name', 'how', 'cardinality', 'relationship', 'fks', 'parentKeys', 'through')}}
    page3 = dict(lines, parts=lines['parts'] + [cust])
    check('a part that is not marked is read-only (the driver aside)', not part_editable(page3, 2) and part_edit_mode(page3, 2) is None)
    page3['parts'][2] = dict(cust, editable=True)
    page3['parts'][0] = dict(page3['parts'][0], editable=False)
    check('...marked editable, a Detail that follows is edited in its Form; the driver can be made read-only',
          part_edit_mode(page3, 2) == 'form' and not part_editable(page3, 0), [part_edit_mode(page3, i) for i in range(3)])
    check('...and that page passes the check', check_pages(model, {'pages': [page3]}) == [], check_pages(model, {'pages': [page3]}))
    bad = {'title': 'Bad', 'parts': [{'entity': 'Orders', 'display': 'tiles', 'editable': True, 'follows': None},
           {'entity': 'Order Details', 'display': 'list', 'editable': 'yes', 'follows': None}]}
    got = check_pages(model, {'pages': [bad]})
    check('the check refuses editable Tiles and a value that is not true or false',
          any('Tiles are read-only' in p for p in got) and any("editable is 'yes'" in p for p in got), got)
    check('Tiles are never editable, not even as the driver', not part_editable({'parts': [{'display': 'tiles'}]}, 0))
    # the Map section (2026-12-11): an entity with location columns, suggested for it; read-only; a List's cards
    check('location columns are found by name: Latitude / Longitude, Lat / Lng, ShipLatitude / ShipLongitude',
          location_keys(['Id', 'Latitude', 'Longitude']) == ('Latitude', 'Longitude')
          and location_keys(['lat', 'lng']) == ('lat', 'lng')
          and location_keys(['ShipLatitude', 'ShipLongitude']) == ('ShipLatitude', 'ShipLongitude')
          and location_keys(['Latitude']) is None and location_keys(['Phone', 'Longitude']) is None)
    check('Map is suggested for an entity with a location, List otherwise',
          suggested_display(['Id', 'Latitude', 'Longitude']) == 'map' and suggested_display(['Id', 'City']) == 'list'
          and suggested_display(['Id'], 'detail') == 'detail')
    geo = json.loads(json.dumps(model))
    geo['Customers']['attributes'] += [{'name': 'Latitude', 'type': 'REAL'}, {'name': 'Longitude', 'type': 'REAL'}]
    mapped = {'title': 'Customer Map', 'parts': [{'entity': 'Customers', 'display': 'map', 'follows': None}]}
    check('a Map of an entity with a location passes the check; its card is a List; it is read-only',
          check_pages(geo, {'pages': [mapped]}) == [] and part_cards(mapped, 0, 'Customer')[0][0] == 'list'
          and not part_editable(mapped, 0), check_pages(geo, {'pages': [mapped]}))
    got = check_pages(model, {'pages': [dict(mapped, parts=[dict(mapped['parts'][0], editable=True)])]})
    check('...without a location the check says Map needs them; made editable, that a Map is read-only',
          any('Map needs a Latitude and a Longitude in Customers' in p for p in got) and any('A Map is read-only' in p for p in got), got)
    # a List and a Map below it (author, 2026-12-11: "Map has all the points, but highlights the selected item in the list")
    linked = {'title': 'Customers and Map', 'parts': [{'entity': 'Customers', 'display': 'list', 'follows': None}]}
    links = drop(geo, linked, 'Customers', 'map')
    check('a Map dropped under a List of the same entity follows it by same, and passes the check',
          linked['parts'][1]['follows'] is not None and linked['parts'][1]['follows']['how'] == 'same'
          and linked['parts'][1]['follows']['part'] == 0 and check_pages(geo, {'pages': [linked]}) == [], links)
    check('...it shows the driver\'s records, all of them, the List\'s row selected; it does not extend the driver',
          part_mirrors_driver(linked, 1) and not part_extends_driver(linked, 1)
          and map_shown(linked, 1, ['ALFKI', 'ANATR', 'BERGS'], 'ANATR', ['ANATR']) == (['ALFKI', 'ANATR', 'BERGS'], 'ANATR'))
    tiles_map = {'parts': [{'entity': 'Customers', 'display': 'tiles'}, {'entity': 'Customers', 'display': 'map', 'follows': {'part': 0, 'how': 'same'}}]}
    check('...Tiles and a Map below them the same way', part_mirrors_driver(tiles_map, 1))
    parent_map = {'parts': [{'entity': 'Orders', 'display': 'list'}, {'entity': 'Customers', 'display': 'map', 'follows': {'part': 0, 'how': 'parent'}}]}
    check('...a Map of another entity shows the records its link gives (an order\'s customer), none selected',
          not part_mirrors_driver(parent_map, 1) and map_shown(parent_map, 1, ['10248'], '10248', ['VINET']) == (['VINET'], None))
    order = {'OrderID': 10248, 'CustomerID': 'VINET'}
    shown = page_link_records(_rows(db, 'SELECT * FROM "Order Details"', ()), order, 'children', ['OrderID'], ['OrderID'])
    e = edits_new('Order Details', shown, ['OrderID', 'ProductID'])
    check('a part\'s edits start with its rows, nothing pending', len(e['rows']) == 3 and not edits_pending(e))
    check('the same value typed again changes nothing', not edit_cell(e, 0, 'Quantity', e['rows'][0]['record']['Quantity']) and not edits_pending(e))
    edit_cell(e, 0, 'Quantity', 20)
    new = add_row(e, 'children', ['OrderID'], ['OrderID'], order)
    edit_cell(e, new, 'ProductID', 1)
    delete_row(e, 1)
    ops = save_operations({'entity': 'Orders', 'record': {'Freight': 33.5}, 'key': {'OrderID': 10248}}, [e])
    check('a Save: the header first, the changed row and the new one as upserts, the deleted one as a delete',
          [(o['op'], o['entity']) for o in ops] == [('upsert', 'Orders'), ('upsert', 'Order Details'), ('upsert', 'Order Details'),
                                                     ('delete', 'Order Details')], ops)
    check('...a changed row is an update (its key), a new one an insert (no key) carrying the order\'s key',
          ops[1]['key'] == {'OrderID': 10248, 'ProductID': 11} and ops[2]['key'] is None
          and ops[2]['attributes'] == {'OrderID': 10248, 'ProductID': 1}, ops[1:3])
    check('...the deleted row by its key; the rows not touched are not sent', ops[3]['key'] == {'OrderID': 10248, 'ProductID': 42} and len(ops) == 4)
    ops = save_operations(None, [e], [{'entity': 'Customers', 'record': {'Phone': '030-0074321'}, 'key': {'CustomerID': 'VINET'}}])
    check('a read-only driver sends nothing; an editable Detail\'s Form goes before the grids\' rows',
          [(o['op'], o['entity']) for o in ops][:2] == [('upsert', 'Customers'), ('upsert', 'Order Details')] and len(ops) == 4, ops)
    # the same entity twice (author, 2026-12-08): an Invoice header and footer, one record, one operation
    inv = {'title': 'Invoice', 'icon': None, 'parts': []}
    drop(model, inv, 'Orders', 'detail')
    drop(model, inv, 'Orders', 'detail')
    check('Orders dropped twice as Details: the second follows the first by same (the same record, another layout)',
          inv['parts'][1]['follows'] is not None and inv['parts'][1]['follows']['how'] == 'same'
          and inv['parts'][1]['follows']['part'] == 0, inv['parts'][1])
    footer = {'entity': 'Orders', 'display': 'detail', 'attributes': ['Freight', 'ShipVia'],
              'follows': {'part': 0, 'how': 'same', 'fks': [], 'parentKeys': []}}
    note = dict(footer, attributes=['ShipName'], follows={'part': 2, 'how': 'same', 'fks': [], 'parentKeys': []})
    invoice = {'title': 'Invoice', 'parts': [{'entity': 'Orders', 'display': 'detail', 'attributes': ['OrderID', 'OrderDate', 'CustomerID'],
               'follows': None}, lines['parts'][1], footer, note]}
    check('an Invoice footer (the driver\'s entity, a Detail following it by same) extends the driver; through another too',
          part_extends_driver(invoice, 2) and part_extends_driver(invoice, 3) and not part_extends_driver(invoice, 1)
          and not part_extends_driver(invoice, 0), [part_extends_driver(invoice, i) for i in range(4)])
    check('...a Customers Detail or a List of the same entity does not',
          not part_extends_driver(dict(invoice, parts=invoice['parts'][:2] + [cust]), 2)
          and not part_extends_driver(dict(invoice, parts=invoice['parts'][:2] + [dict(footer, display='list')]), 2))
    check('...it is edited in its Form when the driver is, whatever it says itself; read-only when the driver is',
          part_edit_mode(invoice, 2) == 'form' and part_edit_mode(dict(invoice, parts=[invoice['parts'][0]] + [dict(footer, editable=False)]), 1) == 'form'
          and part_edit_mode(dict(invoice, parts=[dict(invoice['parts'][0], editable=False), footer]), 1) is None)
    check('...and that page passes the check', check_pages(model, {'pages': [invoice]}) == [], check_pages(model, {'pages': [invoice]}))
    # sections of the same record need not be next to each other (2026-12-08)
    sec = {'title': 'Sections', 'parts': []}
    for entity, display in (('Orders', 'list'), ('Customers', 'detail'), ('Order Details', 'list'), ('Customers', 'detail')):
        drop(model, sec, entity, display)
    check('a second Customers section after the lines: the same record as the first (part 1), not a link of its own',
          sec['parts'][3]['follows']['part'] == 1 and sec['parts'][3]['follows']['how'] == 'same', sec['parts'][3]['follows'])
    inv2 = {'title': 'Invoice', 'parts': []}
    for entity, display in (('Orders', 'detail'), ('Order Details', 'list'), ('Customers', 'detail'), ('Orders', 'detail')):
        drop(model, inv2, entity, display)
    check('...an Invoice footer after the lines and the customer: the header\'s record, an extension of the driver',
          inv2['parts'][3]['follows']['part'] == 0 and part_extends_driver(inv2, 3), inv2['parts'][3]['follows'])
    key = {'OrderID': 10248}
    ops = save_operations({'entity': 'Orders', 'record': {'OrderDate': '1996-07-04'}, 'key': key, 'checksum': 'c1'}, [],
                          [{'entity': 'Orders', 'record': {'Freight': 33.5}, 'key': key, 'driver': True},
                           {'entity': 'Orders', 'record': {'ShipName': 'Vins'}, 'key': key, 'driver': True}])
    check('a Save: the header and its footers are one operation, every layout\'s fields in it, the checksum once',
          len(ops) == 1 and ops[0]['attributes'] == {'OrderDate': '1996-07-04', 'Freight': 33.5, 'ShipName': 'Vins'}
          and ops[0]['checksum'] == 'c1', ops)
    ops = save_operations({'entity': 'Orders', 'record': {'CustomerID': 'VINET'}, 'key': None}, [],
                          [{'entity': 'Orders', 'record': {'Freight': 9}, 'key': None, 'driver': True}])
    check('...a new invoice too: one insert with the footer\'s fields', len(ops) == 1 and ops[0]['key'] is None
          and ops[0]['attributes'] == {'CustomerID': 'VINET', 'Freight': 9}, ops)
    ops = save_operations(None, [], [{'entity': 'Customers', 'record': {'Phone': '1'}, 'key': {'CustomerID': 'VINET'}},
                                     {'entity': 'Customers', 'record': {'Fax': '2'}, 'key': {'CustomerID': 'VINET'}},
                                     {'entity': 'Customers', 'record': {'Fax': '3'}, 'key': {'CustomerID': 'ALFKI'}}])
    check('two Forms of the same record (entity and key) are one operation; another record its own',
          len(ops) == 2 and ops[0]['attributes'] == {'Phone': '1', 'Fax': '2'}, ops)
    # Delete cascades to the rows of the parts that follow as children (2026-12-08)
    keys = {'Orders': ['OrderID'], 'Order Details': ['OrderID', 'ProductID'], 'Customers': ['CustomerID']}
    by = {'Order Details': _rows(db, 'SELECT * FROM "Order Details"', ()), 'Customers': _rows(db, 'SELECT * FROM Customers', ())}
    ops = cascade_deletes(page3, by, order, keys)
    check('Delete: the order\'s lines first, then the order - the customer (a parent) is kept',
          [(o['entity'], o['op']) for o in ops] == [('Order Details', 'delete')] * 3 + [('Orders', 'delete')]
          and ops[-1]['key'] == {'OrderID': 10248} and all(o['key']['OrderID'] == 10248 for o in ops), ops)
    ops = cascade_deletes(invoice, by, order, keys)
    check('...an Invoice: the lines, then the order once (its footer is the same record, not deleted twice)',
          [o['entity'] for o in ops] == ['Order Details'] * 3 + ['Orders'], ops)
    check('...no record: nothing', cascade_deletes(page3, by, None, keys) == [])
    # a List's pages, and its Max rows field (2026-12-08)
    v = list_page(830, 50, 0)
    check('830 rows, 50 a page: page 1 shows rows 1-50, Next and Last apply', v['label'] == 'Rows 1-50 of 830' and v['pages'] == 17
          and v['next'] and v['last'] and not v['previous'] and not v['first'], v)
    v = list_page(830, 50, 16)
    check('...the last page: rows 801-830, Previous and First apply', v['label'] == 'Rows 801-830 of 830' and v['count'] == 30
          and v['previous'] and not v['next'], v)
    check('...a page past the end is the last page', list_page(830, 50, 99)['page'] == 16)
    check('...fewer rows than a page: one page, "12 rows", nothing to page', list_page(12, 50, 3) == {'page': 0, 'pages': 1,
          'offset': 0, 'count': 12, 'label': '12 rows', 'first': False, 'previous': False, 'next': False, 'last': False})
    check('...Max rows 0: every row on one page', list_page(830, 0, 5)['count'] == 830)
    check('...no rows / one row', list_page(0, 50, 0)['label'] == 'No rows' and list_page(1, 50, 0)['label'] == '1 row')
    check('the record navigator\'s row 120, 50 a page: page 3 (index 2)', page_of_row(120, 50) == 2 and page_of_row(5, 0) == 0)
    check('Max rows: a number (at most 1000), empty is every row, anything else keeps the value before',
          max_rows_value('25', 50) == 25 and max_rows_value('', 50) == 0 and max_rows_value('abc', 50) == 50
          and max_rows_value('5000', 50) == 1000 and max_rows_value(' 0 ', 50) == 0)
    # a foreign key shows its parent's name, and takes a name typed over it (2026-12-08)
    products = _rows(db, 'SELECT * FROM Products', ())
    check('a foreign key shows the parent\'s display column (ProductID 11 -> Queso Cabrales)',
          lookup_text(products, 'ProductID', 'ProductName', 11) == 'Queso Cabrales')
    check('...the key itself before the rows arrive, or with no such parent',
          lookup_text([], 'ProductID', 'ProductName', 11) == '11' and lookup_text(products, 'ProductID', 'ProductName', 99) == '99')
    f = lambda typed: lookup_find(products, 'ProductID', 'ProductName', typed, 'Products')
    check('a name typed: the exact name, any case', f('queso cabrales')['key'] == '11')
    check('...the key itself', f('72')['key'] == '72')
    check('...the one name that starts with it', f('moz')['key'] == '72')
    check('...the one name that contains it', f('hokkien')['key'] == '42')
    check('...the one that starts with it before those that contain it ("s" -> Singaporean...)', f('s')['key'] == '42')
    check('...more than one: no key, the names in the message', f('a')['key'] is None and 'Chai' in f('a')['message']
          and 'type more' in f('a')['message'], f('a'))
    check('...none: no key, "No Products matches"', f('zzz') == {'key': None, 'cleared': False, 'message': 'No Products matches "zzz".'})
    check('...empty: the key cleared', f('  ')['cleared'] is True)
    # a person's title beside the name (author, 2026-12-11: "Employee should have title or role that says who that person is")
    employees = _rows(db, 'SELECT * FROM Employees', ())
    check('a person\'s title beside the name (EmployeeID 2 -> "Fuller - Vice President, Sales")',
          lookup_text(employees, 'EmployeeID', 'LastName', 2) == 'Fuller - Vice President, Sales')
    check('...not for what is not a person (a product has no first or last name)', lookup_name({'ProductName': 'Chai', 'Title': 'x'}, 'ProductName') == 'Chai')
    check('...not when the title is the display column, or empty; JobTitle, role, position too (that order)',
          lookup_name({'LastName': 'Ann', 'Title': 'Boss'}, 'Title') == 'Boss' and lookup_name({'LastName': 'Ann', 'Title': ' '}, 'LastName') == 'Ann'
          and lookup_name({'last_name': 'Ann', 'job_title': 'Chef', 'Role': 'Owner'}, 'last_name') == 'Ann - Chef')
    g = lambda typed: lookup_find(employees, 'EmployeeID', 'LastName', typed, 'Employees')
    check('...typed back as shown, or the name alone, finds the person', g('Fuller - Vice President, Sales')['key'] == '2'
          and g('fuller')['key'] == '2' and g('Vice President')['key'] == '2')
    e2 = edits_new('Order Details', [], ['OrderID', 'ProductID'])
    check('a new order (no key yet) cannot give its key: none without the header\'s operation',
          add_row(e2, 'children', ['OrderID'], ['OrderID'], {'CustomerID': 'VINET'}) is None)
    r = add_row(e2, 'children', ['OrderID'], ['OrderID'], {'CustomerID': 'VINET'}, current_operation=0)
    check('...with it, a ref to the header\'s insert (the endpoint fills in the new key)',
          e2['rows'][r]['record'] == {'OrderID': {'ref': 0, 'attribute': 'OrderID'}}, e2['rows'])
    check('a parent or the same record cannot be added from a part', add_row(e2, 'parent', ['CustomerID'], ['CustomerID'], order) is None)
    delete_row(e2, r)
    check('a new row deleted before the Save is simply dropped', not edits_pending(e2))

    # the Add Entity sheet's choices (2026-12-05): tiles, the attributes shown, the navigator
    t = {'title': 'Orders', 'parts': [{'entity': 'Orders', 'display': 'tiles', 'follows': None, 'tagBase': 10100}]}
    check('Tiles: the List\'s XIB, the records as cards', part_nibs(t, 0) == {'list': 'Orders - Orders List'}, part_nibs(t, 0))
    check('a Detail can follow a Tiles part of the same entity (its card chosen)',
          any(l['how'] == 'same' for l in proposed_links(model, t['parts'], 'Orders')))
    names_ = [a['name'] for a in model['Orders']['attributes']]
    few = {'title': 'Few', 'parts': [{'entity': 'Orders', 'display': 'detail', 'navigator': True, 'follows': None, 'tagBase': 10000,
                                      'attributes': ['OrderID', 'CustomerID', 'OrderDate']}]}
    c = part_constants(model, few, 0)
    check('only the attributes chosen get constants, each at its place in the model',
          c == [('_fewOrdersView', 10000)] + [('_fewOrders_' + n, 10000 + names_.index(n) + 1) for n in ('OrderID', 'CustomerID', 'OrderDate')], c)
    nokey = {'title': 'Few', 'parts': [{'entity': 'Orders', 'display': 'detail', 'follows': None, 'attributes': ['CustomerID', 'Nope']}]}
    got = check_pages(model, {'pages': [nokey]})
    check('the check reports a key left out and an attribute the entity does not have',
          any("key 'OrderID' is left out" in p for p in got) and any("no attribute 'Nope'" in p for p in got), got)
    check('...and the key shows even so', ('_fewOrders_OrderID', 10001) in part_constants(model, dict(nokey, parts=[dict(nokey['parts'][0], tagBase=10000)]), 0))
    check('a page of chosen attributes and Tiles passes the check', check_pages(model, {'pages': [few, t]}) == [], check_pages(model, {'pages': [few, t]}))
    check('...and not the same entity twice on a page (numbered)', not any('name in code' in p for p in check_pages(model, {'pages': [entry]})),
          check_pages(model, {'pages': [entry]}))

    # the canvas (2026-12-05): places, anchors, the card under a point, a connector drawn
    cpage = {'title': 'Customer Orders', 'parts': []}
    for entity, display in (('Customers', 'detail'), ('Orders', 'list'), ('Order Details', 'list')):
        drop(model, cpage, entity, display)
    check('canvas: the driver at the top left', canvas_place(cpage, 0) == (24, 24, 220, 72), canvas_place(cpage, 0))
    check('...each part below the last, a column to the right per part down the chain',
          canvas_place(cpage, 1) == (284, 136, 220, 72) and canvas_place(cpage, 2) == (544, 248, 220, 72),
          [canvas_place(cpage, i) for i in range(3)])
    cpage['parts'][1]['x'], cpage['parts'][1]['y'] = 400, 30
    check('...a card moved keeps its place', canvas_place(cpage, 1) == (400, 30, 220, 72), canvas_place(cpage, 1))
    check('anchors: side by side, right side to left side',
          smart_anchors((0, 0, 100, 50), (200, 0, 100, 50)) == ((100, 25.0), (200, 25.0)))
    check('anchors: one under the other, bottom middle to top middle',
          smart_anchors((0, 0, 100, 50), (0, 150, 100, 50)) == ((50.0, 50), (50.0, 150)))
    check('anchors: below and well to the right, right side to left side',
          smart_anchors((0, 0, 100, 50), (300, 200, 100, 50)) == ((100, 25.0), (300, 225.0)),
          smart_anchors((0, 0, 100, 50), (300, 200, 100, 50)))
    rects = [(0, 0, 100, 50), (50, 20, 100, 50)]
    check('hit: the card on top wins where two overlap; none outside',
          canvas_hit(rects, 60, 30) == 1 and canvas_hit(rects, 10, 10) == 0 and canvas_hit(rects, 500, 500) == -1)
    f, why = relate(model, cpage, 0, 1)
    check('relate: Customers to Orders, the customer\'s orders', f and f['how'] == 'children' and f['part'] == 0
          and f['cardinality'] == 'oneToMany', (f, why))
    f, why = relate(model, cpage, 2, 0)
    check('relate: not upwards', f is None and 'comes before' in why, why)
    f, why = relate(model, cpage, 0, 2)
    check('relate: Customers and Order Details are not related directly', f is None and 'not related' in why, why)
    pp = {'pages': [cpage, {'title': 'B', 'parts': [{}, {}]}, {'title': 'C', 'parts': []}, {'title': 'D', 'parts': []}]}
    # new cards: from the top left, down the column, then the next column (author, 2026-12-06)
    pp = {'pages': [cpage, {'title': 'B', 'parts': [{}, {}]}, {'title': 'C', 'parts': []}, {'title': 'D', 'parts': []}]}
    check('page cards: the first at the top left, on the grid', page_place(pp, 0) == (20, 20, 260, 128), page_place(pp, 0))
    n = place_unplaced(pp, 500)
    places = [(p['x'], p['y']) for p in pp['pages']]
    check('page cards: down the column, each a gap below the last, then the next column', n == 4 and places ==
          [(20, 20), (20, 180), (20, 320), (360, 20)], places)
    check('page cards: every place on the grid', all(x % 20 == 0 and y % 20 == 0 for x, y in places), places)
    check('page cards: placed ones stay where they are', place_unplaced(pp, 500) == 0
          and [(p['x'], p['y']) for p in pp['pages']] == places)
    pp['pages'][1].update(x=600, y=400)             # B dragged away: its place is free for the next page
    pp['pages'].append({'title': 'E', 'parts': [{}]})
    place_unplaced(pp, 500)
    check('page cards: a new page takes the first free place in the column', (pp['pages'][4]['x'], pp['pages'][4]['y'])
          == (20, 180), (pp['pages'][4]['x'], pp['pages'][4]['y']))
    tall = {'pages': [{'title': 'T', 'parts': [{}] * 20}]}
    place_unplaced(tall, 300)
    check('page cards: a card taller than the canvas still starts at the top left', (tall['pages'][0]['x'],
          tall['pages'][0]['y']) == (20, 20))
    pp = {'pages': [dict(cpage, x=24, y=24), {'title': 'B', 'parts': [{}, {}]}]}
    card = page_place(pp, 0)
    check('a page card: the part under the pointer (rows of 22 under the head of 46)',
          part_row_hit(card, cpage, 40, 24 + 46 + 5) == 0 and part_row_hit(card, cpage, 40, 24 + 46 + 22 * 2 + 21) == 2
          and part_row_hit(card, cpage, 40, 30) == -1 and part_row_hit(card, cpage, 40, 24 + 46 + 22 * 3 + 2) == -1)
    check('a page card: its circle at the middle of its foot', page_handle(card) == (148.0, 146, 12, 12), page_handle(card))

    # the flow (author, 2026-12-06): pages added on the canvas, each opened from the one before along the model
    flow = {'pages': []}
    flow['pages'].append({'title': 'Customers', 'parts': [{'entity': 'Customers', 'display': 'detail', 'follows': None}], 'links': []})
    offer = next_page_offer(model, flow['pages'][0], 'Orders', 'Orders')
    check('next page: Customers -> Orders proposed along the model (the customer\'s orders, 1 : n)',
          offer and offer[0]['how'] == 'children' and offer[0]['fromPart'] == 0 and offer[0]['page'] == 'Orders'
          and offer[0]['cardinality'] == 'oneToMany', offer[:1])
    flow['pages'].append({'title': 'Orders', 'parts': [{'entity': 'Orders', 'display': 'detail', 'follows': None}], 'links': []})
    set_opened_from(flow, 'Orders', 'Customers', offer[0])
    check('the first page is the start page; the next is opened from it',
          page_role(flow, 0) == 'start' and page_role(flow, 1) == 'opened' and opened_from(flow, 'Orders') == [(0, 0)])
    offer = next_page_offer(model, flow['pages'][1], 'Order Details', 'Lines')
    check('next page: Orders -> Order Details proposed (the order\'s lines)', offer and offer[0]['how'] == 'children', offer[:1])
    flow['pages'].append({'title': 'Lines', 'parts': [{'entity': 'Order Details', 'display': 'list', 'follows': None}], 'links': []})
    set_opened_from(flow, 'Lines', 'Orders', offer[0])
    check('the flow passes the check', check_pages(model, flow) == [], check_pages(model, flow))
    set_opened_from(flow, 'Lines', 'Customers', next_page_offer(model, flow['pages'][0], 'Order Details', 'Lines')[0]
                    if next_page_offer(model, flow['pages'][0], 'Order Details', 'Lines') else None)
    check('opened from another page: one way in, the old link gone', len(opened_from(flow, 'Lines')) <= 1
          and not flow['pages'][1]['links'], flow['pages'][1]['links'])
    set_opened_from(flow, 'Lines', None, None)
    check('opened from none: a start page again', page_role(flow, 2) == 'start' and opened_from(flow, 'Lines') == [])
    check('Categories and Customers: no way from one to the other', next_page_offer(model, {'title': 'Categories',
          'parts': [{'entity': 'Categories'}]}, 'Customers', 'Customers') == [])

    # headers, footers and text blocks (author, 2026-12-08)
    tp = {'title': 'Invoice', 'parts': [{'entity': 'Orders', 'display': 'detail', 'follows': None, 'tagBase': 10000},
                                        {'entity': 'Order Details', 'display': 'list', 'tagBase': 10100}]}
    tp['parts'][1]['follows'] = drop(model, {'title': 'x', 'parts': [dict(tp['parts'][0])]}, 'Order Details', 'list')[0]
    check('positions: the top, then after each part', text_positions(tp) == ['Top of the page', 'After Orders',
          'After Order Details'], text_positions(tp))
    a = add_text(tp, 'label', 'Invoice', 0)
    b = add_text(tp, 'paragraph', 'Thank you for your order.', 2)
    c = add_text(tp, 'label', 'Lines', 1)
    check('text blocks get ids of their own: t1, t2, t3', [a['id'], b['id'], c['id']] == ['t1', 't2', 't3'])
    check('the rows: Invoice label, Orders, Lines label, Order Details, the paragraph', page_rows(tp) ==
          [('text', 0), ('part', 0), ('text', 2), ('part', 1), ('text', 1)], page_rows(tp))
    check('the page card grows a row per text block', page_card_height(tp) == 46 + 22 * 5 + 16, page_card_height(tp))
    tcard = (0, 0, 260, page_card_height(tp))
    check('a click on a text row: the text block, not a part', text_row_hit(tcard, tp, 20, 46 + 22 * 2 + 5) == 2
          and part_row_hit(tcard, tp, 20, 46 + 22 * 2 + 5) == -1 and part_row_hit(tcard, tp, 20, 46 + 22 + 5) == 0
          and part_row_hit(tcard, tp, 20, 46 + 22 * 3 + 5) == 1)
    tp['parts'][0]['header'] = 'Invoice header'
    tp['parts'][1]['footer'] = 'Prices include tax.'
    tpages = {'pages': [tp]}
    check('headers, footers and text blocks pass the check', check_pages(model, tpages) == [], check_pages(model, tpages))
    check('part cards: the header is the card\'s title', part_cards(tp, 0, 'Orders') == [('form', 'Invoice header', '')])
    check('part cards: the footer under the List', part_cards(tp, 1, 'Order Details') ==
          [('list', 'Order Details List', 'Prices include tax.')])
    ld = {'parts': [{'display': 'listDetail', 'header': 'Customers', 'footer': 'All customers'}]}
    check('List with detail: the header on the List, the footer on the Form', part_cards(ld, 0, 'Customers') ==
          [('list', 'Customers', ''), ('form', 'Customers Details', 'All customers')], part_cards(ld, 0, 'Customers'))
    check('no header: the card keeps its title', part_cards({'parts': [{'display': 'detail', 'header': '  '}]}, 0, 'X')
          == [('form', 'X Details', '')])
    bad = json.loads(json.dumps(tpages))
    bad['pages'][0]['texts'][1]['at'] = 3
    bad['pages'][0]['texts'][0]['style'] = 'heading'
    bad['pages'][0]['texts'][2]['id'] = 't1'
    bad['pages'][0]['texts'][2]['text'] = 'two\nlines'
    bad['pages'][0]['parts'][0]['header'] = 'a\nb'
    bad['pages'][0]['parts'][1]['footerLook'] = {'size': 99, 'colour': 'red', 'shadow': True}
    pr = check_pages(model, bad)
    check('the check: a place past the parts, a style, an id twice, a two-line label, a two-line header, a look',
          any('place 3' in x for x in pr) and any("'heading'" in x for x in pr) and any('used twice' in x for x in pr)
          and any('a label is one line' in x for x in pr) and any('header is one line' in x for x in pr)
          and any("size is 99" in x for x in pr) and any("colour is 'red'" in x for x in pr)
          and any("'shadow'" in x for x in pr), pr)
    good_look = {'font': 'Avenir Next', 'size': 18, 'bold': True, 'italic': False, 'align': 'center', 'colour': 'accent'}
    check('a look with every attribute passes', check_look(good_look, 'x') == [])
    texts_after_part_removed(tp, 0)
    check('part 0 removed: the blocks below it move up; the one above stays', [t['at'] for t in tp['texts']] == [0, 1, 0],
          [t['at'] for t in tp['texts']])
    tp['parts'].pop(0)
    check('... and the rows keep their order', page_rows(tp) == [('text', 0), ('text', 2), ('part', 0), ('text', 1)],
          page_rows(tp))
    check('a new block takes the lowest free id', new_text_id({'texts': [{'id': 't1'}, {'id': 't3'}]}) == 't2')

    # PD-1 (2026-12-10): Invoice -> its Order Details -> the Product page; Back
    inv = {'title': 'Invoice', 'parts': [{'entity': 'Orders', 'display': 'detail'},
                                         {'entity': 'Order Details', 'display': 'list', 'follows': {'part': 0, 'how': 'children', 'fks': ['OrderID'], 'parentKeys': ['OrderID']}}]}
    po = {'title': 'Place Order', 'parts': [{'entity': 'Orders', 'display': 'listDetail'}]}
    prod = {'title': 'Product', 'parts': [{'entity': 'Products', 'display': 'detail'}]}
    lp = {'pages': [inv, prod, po]}
    offer = page_associations(model, inv, prod)
    check('Invoice to Product: from the Order Details part, the product of its row (parent)', offer[0]['fromPart'] == 1
          and offer[0]['how'] == 'parent' and offer[0]['fks'] == ['ProductID'], offer[:1])
    set_opened_from(lp, 'Product', 'Invoice', offer[0])
    check('the navigation bar: Invoice and Place Order; Product only through its link',
          [in_navigation(lp, i) for i in range(3)] == [True, False, True])
    check('the app\'s pages: the bar\'s first, then Product', app_page_order(lp) == [0, 2, 1], app_page_order(lp))
    links = app_links(lp)
    check('Invoice\'s Order Details card: Open Product (65000), to app page 2', links[0] == [{'tag': 65000, 'fromPart': 1,
          'page': 2, 'title': 'Product', 'how': 'parent', 'fks': ['ProductID'], 'parentKeys': ['ProductID'], 'through': None}] and links[1] == []
          and links[2] == [], links)
    prod['inNavigation'] = True
    check('marked to stay: Product in the bar too, in its own place', app_page_order(lp) == [0, 1, 2] and app_links(lp)[0][0]['page'] == 1)
    del prod['inNavigation']
    loop = {'pages': [{'title': 'A', 'parts': [], 'links': [{'page': 'B', 'how': 'same'}]}, {'title': 'B', 'parts': [], 'links': [{'page': 'A', 'how': 'same'}]}]}
    check('pages that all open each other: the first stays in the bar', [in_navigation(loop, i) for i in range(2)] == [True, False])
    thr = {'pages': [{'title': 'A', 'parts': [], 'links': [{'page': 'B', 'how': 'through'}, {'page': 'Gone', 'how': 'same'}]}, {'title': 'B', 'parts': []}]}
    check('a link to a page not there, or through a join table that names none: no button', app_links(thr) == [[], []], app_links(thr))
    via = {'table': 'Order Details', 'fromFks': ['OrderID'], 'fromKeys': ['OrderID'], 'toFks': ['ProductID'], 'toKeys': ['ProductID']}
    thr['pages'][0]['links'][0]['through'] = via
    check('a link through a join table: its button, the table and keys with it (author, 2026-12-11: "generically, the links in a app should work")',
          [(l['how'], l['through']) for l in app_links(thr)[0]] == [('through', via)], app_links(thr))
    products = [{'ProductID': 1, 'ProductName': 'Chai'}, {'ProductID': 11, 'ProductName': 'Queso Cabrales'}]
    trail = []
    shown, msg = open_link(trail, 0, {'OrderID': 10248}, None, links[0][0], products, {'OrderID': 10248, 'ProductID': 11})
    check('Open Product on the row for product 11: that product; the Invoice and its order on the trail',
          shown == [products[1]] and msg is None and trail == [{'page': 0, 'keys': {'OrderID': 10248}, 'link': None, 'part': 0, 'row': -1}])
    none, msg = open_link(trail, 0, {}, None, links[0][0], products, None)
    check('no row chosen: nothing opens, and the trail is as it was', none is None and 'Choose a row' in msg and len(trail) == 1)
    check('Back: the Invoice page, on its order; then no Back', trail_back(trail) == {'page': 0, 'keys': {'OrderID': 10248}, 'link': None, 'part': 0, 'row': -1}
          and trail_back(trail) is None)
    # PD-1b (2026-12-11): the link's button in the Order Details rows, beside ProductID; Back from the records read
    inv['links'] = [dict(offer[0], page='Product')]
    check('PD-1b: the Order Details List gets a link column beside ProductID; the driver none',
          part_row_links(inv, 1) == ['ProductID'] and part_row_links(inv, 0) == [], part_row_links(inv, 1))
    check('PD-1b: only to a parent\'s page through one key',
          row_link_column({'fromPart': 1, 'how': 'children', 'fks': ['OrderID']}, 1) is None
          and row_link_column({'fromPart': 1, 'how': 'parent', 'fks': ['A', 'B']}, 1) is None
          and row_link_column({'how': 'parent', 'fks': ['CustomerID']}, 0) == 'CustomerID')
    check('PD-1b: a row\'s button tag says its link and its row', row_link_tag(65012, 7) == 2120007
          and row_link_decode(2120007) == (65012, 7) and row_link_decode(65000) == (0, -1) and row_link_decode(row_link_tag(65000, 0)) == (65000, 0))
    shown, msg = open_link(trail, 0, {'OrderID': 10248}, None, links[0][0], products, {'OrderID': 10248, 'ProductID': 11}, part=1, row=2)
    check('PD-1b: from a row, the trail keeps the part and its row for Back', trail[-1]['part'] == 1 and trail[-1]['row'] == 2, trail)
    trail_back(trail)
    read = {'Orders': [], 'Order Details': [], 'Products': products}
    check('PD-1b: Back from the records read when the driver and every part have theirs; else the page reads again',
          back_from_cache(read, 'Orders', ['Order Details']) and not back_from_cache(read, 'Orders', ['Order Details', 'Shippers']))

    print(f'pages_reference: {failed} failed')
    return failed


def flow_example():
    """The example diagram: Northwind's Customers, Orders, the invoice page (Order Entry) and Products, linked."""
    model = read_model(northwind_db())
    customers = {'title': 'Customers', 'icon': None, 'parts': [{'entity': 'Customers', 'display': 'listDetail', 'follows': None}]}
    orders = {'title': 'Orders', 'icon': None, 'parts': [{'entity': 'Orders', 'display': 'listDetail', 'follows': None}]}
    products = {'title': 'Products', 'icon': None, 'parts': [{'entity': 'Products', 'display': 'listDetail', 'follows': None}]}
    entry = {'title': 'Order Entry', 'icon': 'doc.text', 'parts': []}
    for entity, display in (('Orders', 'detail'), ('Customers', 'detail'), ('Order Details', 'list'), ('Products', 'detail'),
                            ('Employees', 'detail'), ('Shippers', 'detail')):
        drop(model, entry, entity, display)
    customers['links'] = [page_associations(model, customers, orders)[0]]
    orders['links'] = [page_associations(model, orders, entry)[0]]
    entry['links'] = [page_associations(model, entry, customers)[0], page_associations(model, entry, products)[0]]
    products['links'] = [page_associations(model, products, entry)[0]]
    return page_flow_svg({'pages': [customers, orders, entry, products]})


def main(argv):
    if '--test' in argv:
        return 1 if run_tests() else 0
    if '--flow-example' in argv:
        print(flow_example())
        return 0
    if '--flow' in argv and len(argv) > argv.index('--flow') + 1:
        with open(argv[argv.index('--flow') + 1], encoding='utf-8') as f:
            print(page_flow_svg(json.load(f)))
        return 0
    if len(argv) < 2:
        print(__doc__)
        return 2
    model = read_model(argv[1])
    print(json.dumps(default_pages(model), indent=2))
    for a in tables(model):
        for b in tables(model):
            for l in proposed_links(model, [{'entity': a, 'display': 'detail'}], b):
                print(f'{b} on a page with {a}: {l["how"]} ({l["relationship"]}: {l["fks"]} -> {l["parentKeys"]})')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
