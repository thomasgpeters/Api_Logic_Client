#!/usr/bin/env python3
"""The SQL Generator's shorter inputs - whole lists in one call, and a query from JSON - and the reference for their FB
port in src/Runtime/DataObject_Super.incl (author, 2026-12-05: "add a comma separated list ... and then the system will
call it in enumeration"; "the ability to add a JSON as an input").

    python3 tools/sql_lists_reference.py --test

Each list function only reads text and calls the one-at-a-time builders (AddTableToQuery, AddColumnToQuery, ...), so
the dictionaries, the SQL and the values are the same as before. The test builds each query both ways and compares
them, then runs the SQL on SQLite. The FB functions follow these steps one for one:

    AddTablesToQuery( query, @"person p, contact AS c" )                      name [AS] alias; alias defaults to the name
    AddColumnsToQuery( query, @"p.surName Surname, c.value" )                 column [AS] alias; alias defaults to the column
    AddAssociationsToQuery( query, @"c.personID = p.id" )                     left op right
    AddFiltersToQuery( query, @"p.balance > ? AND c.type IN ('Email', 'Phone')", @[ @100 ] )
                                                                              ? takes the next value; 'text', numbers and
                                                                              NULL are bound too, never pasted into the SQL
    AddOrdersToQuery( query, @"p.surName, p.balance DESC" )
    AddColumnsToInsert / AddColumnsToUpdate( statement, @"givenName, balance = 15.5", @[ @"Kai" ] )
    QueryFromJSON( json ) / QueryFromDictionary( dict )                       keys: tables, columns, associations,
                                                                              filters, values, orderby
"""
import sqlite3
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jsonapi_reference import (init_query, add_table, add_column, add_association, add_filter, add_order, init_write,
                               add_column_value, generate_select_sql, parameter_values, quote, where_sql,
                               IS_EQUAL, IS_NOT_EQUAL, IS_LT, IS_GT, IS_LE, IS_GE, IS_IN, IS_NOT_IN, IS_NULL,
                               IS_NOT_NULL, IS_LIKE, IS_NOT_LIKE, AND, OR, NULL_T, INTEGER_T, REAL_T, TEXT_T, BLOB_T)

OPERATORS = {'=': IS_EQUAL, '==': IS_EQUAL, '!=': IS_NOT_EQUAL, '<>': IS_NOT_EQUAL, '<': IS_LT, '>': IS_GT,
             '<=': IS_LE, '>=': IS_GE}


# --- SQLListTokens: words, 'text', "names" (inside a word), operators, commas, parentheses -----------------------
def tokens(text):
    out, word, i, n = [], '', 0, len(text)
    while i < n:
        c = text[i]
        if c in ' \t\r\n':
            if word: out.append(word); word = ''
            i += 1
        elif c in ',()':
            if word: out.append(word); word = ''
            out.append(c)
            i += 1
        elif c == "'":                                   # a text value: to the closing quote; '' is a quote inside it
            if word: out.append(word); word = ''
            j = i + 1
            while j < n:
                if text[j] == "'":
                    if j + 1 < n and text[j + 1] == "'": j += 2; continue
                    break
                j += 1
            if j >= n: j = n - 1
            out.append(text[i:j + 1])
            i = j + 1
        elif c in '"`[':                                 # a quoted name: part of the word, spaces and all
            close = ']' if c == '[' else c
            j = text.find(close, i + 1)
            if j < 0: j = n - 1
            word += text[i:j + 1]
            i = j + 1
        elif c in '<>=!':
            if word: out.append(word); word = ''
            j = i
            while j < n and text[j] in '<>=!': j += 1
            out.append(text[i:j])
            i = j
        else:
            word += c
            i += 1
    if word: out.append(word)
    return out


# --- SQLListItems: the tokens between the commas (outside parentheses) ---------------------------------------------
def items(text):
    out, item, depth = [], [], 0
    for t in tokens(text):
        if t == '(': depth += 1
        if t == ')': depth -= 1
        if t == ',' and depth <= 0:
            if item: out.append(item)
            item = []
        else:
            item.append(t)
    if item: out.append(item)
    return out


# --- SQLSplitAlias: "p.surName" -> ("p", "surName"); the first dot outside a quoted name -------------------------
def split_alias(name):
    close = ''
    for i, c in enumerate(name):
        if close:
            if c == close: close = ''
        elif c in '"`[':
            close = ']' if c == '[' else c
        elif c == '.':
            return name[:i], name[i + 1:]
    return '', name


def alias_of(item, default):
    """name [AS] alias"""
    if len(item) >= 3 and item[1].upper() == 'AS': return item[2]
    if len(item) >= 2: return item[1]
    return default


