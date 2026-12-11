#!/usr/bin/env python3
"""Related records in one request: API Logic Server's include= - the reference for the generated apps.

    python3 tools/als_include_reference.py --test                  the rules, offline
    python3 tools/als_include_reference.py --test <ALS project> [<server URL>]
                                                                    and against a running server: the same records as
                                                                    separate requests, in fewer of them

JSON:API lets a request name the relationships whose records come with the answer (author, 2026-12-11: "ALS API let
you specify what relationships you want returned in a single response ... optimize the API calls using this"):

    GET /api/Order?page[limit]=200&page[offset]=0
        &include=Customer,Employee,OrderDetailList        the parents (to-one) and the children (to-many)
        &page[OrderDetailList][limit]=100000              see below
        &fields[Customer]=CompanyName&fields[Employee]=LastName   a parent named by one column: only that column
    -> { data: [ { type, id, attributes, relationships: { Customer: { data: {type, id} },
                                                         OrderDetailList: { data: [ {type, id} ], meta: {total} } } } ],
         included: [ { type, id, attributes } ... ], meta: { total } }

What API Logic Server (SAFRS 3.1) does, checked on its Northwind here (2026-12-11):
  - a to-many relationship's records are cut to the request's page[limit] (SAFRS request.get_page_limit) unless the
    request names a limit for it: page[<relationship>][limit]. Its meta.total says how many there are: fewer arrived
    than that -> the children are incomplete, and the app reads them on their own instead.
  - included holds each record once per answer; a parent many records share comes once.
  - fields[<type>] keeps only those attributes of that type - in included AND in data, so it is never set for the
    entity asked for itself (an employee's manager is an Employee) or for a type whose records are wanted whole.

Where the apps use it:
  - a designed page whose part shows the driver's children (Order -> its Order Details): the driver's list includes
    them, and the children's own list is not asked for (desktop: App Data Professional.incl AppDataListWith; web:
    Web Data Professional.incl DataFetchWith);
  - a List's foreign key shown by its parent's name (an Order's Customer): the parents' names come with the records
    (web: the table's rows; the whole parent table is read only for a Dropdown's choices, once a page).
  - a relationship name the server does not have fails the whole request (400 "Invalid Relationship"): the apps
    then read the same records without include=, the way they did before.
Professional only (author, 2026-12-11: "Lite does not need the join, let's keep advanced features in the professional
edition"): Lite reads its own SQLite file the way it always has; its web data layer answers DataFetchWith with a plain
read, so the pages' code is the same in both editions.
"""
import json
import sys
import urllib.parse
import urllib.request

CHILD_LIMIT = 100000            # SAFRS's own MAX_PAGE_LIMIT: no driver page has more children than this


def relationship(model, entity, direction, resource, fks):
    """The entity's relationship of that direction to resource on those foreign keys (the child's columns), or None."""
    for rel in model.get(entity, {}).get('relationships', []):
        if rel.get('direction') == direction and rel.get('resource') == resource and list(rel.get('fks') or []) == list(fks):
            return rel['name']
    return None


def page_children(model, driver, associations):
    """The parts of a page that come with the driver's list: [(relationship, entity)].

    An entity comes with the driver only when every part of the page showing it shows the children of the driver
    (part 0), along a to-many relationship the model names. Another part of the same entity (every record, a parent,
    a child of another part) needs its own list, so it is asked for on its own."""
    by_entity = {}
    for a in associations:
        by_entity.setdefault(a['entity'], []).append(a)
    found = []
    for entity, parts in by_entity.items():
        if entity == driver:
            continue
        names = set()
        for a in parts:
            if a.get('how') != 'children' or int(a.get('from', -1)) != 0:
                names = None
                break
            names.add(relationship(model, driver, 'tomany', entity, a.get('fks') or []))
        if names and len(names) == 1 and None not in names:
            found.append((names.pop(), entity))
    return found


def parent_lookups(model, entity, lookups):
    """[(relationship, parent, key, display, column)] for the lookups whose parent can come with the records: a to-one
    relationship on that one column, and a display column that is not the key (the key alone needs no parent)."""
    found = []
    for column, lk in lookups:
        display = lk.get('display') or lk['key']
        if display == lk['key']:
            continue
        name = relationship(model, entity, 'toone', lk['entity'], [column])
        if name:
            found.append((name, lk['entity'], lk['key'], display, column))
    return found


