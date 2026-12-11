#!/usr/bin/env python3
"""
app_tests_reference - the generated app's tests: the reference for the FB code that writes and runs them.

    app_tests_reference.py --test <Northwind db.sqlite>      the checks below (a copy of the database; never changed)
    app_tests_reference.py --plan <db.sqlite | Model.json> [--rules Rules.json] [--html]
                                                             the test plan, as the Studio writes it
    app_tests_reference.py --help

Generate App writes <project>/Tests/ beside the app (App Tests Generator.incl):

    Test Plan.md, Test Plan.html   the manual test plan: the app, each page, each business rule - steps, the expected
                                   result, Pass / Fail (plan(), markdown(), html() here)
    <App> Tests.fbeproj            an FB project: the app's data runtime, its rules and App Tests.incl, which drives the
                                   app's own data interface (AppDataList / AppDataSave / AppDataRemove) through every
                                   entity: the list reads; a new record is saved, reads back with its values, is changed,
                                   is deleted; each sum and count rule moves its parent's total by the new record's share and
                                   back (run() here: the same steps, the same order, the same record values)
    testharness.json, run_tests.sh the Imagery Testing Harness suite: the built test app run once per entity

The FB test app works on a copy of a Lite app's database and on the server itself for a Professional one (a test record
is made, then deleted). run() follows src/Runtime/App Tests.incl step by step; the record a test saves is made by
new_record(), the field it changes by edit_field(), the rules it checks by aggregate_rules() - one function each in FB.
"""
import html as htmllib
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sqlite_model  # noqa: E402
import logic_reference  # noqa: E402
from rules_ai_reference import describe  # noqa: E402


# ------------------------------------------------------------------ the model (Model.json's resources)

def type_class(sql_type):
    """AppTestsTypeClass: text | integer | number | boolean | date | datetime | time | binary"""
    t = (sql_type or '').upper()
    if 'BOOL' in t or t == 'BIT':
        return 'boolean'
    if 'DATETIME' in t or 'TIMESTAMP' in t:
        return 'datetime'
    if 'DATE' in t:
        return 'date'
    if 'TIME' in t:
        return 'time'
    if 'BLOB' in t or 'BINARY' in t or 'IMAGE' in t:
        return 'binary'
    if 'INT' in t:
        return 'integer'
    if any(w in t for w in ('REAL', 'FLOA', 'DOUB', 'DEC', 'NUM', 'MONEY', 'CURRENCY')):
        return 'number'
    return 'text'


def max_length(sql_type):
    """AppTestsMaxLength: VARCHAR(40) -> 40; 0 when the type names none"""
    m = re.search(r'\(\s*(\d+)', sql_type or '')
    return int(m.group(1)) if m else 0


def model_from_sqlite(path, rules=()):
    """Model.json's resources for a database, as the Studio writes them (the fields' "derived" from the rules)."""
    derived = {(r['entity'], r['attr']) for r in rules if r.get('enabled', True) and r.get('attr')
               and r['kind'] in ('formula', 'sum', 'count', 'copy')}
    resources = []
    for name, entity in sqlite_model.read_model(path).items():
        fields = []
        for a in entity['attributes']:
            f = {'name': a['name'], 'title': a['name'], 'type': a.get('type') or '', 'pk': a.get('pk', 0),
                 'notnull': bool(a.get('notnull'))}
            if (name, a['name']) in derived:
                f['derived'] = True
            fields.append(f)
        resources.append({'name': name, 'kind': entity.get('kind', 'table'), 'fields': fields,
                          'keys': entity.get('keys', []), 'keyKind': entity.get('keyKind', 'none'),
                          'relationships': entity.get('relationships', [])})
    return resources


def entity(model, name):
    return next((r for r in model if r['name'] == name), None)


def fks_of(resource):
    return {fk for rel in resource.get('relationships', []) if rel['direction'] == 'toone' for fk in rel['fks']}


def key_generated(resource):
    return resource.get('keyKind') in ('identity', 'autoincrement')


# ------------------------------------------------------------------ a test record

def test_value(cls, length, stamp, numeric_value=1):
    """AppTestsValue: the value a test puts in a field of this class"""
    if cls == 'text':
        text = f'Test {stamp}'
        return text[:length] if length > 0 else text
    if cls in ('integer', 'boolean'):
        return numeric_value if cls == 'integer' else 0
    if cls == 'number':
        return float(numeric_value)
    if cls == 'date':
        return '20' + stamp[:2] + '-' + stamp[2:4] + '-' + stamp[4:6]
    if cls == 'datetime':
        return '20' + stamp[:2] + '-' + stamp[2:4] + '-' + stamp[4:6] + ' 12:00:00'
    if cls == 'time':
        return '12:00:00'
    return None


def unique_key(field, rows, stamp):
    """AppTestsUniqueKey: an assigned key no row has - text: T + a number; numbers: the largest + 1"""
    name, cls = field['name'], type_class(field['type'])
    taken = {str(r.get(name)) for r in rows}
    if cls in ('integer', 'number'):
        top = max([int(float(r[name])) for r in rows if isinstance(r.get(name), (int, float))] or [0])
        return top + 1
    length = max_length(field['type'])
    n = int(stamp[-4:]) if stamp[-4:].isdigit() else 1
    for i in range(1000):
        text = f'T{(n + i) % 10000:04d}'
        if length > 0:
            text = text[-length:] if length < len(text) else text
        if text not in taken:
            return text
    return None


