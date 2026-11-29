#!/usr/bin/env python3
"""
rules_ai_reference - rules written as sentences, translated by Claude: the reference for App Builder's Rules page.

    rules_ai_reference.py --test <db.sqlite>                       offline tests, recorded answers (run_tests.sh)
    rules_ai_reference.py --request <db.sqlite> "<sentence>"       the request the Studio sends, as JSON (no key needed)
    rules_ai_reference.py --live <db.sqlite> "<sentence>"          send it (ANTHROPIC_API_KEY), print the rules and the FB

The FB port is src/AppBuilder/AI Connector.incl (the request, the answer) and src/AppBuilder/Rules Model.incl (the
model as text, the rules from an answer, the check, Rules.json, Studio Rules.incl); same names, same JSON:
    model_text           RulesModelText
    user_message         RulesUserMessage
    request_body         AIRequestBody
    read_answer          AIReadAnswer
    rules_from_answer    RulesFromAnswer
    check_rule           RulesCheckRule
The prompt and the answer's JSON schema are templates (src/Templates/AI/Rules Prompt.md, Rules Answer Schema.json),
copied into the workspace like the others, so the author can tune the prompt without rebuilding the Studio.
Design: docs/design/AI Assistant Design.md. A tool that runs here: nothing of it goes into the Studio or an app.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import rules_bridge  # noqa: E402
import sqlite_model  # noqa: E402

TEMPLATES = os.path.join(ROOT, 'src', 'Templates', 'AI')
API_URL = 'https://api.anthropic.com/v1/messages'
API_VERSION = '2026-10-21'
API_BETA = 'server-side-fallback-2026-07-01'      # fallbacks "default": a declined request is answered by another model
MODEL = 'claude-opus-5-5'
MAX_TOKENS = 16000
EFFORT = 'high'
TIMEOUT_SECONDS = 300
RULE_FIELDS = ('title', 'attr', 'list', 'childAttr', 'role', 'parentAttr', 'where', 'body', 'expression', 'condition',
               'message', 'action')
FB_FIELDS = ('where', 'body', 'expression', 'condition')


def prompt_text():
    with open(os.path.join(TEMPLATES, 'Rules Prompt.md')) as f:
        return f.read()


def answer_schema():
    with open(os.path.join(TEMPLATES, 'Rules Answer Schema.json')) as f:
        return json.load(f)


# ------------------------------------------------------------------ what the AI is told

def model_text(resources):
    """The model, as the prompt shows it: tables in name order; attributes in column order with their declared type;
    each table's parents (role, through which key) and child lists. Views are left out (no rules on them)."""
    lines = []
    for name in sorted(resources):
        r = resources[name]
        if r.get('kind', 'table') != 'table':
            continue
        keys = r.get('keys') or []
        lines.append(f'{name} (key: {", ".join(keys) if keys else "none"})')
        for a in r.get('attributes', []):
            notes = []
            if a['name'] in keys:
                notes.append('key')
            if a.get('notnull') and a['name'] not in keys:
                notes.append('required')
            kind = (a.get('type') or '').strip() or 'no type'
            lines.append(f'  {a["name"]} {kind}' + (f', {", ".join(notes)}' if notes else ''))
        for rel in r.get('relationships', []):
            through = ', '.join(rel.get('fks') or [])
            if rel['direction'] == 'toone':
                lines.append(f'  parent {rel["resource"]}: role {rel["name"]}, through {through}')
            else:
                lines.append(f'  child list {rel["name"]}: {rel["resource"]} rows, through their {through}')
    return '\n'.join(lines)


def rule_line(rule):
    target = rule.get('attr') or rule.get('role') or rule.get('list') or ''
    head = f'[{rule.get("kind")}] {rule.get("entity")}' + (f'.{target}' if target else '')
    return f'- {head}: {rule.get("sentence") or rule.get("title") or ""}'


def user_message(resources, approved, sentence, exchanges=()):
    """The user turn: the model, the rules already approved, the sentence, and any question asked and answered."""
    parts = ['The model:', model_text(resources), '', 'Rules already approved:']
    shown = [r for r in approved if r.get('enabled', True)]
    parts += [rule_line(r) for r in shown] if shown else ['none']
    parts += ['', 'The sentence:', sentence.strip()]
    for question, answer in exchanges:
        parts += ['', f'You asked: {question.strip()}', f'The developer answered: {answer.strip()}']
    return '\n'.join(parts)


