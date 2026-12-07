#!/usr/bin/env python3
"""
check_save_all.py - test: the Professional endpoint's core (src/Professional/als-extensions/api_discovery/imagery_save_all.py)
against LogicBank's own rules, without a server.

A Customer / Order / OrderDetail model with the rules ALS's samples use (Amount = Quantity * UnitPrice, the order's
AmountTotal = the sum of its lines' Amount, the customer's Balance = the sum of their orders' AmountTotal, Balance must not
exceed CreditLimit), and save_all() as the endpoint calls it: one session, one commit. Checked: a new order with new
lines in one Save (the lines take the order's new key through a ref); changes, additions and deletions of lines in one
Save; a Save that breaks the credit limit saves nothing, and says which operation; an upsert whose key is not there
inserts it; an unknown entity, a bad ref, a deleted record refused.

Needs SQLAlchemy and LogicBank (pip install logicbank, which brings SQLAlchemy): run it with that Python, e.g.
    SAVE_ALL_PYTHON=/path/to/venv/bin/python tools/run_tests.sh
Exit 2 (skipped) when they are not installed.

--live URL [user password]: the endpoint in a running API Logic Server - ALS's Northwind sample with its rules (genai-logic
create --db-url=nw+, security on: admin / p), the endpoint installed by src/Professional/als-extensions/install.sh. Checked:
ALS found it; no token, no Save; an order and its lines in one Save, the rules in that commit (Amount from the product's
price, AmountTotal, the customer's Balance); past the credit limit nothing is saved; a row another user saved since it was
read is refused (ALS's own S_CheckSum check); the order deleted with its lines in one Save. It leaves the data as it found
it. Python's standard library only.
"""
import os
import sys

import json
import urllib.error
import urllib.request