def same_key(a, b, keys):
    return all(str(a.get(k)) == str(b.get(k)) for k in keys)


def new_record(model, name, cache, stamp):
    """AppTestsNewRecord: (record, why not). Every field a value but a generated key and a derived field; each parent
    role its first record (a key made of parents' keys: the first combination no record has yet)."""
    resource = entity(model, name)
    record = {}
    keys = resource.get('keys', [])
    rels = [r for r in resource.get('relationships', []) if r['direction'] == 'toone']
    fields = {f['name']: f for f in resource['fields']}
    # the parents: each role its first record
    for rel in rels:
        parents = cache.get(rel['resource']) or []
        if not parents:
            if any(fields.get(fk, {}).get('notnull') or fk in keys for fk in rel['fks']):
                return None, f'no {rel["resource"]} to attach it to'
            continue
        for fk, pk in zip(rel['fks'], rel['parentKeys']):
            record[fk] = parents[0].get(pk)
    # a key made of parents' keys: the last such role's records tried in turn, until no record has the key
    key_rels = [r for r in rels if any(fk in keys for fk in r['fks'])]
    if keys and not key_generated(resource) and key_rels and all(k in fks_of(resource) for k in keys):
        rel, rows = key_rels[-1], cache.get(name) or []
        found = False
        for parent in cache.get(rel['resource']) or []:
            for fk, pk in zip(rel['fks'], rel['parentKeys']):
                record[fk] = parent.get(pk)
            if not any(same_key(record, row, keys) for row in rows):
                found = True
                break
        if not found:
            return None, 'every key it could have is taken'
    for f in resource['fields']:
        n, cls = f['name'], type_class(f['type'])
        if n in record or f.get('derived'):
            continue
        if n in keys:
            if key_generated(resource):
                continue
            value = unique_key(f, cache.get(name) or [], stamp)
            if value is None:
                return None, f'no free {n}'
            record[n] = value
            continue
        value = test_value(cls, max_length(f['type']), stamp)
        if value is not None:
            record[n] = value
    return record, None


def edit_field(model, name):
    """AppTestsEditField: the field a test changes - the first text field that is no key, no parent's key, not derived
    (else the first such number); None when there is none"""
    resource = entity(model, name)
    skip = set(resource.get('keys', [])) | fks_of(resource)
    candidates = [f for f in resource['fields'] if f['name'] not in skip and not f.get('derived')]
    for cls in ('text', 'integer', 'number'):
        for f in candidates:
            if type_class(f['type']) == cls:
                return f
    return None


def edited_value(field, stamp):
    cls = type_class(field['type'])
    if cls == 'text':
        return test_value('text', max_length(field['type']), 'E' + stamp)
    return test_value(cls, 0, stamp, 2)


def aggregate_rules(model, rules, name):
    """AppTestsAggregates: the enabled sum and count rules over a list of this entity, with no condition (a rule with
    a condition is in the test plan): each with its parent role on this entity"""
    out = []
    for r in rules:
        if not r.get('enabled', True) or r['kind'] not in ('sum', 'count') or r.get('where'):
            continue
        parent = entity(model, r['entity'])
        rel = next((x for x in (parent or {}).get('relationships', []) if x['name'] == r.get('list')
                    and x['direction'] == 'tomany'), None)
        if rel is None or rel['resource'] != name:
            continue
        out.append({'rule': r, 'parent': r['entity'], 'fks': rel['fks'], 'parentKeys': rel['parentKeys']})
    return out


def same_value(expected, actual, cls):
    """AppTestsSameValue: numbers by value, dates and times by their start, text as text"""
    if expected is None:
        return actual is None
    if actual is None:
        return False
    if cls in ('integer', 'number', 'boolean'):
        try:
            return abs(float(expected) - float(actual)) < 1e-6
        except (TypeError, ValueError):
            return False
    if cls in ('date', 'datetime', 'time'):
        return str(actual).startswith(str(expected)[:10])
    return str(expected) == str(actual)


def number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


# ------------------------------------------------------------------ the run (App Tests.incl)

class Results:
    def __init__(self):
        self.lines, self.passed, self.failed, self.skipped = [], 0, 0, 0

    def check(self, ok, text, detail=''):
        if ok:
            self.passed += 1
            self.lines.append(f'PASS  {text}')
        else:
            self.failed += 1
            self.lines.append(f'FAIL  {text}' + (f' - {detail}' if detail else ''))
        return ok

    def skip(self, text, why):
        self.skipped += 1
        self.lines.append(f'SKIP  {text} - {why}')

    def summary(self):
        return f'{self.passed} passed, {self.failed} failed, {self.skipped} skipped'


def find(rows, record, keys):
    return next((r for r in rows if same_key(r, record, keys)), None)