def request_body(system, message, schema):
    return {
        'model': MODEL,
        'max_tokens': MAX_TOKENS,
        'system': system,
        'messages': [{'role': 'user', 'content': message}],
        'output_config': {'effort': EFFORT, 'format': {'type': 'json_schema', 'schema': schema}},
        'fallbacks': 'default',
    }


def request_headers(key):
    return {'content-type': 'application/json', 'x-api-key': key, 'anthropic-version': API_VERSION,
            'anthropic-beta': API_BETA}


# ------------------------------------------------------------------ what comes back

def read_answer(status, body):
    """(answer, problem): the answer's JSON, or why there is none, in words for the developer."""
    try:
        doc = json.loads(body) if isinstance(body, (str, bytes)) else body
    except ValueError:
        doc = None
    if status != 200:
        message = ''
        if isinstance(doc, dict) and isinstance(doc.get('error'), dict):
            message = doc['error'].get('message') or ''
        if status == 401:
            return None, 'The API key was refused. Enter it again with AI Key... (console.anthropic.com, API Keys).'
        if status == 429:
            return None, 'Too many requests just now. Try again in a minute.'
        if status in (500, 529) or status >= 502:
            return None, f'The AI service is busy or unavailable (HTTP {status}). Try again shortly.'
        return None, f'The AI service refused the request (HTTP {status}): {message}'.rstrip(': ')
    if not isinstance(doc, dict):
        return None, 'The AI service answered with something that is not JSON.'
    stop = doc.get('stop_reason')
    if stop == 'refusal':
        return None, 'The AI declined to answer this sentence. Rephrase it in the model\'s words.'
    if stop == 'max_tokens':
        return None, 'The answer was cut short. Split the sentence into simpler ones.'
    text = ''.join(b.get('text', '') for b in doc.get('content', []) if b.get('type') == 'text')
    try:
        answer = json.loads(text)
    except ValueError:
        return None, 'The answer was not in the expected form. Try again.'
    if not isinstance(answer, dict) or answer.get('outcome') not in ('rules', 'question', 'cannot'):
        return None, 'The answer was not in the expected form. Try again.'
    if answer['outcome'] == 'rules' and not answer.get('rules'):
        answer['outcome'] = 'cannot'
    return answer, None


def unique_id(rule, taken):
    target = rule.get('attr') or rule.get('role') or rule.get('list') or 'rule'
    base = f'{rule["kind"]}-{rule["entity"]}-{target}'
    rid, n = base, 2
    while rid in taken:
        rid, n = f'{base}-{n}', n + 1
    taken.add(rid)
    return rid


def rules_from_answer(answer, sentence, existing, day):
    """The answer's rules as Rules.json rules: the fields used (empty ones dropped), an id of their own, the sentence
    they came from, origin "ai" and the day; switched on (they are approved before they are saved)."""
    taken = {r.get('id') for r in existing}
    out = []
    for a in answer.get('rules', []):
        rule = {'kind': a.get('kind', ''), 'entity': a.get('entity', '')}
        for field in RULE_FIELDS:
            value = a.get(field) or ''
            if isinstance(value, str) and value.strip():
                rule[field] = value.replace('\r\n', '\n').replace('\r', '\n').strip('\n') if field == 'body' else value.strip()
        rule['id'] = unique_id(rule, taken)
        rule.update({'enabled': True, 'sentence': sentence.strip(), 'origin': 'ai', 'approved': day})
        out.append(rule)
    return out


# ------------------------------------------------------------------ the check

# what a rule's FB may not do: a rule only reads and computes (the Rules page shows the code; this stops the obvious)
FORBIDDEN_LINE = re.compile(r'(?im)^\s*(local\s+fn|void\s+local\s+fn|end\s+fn|include\b|toolbox\b|#|BeginC|EndC|cln\b|:)')
FORBIDDEN_WORD = re.compile(r'(?i)\b(FileManager\w*|URLSession\w*|NSTask|unix|shell|kill|open\s+"|system\s*\(|'
                            r'BeginCFunction|BeginCCode|EndC)\b')