# --- SQLListValue: ? -> the next value; 'text'; NULL; a number; anything else as text ------------------------------
def is_number(t):
    """SQLListIsNumber: strictly a number - [+-] digits [. digits] [e [+-] digits], or [+-] . digits. A leading 0
    followed by a digit is text (a zip code, 04101); so are dates (2026-12-05), phone numbers and over 18 digits."""
    n, i = len(t), 0
    if i < n and t[i] in '+-': i += 1
    start = i
    while i < n and t[i].isdigit(): i += 1
    whole = i - start
    if whole > 1 and t[start] == '0': return False
    frac = 0
    if i < n and t[i] == '.':
        i += 1
        f0 = i
        while i < n and t[i].isdigit(): i += 1
        frac = i - f0
        if frac == 0: return False
    if whole + frac == 0 or whole > 18: return False
    if i < n and t[i] in 'eE':
        i += 1
        if i < n and t[i] in '+-': i += 1
        e0 = i
        while i < n and t[i].isdigit(): i += 1
        if i == e0: return False
    return i == n


def base64_value(t):
    """SQLBase64Value: 'base64:<text>' or a data URI ('data:image/png;base64,<text>') -> the bytes (a BLOB); else None."""
    import base64, binascii
    body = None
    if t.startswith('base64:'):
        body = t[7:]
    elif t.startswith('data:') and ';base64,' in t[:80]:
        body = t[t.index(';base64,') + 8:]
    if body is None: return None
    try:
        return base64.b64decode(''.join(c for c in body if c.isalnum() or c in '+/='), validate=False)
    except (binascii.Error, ValueError):
        return None


def string_value(t, quoted=False):
    """SQLStringValue: a value written as text. Quoted: text (or a BLOB from base64). Not quoted: NULL, a number, a
    BLOB from base64, else the text as it is - dates and times stay text in SQLite's format."""
    blob = base64_value(t)
    if blob is not None: return blob
    if quoted: return t
    if t.upper() == 'NULL': return None
    if is_number(t):
        return float(t) if any(c in t for c in '.eE') else int(t)
    return t


REFUSED = object()


def word_value(t):
    """SQLListWord: a value written in a list without quotes (author, 2026-12-05: "the lists have to be quoted values"):
    NULL or a number; anything else is refused - text goes in single quotes, as in SQL ('Elif', 'O''Brien',
    '2026-12-05'), so a word is never guessed at."""
    if t.upper() == 'NULL': return None
    if is_number(t): return float(t) if any(c in t for c in '.eE') else int(t)
    return REFUSED


def refuse(statement, what):
    """SQLListRefuse: the statement is marked; its Generate...SQL then gives no SQL (the first refusal is kept)"""
    statement.setdefault('listerror', 'text in a list must be in single quotes: ' + what)


def list_error(statement):
    """StatementListError: why a list was refused, or None"""
    return statement.get('listerror')


def quote_text(t):
    """SQLQuoteText: a value to write into a list's text, quoted: O'Brien -> 'O''Brien' (a quote doubled, as SQL does).
    Only for text you put in the list itself; values passed in the array (or JSON "values") need nothing - they are
    bound to ?, so their quotes never reach the SQL."""
    return "'" + str(t).replace("'", "''") + "'"


def date_text(d):
    """SQLDateText: a date as SQLite keeps it - 'YYYY-MM-DD HH:MM:SS', in UTC like CURRENT_TIMESTAMP (an NSDate in FB)."""
    import datetime
    if isinstance(d, datetime.datetime):
        if d.tzinfo is not None: d = d.astimezone(datetime.timezone.utc)
        return d.strftime('%Y-%m-%d %H:%M:%S')
    if isinstance(d, datetime.date): return d.strftime('%Y-%m-%d')
    if isinstance(d, datetime.time): return d.strftime('%H:%M:%S')
    return d


def value_list(values):
    """SQLListValues: the values for the ? placeholders - an array, or one comma-separated string. In the string, text
    is 'quoted' (it may hold commas; '' is a quote), numbers and NULL are bare, an empty value is NULL; a bare word is
    refused: the whole list is None. In an array each string is read with string_value (its own value: no quotes
    needed); dates become text."""
    if values is None: return []
    if isinstance(values, str):
        out, i, n = [], 0, len(values)
        while i <= n:
            while i < n and values[i] in ' \t\r\n': i += 1
            if i < n and values[i] == "'":
                j, buf = i + 1, []
                while j < n:
                    if values[j] == "'":
                        if j + 1 < n and values[j + 1] == "'": buf.append("'"); j += 2; continue
                        break
                    buf.append(values[j]); j += 1
                out.append(string_value(''.join(buf), True))
                j += 1
                while j < n and values[j] != ',': j += 1
                i = j + 1
            else:
                j = i
                while j < n and values[j] != ',': j += 1
                part = values[i:j].strip()
                if part:
                    v = word_value(part)
                    if v is REFUSED: return None                   # a word without quotes
                    out.append(v)
                elif j < n or out: out.append(None)                # empty: NULL
                i = j + 1
        return out
    return [string_value(v) if isinstance(v, str) else date_text(v) for v in values]