def run(app_data, model, rules, stamp, only=None):
    """AppTestsRun: every entity's list read, then each table's record made, read back, changed and deleted; each
    sum / count rule checked on the way. app_data: list(entity) -> (rows, message); save(entity, record, key) ->
    (record, message); remove(entity, key) -> message (message None when it worked) - AppDataList / Save / Remove."""
    res, cache = Results(), {}
    names = [r['name'] for r in model]
    for name in names:                                     # 1. every list (the parents' records for the new records)
        rows, message = app_data.list(name)
        cache[name] = rows or []
        if only is None or name == only:
            res.check(message is None, f'{name}: the list reads ({len(cache[name])} records)', message)
    for resource in model:                                 # 2. each table, a record through its life
        name = resource['name']
        if only is not None and name != only:
            continue
        if resource.get('kind') == 'view':
            res.skip(f'{name}: add, change, delete', 'a view is read only')
            continue
        keys = resource.get('keys', [])
        if not keys:
            res.skip(f'{name}: add, change, delete', 'it has no primary key')
            continue
        record, why = new_record(model, name, cache, stamp)
        if record is None:
            res.skip(f'{name}: add, change, delete', why)
            continue
        aggregates = aggregate_rules(model, rules, name)
        before = {}
        for agg in aggregates:                             # each total as it is before the new record
            rows, message = app_data.list(agg['parent'])
            cache[agg['parent']] = rows or []
            parent = find(cache[agg['parent']], {pk: record.get(fk) for fk, pk in zip(agg['fks'], agg['parentKeys'])}, agg['parentKeys'])
            before[id(agg)] = None if parent is None else number(parent.get(agg['rule']['attr']))
        sent = dict(record)
        saved, message = app_data.save(name, dict(record), None)
        if message is not None:
            res.skip(f'{name}: add, change, delete', f'the new record was refused: {message}')
            continue
        res.check(True, f'{name}: a new record is saved')
        key = {k: saved.get(k) for k in keys}
        rows, message = app_data.list(name)
        row = find(rows or [], key, keys)
        fields = {f['name']: f for f in resource['fields']}
        wrong = [n for n, v in sent.items() if row is not None and not same_value(v, row.get(n), type_class(fields[n]['type']))]
        res.check(row is not None and not wrong, f'{name}: the new record reads back with its values',
                  'not found' if row is None else 'different: ' + ', '.join(wrong))
        if row is None:
            continue
        for agg in aggregates:                             # each total moved by the new record's share
            r = agg['rule']
            share = 1.0 if r['kind'] == 'count' else number(row.get(r.get('childAttr')))
            label = f'{r["entity"]}.{r["attr"]} ({describe(r)}) takes the new {name}'
            if before[id(agg)] is None:
                res.skip(label, f'its {r["entity"]} was not found')
                continue
            rows, message = app_data.list(agg['parent'])
            parent = find(rows or [], {pk: row.get(fk) for fk, pk in zip(agg['fks'], agg['parentKeys'])}, agg['parentKeys'])
            after = None if parent is None else number(parent.get(r['attr']))
            res.check(after is not None and abs(after - (before[id(agg)] + share)) < 1e-6, label,
                      f'{before[id(agg)]} + {share} expected, {after} found')
        field = edit_field(model, name)                    # 3. a change
        if field is None:
            res.skip(f'{name}: a change is saved', 'no field a test can change')
        else:
            changed = dict(row)
            changed[field['name']] = edited_value(field, stamp)
            for f in resource['fields']:
                if f.get('derived'):
                    changed.pop(f['name'], None)
            saved, message = app_data.save(name, changed, key)
            if res.check(message is None, f'{name}: a change to {field["name"]} is saved', message):
                rows, message = app_data.list(name)
                again = find(rows or [], key, keys)
                res.check(again is not None and same_value(changed[field['name']], again.get(field['name']), type_class(field['type'])),
                          f'{name}: the change reads back', 'not found' if again is None else f'{again.get(field["name"])!r}')
        message = app_data.remove(name, key)               # 4. the delete
        if res.check(message is None, f'{name}: the record is deleted', message):
            rows, message = app_data.list(name)
            res.check(find(rows or [], key, keys) is None, f'{name}: the deleted record is gone')
            for agg in aggregates:                         # each total back where it was
                r = agg['rule']
                if before[id(agg)] is None:
                    continue
                rows, message = app_data.list(agg['parent'])
                parent = find(rows or [], {pk: row.get(fk) for fk, pk in zip(agg['fks'], agg['parentKeys'])}, agg['parentKeys'])
                after = None if parent is None else number(parent.get(r['attr']))
                res.check(after is not None and abs(after - before[id(agg)]) < 1e-6,
                          f'{r["entity"]}.{r["attr"]} is back after the delete', f'{before[id(agg)]} expected, {after} found')
    res.lines.append(f'Done: {res.summary()}')
    return res


class LiteData:
    """App Data Lite.incl over the reference engine: list, save (LogicInsert / LogicUpdate), remove (LogicDelete)."""
    def __init__(self, data, logic):
        self.data, self.logic = data, logic

    def list(self, name):
        try:
            return self.data.fetch(name), None
        except Exception as e:  # noqa: BLE001 - the app says "could not be read"
            return [], f'{name} could not be read from the database. ({e})'

    def save(self, name, record, key):
        ok = self.logic.insert(name, record) if key is None else self.logic.update(name, record, key)
        if ok and key is None and logic_reference_key_missing(self.data, name, record):
            record.update(self.data.key_values(name, record))
        return record, (None if ok else self.logic.message)

    def remove(self, name, key):
        return None if self.logic.delete(name, key) else self.logic.message


