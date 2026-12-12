#!/usr/bin/env python3
"""
display_formats_reference - how a generated app shows a value: Date, Time, Date and time, Currency, Percentage.

    display_formats_reference.py --test        the checks (Northwind's model, stored values, typed text)
    display_formats_reference.py --model <db>  each column's format, from a SQLite database's model

The FB side: src/AppBuilder/Type Mapping.incl (TypeMapRecommendedFormat, TypeMapAttributeFormat: the format App Builder
recommends, or the designer's, written into Model.json as "format") and src/Runtime/Display Formats.incl (the
generated app: DisplayText for a Form, a List's cell, a tile and the web app; DisplayValue for text typed back).

The format, from the column's declared type and its name (author, 2026-12-10: "figure out when a value is Date, Time,
Date-Time, Currency, Percentage and make sure the data is displayed correctly in the generated apps, in both the forms,
tiles & lists"):

    date        DATE                                              Jul 4, 1996        (the user's date style: medium)
    datetime    DATETIME, TIMESTAMP                               Jul 4, 1996, 2:30 PM
    time        TIME                                              2:30 PM            (short)
    currency    MONEY / SMALLMONEY / CURRENCY; or a decimal type  $1,234.50          (the user's currency)
                (REAL, FLOAT, DOUBLE, DECIMAL, NUMERIC) whose name
                says money: price, cost, amount, total, freight,
                balance, salary, fee, charge, payment, subtotal,
                limit, dues
    percent     a decimal type whose name says percent (percent,  5%                 (stored as a fraction: 0.05)
                pct) or ends in discount or rate
    number      any other number                                  as stored
    text        the rest; keys and foreign keys are never formatted

The designer chooses another in App Builder (the Format popup beside Control: Design.json "format").
"""
import re, sys, sqlite3, datetime

FORMATS = ['text', 'number', 'currency', 'percent', 'date', 'time', 'datetime']
TITLES = {'text': 'Text', 'number': 'Number', 'currency': 'Currency', 'percent': 'Percentage', 'date': 'Date',
          'time': 'Time', 'datetime': 'Date and time'}
MONEY_WORDS = ['price', 'cost', 'amount', 'total', 'freight', 'balance', 'salary', 'fee', 'charge', 'payment',
               'subtotal', 'limit', 'dues']
DECIMAL_TYPES = ['REAL', 'FLOA', 'DOUB', 'DEC', 'NUM']


NOT_TEXT = ('SMALLINT', 'INT', 'BIGINT', 'TINYINT', 'FLOAT', 'DOUBLE', 'REAL', 'DECIMAL', 'NUMERIC', 'MONEY', 'DATE', 'TIME', 'BOOL')


def text_holds_date(name, sql_type):
    """a text column that holds dates, by its name (Type Mapping.incl TypeMapTextHoldsDate; author, 2026-12-12: the API
    Logic Server's Northwind keeps OrderDate and ShippedDate as VARCHAR): ending in "Date", "_date" or " date", or "date"
    alone - not "LastUpdate" or "Mandate".
    """
    t = (sql_type or 'TEXT').upper()
    if t.startswith(NOT_TEXT) or t == 'BIT':
        return False
    n = name or ''
    return n.lower() in ('date',) or n.lower().endswith(('_date', ' date')) or n.endswith('Date')


NOTE_WORDS = ('notes', 'note', 'comments', 'comment', 'memo', 'remarks')


def text_is_note(name, sql_type):
    """a text column that holds notes (Type Mapping.incl TypeMapTextIsNote; author, 2026-12-12: "put an ICON (Symbol)
    for a note"): long text (TEXT, or a length of 200 or more) named Notes, Note, Comments, Memo, Remarks, or ending in
    one ("ShipNotes", "order_notes"). A Text area in a Form; a small note symbol in a List, its text in an overlay.
    """
    t = (sql_type or 'TEXT').upper()
    if t.startswith(NOT_TEXT) or t == 'BIT':
        return False
    length = int(t.split('(')[1].split(')')[0].split(',')[0] or 0) if '(' in t else 0
    if 0 < length < 200:
        return False
    n = name or ''
    low = n.lower()
    if low in NOTE_WORDS or low.endswith(tuple('_' + w for w in NOTE_WORDS) + tuple(' ' + w for w in NOTE_WORDS)):
        return True
    return n.endswith(('Notes', 'Comments', 'Memo', 'Remarks'))


def recommended_format(name, sql_type, is_key=False, is_fk=False):
    t = (sql_type or '').upper()
    n = (name or '').lower()
    if is_key or is_fk: return 'text'
    if 'BOOL' in t or t == 'BIT': return 'text'
    if t.startswith('DATETIME') or t.startswith('TIMESTAMP'): return 'datetime'
    if t.startswith('DATE'): return 'date'
    if t.startswith('TIME'): return 'time'
    if text_holds_date(name, sql_type): return 'date'
    if 'MONEY' in t or 'CURRENCY' in t: return 'currency'
    decimal = any(d in t for d in DECIMAL_TYPES)
    if decimal and ('percent' in n or 'pct' in n or n.endswith('discount') or n.endswith('rate')): return 'percent'
    if decimal and any(w in n for w in MONEY_WORDS): return 'currency'
    if decimal or 'INT' in t: return 'number'
    return 'text'


