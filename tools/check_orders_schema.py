#!/usr/bin/env python3
"""check_orders_schema - test: the Web Toolkit's Orders example on SQLite.

    python3 tools/check_orders_schema.py

1. Orders Schema.sql makes the database the way the app does (Orders Database.incl: the file split on ";", each
   statement trimmed and run; the comments ride along with the statement after them).
2. The tables, columns, types, keys and relationships it makes are Model.json's (which the data runtime reads),
   as tools/logicbank_example_reference.py writes Model.json from a database.
3. The example's sample data (Pages.incl, OrdersSampleData) goes through the example's rules (the reference engine,
   tools/logic_reference.py, which LogicBank for FutureBasic follows function for function) on that database, and
   the totals and balances come out as the rules say.
4. Orders Database.incl's question "is it empty?" answers on it.
"""
import json
import os
import sqlite3
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import logic_reference                          # noqa: E402
from logic_reference import Data, Logic         # noqa: E402
import logicbank_example_reference as example   # noqa: E402

EXAMPLE = os.path.join(HERE, '..', 'src', 'WebToolkitExample')
failed = 0


def check(what, ok, detail=''):
    global failed
    failed += 0 if ok else 1
    print(f'{"PASS" if ok else "FAIL"}  {what}' + ('' if ok else f'   ({detail})'))


def make_database(path):
    """as OrdersDatabaseMakeTables does it"""
    schema = open(os.path.join(EXAMPLE, 'Orders Schema.sql'), encoding='utf-8').read()
    db = sqlite3.connect(path)
    for statement in schema.split(';'):
        statement = statement.strip()
        if statement:
            db.execute(statement)
    db.commit()
    db.close()


def main():
    path = os.path.join(tempfile.mkdtemp(), 'Orders.sqlite')
    make_database(path)
    check('Orders Schema.sql runs statement by statement, as the app runs it', os.path.exists(path))

    made = example.model_json(path)['resources']
    expected = json.load(open(os.path.join(EXAMPLE, 'Model.json'), encoding='utf-8'))['resources']
    check('its tables are Model.json\'s (columns, types, keys, relationships)', made == expected,
          json.dumps([r['name'] for r in made]) + ' vs ' + json.dumps([r['name'] for r in expected]))

    data = Data(path)
    db = data.db
    empty = db.execute('SELECT COUNT(*) AS "n" FROM "Customer"').fetchone()[0] == 0
    check('a new database is empty (OrdersDatabaseIsEmpty), so the sample data goes in', empty)

    logic = Logic(data)
    example.declare(logic)
    check('the example\'s rules activate on it', logic.activate(), '; '.join(logic.log))
    ok = True
    for name, limit, discount in (('Alice Outerbridge', 1000, 10), ('Bermuda Sails Ltd', 5000, 5), ('Carmen Trott', 400, 0)):
        ok = logic.insert('Customer', {'Name': name, 'CreditLimit': float(limit), 'Discount': float(discount)}) and ok
    ok = logic.insert('Order', {'CustomerId': 1}) and ok
    for order, product, quantity, price in ((1, 'Widget', 2, 100), (1, 'Gadget', 1, 300)):
        ok = logic.insert('Item', {'OrderId': order, 'Product': product, 'Quantity': float(quantity), 'UnitPrice': float(price)}) and ok
    ok = logic.insert('Order', {'CustomerId': 2}) and ok
    for order, product, quantity, price in ((2, 'Mainsail', 1, 2400), (2, 'Shackle', 12, 18.5)):
        ok = logic.insert('Item', {'OrderId': order, 'Product': product, 'Quantity': float(quantity), 'UnitPrice': float(price)}) and ok
    check('the sample data goes in through the rules, every save kept', ok, logic.message)

    one = lambda sql: tuple(db.execute(sql).fetchone())
    rows = lambda sql: [tuple(r) for r in db.execute(sql).fetchall()]
    check('order 1: Widget 2 x 100 and Gadget 300 at Alice\'s 10% = 450',
          one('SELECT "AmountTotal", "ItemCount" FROM "Order" WHERE "Id" = 1') == (450.0, 2), one('SELECT "AmountTotal", "ItemCount" FROM "Order" WHERE "Id" = 1'))
    check('order 2: Mainsail 2400 and 12 Shackles at 18.50, at Bermuda Sails\' 5% = 2490.90',
          one('SELECT "AmountTotal", "ItemCount" FROM "Order" WHERE "Id" = 2') == (2490.9, 2), one('SELECT "AmountTotal", "ItemCount" FROM "Order" WHERE "Id" = 2'))
    check('balances: Alice 450, Bermuda Sails 2490.90, Carmen 0; one unshipped order each for the first two',
          rows('SELECT "Balance", "UnshippedOrders" FROM "Customer" ORDER BY "Id"') == [(450.0, 1), (2490.9, 1), (0.0, 0)],
          rows('SELECT "Balance", "UnshippedOrders" FROM "Customer" ORDER BY "Id"'))
    check('no longer empty: a restart keeps the data (the sample data does not go in again)',
          one('SELECT COUNT(*) AS "n" FROM "Customer"')[0] == 3)
    over = logic.update('Customer', {'Id': 3, 'CreditLimit': 400.0}) and logic.insert('Order', {'CustomerId': 3}) \
        and logic.insert('Item', {'OrderId': 3, 'Product': 'Anchor', 'Quantity': 1.0, 'UnitPrice': 500.0})
    check('a save over the credit limit is refused on SQLite as in memory (Carmen, 500 over 400)', not over, logic.message)
    print(f'check_orders_schema: {failed} failed')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