def logic_reference_key_missing(data, name, record):
    return any(record.get(k) is None for k in data.keys(name))


# ------------------------------------------------------------------ the test plan (Test Plan.md / .html)

def field_titles(fields):
    return ', '.join(f.get('title') or f['name'] for f in fields) or '(none)'


def rule_steps(rule, model):
    """AppTestsRuleSteps: (steps, expected) for one rule, by its kind"""
    k, e = rule['kind'], rule['entity']
    attr = rule.get('attr')
    where = f' (only those where {rule["where"]})' if rule.get('where') else ''
    if k == 'sum':
        return (f'Open a {e}. Add a row to its {rule.get("list")}{where} with a {rule.get("childAttr")}; save. Then change '
                f'that {rule.get("childAttr")}; save. Then delete the row.',
                f'{e}.{attr} goes up by the row\'s {rule.get("childAttr")}, follows the change, and goes back down after the delete.')
    if k == 'count':
        return (f'Open a {e}. Add a row to its {rule.get("list")}{where}; save. Then delete it.',
                f'{e}.{attr} goes up by 1, then back down by 1.')
    if k == 'formula':
        deps = rule.get('dependsOn') or []
        what = ', '.join(deps) if deps else 'the values it is computed from'
        return (f'Open a {e}. Change {what}; save.',
                f'{e}.{attr} is computed again: {rule.get("expression") or describe(rule)}. It cannot be typed in.')
    if k == 'copy':
        return (f'Add a {e} to a {rule.get("role")}; save. Then change the {rule.get("role")}\'s {rule.get("parentAttr")}.',
                f'The new {e}\'s {attr} is the {rule.get("role")}\'s {rule.get("parentAttr")}; a later change to the '
                f'{rule.get("role")} does not change it (a copy is taken once).')
    if k == 'constraint':
        message = rule.get('message') or 'a message'
        return (f'Change a {e} so that this no longer holds: {rule.get("condition") or describe(rule)}; save.',
                f'The save is refused with "{message}" and nothing is changed.')
    if k == 'parentCheck':
        return (f'Add a {e} with no {rule.get("role")} (or one that does not exist); save.',
                f'The save is refused{": " + chr(34) + rule["message"] + chr(34) if rule.get("message") else ""}.')
    if k == 'deleteAction':
        action = rule.get('action')
        result = {'prevent': f'The delete is refused while it has {rule.get("list")} rows'
                             f'{": " + chr(34) + rule["message"] + chr(34) if rule.get("message") else ""}.',
                  'cascade': f'Its {rule.get("list")} rows are deleted with it.',
                  'nullify': f'Its {rule.get("list")} rows stay, no longer pointing to it.'}.get(action, 'As the rule says.')
        return (f'Delete a {e} that has {rule.get("list")} rows.', result)
    return (f'Do what the rule reacts to on a {e}.', describe(rule))


def page_list(model, pages):
    """The app's pages, as App Generator.incl's AppPageSpecs makes them: the pages designed, else one per entity."""
    designed = (pages or {}).get('pages') or []
    out = []
    for page in designed:
        parts = [p for p in page.get('parts', []) if entity(model, p.get('entity'))]
        if parts:
            out.append({'title': page.get('title') or parts[0]['entity'], 'parts': parts})
    if out:
        return out
    return [{'title': r['name'], 'parts': [{'entity': r['name'], 'display': 'listDetail'}]} for r in model]