def live(url, user='admin', password='p'):
    failed = 0

    def check(what, ok, detail=''):
        nonlocal failed
        print(('PASS  ' if ok else 'FAIL  ') + what + ('' if ok else f'   [{detail}]'))
        failed += 0 if ok else 1

    def call(method, path, body=None, token=None):
        headers = {'Content-Type': 'application/json' if 'imagery' in path else 'application/vnd.api+json'}
        if token:
            headers['Authorization'] = 'Bearer ' + token
        data = json.dumps(body).encode() if body is not None else None
        try:
            with urllib.request.urlopen(urllib.request.Request(url + path, data=data, method=method, headers=headers)) as r:
                return r.status, json.loads(r.read() or b'null')
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read() or b'null')

    def attrs(path, token):
        status, body = call('GET', path, token=token)
        return body['data']['attributes'] if status == 200 else {}

    status, body = call('POST', '/api/imagery/save-all', {'operations': []})
    check('the endpoint is there and asks for the sign-in token (401 without it)', status == 401, (status, body))
    status, body = call('POST', '/api/auth/login', {'username': user, 'password': password})
    token = (body or {}).get('access_token')
    if not token:
        print(f'FAIL  sign in as {user} ({status})')
        return 1
    customer = attrs('/api/Customer/ALFKI', token)
    balance, limit = customer.get('Balance'), customer.get('CreditLimit')
    chai = attrs('/api/Product/1', token).get('UnitPrice')
    save = lambda ops: call('POST', '/api/imagery/save-all', {'operations': ops}, token)

    # an order and two lines, one Save: the lines carry the order's new key; the rules run in that commit
    status, body = save([{'entity': 'Order', 'op': 'upsert', 'key': None,
                          'attributes': {'CustomerId': 'ALFKI', 'EmployeeId': 1, 'Ready': True, 'ShipName': 'save-all test'}},
                         {'entity': 'OrderDetail', 'op': 'upsert', 'key': None,
                          'attributes': {'OrderId': {'ref': 0, 'attribute': 'Id'}, 'ProductId': 1, 'Quantity': 2}},
                         {'entity': 'OrderDetail', 'op': 'upsert', 'key': None,
                          'attributes': {'OrderId': {'ref': 0}, 'ProductId': 1, 'Quantity': 1}}])
    ok = status == 200
    check('an order and two lines in one Save (the lines take the order\'s new key)', ok, (status, body))
    if not ok:
        return 1
    order_id = body['results'][0]['key']['Id']
    lines = [r['key'] for r in body['results'][1:]]
    order = attrs(f'/api/Order/{order_id}', token)
    check(f'...the rules ran in that commit: UnitPrice copied ({chai}), AmountTotal = 3 x {chai}',
          float(order.get('AmountTotal') or 0) == 3 * chai, order.get('AmountTotal'))
    check('...the customer\'s Balance went up by it', float(attrs('/api/Customer/ALFKI', token).get('Balance')) == balance + 3 * chai)
    check('...the answer has each record as the rules left it (a line\'s Amount, its S_CheckSum)',
          body['results'][1]['attributes'].get('Amount') == 2 * chai and body['results'][1].get('S_CheckSum'), body['results'][1])

    # past the credit limit: refused, nothing saved
    over = int((limit - balance) / chai) + 10
    status, body = save([{'entity': 'Order', 'op': 'upsert', 'key': {'Id': order_id}, 'attributes': {'ShipName': 'changed'}},
                         {'entity': 'OrderDetail', 'op': 'upsert', 'key': lines[0], 'attributes': {'Quantity': over}}])
    check('past the credit limit: refused with the rule\'s message', status >= 400
          and 'exceeds credit' in (body.get('message') or ''), (status, body))
    order = attrs(f'/api/Order/{order_id}', token)
    check('...nothing saved: the header\'s change before it rolled back too', order.get('ShipName') == 'save-all test'
          and float(order.get('AmountTotal')) == 3 * chai, order.get('ShipName'))

    # another user saved the record since it was read: refused by ALS's own optimistic locking. The customer: in ALS
    # 17.5.55's Northwind sample, Order and OrderDetail come without S_CheckSum (Customer has it)
    read = attrs('/api/Customer/ALFKI', token)
    contact = read.get('ContactName')
    call('PATCH', '/api/Customer/ALFKI', {'data': {'type': 'Customer', 'id': 'ALFKI',
         'attributes': {'ContactName': contact + ' (2)', 'S_CheckSum': read.get('S_CheckSum')}}}, token)
    status, body = save([{'entity': 'Customer', 'op': 'upsert', 'key': {'Id': 'ALFKI'}, 'checksum': read.get('S_CheckSum'),
                          'attributes': {'ContactName': contact + ' (3)'}}])
    check('a record another user saved since it was read: refused (ALS\'s S_CheckSum check)', read.get('S_CheckSum')
          and status >= 400 and 'altered by another user' in (body.get('message') or ''), (status, body))
    fresh = attrs('/api/Customer/ALFKI', token)
    status, body = save([{'entity': 'Customer', 'op': 'upsert', 'key': {'Id': 'ALFKI'}, 'checksum': fresh.get('S_CheckSum'),
                          'attributes': {'ContactName': contact}}])
    check('...read again, the change is saved', status == 200 and attrs('/api/Customer/ALFKI', token).get('ContactName') == contact,
          (status, body))

    # a Ready order deleted with its lines in one Save: the commit constraint (an order made Ready has lines) is checked
    # on the order being deleted too, so it is refused - as one JSON:API request at a time would be. Not Ready first:
    status, body = save([{'entity': 'OrderDetail', 'op': 'delete', 'key': lines[0]},
                         {'entity': 'OrderDetail', 'op': 'delete', 'key': lines[1]},
                         {'entity': 'Order', 'op': 'delete', 'key': {'Id': order_id}}])
    check('a Ready order deleted with its lines in one Save: refused by the commit constraint (as today; asked about)',
          status >= 400 and 'Empty Order' in (body.get('message') or ''), (status, body))
    status, body = save([{'entity': 'Order', 'op': 'upsert', 'key': {'Id': order_id}, 'attributes': {'Ready': False}}])
    status2, body2 = save([{'entity': 'OrderDetail', 'op': 'delete', 'key': lines[0]},
                           {'entity': 'OrderDetail', 'op': 'delete', 'key': lines[1]},
                           {'entity': 'Order', 'op': 'delete', 'key': {'Id': order_id}}])
    check('...made not Ready, then deleted with its lines in one Save', status == 200 and status2 == 200
          and call('GET', f'/api/Order/{order_id}', token=token)[0] == 404, (status, body, status2, body2))
    check('...the customer\'s Balance is back where it was', float(attrs('/api/Customer/ALFKI', token).get('Balance')) == balance)
    print(f'\n{"all passed" if not failed else f"{failed} FAILED"}')
    return 1 if failed else 0


if '--live' in sys.argv:
    at = sys.argv.index('--live')
    sys.exit(live(*sys.argv[at + 1:at + 4]))

try:
    from sqlalchemy import Column, ForeignKey, Integer, Numeric, String, create_engine
    from sqlalchemy.orm import declarative_base, relationship, sessionmaker
    from logic_bank.logic_bank import LogicBank, Rule
