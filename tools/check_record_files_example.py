#!/usr/bin/env python3
"""check_record_files_example.py - test: the Record Files example's C outside the B-tree.

Compiles the text between the markers in src/RecordFilesExample/Sample Data.incl ("sample data core") and
SQLite Comparison.incl ("sqlite comparison core") with a small driver, runs the SQLite side of the benchmark on
1,000 customers, and checks what comes back: every row there, every lookup found, each customer's orders, the
customers in caseless name order, the deletes and adds; and that the sample data's amounts and dates are sound.
Skipped when there is no C compiler or no sqlite3 header.
"""
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = os.path.join(ROOT, 'src', 'RecordFilesExample')

DRIVER = r'''
int main( int argc, char **argv ) {
    long customers = 1000;
    double t = SQLiteBuildPath( argv[1], customers, 5, 4 );
    printf( "build %f\n", t );
    t = SQLiteReopenPath( argv[1] ); printf( "reopen %f\n", t );
    t = SQLiteFindCustomers( 10000, customers, 2026 ); printf( "find %f %ld\n", t, SQLiteLastRows() );
    t = SQLiteOrdersOfCustomers( 2000, customers, 2027 ); printf( "orders %f %ld\n", t, SQLiteLastRows() );
    t = SQLiteScanByName(); printf( "scan %f %ld\n", t, SQLiteLastRows() );
    t = SQLiteDeleteAndAdd( 1000, customers * 20, 2028 ); printf( "delete %f %ld\n", t, SQLiteLastRows() );
    t = SQLiteReadNotes( 10000, customers * 5, 2029 ); printf( "notes %f %ld\n", t, SQLiteLastRows() );
    t = SQLiteReviseNotes( 1000, customers * 5, 5, 2030 ); printf( "revise %f %ld\n", t, SQLiteLastRows() );
    SQLiteCloseDatabase();
    RBSeed( 7 ); long lo = 99, hi = 0;
    for ( int n = 0; n < 100000; n++ ) { long r = RBRandom( 50 ); if ( r < lo ) lo = r; if ( r > hi ) hi = r; }
    printf( "random %ld %ld\n", lo, hi );
    char name[64]; RBCustomerNameC( 31, name, sizeof name ); printf( "name %s\n", name );
    char note[4096]; long lo2 = 99999, hi2 = 0, over = 0;
    for ( long i = 1; i <= customers; i++ ) for ( long j = 1; j <= 5; j++ ) for ( long r = 0; r <= 1; r++ ) {
        long n = RBOrderNoteC( i, j, r, note, sizeof note ); if ( n < lo2 ) lo2 = n; if ( n > hi2 ) hi2 = n; if ( n > 255 ) over++;
        if ( (long)strlen( note ) != n ) { printf( "notelength wrong\n" ); return 1; } }
    printf( "notelen %ld %ld %ld\n", lo2, hi2, over );
    return argc > 99;
}
'''


def core(path, start, end):
    text = open(path, 'rb').read().decode('utf-8').replace('\r\n', '\n').replace('\r', '\n')
    return text[text.index(start):text.index(end) + len(end)]