def include_query(entity, children, parents):
    """The parameters after page[limit] and page[offset]: '&include=...&page[R][limit]=N&fields[T]=a,b' (encoded)."""
    names = [r for r, _ in children] + [p[0] for p in parents]
    if not names:
        return ''
    q = '&include=' + ','.join(dict.fromkeys(names))
    for r, _ in children:
        q += '&page%%5B%s%%5D%%5Blimit%%5D=%d' % (r, CHILD_LIMIT)
    whole = {entity} | {e for _, e in children}
    displays = {}
    for _, parent, _, display, _ in parents:
        if parent not in whole:
            displays.setdefault(parent, [])
            if display not in displays[parent]:
                displays[parent].append(display)
    for parent, cols in displays.items():
        q += '&fields%%5B%s%%5D=%s' % (parent, ','.join(cols))
    return q


def titles_key(parent, display):
    return parent + '|' + display


def read_answer(json_answer, entity, keys, children, parents, out):
    """One page of the answer into out: records (the entity's), children {entity: [records]}, titles
    {parent|display: {key text: name}}, incomplete {child entities whose records did not all come}."""
    child_types = {e for _, e in children}
    for row in json_answer.get('data') or []:
        rec = dict(row.get('attributes') or {})
        if len(keys) == 1 and keys[0] not in rec:
            rec[keys[0]] = row.get('id')
        out['records'].append(rec)
        rels = row.get('relationships') or {}
        for r, child in children:
            link = rels.get(r) or {}
            total = (link.get('meta') or {}).get('total')
            if total is not None and total > len(link.get('data') or []):
                out['incomplete'].add(child)
    for item in json_answer.get('included') or []:
        t = item.get('type')
        attrs = item.get('attributes') or {}
        if t in child_types:
            out['children'].setdefault(t, []).append(dict(attrs))
        for _, parent, _, display, _ in parents:
            if t == parent and display in attrs:
                out['titles'].setdefault(titles_key(parent, display), {})[str(item.get('id'))] = attrs[display]


# --- tests ---

MODEL = {
    'Order': {'keys': ['Id'], 'relationships': [
        {'name': 'Customer', 'direction': 'toone', 'resource': 'Customer', 'fks': ['CustomerId']},
        {'name': 'Employee', 'direction': 'toone', 'resource': 'Employee', 'fks': ['EmployeeId']},
        {'name': 'OrderDetailList', 'direction': 'tomany', 'resource': 'OrderDetail', 'fks': ['OrderId']}]},
    'OrderDetail': {'keys': ['Id'], 'relationships': [
        {'name': 'Order', 'direction': 'toone', 'resource': 'Order', 'fks': ['OrderId']},
        {'name': 'Product', 'direction': 'toone', 'resource': 'Product', 'fks': ['ProductId']}]},
    'Employee': {'keys': ['Id'], 'relationships': [
        {'name': 'Manager', 'direction': 'toone', 'resource': 'Employee', 'fks': ['ReportsTo']}]},
}


def offline_tests(check):
    a_children = {'entity': 'OrderDetail', 'from': '0', 'how': 'children', 'fks': ['OrderId']}
    check('a driver\'s children come with it', page_children(MODEL, 'Order', [a_children]) == [('OrderDetailList', 'OrderDetail')])
    check('the same entity shown another way too: its own list',
          page_children(MODEL, 'Order', [a_children, {'entity': 'OrderDetail', 'from': '0', 'how': 'all', 'fks': []}]) == [])
    check('children of another part: their own list',
          page_children(MODEL, 'Order', [{'entity': 'OrderDetail', 'from': '1', 'how': 'children', 'fks': ['OrderId']}]) == [])
    check('no relationship on those keys: their own list',
          page_children(MODEL, 'Order', [{'entity': 'OrderDetail', 'from': '0', 'how': 'children', 'fks': ['Other']}]) == [])
    check('the driver itself is not included', page_children(MODEL, 'Order', [{'entity': 'Order', 'from': '0', 'how': 'same'}]) == [])
    lk = [('CustomerId', {'entity': 'Customer', 'key': 'Id', 'display': 'CompanyName'}),
          ('EmployeeId', {'entity': 'Employee', 'key': 'Id', 'display': 'Id'})]
    check('a parent shown by its key needs no include', parent_lookups(MODEL, 'Order', lk) == [('Customer', 'Customer', 'Id', 'CompanyName', 'CustomerId')])
    q = include_query('Order', [('OrderDetailList', 'OrderDetail')], parent_lookups(MODEL, 'Order', lk))
    check('the query', q == '&include=OrderDetailList,Customer&page%5BOrderDetailList%5D%5Blimit%5D=100000&fields%5BCustomer%5D=CompanyName', q)
    mgr = parent_lookups(MODEL, 'Employee', [('ReportsTo', {'entity': 'Employee', 'key': 'Id', 'display': 'LastName'})])
    check('a self relationship: no fields[] (it would cut the records asked for)', include_query('Employee', [], mgr) == '&include=Manager')
    check('nothing to include: nothing added', include_query('Order', [], []) == '')
    out = {'records': [], 'children': {}, 'titles': {}, 'incomplete': set()}
    read_answer({'data': [{'id': '1', 'attributes': {'CustomerId': 'A'}, 'relationships': {
        'OrderDetailList': {'data': [{'type': 'OrderDetail', 'id': '7'}], 'meta': {'total': 2}}}}],
        'included': [{'type': 'OrderDetail', 'id': '7', 'attributes': {'Id': 7, 'OrderId': 1}},
                     {'type': 'Customer', 'id': 'A', 'attributes': {'CompanyName': 'Alfreds'}}]},
        'Order', ['Id'], [('OrderDetailList', 'OrderDetail')], parent_lookups(MODEL, 'Order', lk), out)
    check('the key from the id', out['records'] == [{'CustomerId': 'A', 'Id': '1'}], out['records'])
    check('the children', out['children'] == {'OrderDetail': [{'Id': 7, 'OrderId': 1}]})
    check('the parents\' names', out['titles'] == {'Customer|CompanyName': {'A': 'Alfreds'}})
    check('fewer children than meta.total: incomplete', out['incomplete'] == {'OrderDetail'})


