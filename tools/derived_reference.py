#!/usr/bin/env python3
"""Derived attributes: the attributes a rule computes, which the generated app shows read-only and never sends on a
Save (author, 2026-12-08: "properties with derived values should be read only in the form and columns with derived
values in the grid also"). The reference for src/AppBuilder/Derived Attributes.incl and its test.

    python3 tools/derived_reference.py --test [<folder of ALS projects>]

Two sources, both read as text, never run:
  - the Studio's rules, Rules.json: a formula, sum, count or copy rule switched on names its entity and attribute
    ({"kind": "sum", "entity": "Order", "attr": "AmountTotal", ...});
  - an ALS project's logic (Professional), logic/declare_logic.py and logic/logic_discovery/**/*.py:
        Rule.sum(derive=models.Order.AmountTotal, as_sum_of=models.OrderDetail.Amount)
        Rule.formula(derive=OrderDetail.Amount, as_expression=lambda row: ...)
    LogicBank's derivations are Rule.sum, Rule.count, Rule.formula and Rule.copy, each with derive=<class>.<attribute>
    (models. in front or not). Docstrings and # comments are left out first: ALS's own files explain rules in them.

Result: { entity: [ attribute, ... ] } in the order found, each attribute once.
"""
import json
import os
import re
import sys

DERIVING_KINDS = ('formula', 'sum', 'count', 'copy')
RULE_PATTERN = r'Rule\s*\.\s*(sum|count|formula|copy)\s*\(\s*derive\s*=\s*(?:models\s*\.\s*)?(\w+)\s*\.\s*(\w+)'


def without_comments(text):
    """the logic's text with its docstrings (triple-quoted strings) and # comments taken out"""
    for quote in ('"""', "'''"):
        while True:
            start = text.find(quote)
            if start < 0:
                break
            end = text.find(quote, start + 3)
            if end < 0:
                text = text[:start]
                break
            text = text[:start] + text[end + 3:]
    lines = []
    for line in text.split('\n'):
        at = line.find('#')
        lines.append(line if at < 0 else line[:at])
    return '\n'.join(lines)


def add(derived, entity, attr):
    attrs = derived.setdefault(entity, [])
    if attr not in attrs:
        attrs.append(attr)


def from_logic(text, derived=None):
    """the attributes an ALS project's logic derives"""
    derived = {} if derived is None else derived
    for _kind, entity, attr in re.findall(RULE_PATTERN, without_comments(text)):
        add(derived, entity, attr)
    return derived


def from_rules(rules, derived=None):
    """the attributes the Studio's rules (Rules.json's "rules") derive - those switched on"""
    derived = {} if derived is None else derived
    for rule in rules:
        if rule.get('enabled', True) is False:
            continue
        if rule.get('kind') in DERIVING_KINDS and rule.get('entity') and rule.get('attr'):
            add(derived, rule['entity'], rule['attr'])
    return derived


def logic_files(project):
    """an ALS project's logic files, in the order the Studio reads them: declare_logic.py, then logic_discovery's"""
    files = []
    main = os.path.join(project, 'logic', 'declare_logic.py')
    if os.path.isfile(main):
        files.append(main)
    discovery = os.path.join(project, 'logic', 'logic_discovery')
    for root, dirs, names in os.walk(discovery):
        dirs.sort()
        for name in sorted(names):
            if name.endswith('.py'):
                files.append(os.path.join(root, name))
    return files


def kept_text(project):
    """the logic as the Studio keeps it beside the model (<project>/ALS Model/logic.py): each file after a line naming it"""
    parts = []
    for path in logic_files(project):
        parts.append('# ---- %s\n%s\n' % (os.path.relpath(path, project), open(path, encoding='utf-8').read()))
    return ''.join(parts)


