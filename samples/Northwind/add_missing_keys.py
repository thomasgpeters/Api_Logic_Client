#!/usr/bin/env python3
"""API Logic Server's Northwind declares no foreign key for Product.SupplierId or Territory.RegionId, so ALS's model
has no Product-Supplier or Territory-Region relationship, and App Builder offers no link or lookup for them (author,
2026-12-11: Supplier dropped on the Product page showed only "Not linked"). This writes a copy with both keys declared.

    python3 samples/Northwind/add_missing_keys.py [IN.sqlite] [OUT.sqlite]
        defaults: NW_with_geolocation.sqlite -> NW_with_keys.sqlite (beside this script)

The keys are added to the tables' CREATE statements in place (SQLite's documented writable_schema route for a change
that does not touch the stored rows), then the copy is checked: integrity_check ok, no row breaks a key."""
import os, shutil, sqlite3, sys

HERE = os.path.dirname(os.path.abspath(__file__))
KEYS = (('Product', 'SupplierId', 'Supplier'), ('Territory', 'RegionId', 'Region'))


def add_keys(source, target):
    shutil.copyfile(source, target)
    db = sqlite3.connect(target)
    version = db.execute('PRAGMA schema_version').fetchone()[0]
    db.execute('PRAGMA writable_schema = ON')
    for table, column, parent in KEYS:
        sql = db.execute("SELECT sql FROM sqlite_master WHERE type = 'table' AND name = ?", (table,)).fetchone()[0]
        clause = f'FOREIGN KEY("{column}") REFERENCES "{parent}"("Id")'
        if clause in sql:
            continue
        end = sql.rstrip().rindex(')')
        sql = sql[:end].rstrip() + f',\n  {clause}\n)'
        db.execute("UPDATE sqlite_master SET sql = ? WHERE type = 'table' AND name = ?", (sql, table))
    db.execute(f'PRAGMA schema_version = {version + 1}')
    db.execute('PRAGMA writable_schema = OFF')
    db.commit()
    db.close()
    db = sqlite3.connect(target)
    problems = []
    if db.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
        problems.append('integrity_check failed')
    for table, column, parent in KEYS:
        if not any(r[2] == parent and r[3] == column for r in db.execute(f'PRAGMA foreign_key_list("{table}")')):
            problems.append(f'{table}.{column} has no key to {parent}')
        broken = db.execute(f'PRAGMA foreign_key_check("{table}")').fetchall()
        if broken:
            problems.append(f'{len(broken)} {table} rows point at no {parent}')
    db.close()
    return problems


if __name__ == '__main__':
    source = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'NW_with_geolocation.sqlite')
    target = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'NW_with_keys.sqlite')
    problems = add_keys(source, target)
    print('\n'.join(problems) if problems else f'wrote {target}: Product.SupplierId -> Supplier, Territory.RegionId -> Region')
    sys.exit(1 if problems else 0)