def live_tests(check, project, server):
    sys.path.insert(0, __file__.rsplit('/', 1)[0])
    from models_py_reference import read_models_py
    model = read_models_py(open(project + '/database/models.py').read())
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    count = {'n': 0}

    def get(path):
        count['n'] += 1
        req = urllib.request.Request(server + path, headers={'Accept': 'application/vnd.api+json'})
        return json.loads(opener.open(req).read())

    def list_all(entity, children=(), parents=()):
        """Every record, page by page, as the apps read them (offset until meta.total)."""
        out = {'records': [], 'children': {}, 'titles': {}, 'incomplete': set()}
        query = include_query(entity, children, parents)
        offset = 0
        while True:
            answer = get('/api/%s?page%%5Blimit%%5D=200&page%%5Boffset%%5D=%d%s' % (entity, offset, query))
            rows = answer.get('data') or []
            read_answer(answer, entity, model[entity]['keys'], children, parents, out)
            offset += len(rows)
            if not rows or offset >= (answer.get('meta') or {}).get('total', 0):
                return out

    customer_display = 'CompanyName'
    children = page_children(model, 'Order', [{'entity': 'OrderDetail', 'from': '0', 'how': 'children', 'fks': ['OrderId']}])
    check('live: Order -> OrderDetail by the model', children == [('OrderDetailList', 'OrderDetail')], children)
    parents = parent_lookups(model, 'Order', [('CustomerId', {'entity': 'Customer', 'key': 'Id', 'display': customer_display})])
    check('live: Order -> Customer by the model', [p[0] for p in parents] == ['Customer'], parents)
    count['n'] = 0
    together = list_all('Order', children, parents)
    with_include = count['n']
    count['n'] = 0
    orders = list_all('Order')['records']
    details = list_all('OrderDetail')['records']
    customers = list_all('Customer')['records']
    apart = count['n']

    def by_id(rows):
        return sorted(json.dumps(r, sort_keys=True) for r in rows)
    check('live: the same orders', by_id(together['records']) == by_id(orders), (len(together['records']), len(orders)))
    check('live: the same order details', by_id(together['children'].get('OrderDetail', [])) == by_id([d for d in details if d.get('OrderId') is not None]),
          (len(together['children'].get('OrderDetail', [])), len(details)))
    check('live: nothing incomplete', together['incomplete'] == set())
    names = {str(c['Id']): c[customer_display] for c in customers}
    used = {str(o['CustomerId']) for o in orders if o.get('CustomerId') is not None}
    got = together['titles'].get('Customer|' + customer_display, {})
    check('live: every customer an order names, by name', all(got.get(k) == names.get(k) for k in used) and set(got) == used & set(names),
          (len(got), len(used)))
    check('live: fewer requests', with_include < apart, '%d with include, %d apart' % (with_include, apart))
    print('  requests: %d with include=, %d apart' % (with_include, apart))


def main():
    failed = []

    def check(name, ok, info=''):
        print(('ok    ' if ok else 'FAIL  ') + name + ('' if ok else '  ' + str(info)))
        if not ok:
            failed.append(name)
    if '--test' not in sys.argv:
        print(__doc__)
        return 0
    offline_tests(check)
    rest = [a for a in sys.argv[1:] if a != '--test']
    if rest:
        live_tests(check, rest[0], (rest[1] if len(rest) > 1 else 'http://localhost:5656').rstrip('/'))
    print('%d failed' % len(failed))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