def fb_names(code):
    """The attributes FB code reads: own ('Attr', None) and through a parent ('Attr', 'Role')."""
    found = []
    for m in rules_bridge.PDEP_RE.finditer(code or ''):
        found.append((m.group(2), m.group(1)))
    for m in rules_bridge.DEP_RE.finditer(code or ''):
        found.append((m.group(1), None))
    return found


def check_rule(rule, model):
    """What is wrong with one rule ([] when nothing): the bridge's check (kinds, names, relationships, cycles with
    itself), every name its FB reads, and what its FB may not do."""
    problems = [p['message'] for p in rules_bridge.check([dict(rule)], model)]
    entity = rule.get('entity')
    if problems or not model.has(entity):
        return problems
    for field in FB_FIELDS:
        code = rule.get(field) or ''
        if not code:
            continue
        if field != 'body' and '\n' in code.strip():
            problems.append(f'{field} must be one expression on one line')
        if FORBIDDEN_LINE.search(code) or FORBIDDEN_WORD.search(code):
            problems.append(f'{field} does more than read and compute (a declaration, an include, C, files or the '
                            'network): not allowed in a rule')
        owner = entity
        if field == 'where':
            rel = model.relationship(entity, rule.get('list'))
            owner = rel['resource'] if rel else None
        if owner is None:
            continue
        for attr, role in fb_names(code):
            if role is None:
                if not model.has(owner, attr):
                    problems.append(f'{field} reads {owner}.{attr}, which is not in the model')
                continue
            rel = model.relationship(owner, role)
            if rel is None or rel['direction'] != 'toone':
                problems.append(f'{field} reads the parent {role} of {owner}, which the model does not have')
            elif not model.has(rel['resource'], attr):
                problems.append(f'{field} reads {rel["resource"]}.{attr} (through {role}), which is not in the model')
    if rule.get('kind') == 'formula' and not (rule.get('expression') or '').strip():
        problems.append('a formula needs its expression (the value)')
    if rule.get('kind') == 'constraint' and not (rule.get('condition') or '').strip():
        problems.append('a constraint needs its condition')
    return problems


def describe(rule):
    """The rule in plain terms, as the approval sheet shows it under the AI's title."""
    k, e = rule.get('kind'), rule.get('entity')
    if k == 'sum':
        text = f'{e}.{rule.get("attr")} = sum of {rule.get("list")}.{rule.get("childAttr")}'
    elif k == 'count':
        text = f'{e}.{rule.get("attr")} = count of {rule.get("list")}'
    elif k == 'copy':
        text = f'{e}.{rule.get("attr")} copied from {rule.get("role")}.{rule.get("parentAttr")}'
    elif k == 'formula':
        text = f'{e}.{rule.get("attr")} = {rule.get("expression")}'
    elif k == 'constraint':
        text = f'{e} must meet: {rule.get("condition")}'
    elif k == 'parentCheck':
        text = f'{e} needs its {rule.get("role")}'
    elif k == 'deleteAction':
        text = f'deleting a {e}: {rule.get("action")} its {rule.get("list")}'
    else:
        text = f'{k} on {e}'
    if rule.get('where'):
        text += f', where {rule["where"]}'
    return text


# ------------------------------------------------------------------ the live call (here only; the Studio's is FB)

def send(sentence, db, approved=(), exchanges=()):
    key = os.environ.get('ANTHROPIC_API_KEY')
    if not key:
        raise SystemExit('ANTHROPIC_API_KEY is not set')
    resources = sqlite_model.read_model(db)
    body = request_body(prompt_text(), user_message(resources, list(approved), sentence, exchanges), answer_schema())
    request = urllib.request.Request(API_URL, data=json.dumps(body).encode(), headers=request_headers(key), method='POST')
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as r:
            return read_answer(r.status, r.read())
    except urllib.error.HTTPError as e:
        return read_answer(e.code, e.read())


# ------------------------------------------------------------------ tests (recorded answers, no network)