def plan(model, rules, pages, edition, project):
    """AppTestsPlan: the sections of the test plan, each {title, intro, cases: [{id, title, steps, expected}]}"""
    rules = [r for r in (rules or []) if r.get('enabled', True)]
    pro = edition == 'Professional'
    page_specs = page_list(model, pages)
    sections = []
    app = [('A1', 'The app opens', f'Build {project}.fbeproj in FutureBasic and run it.' + (' Sign in if the server asks.' if pro else ''),
            'The window opens on the first page. The navigation bar lists: ' + ', '.join(p['title'] for p in page_specs) + '.'),
           ('A2', 'Each page opens', 'Click each page in the navigation bar.', 'Each page shows its list; nothing is blank or cut off.'),
           ('A3', 'Light and dark', 'Choose each theme from the theme menu; switch macOS between Light and Dark.',
            'Every page stays readable in each one.'),
           ('A4', 'About', 'Choose About from the app menu.', 'The About box shows the app\'s About text.'),
           ('A5', 'Settings', 'Choose Settings… (⌘,).',
            'Professional: the server\'s address; Use connects to it.' if pro else
            'The database\'s folder: Choose…, Default, Show in Finder. The app opens the database in the folder chosen.')]
    if pro:
        app.append(('A6', 'Sign in', 'Quit and run the app again. Sign in with a wrong password, then the right one.',
                    'The wrong password is refused with a message; the right one opens the app. "Remember" keeps it in the Keychain.'))
    sections.append({'title': 'The app', 'intro': 'Before you start: ' + (
        'run the API Logic Server the app works with (a test server, not the live one: the tests add and delete records).'
        if pro else 'work on a copy of the database (Settings… names its folder): the tests add and delete records.'),
        'cases': [{'id': i, 'title': t, 'steps': s, 'expected': x} for i, t, s, x in app]})
    for n, page in enumerate(page_specs, 1):
        cases = []
        driver = entity(model, page['parts'][0]['entity'])
        shown = [f for f in driver['fields'] if not f.get('hidden')]
        keys = driver.get('keys', [])
        required = [f for f in shown if f.get('notnull') and f['name'] not in keys and not f.get('derived')]
        derived = [f for f in shown if f.get('derived')]
        rels = [r for r in driver.get('relationships', []) if r['direction'] == 'toone']
        editf = edit_field(model, driver['name'])
        text = next((f for f in shown if type_class(f['type']) == 'text' and f['name'] not in keys), None)

        def add(title, steps, expected):
            cases.append({'id': f'P{n}.{len(cases) + 1}', 'title': title, 'steps': steps, 'expected': expected})
        add('The list', f'Open {page["title"]} from the navigation bar.',
            f'The {driver["name"]} records are listed; the foot says "Rows 1-… of …".')
        add('Paging', 'Click Next, Last, Previous, First; set Max rows to 10.',
            'Each click shows the next / last / previous / first rows; Max rows changes how many rows a page shows.')
        add('Grid and Tiles', 'Switch the list between Grid and Tiles.', 'Tiles show the same records, three or four across.')
        if text:
            add('Search', f'Type the start of a {text.get("title") or text["name"]} in Search.', 'Only the records that match are listed.')
        add('Details', 'Click a record.', f'Its details show: {field_titles(shown)}.')
        add('New', f'Click New; fill in {field_titles(required) if required else "the fields"}; Save.',
            f'The new {driver["name"]} is in the list, with what you typed.')
        if required:
            add('Required', f'Click New; leave {required[0].get("title") or required[0]["name"]} empty; Save.',
                'The save is refused with a message saying what is missing; nothing is saved.')
        if editf:
            add('Change', f'Change {editf.get("title") or editf["name"]} on a record; Save; then Refresh.',
                'The change is still there after Refresh.')
        for rel in rels:
            fk = ', '.join(rel['fks'])
            add(f'{rel["name"]} lookup', f'On a record, look at {fk}; choose another {rel["resource"]} in it; Save.',
                f'{fk} shows the {rel["resource"]}\'s name, not its key; the record keeps the {rel["resource"]} chosen.')
        if derived:
            add('Computed fields', f'Try to type in {field_titles(derived)}.', 'They cannot be typed in: the business rules compute them.')
        add('Delete', 'Select a record you added; Delete; confirm.', 'The record is gone from the list.')
        for i, part in enumerate(page['parts'][1:], 1):
            follows = part.get('follows') or {}
            how = follows.get('how') if isinstance(follows, dict) else None
            src = page['parts'][follows['part']]['entity'] if isinstance(follows, dict) and isinstance(follows.get('part'), int) \
                and follows['part'] < len(page['parts']) else driver['name']
            what = {'children': f'only the {part["entity"]} rows of that {src}', 'parent': f'that {src}\'s {part["entity"]}',
                    'same': f'the same {part["entity"]} record', 'through': f'the {part["entity"]} records linked to it'}.get(how, f'every {part["entity"]}')
            add(f'Part {i + 1}: {part["entity"]}', f'Select a {src} in part {follows.get("part", 0) + 1 if isinstance(follows, dict) and isinstance(follows.get("part"), int) else 1}.',
                f'Part {i + 1} shows {what}.')
            if part.get('editable') and part.get('display') not in ('detail', 'tiles', 'map'):
                add(f'Part {i + 1}: rows', f'Add a row with +, change a cell, remove a row with -; then Save the page.',
                    'Every change is saved together; a change that a rule refuses saves none of them, with the message.')
        sections.append({'title': f'Page: {page["title"]}', 'intro': f'{page["title"]} shows ' + ', '.join(p['entity'] for p in page['parts']) + '.',
                         'cases': cases})
    if rules:
        cases = []
        for i, r in enumerate(rules, 1):
            steps, expected = rule_steps(r, model)
            cases.append({'id': f'R{i}', 'title': r.get('title') or describe(r), 'steps': steps, 'expected': expected})
        sections.append({'title': 'Business rules', 'intro': 'One case per rule kept in the Studio (Rules.json).' + (
            ' A Professional app\'s rules run on the server.' if pro else ''), 'cases': cases})
    sections.append({'title': 'Automated tests', 'intro': f'Open Tests/{project} Tests.fbeproj in FutureBasic, build and run it: each entity\'s '
                     'list read, a record added, read back, changed and deleted, and each sum and count rule checked - PASS / FAIL in its window '
                     'and in Tests/Results.txt. Or run Tests/run_tests.sh, or load the Tests folder in the Imagery Testing Harness '
                     '(testharness.json).', 'cases': []})
    return sections