def attribute_format(field):
    """the designer's (Design.json "format", a title or a name), else the recommendation"""
    chosen = (field.get('design') or {}).get('format', '')
    for f in FORMATS:
        if chosen in (f, TITLES[f]): return f
    return recommended_format(field['name'], field.get('type'), field.get('pk', False), bool(field.get('lookup')))


def stored_date(value):
    """a stored date or date-time as a datetime: "1996-07-04", "1996-07-04 00:00:00.000", "1996-07-04T14:30:00";
       a time alone "14:30" / "14:30:00" on 2001-01-01 (NSDate's reference day, as the FB side); None if unreadable"""
    if value is None: return None
    s = str(value).strip().replace('T', ' ')
    for form, size in (('%Y-%m-%d %H:%M:%S', 19), ('%Y-%m-%d %H:%M', 16), ('%Y-%m-%d', 10)):
        try: return datetime.datetime.strptime(s[:size], form)
        except ValueError: pass
    for form, size in (('%H:%M:%S', 8), ('%H:%M', 5)):
        try: return datetime.datetime.strptime('2001-01-01 ' + s[:size], '%Y-%m-%d ' + form)
        except ValueError: pass
    return None


def display_text(value, fmt):
    """what the user sees, en_US (the FB side uses the user's own region: the same styles)"""
    if value is None or value == '': return ''
    if fmt in ('date', 'time', 'datetime'):
        d = stored_date(value)
        if d is None: return str(value)
        date = d.strftime('%b ') + str(d.day) + d.strftime(', %Y')
        hour = d.hour % 12 or 12
        clock = '%d:%02d %s' % (hour, d.minute, 'AM' if d.hour < 12 else 'PM')
        return {'date': date, 'time': clock, 'datetime': date + ', ' + clock}[fmt]
    if fmt in ('currency', 'percent', 'number'):
        try: n = float(value)
        except (TypeError, ValueError): return str(value)
        if fmt == 'currency': return ('-' if n < 0 else '') + '${:,.2f}'.format(abs(n))
        if fmt == 'percent':
            p = round(n * 100, 2)
            return ('%d' % p if p == int(p) else ('%g' % p)) + '%'
        return str(value)
    return str(value)


def display_value(text, fmt):
    """text typed into a Currency or Percentage field (or a grid's cell) -> the number stored; None for empty;
       the text itself when it is not a number. Percentage: "5%" and "5" are 0.05; "0.05" (below 1, no %) stays."""
    if text is None: return None
    s = text.strip()
    if s == '': return None
    if fmt not in ('currency', 'percent', 'number'): return s
    negative = s.startswith('(') and s.endswith(')') or s.startswith('-')
    digits = re.sub(r'[^0-9.]', '', s)
    if digits.count('.') > 1 or digits in ('', '.'): return s
    n = float(digits) * (-1 if negative else 1)
    if fmt == 'percent' and ('%' in s or abs(n) >= 1): n = n / 100
    return n


def model_formats(db):
    con = sqlite3.connect(db)
    out = {}
    for (table,) in con.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'"):
        fks = {r[3] for r in con.execute(f'pragma foreign_key_list("{table}")')}
        for cid, name, sql_type, notnull, dflt, pk in con.execute(f'pragma table_info("{table}")'):
            out[(table, name)] = recommended_format(name, sql_type, bool(pk), name in fks)
    return out