def api_reply(answer, stop='end_turn'):
    return json.dumps({'type': 'message', 'role': 'assistant', 'model': MODEL, 'stop_reason': stop,
                       'content': [{'type': 'thinking', 'thinking': '', 'signature': 'x'},
                                   {'type': 'text', 'text': json.dumps(answer)}]})


def blank(**fields):
    rule = {f: '' for f in ('kind', 'entity') + RULE_FIELDS}
    rule.update(fields)
    return rule


def self_test(db):
    results = []

    def ok(name, cond, detail=''):
        results.append((name, bool(cond), detail))

    resources = sqlite_model.read_model(db)
    model = rules_bridge.Model(db)
    text = model_text(resources)
    ok('model text: tables, keys, types', 'Customer (key: Id)' in text and '  CreditLimit Decimal' in text, text[:300])
    ok('model text: parents by role and child lists', 'parent Customer: role Customer, through CustomerId' in text
       and 'child list OrderList: Order rows, through their CustomerId' in text, text[:600])
    msg = user_message(resources, [{'kind': 'sum', 'entity': 'Customer', 'attr': 'Balance', 'sentence': 'Balance is...'}],
                       'An Order\'s AmountTotal is the sum of its OrderDetail Amount.', [('Which lines?', 'All of them.')])
    ok('user message: model, approved rules, sentence, the exchange', msg.startswith('The model:')
       and '- [sum] Customer.Balance: Balance is...' in msg and msg.index('The sentence:') < msg.index('You asked: Which lines?')
       and 'The developer answered: All of them.' in msg, msg[-300:])
    body = request_body(prompt_text(), msg, answer_schema())
    ok('request: the model, the schema as the answer format, fallbacks', body['model'] == 'claude-opus-5-5'
       and body['output_config']['format']['schema']['required'] == ['outcome', 'question', 'explanation', 'rules']
       and body['fallbacks'] == 'default' and 'thinking' not in body and 'temperature' not in body)
    heads = request_headers('sk-test')
    ok('request headers: key, version, the fallback beta', heads['anthropic-version'] == '2026-10-21'
       and heads['anthropic-beta'] == 'server-side-fallback-2026-07-01' and heads['x-api-key'] == 'sk-test')
    schema = answer_schema()
    item = schema['properties']['rules']['items']
    ok('schema: every rule field required, no extra fields (structured outputs)', item['additionalProperties'] is False
       and set(item['required']) == set(item['properties']) and set(RULE_FIELDS) <= set(item['properties']))

    # 1. a sum with a where, and a constraint: two rules from one sentence
    reply = {'outcome': 'rules', 'question': '', 'explanation': 'Unshipped orders count against the limit.', 'rules': [
        blank(kind='sum', entity='Customer', title='Balance is the unshipped orders', attr='Balance', list='OrderList',
              childAttr='AmountTotal', where='fn LogicIsEmpty( logicRow, @"ShippedDate" )'),
        blank(kind='constraint', entity='Customer', title='Within the credit limit',
              condition='( fn LogicDouble( logicRow, @"Balance" ) <= fn LogicDouble( logicRow, @"CreditLimit" ) )',
              message='Balance {Balance} exceeds the credit limit {CreditLimit}')]}
    answer, problem = read_answer(200, api_reply(reply))
    ok('answer read: text block after an empty thinking block', answer and answer['outcome'] == 'rules' and problem is None)
    rules = rules_from_answer(answer, ' A Customer\'s Balance is ... ', [], '2026-11-29')
    ok('rules from the answer: empty fields dropped, sentence, origin, day', rules[0] == {
        'kind': 'sum', 'entity': 'Customer', 'title': 'Balance is the unshipped orders', 'attr': 'Balance',
        'list': 'OrderList', 'childAttr': 'AmountTotal', 'where': 'fn LogicIsEmpty( logicRow, @"ShippedDate" )',
        'id': 'sum-Customer-Balance', 'enabled': True, 'sentence': 'A Customer\'s Balance is ...', 'origin': 'ai',
        'approved': '2026-11-29'}, rules[0])
    ok('rules from the answer: ids unique', [r['id'] for r in rules_from_answer(answer, 's', rules, 'd')]
       == ['sum-Customer-Balance-2', 'constraint-Customer-rule-2'] and rules[1]['id'] == 'constraint-Customer-rule')
    ok('check: both pass', all(check_rule(r, model) == [] for r in rules), [check_rule(r, model) for r in rules])
    ok('check: a where reads the child row', check_rule(dict(rules[0], where='fn LogicIsEmpty( logicRow, @"CreditLimit" )'), model)
       == ['where reads Order.CreditLimit, which is not in the model'])

    # 2. a formula with statements first, reading a parent
    f = rules_from_answer({'rules': [blank(kind='formula', entity='OrderDetail', attr='Amount', title='Line amount',
                          body='double price = fn LogicDouble( logicRow, @"UnitPrice" )\r\n'
                               'if ( fn LogicParentValue( logicRow, @"Product", @"UnitPrice" ) == NULL ) then price = 0\n',
                          expression='fn NumberWithDouble( fn StudioRound( price * fn LogicDouble( logicRow, @"Quantity" ), 2 ) )')]},
                          'Amount is ...', [], 'd')[0]
    ok('formula with a body: body kept, line endings LF, passes', f['body'].count('\n') == 1 and check_rule(f, model) == [],
       check_rule(f, model))
    ok('check: a parent attribute that is not there', any('Product.Colour' in p for p in
       check_rule(dict(f, body='double p = fn LogicParentDouble( logicRow, @"Product", @"Colour" )'), model)))
    ok('check: a role that is not there', any('Supplier' in p for p in
       check_rule(dict(f, body='double p = fn LogicParentDouble( logicRow, @"Supplier", @"Name" )'), model)))
    ok('check: a constraint\'s body is checked too (the bridge reads only formulas)', any('Order.Colour' in p for p in check_rule(
       dict(rules[1], body='double c = fn LogicDouble( logicRow, @"Colour" )'), model)) is False and any('Customer.Colour' in p for p in
       check_rule(dict(rules[1], body='double c = fn LogicDouble( logicRow, @"Colour" )'), model)))
    for bad in ('include "Evil.incl"', 'local fn X\nend fn', 'cln system("rm -rf ~");',
                'fn FileManagerRemoveItemAtURL( url )', '#define X 1', ': x = 1'):
        ok(f'check refuses: {bad.splitlines()[0][:30]}', any('more than read' in p for p in check_rule(dict(f, body=bad), model)))
    ok('check: an expression over two lines', 'expression must be one expression on one line'
       in check_rule(dict(f, expression='fn NumberWithDouble(\n1 )'), model))
    ok('check: an unknown attribute in the target', any('Amountt' in p for p in check_rule(dict(f, attr='Amountt'), model)))

    # 3. a question; a cannot; refusals and errors
    q, _ = read_answer(200, api_reply({'outcome': 'question', 'question': 'Only shipped orders?', 'explanation': '', 'rules': []}))
    ok('a question comes back as a question', q and q['outcome'] == 'question' and q['question'] == 'Only shipped orders?')
    c, _ = read_answer(200, api_reply({'outcome': 'rules', 'question': '', 'explanation': 'x', 'rules': []}))
    ok('rules with none in them read as cannot', c['outcome'] == 'cannot')
    ok('refusal: said plainly', 'declined' in read_answer(200, api_reply({}, stop='refusal'))[1])
    ok('cut short: said plainly', 'cut short' in read_answer(200, api_reply({}, stop='max_tokens'))[1])
    ok('401: the key', 'API key was refused' in read_answer(401, '{"type":"error","error":{"type":"authentication_error","message":"invalid x-api-key"}}')[1])
    ok('400: the service\'s own message', read_answer(400, '{"type":"error","error":{"type":"invalid_request_error","message":"bad field"}}')[1]
       == 'The AI service refused the request (HTTP 400): bad field')
    ok('529: busy', 'busy' in read_answer(529, '{}')[1])
    ok('not JSON text: said plainly', 'expected form' in read_answer(200, json.dumps({'stop_reason': 'end_turn', 'content': [{'type': 'text', 'text': 'Sure!'}]}))[1])
    ok('describe: plain terms', describe(rules[0]) == 'Customer.Balance = sum of OrderList.AmountTotal, where fn LogicIsEmpty( logicRow, @"ShippedDate" )')

    # the FB port carries the same helpers and patterns (src/AppBuilder/Rules Model.incl)
    port = open(os.path.join(ROOT, 'src', 'AppBuilder', 'Rules Model.incl'), newline='').read().replace('\r', '\n')

    def fb_literal(literal):
        return re.sub(r'\\(.)', lambda m: {'n': '\n'}.get(m.group(1), m.group(1)), literal)
    helpers = port.split('// RULES HELPERS BEGIN\n')[1].split('// RULES HELPERS END')[0]
    ported = ''.join(fb_literal(m.group(1)) for m in re.finditer(r'^MutableStringAppendString\( s, @"(.*)" \)$', helpers, re.M))
    ok('FB port: the helpers are the reference\'s, line for line', ported == rules_bridge.STUDIO_HELPERS)
    for fn_name, pattern in (('RulesOwnPattern', rules_bridge.DEP_RE.pattern), ('RulesParentPattern', rules_bridge.PDEP_RE.pattern),
                             ('RulesForbiddenLine', FORBIDDEN_LINE.pattern.replace('(?im)', '')),
                             ('RulesForbiddenWord', FORBIDDEN_WORD.pattern.replace('(?i)', ''))):
        m = re.search(r'local fn ' + fn_name + r' as CFStringRef\nend fn = @"(.*)"\n', port)
        ok(f'FB port: {fn_name} is the reference\'s pattern', m and fb_literal(m.group(1)) == pattern,
           m and fb_literal(m.group(1)))

    # 4. approved rules generate FB that lints with the runtime and the helpers
    work = tempfile.mkdtemp()
    try:
        path = os.path.join(work, 'Studio Rules.incl')
        with open(path, 'w', newline='') as fh:
            fh.write(rules_bridge.generate(rules + [f], 'Northwind').replace('\n', '\r'))
        runtime = os.path.join(ROOT, 'src', 'Runtime')
        files = [os.path.join(runtime, n) for n in sorted(os.listdir(runtime)) if n.startswith(('Logic', 'Data'))]
        lint = subprocess.run([sys.executable, os.path.join(HERE, 'fblint.py'), path] + files, capture_output=True, text=True)
        ok('generated Studio Rules.incl (helpers, body) lints with the runtime', lint.returncode == 0, lint.stdout[-500:])
        fb = open(path, newline='').read().replace('\r', '\n')
        ok('the formula\'s body sits between its header and its result', 'as CFTypeRef\ndouble price = ' in fb
           and 'then price = 0\nend fn = fn NumberWithDouble( fn StudioRound(' in fb)
        ok('dependsOn from the body too', 'fn LogicFormula( @"OrderDetail", @"Amount", @fn OrderDetailAmountFormula, @[ @"Product.UnitPrice", @"UnitPrice", @"Quantity" ] )' in fb,
           [l for l in fb.splitlines() if 'LogicFormula' in l])
    finally:
        for n in os.listdir(work):
            os.remove(os.path.join(work, n))
        os.rmdir(work)

    for name, passed, detail in results:
        print(('PASS  ' if passed else 'FAIL  ') + name + ('' if passed or detail == '' else f'   [{detail}]'))
    failed = sum(1 for _, p, _ in results if not p)
    print(f'rules_ai_reference: {len(results)} checks, {failed} failed')
    return 1 if failed else 0


def main(argv):
    if len(argv) >= 2 and argv[0] == '--test':
        return self_test(argv[1])
    if len(argv) >= 3 and argv[0] == '--request':
        resources = sqlite_model.read_model(argv[1])
        print(json.dumps(request_body(prompt_text(), user_message(resources, [], argv[2]), answer_schema()), indent=2))
        return 0
    if len(argv) >= 3 and argv[0] == '--live':
        answer, problem = send(argv[2], argv[1])
        if problem:
            print(problem)
            return 1
        print(json.dumps(answer, indent=2))
        if answer['outcome'] == 'rules':
            model = rules_bridge.Model(argv[1])
            rules = rules_from_answer(answer, argv[2], [], 'today')
            for r in rules:
                print(describe(r), check_rule(r, model) or 'OK')
            print(rules_bridge.generate(rules, 'the sentence'))
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