def main():
    cc = shutil.which('cc') or shutil.which('gcc') or shutil.which('clang')
    if not cc or not os.path.exists('/usr/include/sqlite3.h'):
        print('skipped: no C compiler or no sqlite3 header')
        return 0
    failed = []

    def check(name, ok, detail=''):
        print(('PASS  ' if ok else 'FAIL  ') + name + ('' if ok else f'   {detail}'))
        if not ok:
            failed.append(name)

    tmp = tempfile.mkdtemp(prefix='recordfiles')
    try:
        src = '#define _XOPEN_SOURCE 700\n#define _DEFAULT_SOURCE\n#include <sqlite3.h>\n' + \
              core(os.path.join(FOLDER, 'Sample Data.incl'), '/* --- sample data core', '/* --- end sample data core --- */') + '\n' + \
              core(os.path.join(FOLDER, 'SQLite Comparison.incl'), '/* --- sqlite comparison core', '/* --- end sqlite comparison core --- */') + DRIVER
        open(os.path.join(tmp, 'x.c'), 'w').write(src)
        exe = os.path.join(tmp, 'x')
        r = subprocess.run([cc, '-std=c99', '-O2', '-Wall', '-Wextra', '-Werror', '-o', exe, os.path.join(tmp, 'x.c'), '-lsqlite3', '-lm'],
                           capture_output=True, text=True)
        check('the sample data and SQLite comparison compile (-Wall -Wextra -Werror)', r.returncode == 0, r.stderr[:600])
        if r.returncode:
            return 1
        db = os.path.join(tmp, 'c.sqlite')
        out = dict((l.split()[0], l.split()[1:]) for l in subprocess.run([exe, db], capture_output=True, text=True).stdout.splitlines())
        check('SQLite build: done', float(out['build'][0]) >= 0)
        check('10,000 customers by number: every one found', out['find'][1] == '10000')
        con = sqlite3.connect(db)
        counts = [con.execute(f'select count(*) from {t}').fetchone()[0] for t in ('Customer', '"Order"', 'Item')]
        check('1,000 customers, 5,000 orders, 20,000 items (after deleting and adding as many)', counts == [1000, 5000, 20000], str(counts))
        check('the orders of 2,000 customers: 5 each', out['orders'][1] == '10000')
        check('every customer in name order', out['scan'][1] == '1000')
        names = [r[0] for r in con.execute('select Name from Customer order by Name collate nocase')]
        check('names sort caseless, as the name index does', names == sorted(names, key=lambda s: s.upper()))
        check('deletes at random: some ids drawn twice, the rest removed', 900 < int(out['delete'][1]) <= 1000, out['delete'][1])
        bad = con.execute('select count(*) from Item where ItemId <= 20000 and abs(Amount - round(Quantity * UnitPrice * (100 - (select Discount from "Order" o where o.OrderId = Item.OrderId)) / 100.0, 2)) > 0.005').fetchone()[0]
        check('every item: quantity x price less the discount, to the cent', bad == 0, f'{bad} wrong')
        bad = con.execute('select count(*) from "Order" o where abs(AmountTotal - (select coalesce(sum(Amount), 0) from Item i where i.OrderId = o.OrderId and i.ItemId <= 20000)) > 0.005 and (select count(*) from Item i where i.OrderId = o.OrderId and i.ItemId <= 20000) = o.ItemCount').fetchone()[0]
        check('every order that kept its items: its items added up', bad == 0, f'{bad} wrong')
        bad = con.execute('select count(*) from Customer c where abs(Balance - (select coalesce(sum(AmountTotal), 0) from "Order" o where o.CustomerId = c.CustomerId and ShippedDate = 0)) > 0.005').fetchone()[0]
        check('every customer: the unshipped orders added up', bad == 0, f'{bad} wrong')
        dates = [r[0] for r in con.execute('select OrderDate from "Order"')]
        check('order dates are real dates (yyyymmdd)', all(1 <= d // 100 % 100 <= 12 and 1 <= d % 100 <= 28 for d in dates))
        check('random numbers: 1 to n', out['random'] == ['1', '50'])
        check('a customer name: "Last, First n"', ' '.join(out['name']) == 'Hughes, Carla 31', ' '.join(out['name']))
        lo, hi, over = (int(x) for x in out['notelen'])
        check(f'order notes: {lo} to {hi} characters, {over} of 10,000 longer than a Str255 holds', lo > 100 and 1500 < hi < 4095 and over > 8000, str(out['notelen']))
        notes = con.execute('select OrderId, CustomerId, Note from "Order"').fetchall()
        bad = [o for o, c, n in notes if not n.startswith(f'Order {(o - 1) % 5 + 1} of customer {c}')]
        check('every order has its own note (SQLite, from the same formula)', not bad and len(notes) == 5000, str(bad[:3]))
        revised = sum(1 for *_, n in notes if ', revised. ' in n)
        check(f'notes revised: {revised} orders (some drawn twice)', 900 < revised <= 1000 and out['revise'][1] == '1000', f'{revised} {out["revise"]}')
        check('10,000 notes read: characters counted', int(out['notes'][1]) > 10000 * lo, out['notes'][1])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f'check_record_files_example: {len(failed)} failed')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