def value_of(t, values, vi):
    if t == '?':
        return (values[vi] if vi < len(values) else None), vi + 1
    if t.startswith("'"):
        inner = t[1:-1] if len(t) >= 2 and t.endswith("'") else t[1:]
        return string_value(inner.replace("''", "'"), True), vi
    return word_value(t), vi


# --- SQLValueType: the type a value is bound as (the binding goes by the value's class) ---------------------------
def type_of(v):
    if isinstance(v, list): return type_of(v[0]) if v else NULL_T
    if v is None: return NULL_T
    if isinstance(v, bool) or isinstance(v, int): return INTEGER_T
    if isinstance(v, float): return REAL_T
    if isinstance(v, bytes): return BLOB_T
    return TEXT_T


# --- the list functions -------------------------------------------------------------------------------------------
def add_tables(q, text):
    for item in items(text):
        add_table(q, item[0], alias_of(item, item[0]))

def add_columns(q, text):
    for item in items(text):
        add_column(q, item[0], alias_of(item, split_alias(item[0])[1]))

def add_associations(q, text):
    for item in items(text):
        if len(item) < 3: continue
        la, lc = split_alias(item[0])
        ra, rc = split_alias(item[2])
        add_association(q, la, lc, ra, rc, OPERATORS.get(item[1], IS_EQUAL))

def add_orders(q, text):
    for item in items(text):
        alias, column = split_alias(item[0])
        add_order(q, alias or None, column, len(item) >= 2 and item[1].upper() == 'DESC')

def default_alias(statement):
    """a filter written without its table's alias: the alias of the query's only table"""
    tables = statement.get('selecttables')
    if tables is not None and len(tables) == 1: return tables[0]['aliasname']
    return None

def add_filters(statement, text, values=()):
    given = values
    values = value_list(values)
    if values is None: return refuse(statement, given)
    t = tokens(text)
    n, i, vi, logic = len(t), 0, 0, 0
    while i < n:
        u = t[i].upper()
        if u in ('AND', ','): logic = AND; i += 1; continue
        if u == 'OR': logic = OR; i += 1; continue
        if t[i] in ('(', ')'): i += 1; continue
        column = t[i]; i += 1
        op = IS_EQUAL
        u = t[i].upper() if i < n else ''
        if u == 'IS':
            i += 1
            op = IS_NULL
            if i < n and t[i].upper() == 'NOT': op = IS_NOT_NULL; i += 1
            if i < n and t[i].upper() == 'NULL': i += 1
        elif u == 'NOT':
            i += 1
            op = IS_NOT_IN if i < n and t[i].upper() == 'IN' else IS_NOT_LIKE
            i += 1
        elif u == 'IN': op = IS_IN; i += 1
        elif u == 'LIKE': op = IS_LIKE; i += 1
        elif i < n: op = OPERATORS.get(t[i], IS_EQUAL); i += 1
        value = None
        if op not in (IS_NULL, IS_NOT_NULL):
            if op in (IS_IN, IS_NOT_IN) and i < n and t[i] == '(':
                i += 1
                value = []
                while i < n and t[i] != ')':
                    if t[i] != ',':
                        v, vi = value_of(t[i], values, vi)
                        if v is REFUSED: return refuse(statement, t[i])
                        value.append(v)
                    i += 1
                i += 1
            elif i < n:
                if t[i].upper() == 'NULL' and op in (IS_EQUAL, IS_NOT_EQUAL):     # = NULL means IS NULL
                    op = IS_NULL if op == IS_EQUAL else IS_NOT_NULL
                else:
                    value, vi = value_of(t[i], values, vi)
                    if value is REFUSED: return refuse(statement, t[i])
                i += 1
        alias, col = split_alias(column)
        add_filter(statement, alias or default_alias(statement), col, value, type_of(value), op, logic)
        logic = AND