except ImportError as missing:
    print(f'skipped: {missing.name} is not installed (pip install logicbank)')
    sys.exit(2)

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', 'src', 'Professional', 'als-extensions', 'api_discovery'))
import imagery_save_all as sa   # noqa: E402

Base = declarative_base()


class Customer(Base):
    __tablename__ = 'Customer'
    Id = Column(Integer, primary_key=True)
    Name = Column(String)
    Balance = Column(Numeric(10, 2), default=0)
    CreditLimit = Column(Numeric(10, 2))
    OrderList = relationship('Order', back_populates='Customer')


class Order(Base):
    __tablename__ = 'Order'
    Id = Column(Integer, primary_key=True, autoincrement=True)
    CustomerId = Column(Integer, ForeignKey('Customer.Id'), nullable=False)
    Notes = Column(String)
    AmountTotal = Column(Numeric(10, 2), default=0)
    Ready = Column(Integer, default=0)
    LineCount = Column(Integer, default=0)
    Customer = relationship('Customer', back_populates='OrderList')
    OrderDetailList = relationship('OrderDetail', back_populates='Order', cascade='all, delete')


class OrderDetail(Base):
    __tablename__ = 'OrderDetail'
    Id = Column(Integer, primary_key=True, autoincrement=True)
    OrderId = Column(Integer, ForeignKey('Order.Id'), nullable=False)
    ProductName = Column(String)
    Quantity = Column(Integer, nullable=False)
    UnitPrice = Column(Numeric(10, 2), nullable=False)
    Amount = Column(Numeric(10, 2), default=0)
    Order = relationship('Order', back_populates='OrderDetailList')


def declare_logic():
    Rule.formula(derive=OrderDetail.Amount, as_expression=lambda row: row.Quantity * row.UnitPrice)
    Rule.sum(derive=Order.AmountTotal, as_sum_of=OrderDetail.Amount)
    Rule.sum(derive=Customer.Balance, as_sum_of=Order.AmountTotal)
    Rule.count(derive=Order.LineCount, as_count_of=OrderDetail)
    Rule.commit_constraint(validate=Order, as_condition=lambda row: not row.Ready or row.LineCount > 0,   # as ALS's sample:
                           error_msg='Empty Order - Cannot Ship or Make Ready')                     # after the whole batch
    Rule.constraint(validate=Customer, as_condition=lambda row: row.Balance <= row.CreditLimit,
                    error_msg='balance ({row.Balance}) exceeds credit ({row.CreditLimit})')


def database():
    engine = create_engine('sqlite://')
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()
    LogicBank.activate(session=session, activator=declare_logic)
    session.add(Customer(Id=1, Name='Alfreds', Balance=0, CreditLimit=1000))
    session.commit()
    return session


CLASSES = {'Customer': Customer, 'Order': Order, 'OrderDetail': OrderDetail}


def save(session, operations):
    """the endpoint's way: save_all, then commit; refused: rolled back. (results or None, refusal or None)"""
    try:
        written = sa.save_all(session, CLASSES.get, operations)
        sa.commit(session)
        return sa.results(operations, written), None
    except sa.SaveAllRefused as refused:
        session.rollback()
        return None, refused