def markdown(sections, project, edition):
    out = [f'# {project} - test plan', '',
           f'Generated by App Builder for FutureBasic ({edition} edition). Mark each case Pass or Fail; write what you saw under a Fail.', '']
    for s in sections:
        out += [f'## {s["title"]}', '', s['intro'], '']
        if s['cases']:
            out += ['| # | Test | Steps | Expected | Pass / Fail |', '|---|---|---|---|---|']
            for c in s['cases']:
                cell = [c['id'], c['title'], c['steps'], c['expected']]
                out.append('| ' + ' | '.join(x.replace('|', '\\|') for x in cell) + ' | ☐ Pass ☐ Fail |')
            out.append('')
    return '\n'.join(out)


def html(sections, project, edition):
    e = htmllib.escape
    out = ['<!DOCTYPE html>', '<html lang="en"><head><meta charset="utf-8">',
           f'<title>{e(project)} - test plan</title>', '<style>',
           ':root { color-scheme: light dark; --line: #c8c8cc; --head: #f2f2f5; }',
           '@media (prefers-color-scheme: dark) { :root { --line: #48484c; --head: #2a2a2e; } }',
           'body { font: 14px -apple-system, system-ui, sans-serif; margin: 24px; }',
           'table { border-collapse: collapse; width: 100%; margin-bottom: 24px; }',
           'th, td { border: 1px solid var(--line); padding: 6px 8px; text-align: left; vertical-align: top; }',
           'th { background: var(--head); } td.id { white-space: nowrap; } td.mark { white-space: nowrap; }',
           '@media print { h2 { break-after: avoid; } tr { break-inside: avoid; } }', '</style></head><body>',
           f'<h1>{e(project)} - test plan</h1>',
           f'<p>Generated by App Builder for FutureBasic ({e(edition)} edition). Mark each case Pass or Fail; '
           'write what you saw under a Fail. Print it, or save it as a PDF (File &gt; Print &gt; PDF).</p>']
    for s in sections:
        out += [f'<h2>{e(s["title"])}</h2>', f'<p>{e(s["intro"])}</p>']
        if s['cases']:
            out.append('<table><tr><th>#</th><th>Test</th><th>Steps</th><th>Expected</th><th>Pass / Fail</th></tr>')
            for c in s['cases']:
                out.append(f'<tr><td class="id">{e(c["id"])}</td><td>{e(c["title"])}</td><td>{e(c["steps"])}</td>'
                           f'<td>{e(c["expected"])}</td><td class="mark">&#9744; Pass &#9744; Fail</td></tr>')
            out.append('</table>')
    out.append('</body></html>')
    return '\n'.join(out)


# ------------------------------------------------------------------ the Testing Harness suite

def harness(project, model):
    """testharness.json: the built test app, once for every entity, once per entity"""
    cases = [{'name': 'Every entity: list, add, change, delete, rules', 'command': ['sh', 'run_tests.sh'],
              'category': 'Integration', 'timeout': 900}]
    for r in model:
        cases.append({'name': f'{r["name"]}: list, add, change, delete', 'command': ['sh', 'run_tests.sh', '--only', r['name']],
                      'category': 'Integration', 'timeout': 300})
    return {'suite': f'{project} Tests', 'short': project, 'only': True, 'cases': cases}


# ------------------------------------------------------------------ checks

def northwind_rules():
    """Rules.json rules for the engine's Northwind check-credit logic (logic_reference.aggregate_scenarios)"""
    return [
        {'id': 'f1', 'kind': 'formula', 'entity': 'OrderDetail', 'attr': 'Amount', 'expression': 'Quantity * UnitPrice',
         'dependsOn': ['Quantity', 'UnitPrice'], 'enabled': True},
        {'id': 'f2', 'kind': 'formula', 'entity': 'OrderDetail', 'attr': 'ShippedDate', 'expression': 'Order.ShippedDate',
         'dependsOn': ['Order.ShippedDate'], 'enabled': True},
        {'id': 's1', 'kind': 'sum', 'entity': 'Order', 'attr': 'AmountTotal', 'list': 'OrderDetailList', 'childAttr': 'Amount', 'enabled': True},
        {'id': 'c1', 'kind': 'count', 'entity': 'Order', 'attr': 'OrderDetailCount', 'list': 'OrderDetailList', 'enabled': True},
        {'id': 's2', 'kind': 'sum', 'entity': 'Customer', 'attr': 'Balance', 'list': 'OrderList', 'childAttr': 'AmountTotal',
         'where': 'ShippedDate is empty', 'enabled': True},
        {'id': 'k1', 'kind': 'constraint', 'entity': 'Customer', 'condition': 'Balance <= CreditLimit',
         'message': 'Customer balance exceeds credit limit', 'enabled': True},
    ]