def add_column_values(statement, text, values=()):
    given = values
    values = value_list(values)
    if values is None: return refuse(statement, given)
    vi = 0
    for item in items(text):
        if len(item) >= 3 and item[1] == '=':          # name = value (a literal, NULL or ?)
            value, vi = value_of(item[2], values, vi)
            if value is REFUSED: return refuse(statement, item[2])
        else:                                            # name: the next value
            value, vi = value_of('?', values, vi)
        add_column_value(statement, item[0], value, type_of(value))


def list_text(v, separator):
    if isinstance(v, str): return v
    if isinstance(v, list): return separator.join(str(x) for x in v)
    return ''

def query_from_dictionary(spec):
    q = init_query()
    for key, fn in (('tables', add_tables), ('columns', add_columns), ('associations', add_associations), ('orderby', add_orders)):
        text = list_text(spec.get(key), ', ')
        if text: fn(q, text)
    text = list_text(spec.get('filters'), ' AND ')
    if text: add_filters(q, text, spec.get('values'))
    return q


# --- results as CSV (DataObject.incl): the first line the column names, then one line per row, every value quoted -----
def query_column_names(q):
    """QueryColumnNames: the columns a SELECT gives back, in order - each alias as the rows' keys have it ('Given Name'
    -> Given Name)."""
    out = []
    for c in q['selectcols']:
        a = c.get('aliasname') or c['columnname']
        if len(a) >= 2 and a[0] in '\'"`[' and a[-1] in '\'"`]': a = a[1:-1]
        out.append(a)
    return out


def csv_field(v):
    """CSVField: one value, quoted, a quote inside doubled (RFC 4180); NULL is empty; bytes as base64; dates as SQLite text;
    numbers as NSNumber writes them."""
    import base64
    if v is None: return ''
    if isinstance(v, (bytes, bytearray)): v = base64.b64encode(bytes(v)).decode()
    elif isinstance(v, float) and v == int(v) and abs(v) < 1e15: v = int(v)     # as NSNumber's stringValue: 2.0 -> 2
    v = date_text(v) if not isinstance(v, (str, int, float)) else v
    return '"' + str(v).replace('"', '""') + '"'


def rows_to_csv(rows, columns):
    """RowsToCSV: the header line, then a line per row (CRLF), each value csv_field."""
    lines = [','.join(csv_field(c) for c in columns)]
    for r in rows:
        lines.append(','.join(csv_field(r.get(c)) for c in columns))
    return '\r\n'.join(lines) + '\r\n'


def results_to_csv(q, rows):
    """ResultsToCSV: a SELECT's results as CSV - its column names, then its rows."""
    return rows_to_csv(rows, query_column_names(q))


# --- the test -----------------------------------------------------------------------------------------------------
FAILS = []

def check(name, ok, info=''):
    print(('ok    ' if ok else 'FAIL  ') + name + ('' if ok else '\n      ' + info))
    if not ok: FAILS.append(name)

def same(name, a, b):
    sa, sb = generate_select_sql(a), generate_select_sql(b)
    va, vb = parameter_values(a), parameter_values(b)
    check(name, sa == sb and va == vb and a == b, f'lists: {sa} {va}\n      one by one: {sb} {vb}')