def test():
    failures = []

    def check(ok, what):
        print(('PASS  ' if ok else 'FAIL  ') + what)
        if not ok: failures.append(what)

    cases = [  # name, type, key, fk, expected - Northwind's columns and some of other databases
        ('OrderDate', 'DATETIME', False, False, 'datetime'), ('BirthDate', 'DATE', False, False, 'date'),
        ('OpensAt', 'TIME', False, False, 'time'), ('UnitPrice', 'DECIMAL', False, False, 'currency'),
        ('Freight', 'DECIMAL(10,2)', False, False, 'currency'), ('AmountTotal', 'DECIMAL(15,2)', False, False, 'currency'),
        ('Balance', 'NUMERIC', False, False, 'currency'), ('CreditLimit', 'Decimal', False, False, 'currency'), ('Salary', 'MONEY', False, False, 'currency'),
        ('Discount', 'REAL', False, False, 'percent'), ('TaxRate', 'DECIMAL(5,4)', False, False, 'percent'),
        ('CommissionPct', 'FLOAT', False, False, 'percent'), ('Quantity', 'INTEGER', False, False, 'number'),
        ('UnitsInStock', 'SMALLINT', False, False, 'number'), ('TotalItems', 'INTEGER', False, False, 'number'),
        ('Weight', 'REAL', False, False, 'number'), ('CompanyName', 'VARCHAR(40)', False, False, 'text'),
        ('Discontinued', 'BOOLEAN', False, False, 'text'), ('OrderID', 'INTEGER', True, False, 'text'),
        ('ProductID', 'INTEGER', False, True, 'text'), ('Notes', 'TEXT', False, False, 'text'),
        ('UpdatedAt', 'TIMESTAMP', False, False, 'datetime'),
        # text that holds dates, by name (ALS Northwind: OrderDate and ShippedDate are VARCHAR(8000))
        ('OrderDate', 'VARCHAR(8000)', False, False, 'date'), ('ShippedDate', 'VARCHAR(8000)', False, False, 'date'),
        ('ship_date', 'TEXT', False, False, 'date'), ('Date', '', False, False, 'date'),
        ('LastUpdate', 'VARCHAR(20)', False, False, 'text'), ('Mandate', 'TEXT', False, False, 'text'),
        ('DateCode', 'INTEGER', False, False, 'number'), ('ShipDate', 'VARCHAR(10)', True, False, 'text')]
    for name, t, key, fk, want in cases:
        got = recommended_format(name, t, key, fk)
        check(got == want, f'{name} {t}{" (key)" if key else ""}{" (foreign key)" if fk else ""} -> {want} (got {got})')
    check(attribute_format({'name': 'Discount', 'type': 'REAL', 'design': {'format': 'Number'}}) == 'number',
          "the designer's choice (Design.json format: Number) wins over the recommendation (Percentage)")
    check(attribute_format({'name': 'Discount', 'type': 'REAL', 'design': {'format': ''}}) == 'percent',
          'an empty choice is the recommendation')
    shown = [('1996-07-04 00:00:00.000', 'date', 'Jul 4, 1996'), ('1996-07-04T14:30:00', 'datetime', 'Jul 4, 1996, 2:30 PM'),
             ('1996-07-04', 'datetime', 'Jul 4, 1996, 12:00 AM'), ('14:30:00', 'time', '2:30 PM'), ('09:05', 'time', '9:05 AM'),
             (18, 'currency', '$18.00'), (1234.5, 'currency', '$1,234.50'), (-3.2, 'currency', '-$3.20'),
             (0.05, 'percent', '5%'), (0.125, 'percent', '12.5%'), (None, 'currency', ''), ('n/a', 'date', 'n/a'),
             ('Chai', 'text', 'Chai'), (12, 'number', '12')]
    for value, fmt, want in shown:
        got = display_text(value, fmt)
        check(got == want, f'{value!r} as {fmt} shows "{want}" (got "{got}")')
    typed = [('$1,234.50', 'currency', 1234.5), ('1234.5', 'currency', 1234.5), ('($3.20)', 'currency', -3.2),
             ('5%', 'percent', 0.05), ('5', 'percent', 0.05), ('0.05', 'percent', 0.05), ('12.5 %', 'percent', 0.125),
             ('', 'currency', None), ('abc', 'currency', 'abc'), ('Chai', 'text', 'Chai')]
    for text, fmt, want in typed:
        got = display_value(text, fmt)
        ok = got == want if not isinstance(want, float) else isinstance(got, float) and abs(got - want) < 1e-9
        check(ok, f'"{text}" typed as {fmt} is stored as {want!r} (got {got!r})')
    for value, fmt in ((18.0, 'currency'), (0.05, 'percent'), (1234.5, 'currency')):
        check(abs(display_value(display_text(value, fmt), fmt) - value) < 1e-9, f'{value} as {fmt}: shown and typed back unchanged')
    # notes: long text named like a note is a Text area in a Form and a note symbol in a List
    for name, t, want in (('Notes', 'TEXT', True), ('notes', 'TEXT', True), ('Note', 'NVARCHAR(1024)', True),
                          ('ShipNotes', 'TEXT', True), ('order_notes', 'TEXT', True), ('Comments', 'CLOB', True),
                          ('Memo', None, True), ('Remarks', 'TEXT', True), ('Notes', 'VARCHAR(40)', False),
                          ('Notes', 'INTEGER', False), ('Banknote', 'TEXT', False), ('Description', 'TEXT', False),
                          ('NoteCount', 'TEXT', False), ('Notes', 'VARCHAR(255)', True)):
        check(text_is_note(name, t) == want, f'{name} {t}: a note {want}')
    print('display_formats_reference: ' + ('FAIL' if failures else 'OK'))
    return 0 if not failures else 1


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--test': sys.exit(test())
    if len(sys.argv) > 2 and sys.argv[1] == '--model':
        for (t, c), f in sorted(model_formats(sys.argv[2]).items()):
            if f != 'text': print(f'{t}.{c}: {f}')
        sys.exit(0)
    print(__doc__)