SAMPLE_LOGIC = '''
"""
    Rule.sum(derive=models.Customer.NotInADocstring, as_sum_of=models.Order.AmountTotal)
"""
def declare_logic():
    # Rule.formula(derive=models.Order.NotInAComment, as_expression=lambda row: 0)
    Rule.constraint(validate=models.Customer, as_condition=lambda row: row.Balance <= row.CreditLimit)
    Rule.sum(derive=models.Customer.Balance, as_sum_of=models.Order.AmountTotal,
             where=lambda row: row.ShippedDate is None)
    Rule.sum(derive=models.Order.AmountTotal, as_sum_of=models.OrderDetail.Amount)
    Rule.formula(derive=models.OrderDetail.Amount,
                 as_expression=lambda row: row.UnitPrice * row.Quantity)
    Rule.copy(derive=OrderDetail.UnitPrice, from_parent=models.Product.UnitPrice)
    Rule.count(
        derive=models.Customer.UnpaidOrderCount, as_count_of=models.Order)
    Rule.sum(derive=models.Customer.Balance, as_sum_of=models.Order.AmountTotal)   # again: once
'''

SAMPLE_RULES = [
    {'id': 'r1', 'kind': 'formula', 'entity': 'OrderDetail', 'attr': 'Amount', 'expression': 'q * p'},
    {'id': 'r2', 'kind': 'sum', 'entity': 'Order', 'attr': 'AmountTotal', 'list': 'OrderDetailList', 'childAttr': 'Amount'},
    {'id': 'r3', 'kind': 'constraint', 'entity': 'Customer', 'condition': 'x'},
    {'id': 'r4', 'kind': 'count', 'entity': 'Customer', 'attr': 'OrderCount', 'list': 'OrderList', 'enabled': False},
    {'id': 'r5', 'kind': 'copy', 'entity': 'OrderDetail', 'attr': 'UnitPrice', 'role': 'Product', 'parentAttr': 'UnitPrice'},
]


def test(folder=None):
    failed = 0

    def check(what, ok):
        nonlocal failed
        print(('PASS' if ok else 'FAIL') + '  ' + what)
        failed += 0 if ok else 1

    logic = from_logic(SAMPLE_LOGIC)
    check('ALS logic: sum, formula, copy and count, models. or not, over two lines',
          logic == {'Customer': ['Balance', 'UnpaidOrderCount'], 'Order': ['AmountTotal'], 'OrderDetail': ['Amount', 'UnitPrice']})
    check('ALS logic: nothing from a docstring or a comment',
          'NotInADocstring' not in json.dumps(logic) and 'NotInAComment' not in json.dumps(logic))
    check('ALS logic: a constraint derives nothing', 'Customer' in logic and 'CreditLimit' not in logic['Customer'])
    rules = from_rules(SAMPLE_RULES)
    check('Rules.json: formula, sum and copy switched on; a constraint and a rule switched off derive nothing',
          rules == {'OrderDetail': ['Amount', 'UnitPrice'], 'Order': ['AmountTotal']})
    both = from_rules(SAMPLE_RULES, from_logic(SAMPLE_LOGIC))
    check('both sources together: each attribute once', both['OrderDetail'] == ['Amount', 'UnitPrice'])
    if folder:
        # ALS's own sample projects (its source, prototypes/): Northwind derives Order.AmountTotal and OrderDetail.Amount
        projects = sorted(os.path.dirname(os.path.dirname(p)) for p in
                          (os.path.join(r, n) for r, _d, ns in os.walk(folder) for n in ns if n == 'declare_logic.py'))
        found = 0
        for project in projects:
            derived = from_logic(kept_text(project))
            found += sum(len(a) for a in derived.values())
            if os.path.basename(project) == 'nw':
                check('ALS Northwind (%s): Order.AmountTotal, OrderDetail.Amount, Customer.Balance derived' % project,
                      'AmountTotal' in derived.get('Order', []) and 'Amount' in derived.get('OrderDetail', [])
                      and 'Balance' in derived.get('Customer', []))
        check('ALS sample projects: %d projects, %d derived attributes found' % (len(projects), found), found > 0)
    print('derived_reference: %d failed' % failed)
    return failed


if __name__ == '__main__':
    if len(sys.argv) >= 2 and sys.argv[1] == '--test':
        sys.exit(1 if test(sys.argv[2] if len(sys.argv) > 2 else None) else 0)
    print(__doc__)