def engine(path, leave_out=()):
    data = logic_reference.Data(path)
    logic = logic_reference.Logic(data)
    n = logic_reference.Logic.number
    unshipped = lambda lr: lr['row'].get('ShippedDate') is None                                   # noqa: E731
    logic.formula('OrderDetail', 'Amount', lambda lr: n(lr, 'Quantity') * n(lr, 'UnitPrice'), ['Quantity', 'UnitPrice'])
    logic.formula('OrderDetail', 'ShippedDate', lambda lr: logic.parent_value(lr, 'Order', 'ShippedDate'), ['Order.ShippedDate'])
    if 'sum' not in leave_out:
        logic.sum('Order', 'AmountTotal', 'OrderDetailList', 'Amount')
    logic.count('Order', 'OrderDetailCount', 'OrderDetailList')
    logic.sum('Customer', 'Balance', 'OrderList', 'AmountTotal', unshipped)
    logic.constraint('Customer', lambda lr: n(lr, 'Balance') <= n(lr, 'CreditLimit') or lr['row'].get('CreditLimit') is None,
                     'Customer balance ({row.Balance}) exceeds credit limit ({row.CreditLimit})')
    assert logic.activate(), logic.log
    return data, logic


def test(db):
    failures = []

    def ok(name, cond, detail=''):
        print(('PASS  ' if cond else 'FAIL  ') + name + ('' if cond else f'   [{detail}]'))
        if not cond:
            failures.append(name)

    rules = northwind_rules()
    ok('type classes', [type_class(t) for t in ('INTEGER', 'VARCHAR(40)', 'DECIMAL(10,2)', 'DATE', 'DATETIME', 'BOOLEAN', 'BLOB', 'Decimal', 'INT')]
       == ['integer', 'text', 'number', 'date', 'datetime', 'boolean', 'binary', 'number', 'integer'])
    ok('a text field\'s length', max_length('NVARCHAR(5)') == 5 and max_length('TEXT') == 0)
    work = tempfile.mkdtemp()
    try:
        copy = os.path.join(work, 'northwind.sqlite')
        shutil.copy(db, copy)
        model = model_from_sqlite(copy, rules)
        ok('the model: Amount derived, Balance derived', any(f.get('derived') for f in entity(model, 'OrderDetail')['fields'] if f['name'] == 'Amount')
           and any(f.get('derived') for f in entity(model, 'Customer')['fields'] if f['name'] == 'Balance'))
        data, logic = engine(copy)
        cache = {r['name']: data.fetch(r['name']) for r in model}
        rec, why = new_record(model, 'OrderDetail', cache, '261210153000')
        ok('a new OrderDetail: its Order and Product the first ones, no Amount (derived), no Id (generated)',
           rec and rec['OrderId'] == cache['Order'][0]['Id'] and rec['ProductId'] == cache['Product'][0]['Id']
           and 'Amount' not in rec and 'Id' not in rec and rec['Quantity'] == 1, rec or why)
        rec, why = new_record(model, 'Customer', cache, '261210153000')
        ok('a new Customer: an assigned text key no Customer has', rec and rec['Id'] not in {c['Id'] for c in cache['Customer']}
           and 'Balance' not in rec, rec or why)
        ok('the field a test changes: the first text field (Order: not its CustomerId)', edit_field(model, 'Order')['name'] not in ('Id', 'CustomerId'))
        aggs = aggregate_rules(model, rules, 'OrderDetail')
        ok('OrderDetail\'s sums and counts: Order.AmountTotal and Order.OrderDetailCount; Customer.Balance has a condition, so not here',
           sorted(a['rule']['attr'] for a in aggregate_rules(model, rules, 'OrderDetail')) == ['AmountTotal', 'OrderDetailCount']
           and aggregate_rules(model, rules, 'Order') == [], [a['rule']['attr'] for a in aggs])
        # a key made of parents' keys: the first combination no record has
        model_k = [{'name': 'P', 'kind': 'table', 'fields': [{'name': 'Id', 'type': 'INTEGER', 'pk': 1}], 'keys': ['Id'], 'keyKind': 'autoincrement', 'relationships': []},
                   {'name': 'Q', 'kind': 'table', 'fields': [{'name': 'Id', 'type': 'INTEGER', 'pk': 1}], 'keys': ['Id'], 'keyKind': 'autoincrement', 'relationships': []},
                   {'name': 'PQ', 'kind': 'table', 'fields': [{'name': 'PId', 'type': 'INTEGER', 'pk': 1}, {'name': 'QId', 'type': 'INTEGER', 'pk': 2}],
                    'keys': ['PId', 'QId'], 'keyKind': 'assigned',
                    'relationships': [{'name': 'P', 'direction': 'toone', 'resource': 'P', 'fks': ['PId'], 'parentKeys': ['Id']},
                                      {'name': 'Q', 'direction': 'toone', 'resource': 'Q', 'fks': ['QId'], 'parentKeys': ['Id']}]}]
        rec, why = new_record(model_k, 'PQ', {'P': [{'Id': 1}], 'Q': [{'Id': 7}, {'Id': 8}, {'Id': 9}], 'PQ': [{'PId': 1, 'QId': 7}, {'PId': 1, 'QId': 8}]}, '261210153000')
        ok('a key made of parents\' keys: the first pair no record has', rec == {'PId': 1, 'QId': 9}, rec or why)
        rec, why = new_record(model_k, 'PQ', {'P': [{'Id': 1}], 'Q': [{'Id': 7}], 'PQ': [{'PId': 1, 'QId': 7}]}, '261210153000')
        ok('every key taken: not added, and why', rec is None and 'taken' in why, why)
        rec, why = new_record(model_k, 'PQ', {'P': [], 'Q': [{'Id': 7}], 'PQ': []}, '261210153000')
        ok('no parent to attach it to: not added, and why', rec is None and 'no P' in why, why)

        res = run(LiteData(data, logic), model, rules, '261210153000')
        print('\n'.join('      ' + line for line in res.lines if not line.startswith('PASS')))
        ok(f'the run on Northwind (Lite): {res.summary()}', res.failed == 0 and res.passed > 40, [l for l in res.lines if l.startswith('FAIL')])
        ok('the run checks Order.AmountTotal and Order.OrderDetailCount, up and back',
           sum(1 for l in res.lines if l.startswith('PASS  Order.AmountTotal')) == 2 and sum(1 for l in res.lines if l.startswith('PASS  Order.OrderDetailCount')) == 2)
        ok('a view is listed, not changed', any(l.startswith('SKIP  ProductDetails_View') for l in res.lines))
        left = {r['name']: len(data.fetch(r['name'])) for r in model}
        ok('the run leaves every table as it found it', left == {k: len(v) for k, v in cache.items()},
           {k: (len(cache[k]), left[k]) for k in left if left[k] != len(cache[k])})
        one = run(LiteData(data, logic), model, rules, '261210153001', only='OrderDetail')
        ok('--only OrderDetail: that entity\'s tests and nothing else', one.failed == 0 and all('OrderDetail' in l or 'Order.' in l or l.startswith('Done') for l in one.lines), one.lines)
        data.db.close() if hasattr(data, 'db') else None

        copy2 = os.path.join(work, 'northwind2.sqlite')
        shutil.copy(db, copy2)
        data2, logic2 = engine(copy2, leave_out=('sum',))
        broken = run(LiteData(data2, logic2), model, rules, '261210153000', only='OrderDetail')
        ok('a sum rule missing from the app: the test fails it', any(l.startswith('FAIL  Order.AmountTotal') for l in broken.lines), broken.lines)

        sections = plan(model, rules, None, 'Lite', 'Northwind')
        titles = [s['title'] for s in sections]
        ok('the plan: the app, a page per entity, the rules, the automated tests', titles[0] == 'The app' and 'Page: OrderDetail' in titles
           and titles[-2:] == ['Business rules', 'Automated tests'], titles)
        rule_cases = sections[-2]['cases']
        ok('a case per rule, the sum\'s expected result names its total', len(rule_cases) == len(rules)
           and 'Order.AmountTotal goes up by' in rule_cases[2]['expected'], rule_cases[2])
        od = next(s for s in sections if s['title'] == 'Page: OrderDetail')
        ok('OrderDetail\'s page: its lookups and its computed Amount', any(c['title'] == 'Order lookup' for c in od['cases'])
           and any(c['title'] == 'Computed fields' and 'Amount' in c['steps'] for c in od['cases']), [c['title'] for c in od['cases']])
        pages = {'pages': [{'title': 'Invoice', 'parts': [{'entity': 'Order', 'display': 'listDetail'},
                                                           {'entity': 'OrderDetail', 'display': 'list', 'editable': True,
                                                            'follows': {'part': 0, 'how': 'children'}}]}]}
        pro = plan(model, rules, pages, 'Professional', 'Northwind')
        inv = pro[1]
        ok('designed pages (Professional): the Invoice page, its lines follow the order, rows saved together',
           [s['title'] for s in pro][:2] == ['The app', 'Page: Invoice'] and any('only the OrderDetail rows of that Order' in c['expected'] for c in inv['cases'])
           and any(c['title'] == 'Part 2: rows' for c in inv['cases']) and any(c['id'] == 'A6' for c in pro[0]['cases']), [c['title'] for c in inv['cases']])
        md, page = markdown(sections, 'Northwind', 'Lite'), html(sections, 'Northwind', 'Lite')
        ok('Markdown: a table per section, Pass / Fail on every case', md.count('| ☐ Pass ☐ Fail |') == sum(len(s['cases']) for s in sections))
        ok('HTML: the same cases, escaped, light and dark', page.count('&#9744; Pass') == sum(len(s['cases']) for s in sections)
           and 'prefers-color-scheme: dark' in page and '<script' not in page)
        suite = harness('Northwind', model)
        ok('testharness.json: one case for all, one per entity, each the built test app', len(suite['cases']) == len(model) + 1
           and suite['cases'][1]['command'] == ['sh', 'run_tests.sh', '--only', model[0]['name']])
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print(f'\n{"all checks passed" if not failures else str(len(failures)) + " failed"}')
    return 0 if not failures else 1


def main(argv):
    if len(argv) < 2 or argv[1] in ('-h', '--help'):
        print(__doc__)
        return 0
    if argv[1] == '--test' and len(argv) > 2:
        return test(argv[2])
    if argv[1] == '--plan' and len(argv) > 2:
        rules = []
        if '--rules' in argv:
            rules = json.load(open(argv[argv.index('--rules') + 1])).get('rules', [])
        src = argv[2]
        model = json.load(open(src))['resources'] if src.endswith('.json') else model_from_sqlite(src, rules)
        sections = plan(model, rules, None, 'Lite', os.path.splitext(os.path.basename(src))[0])
        print(html(sections, 'App', 'Lite') if '--html' in argv else markdown(sections, 'App', 'Lite'))
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