def test():
    # tokens and splitting
    check('tokens: names, operators, text with a quote in it, commas',
          tokens("p.balance>=100, c.type = 'O''Brien' AND p.\"Given Name\" IN (?, 2)") ==
          ['p.balance', '>=', '100', ',', 'c.type', '=', "'O''Brien'", 'AND', 'p."Given Name"', 'IN', '(', '?', ',', '2', ')'])
    check('split: the first dot outside a quoted name', split_alias('p."a.b"') == ('p', '"a.b"') and split_alias('x') == ('', 'x'))

    # the smallest program's query, both ways
    a = init_query()
    add_tables(a, 'person p')
    add_columns(a, "p.givenName 'Given Name', p.surName AS Surname, p.balance Balance")
    add_filters(a, 'p.balance > ?', [100.0])
    add_orders(a, 'p.surName')
    b = init_query()
    add_table(b, 'person', 'p')
    add_column(b, 'p.givenName', "'Given Name'"); add_column(b, 'p.surName', 'Surname'); add_column(b, 'p.balance', 'Balance')
    add_filter(b, 'p', 'balance', 100.0, REAL_T, IS_GT, 0)
    add_order(b, 'p', 'surName', False)
    same('the smallest program: lists = one at a time', a, b)

    # a join, defaults, AND / OR, literals, IS NULL, LIKE, order DESC
    a = init_query()
    add_tables(a, 'person p, contact AS c')
    add_columns(a, 'p.surName, c.value Email')
    add_associations(a, 'c.personID = p.id')
    add_filters(a, "c.type = 'Email' AND p.balance >= 10.5 OR p.surName LIKE ? AND c.value IS NOT NULL", ['N%'])
    add_orders(a, 'p.surName, p.balance DESC')
    b = init_query()
    add_table(b, 'person', 'p'); add_table(b, 'contact', 'c')
    add_column(b, 'p.surName', 'surName'); add_column(b, 'c.value', 'Email')
    add_association(b, 'c', 'personID', 'p', 'id', IS_EQUAL)
    add_filter(b, 'c', 'type', 'Email', TEXT_T, IS_EQUAL, 0)
    add_filter(b, 'p', 'balance', 10.5, REAL_T, IS_GE, AND)
    add_filter(b, 'p', 'surName', 'N%', TEXT_T, IS_LIKE, OR)
    add_filter(b, 'c', 'value', None, NULL_T, IS_NOT_NULL, AND)
    add_order(b, 'p', 'surName', False); add_order(b, 'p', 'balance', True)
    same('a join with literals, AND / OR, LIKE, IS NOT NULL, DESC', a, b)

    # one table: a filter without its alias takes the table's
    a = init_query(); add_tables(a, 'person p'); add_columns(a, 'p.id'); add_filters(a, 'balance = NULL, surName != NULL')
    b = init_query(); add_table(b, 'person', 'p'); add_column(b, 'p.id', 'id')
    add_filter(b, 'p', 'balance', None, NULL_T, IS_NULL, 0); add_filter(b, 'p', 'surName', None, NULL_T, IS_NOT_NULL, AND)
    same('one table: the alias by default; = NULL is IS NULL; a comma is AND', a, b)

    # IN with a list
    a = init_query(); add_tables(a, 'person p'); add_columns(a, 'p.surName'); add_filters(a, "p.surName IN ('Turing', ?, 'Hopper')", ['Lovelace'])
    check('IN ( ?, ?, ? ): one placeholder per value', generate_select_sql(a).endswith('"p"."surName" IN ( ?, ?, ? )')
          and parameter_values(a) == ['Turing', 'Lovelace', 'Hopper'], generate_select_sql(a))
    a2 = init_query(); add_tables(a2, 'person p'); add_columns(a2, 'p.surName'); add_filters(a2, 'p.surName NOT IN ?', [['Turing', 'Hopper']])
    check('NOT IN ?, the value a list', generate_select_sql(a2).endswith('NOT IN ( ?, ? )') and parameter_values(a2) == ['Turing', 'Hopper'])

    # JSON
    import json
    spec = json.loads('{"tables": "person p, contact c", "columns": ["p.surName", "c.value Email"], '
                      '"associations": "c.personID = p.id", "filters": ["c.type = ?", "p.balance > ?"], '
                      '"values": ["Email", 100], "orderby": "p.surName"}')
    a = query_from_dictionary(spec)
    b = init_query()
    add_tables(b, 'person p, contact c'); add_columns(b, 'p.surName, c.value Email'); add_associations(b, 'c.personID = p.id')
    add_orders(b, 'p.surName'); add_filters(b, 'c.type = ? AND p.balance > ?', ['Email', 100])
    same('JSON: the same query as the lists (arrays and strings both)', a, b)

    # INSERT and UPDATE columns
    w = init_write('insertintotable', False); w['insertintotable'] = 'person'
    add_column_values(w, "givenName, surName, balance = 15.5, type = 'Personal', note = NULL", ['Kai', 'Nakamura'])
    w2 = init_write('insertintotable', False); w2['insertintotable'] = 'person'
    for c, v, t in (('givenName', 'Kai', TEXT_T), ('surName', 'Nakamura', TEXT_T), ('balance', 15.5, REAL_T), ('type', 'Personal', TEXT_T), ('note', None, NULL_T)):
        add_column_value(w2, c, v, t)
    check('INSERT columns: names with values, = literals, NULL', w == w2, str(w))
    u = init_write('updatetable', True); u['updatetable'] = 'person'
    add_column_values(u, 'balance', [99.0]); add_filters(u, 'id = ?', [3])
    check('UPDATE: SET from the list, WHERE from AddFiltersToQuery', parameter_values(u) == [99.0, 3]
          and where_sql(u['filter'], False, ' WHERE ') == ' WHERE "id" = ?')

    # run on SQLite: the IN list and a join, both ways the same rows
    db = sqlite3.connect(':memory:')
    db.executescript("CREATE TABLE person ( id INTEGER PRIMARY KEY, givenName TEXT, surName TEXT, balance REAL );"
                     "CREATE TABLE contact ( id INTEGER PRIMARY KEY, personID INTEGER, type TEXT, value TEXT );"
                     "INSERT INTO person VALUES (1,'Ada','Lovelace',1815),(2,'Alan','Turing',42),(3,'Grace','Hopper',1906.5);"
                     "INSERT INTO contact VALUES (1,1,'Email','ada@example.com'),(2,3,'Email','grace@example.com'),(3,2,'Phone','555');")
    rows = db.execute(generate_select_sql(a), parameter_values(a)).fetchall()
    check('SQLite: the JSON query runs and finds the two by email over 100', rows == [('Hopper', 'grace@example.com'), ('Lovelace', 'ada@example.com')], str(rows))
    q = init_query(); add_tables(q, 'person p'); add_columns(q, 'p.givenName'); add_filters(q, "p.surName IN ('Turing', 'Hopper')"); add_orders(q, 'p.givenName')
    rows = db.execute(generate_select_sql(q), parameter_values(q)).fetchall()
    check('SQLite: IN with two values finds both', rows == [('Alan',), ('Grace',)], str(rows))
    q = init_query(); add_tables(q, 'person p'); add_columns(q, 'p.givenName'); add_filters(q, 'p.surName NOT IN ?', [['Turing', 'Hopper']])
    rows = db.execute(generate_select_sql(q), parameter_values(q)).fetchall()
    check('SQLite: NOT IN with a list value', rows == [('Ada',)], str(rows))

    # the SQL Generator example's examples 11 and 12 (src/SQLGeneratorExample/CRM Examples.incl), on its CRM data
    crm = sqlite3.connect(':memory:')
    crm.executescript("CREATE TABLE person ( id INTEGER PRIMARY KEY, type TEXT, givenName TEXT, middleName TEXT, surName TEXT, balance REAL DEFAULT 0 );"
                      "CREATE TABLE contact ( id INTEGER PRIMARY KEY, personID INTEGER, type TEXT, contact TEXT );"
                      "INSERT INTO person VALUES (1,'Business','Maria',NULL,'Santos',250),(2,'Personal','James',NULL,'Okafor',0),"
                      "(3,'Business','Lena',NULL,'Fischer',1200.5),(4,'Personal','Tom',NULL,'Becker',75.25),(5,'Business','Priya',NULL,'Raman',430);"
                      "INSERT INTO contact VALUES (1,1,'Email','maria.santos@test.com'),(2,1,'Phone','207-555-0142'),(3,2,'Email','j.okafor@example.com'),"
                      "(4,3,'Email','lena@test.com'),(5,4,'Phone','608-555-0199'),(6,5,'Email','priya.raman@test.com');")
    q = init_query()
    add_tables(q, 'person p, contact c')
    add_columns(q, "p.givenName 'Given Name', p.surName Surname, c.type Type, c.contact Contact")
    add_associations(q, 'c.personID = p.id')
    add_filters(q, "c.type IN ('Email', 'Phone') AND p.balance > ?", [100.0])
    add_orders(q, 'p.surName, c.type DESC')
    rows = crm.execute(generate_select_sql(q), parameter_values(q)).fetchall()
    check('example 11: lists, a join, IN and ?', rows == [('Lena', 'Fischer', 'Email', 'lena@test.com'),
          ('Priya', 'Raman', 'Email', 'priya.raman@test.com'), ('Maria', 'Santos', 'Phone', '207-555-0142'),
          ('Maria', 'Santos', 'Email', 'maria.santos@test.com')], str(rows))
    q = query_from_dictionary(json.loads('{ "tables": "person p", "columns": ["p.givenName \'Given Name\'", "p.surName Surname", '
                                         '"p.balance Balance"], "filters": "p.surName NOT IN (?, ?) OR p.balance IS NULL", '
                                         '"values": ["Okafor", "Fischer"], "orderby": "p.balance DESC" }'))
    rows = crm.execute(generate_select_sql(q), parameter_values(q)).fetchall()
    check('example 12: a query from JSON, NOT IN', rows == [('Priya', 'Raman', 430.0), ('Maria', 'Santos', 250.0), ('Tom', 'Becker', 75.25)], str(rows))

    # values as strings: a comma-separated string or an array of strings; numbers, dates, NULL, base64 (author, 2026-12-05)
    import base64, datetime
    check('numbers from strings, strictly', [is_number(t) for t in ('15', '-3', '0', '0.5', '15.5', '+2', '.5', '1e3', '2.5E-2')] == [True] * 9
          and not any(is_number(t) for t in ('04101', '2026-12-05', '608-555-0199', '1-2', '12:30', '.', '1e', '1234567890123456789', 'e5', '')))
    vals = value_list("'Personal', 'Elif',15.5, '04101', '2026-12-05 10:30:00', 'Smith, Jr.', 'O''Brien', '42', NULL, , 7")
    check('a comma-separated string of values', vals == ['Personal', 'Elif', 15.5, '04101', '2026-12-05 10:30:00', 'Smith, Jr.', "O'Brien", '42', None, None, 7], str(vals))
    for bare in ("Personal, 'Elif'", "'Elif', 04101", "2026-12-05", "'a', 608-555-0199", "Smith, Jr.", "TRUE"):
        check('a word without quotes refuses the list: ' + bare, value_list(bare) is None)
    w = init_write('insertintotable', False); w['insertintotable'] = 'person'
    add_column_values(w, 'type, givenName', "Personal, 'Elif'")
    check('a refused list marks the statement', list_error(w) == "text in a list must be in single quotes: Personal, 'Elif'", str(list_error(w)))
    q = init_query(); add_tables(q, 'person p'); add_columns(q, 'p.id'); add_filters(q, "p.surName = Okafor")
    check('a bare word in a filter is refused too', list_error(q) == 'text in a list must be in single quotes: Okafor')
    q = init_query(); add_tables(q, 'person p'); add_columns(q, 'p.id'); add_filters(q, "p.type IN ('Email', Phone)")
    check('and in an IN list', list_error(q) == 'text in a list must be in single quotes: Phone')
    q = init_query(); add_tables(q, 'person p'); add_columns(q, 'p.id'); add_filters(q, "p.surName = 'Okafor' AND p.balance > 10.5 AND p.note = NULL")
    check('quoted text, numbers and NULL are not refused', list_error(q) is None)
    vals = value_list(['Elif', '15.5', '04101', '2026-12-05', 3, None, datetime.datetime(2026, 12, 5, 14, 30, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=-5))), datetime.date(2026, 12, 5)])
    check('an array of strings: the same rules; dates as SQLite keeps them (UTC)', vals == ['Elif', 15.5, '04101', '2026-12-05', 3, None, '2026-12-05 19:30:00', '2026-12-05'], str(vals))
    png = bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A]) + bytes(range(40))
    b64 = base64.b64encode(png).decode()
    check('base64: and a data URI become bytes (a BLOB); in a string list, quoted', value_list([ 'base64:' + b64, 'data:image/png;base64,' + b64 ]) == [png, png]
          and value_list("'data:image/png;base64," + b64 + "', 1") == [png, 1])
    w = init_write('insertintotable', False); w['insertintotable'] = 'item'
    add_column_values(w, 'name, price, zip, added, photo', "'Lamp', 15.50, '04101', '2026-12-05 10:30:00', 'base64:" + b64 + "'")
    check('INSERT from strings: types from the values', [c['type'] for c in w['columnvalues']] == [TEXT_T, REAL_T, TEXT_T, TEXT_T, BLOB_T], str([c['type'] for c in w['columnvalues']]))
    db2 = sqlite3.connect(':memory:')
    db2.execute('CREATE TABLE item ( id INTEGER PRIMARY KEY, name TEXT, price REAL, zip TEXT, added TEXT, photo BLOB )')
    cols = ', '.join(quote(c['columnname']) for c in w['columnvalues'])
    db2.execute(f'INSERT INTO "item" ( {cols} ) VALUES ( ?, ?, ?, ?, ? )', parameter_values(w))
    q = init_query(); add_tables(q, 'item i'); add_columns(q, 'i.name, i.price, i.zip, i.photo')
    add_filters(q, "i.added >= ? AND i.price > ?", "'2026-12-01', 10")
    rows = db2.execute(generate_select_sql(q), parameter_values(q)).fetchall()
    check('SQLite: the image back byte for byte; the date compared as text, the price as a number', rows == [('Lamp', 15.5, '04101', png)], str(rows)[:120])

    # the example app's examples 15 to 17 (CRM Examples.incl): their values and queries
    vals = value_list("15, -3, 0.5, 1e3, '04101', '2026-12-05', '14:30:00', '608-555-0199', '15', NULL, , 'O''Brien'")
    check('example 17: what each value becomes', vals == [15, -3, 0.5, 1000.0, '04101', '2026-12-05', '14:30:00', '608-555-0199', '15', None, None, "O'Brien"], str(vals))
    check('example 17: the same list with a word not quoted is refused', value_list("15, 04101") is None)
    crm.executescript("CREATE TABLE note ( id INTEGER PRIMARY KEY, personID INTEGER, written TEXT, body TEXT, picture BLOB );"
                      "INSERT INTO person VALUES (6,'Personal','Se\u00e1n',NULL,'O''Brien',0);"
                      "INSERT INTO note VALUES (1,6,'2026-12-05 09:00:00','Wants it \"done right\"; won''t pay for ''extras''.',NULL),"
                      "(2,1,'2026-11-30 09:15:00','Asked for a quote on the harbor job.',NULL),(3,4,'2026-12-04 11:05:00','Left a message.',NULL);")
    q = query_from_dictionary({'tables': 'person p, note n', 'columns': "p.givenName 'Given Name', p.surName Surname, n.body Note",
                               'associations': 'n.personID = p.id', 'filters': 'p.surName = ' + quote_text("O'Brien")})
    rows = crm.execute(generate_select_sql(q), parameter_values(q)).fetchall()
    check('example 15: quotes from JSON found through SQLQuoteText and QueryFromDictionary', rows == [('Se\u00e1n', "O'Brien", 'Wants it "done right"; won\'t pay for \'extras\'.')], str(rows))
    q = init_query(); add_tables(q, 'note n, person p'); add_columns(q, 'n.written Written, p.surName Surname')
    add_associations(q, 'n.personID = p.id'); add_filters(q, 'n.written >= ? AND n.written < ?', "'2026-12-01', '2100-01-01 00:00:00'"); add_orders(q, 'n.written DESC')
    rows = crm.execute(generate_select_sql(q), parameter_values(q)).fetchall()
    check('example 16: a date range as one string, newest first', rows == [('2026-12-05 09:00:00', "O'Brien"), ('2026-12-04 11:05:00', 'Becker')], str(rows))

    # quotes in the data (author, 2026-12-05: "the quote will break the sequel"): bound values need nothing; text written
    # into a list is quoted with quote_text
    tricky = ["O'Brien", 'say "hi"', "it''s", "x'); DROP TABLE person; --", "Smith, Jr."]
    db3 = sqlite3.connect(':memory:'); db3.execute('CREATE TABLE person ( id INTEGER PRIMARY KEY, surName TEXT )')
    for t in tricky:
        w = init_write('insertintotable', False); w['insertintotable'] = 'person'
        add_column_values(w, 'surName', [t])
        db3.execute('INSERT INTO "person" ( "surName" ) VALUES ( ? )', parameter_values(w))
    spec = json.loads(json.dumps({'tables': 'person p', 'columns': 'p.surName', 'filters': 'p.surName IN ( ?, ?, ?, ?, ? )', 'values': tricky, 'orderby': 'p.id'}))
    rows = [r[0] for r in db3.execute(generate_select_sql(query_from_dictionary(spec)), parameter_values(query_from_dictionary(spec))).fetchall()]
    check('quotes from JSON and arrays: bound, stored and found as they are', rows == tricky, str(rows))
    for t in tricky:
        q = init_query(); add_tables(q, 'person p'); add_columns(q, 'p.surName'); add_filters(q, 'p.surName = ' + quote_text(t))
        found = db3.execute(generate_select_sql(q), parameter_values(q)).fetchall()
        if found != [(t,)]: check('quote_text: ' + t, False, str(found))
    check('quote_text: a value written into the list text, quotes doubled, finds its row', quote_text("O'Brien") == "'O''Brien'")
    vals = value_list(', '.join(quote_text(t) for t in tricky))
    check('quote_text in a comma-separated string of values', vals == tricky, str(vals))

    # results as CSV (author, 2026-12-05: "the first line having the column names and all the subsequent lines having the values")
    import csv, io
    q = init_query(); add_tables(q, 'person p'); add_columns(q, "p.surName 'Last Name', p.id"); add_orders(q, 'p.id')
    names = query_column_names(q)
    cur = db3.execute(generate_select_sql(q), parameter_values(q))
    rows = [dict(zip([d[0] for d in cur.description], r)) for r in cur.fetchall()]
    text = results_to_csv(q, rows + [{'Last Name': None, 'id': 99}])
    back = list(csv.reader(io.StringIO(text)))
    check('CSV: the header, then every row; quotes and commas survive a CSV reader', names == ['Last Name', 'id']
          and back[0] == ['Last Name', 'id'] and [r[0] for r in back[1:6]] == tricky and back[6] == ['', '99'], text[:160])
    check('CSV: every value quoted, a quote doubled, CRLF lines', text.startswith('"Last Name","id"\r\n"O\'Brien","1"\r\n"say ""hi""","2"'), text[:80])
    check('CSV: a BLOB as base64, a real number as written', csv_field(b'\x89PNG') == '"iVBORw=="' and csv_field(15.5) == '"15.5"' and csv_field(2.0) == '"2"')

    print(f'sql_lists_reference: {len(FAILS)} failed')
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(test() if '--test' in sys.argv else (print(__doc__) or 0))