def main():
    failed = 0

    def check(what, ok, detail=''):
        nonlocal failed
        print(('PASS  ' if ok else 'FAIL  ') + what + ('' if ok else f'   [{detail}]'))
        failed += 0 if ok else 1

    session = database()

    # a new order and its new lines in one Save: the lines take the order's new key (ref)
    out, refused = save(session, [{'entity': 'Order', 'op': 'upsert', 'key': None, 'attributes': {'CustomerId': 1, 'Ready': 1}}])
    check('a Ready order with no lines: refused by the rule', out is None and refused is not None and 'Empty Order' in refused.message,
          refused and refused.message)
    ops = [{'entity': 'Order', 'op': 'upsert', 'key': None, 'attributes': {'CustomerId': 1, 'Notes': 'new', 'Ready': 1}},
           {'entity': 'OrderDetail', 'op': 'upsert', 'key': None,
            'attributes': {'OrderId': {'ref': 0, 'attribute': 'Id'}, 'ProductName': 'Chai', 'Quantity': 2, 'UnitPrice': '18.00'}},
           {'entity': 'OrderDetail', 'op': 'upsert', 'key': None,
            'attributes': {'OrderId': {'ref': 0}, 'ProductName': 'Tofu', 'Quantity': '3', 'UnitPrice': 23.25}}]
    out, refused = save(session, ops)
    order = session.get(Order, out[0]['key']['Id']) if out else None
    check('a Ready order with two new lines, one Save: the rules see them together; the lines carry its new key', out is not None and order is not None
          and all(d.OrderId == order.Id for d in order.OrderDetailList) and len(order.OrderDetailList) == 2, refused and refused.message)
    check('...the rules ran in that commit: AmountTotal 105.75, the customer\'s Balance 105.75',
          order is not None and float(order.AmountTotal) == 105.75 and float(session.get(Customer, 1).Balance) == 105.75,
          order and (order.AmountTotal, session.get(Customer, 1).Balance))
    check('...the answer has each record as the rules left it (a line\'s Amount 36.0)',
          out is not None and out[1]['attributes']['Amount'] == 36.0 and out[0]['attributes']['AmountTotal'] == 105.75, out)
    chai, tofu = (out[1]['key'], out[2]['key']) if out else ({}, {})

    # change one line, delete the other, add one: one Save
    ops = [{'entity': 'OrderDetail', 'op': 'upsert', 'key': chai, 'attributes': {'Quantity': 5}},
           {'entity': 'OrderDetail', 'op': 'delete', 'key': tofu},
           {'entity': 'OrderDetail', 'op': 'upsert', 'key': None,
            'attributes': {'OrderId': order.Id if order else 0, 'ProductName': 'Ikura', 'Quantity': 1, 'UnitPrice': 31}}]
    out, refused = save(session, ops)
    session.expire_all()
    order = session.get(Order, order.Id) if order else None
    check('a line changed, one deleted, one added, one Save: AmountTotal 121.0 (5 x 18 + 31)',
          out is not None and order is not None and float(order.AmountTotal) == 121.0 and len(order.OrderDetailList) == 2,
          refused and refused.message or (order and order.AmountTotal))

    # past the credit limit: nothing saved, the operation named
    ops = [{'entity': 'Order', 'op': 'upsert', 'key': {'Id': order.Id}, 'attributes': {'Notes': 'big'}},
           {'entity': 'OrderDetail', 'op': 'upsert', 'key': None,
            'attributes': {'OrderId': order.Id, 'ProductName': 'Caviar', 'Quantity': 10, 'UnitPrice': 100}}]
    out, refused = save(session, ops)
    session.expire_all()
    order = session.get(Order, order.Id)
    check('past the credit limit: refused, with the rule\'s message', out is None and refused is not None
          and 'exceeds credit' in refused.message, refused and (refused.operation, refused.message))
    check('...and nothing was saved: not the line, not the header\'s change made before it',
          float(order.AmountTotal) == 121.0 and order.Notes == 'new' and len(order.OrderDetailList) == 2, (order.AmountTotal, order.Notes))

    # an upsert whose key is not there inserts it with that key
    out, refused = save(session, [{'entity': 'OrderDetail', 'op': 'upsert', 'key': {'Id': 900},
                                   'attributes': {'OrderId': order.Id, 'ProductName': 'Konbu', 'Quantity': 1, 'UnitPrice': 6}}])
    check('an upsert with a key that is not there: inserted with that key', out is not None and session.get(OrderDetail, 900) is not None,
          refused and refused.message)

    # refusals
    out, refused = save(session, [{'entity': 'Nope', 'op': 'upsert', 'key': None, 'attributes': {}}])
    check('an unknown entity: refused', out is None and refused is not None and 'Nope' in refused.message)
    out, refused = save(session, [{'entity': 'OrderDetail', 'op': 'upsert', 'key': None,
                                   'attributes': {'OrderId': {'ref': 3}, 'Quantity': 1, 'UnitPrice': 1}}])
    check('a ref to a later operation: refused', out is None and refused is not None and refused.operation == 0)
    out, refused = save(session, [{'entity': 'OrderDetail', 'op': 'delete', 'key': {'Id': 12345}}])
    check('deleting a record that is not there: refused (409: another user deleted it)',
          out is None and refused is not None and refused.status == 409)
    out, refused = save(session, [{'entity': 'OrderDetail', 'op': 'upsert', 'key': None,
                                   'attributes': {'OrderId': order.Id, 'Quantity': 'two', 'UnitPrice': 1}}])
    check('a value that is not the column\'s type: refused, with the attribute named',
          out is None and refused is not None and 'Quantity' in refused.message, refused and refused.message)
    session.expire_all()
    check('after the refusals the data is as before (AmountTotal 127.0, Balance 127.0)',
          float(session.get(Order, order.Id).AmountTotal) == 127.0 and float(session.get(Customer, 1).Balance) == 127.0,
          (session.get(Order, order.Id).AmountTotal, session.get(Customer, 1).Balance))

    print(f'\n{"all passed" if not failed else f"{failed} FAILED"}')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
