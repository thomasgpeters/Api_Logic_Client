#!/usr/bin/env python3
"""
 *   I M A G E R Y    B U S I N E S S     S Y S T E M S,   L L C
 *
 *   geo_locations.py - Latitude and Longitude for Northwind's Customer, Supplier and Shipper tables

Northwind has addresses but no locations; a map (src/Runtime/Record Map.incl) needs them.  This
writes the SQL that adds two columns to each table, Latitude and Longitude (REAL, decimal degrees),
and fills them from the row's City: the city's centre, so the points are approximate (a few
kilometres), good enough to show where customers and suppliers are.  Shippers have no address in
Northwind: their three rows get invented places in Portland, Oregon (their phone numbers are 503,
Portland's area code), and the SQL says so.

    geo_locations.py --write                  samples/Northwind/locations.sql (ALS: Customer, Supplier, Shipper, key Id)
                                              and samples/Northwind/locations_classic.sql (Customers, Suppliers, Shippers)
    geo_locations.py --apply <db.sqlite>      runs the right one on a database (a copy: it changes the file)
    geo_locations.py --test [<db.sqlite>]     every city in the database has a location; the files are up to date

Run the SQL once (sqlite3 <db> < samples/Northwind/locations.sql).  ALTER TABLE fails on a database
that already has the columns: that is harmless, the UPDATEs still run (sqlite3 goes on after an error;
--apply skips the ALTER when the column exists).  On an API Logic Server project, run it on the
server's database, then rebuild the project from the database (ApiLogicServer rebuild-from-database)
so the API has the two attributes.

MIT License. Copyright (c) 2026 Imagery Business Systems, LLC.
"""
import os
import shutil
import sqlite3
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
OUT_ALS = os.path.join(REPO, 'samples', 'Northwind', 'locations.sql')
OUT_CLASSIC = os.path.join(REPO, 'samples', 'Northwind', 'locations_classic.sql')

# a city's centre (decimal degrees, WGS 84), rounded to three places: about 100 m, far finer than a
# city centre is a guess at an address.  Names as Northwind spells them, with the other spellings seen.
CITIES = {
    'Aachen': (50.776, 6.084), 'Albuquerque': (35.084, -106.650), 'Anchorage': (61.218, -149.900),
    'Ann Arbor': (42.281, -83.743), 'Annecy': (45.899, 6.129), 'Barcelona': (41.385, 2.173),
    'Barquisimeto': (10.068, -69.347), 'Bath': (51.381, -2.359), 'Bend': (44.058, -121.315),
    'Bergamo': (45.698, 9.677), 'Berlin': (52.520, 13.405), 'Bern': (46.948, 7.447),
    'Boise': (43.615, -116.202), 'Boston': (42.360, -71.059), 'Brandenburg': (52.412, 12.532),
    'Bruxelles': (50.847, 4.357), 'Bräcke': (62.750, 15.420), 'Buenos Aires': (-34.604, -58.382),
    'Butte': (46.004, -112.535), 'Campinas': (-22.906, -47.061), 'Caracas': (10.481, -66.904),
    'Charleroi': (50.411, 4.445), 'Cork': (51.899, -8.476), 'Cowes': (50.763, -1.298),
    'Cunewalde': (51.100, 14.517), 'Cuxhaven': (53.861, 8.694), 'Elgin': (42.035, -88.282),
    'Eugene': (44.052, -123.087), 'Frankfurt a.M.': (50.110, 8.682), 'Frankfurt': (50.110, 8.682),
    'Genève': (46.204, 6.143), 'Göteborg': (57.709, 11.975), 'Graz': (47.071, 15.440),
    'Helsinki': (60.170, 24.938), 'I. de Margarita': (10.999, -63.912), 'Kirkland': (47.677, -122.206),
    'Kobenhavn': (55.676, 12.568), 'København': (55.676, 12.568), 'Köln': (50.938, 6.960),
    'Lander': (42.833, -108.731), 'Lappeenranta': (61.059, 28.188), 'Leipzig': (51.340, 12.375),
    'Lille': (50.629, 3.057), 'Lisboa': (38.722, -9.139), 'London': (51.507, -0.128),
    'Luleå': (65.584, 22.155), 'Lyngby': (55.771, 12.504), 'Lyon': (45.764, 4.836),
    'Madrid': (40.417, -3.704), 'Manchester': (53.481, -2.242), 'Mannheim': (49.487, 8.466),
    'Marseille': (43.296, 5.370), 'Melbourne': (-37.814, 144.963), 'Montceau': (46.667, 4.367),
    'Montréal': (45.502, -73.567), 'México D.F.': (19.433, -99.133), 'München': (48.137, 11.576),
    'Münster': (51.961, 7.626), 'Nantes': (47.218, -1.554), 'New Orleans': (29.951, -90.072),
    'Osaka': (34.694, 135.502), 'Oulu': (65.012, 25.465), 'Oviedo': (43.361, -5.849),
    'Paris': (48.857, 2.352), 'Portland': (45.515, -122.679), 'Ravenna': (44.418, 12.204),
    'Reggio Emilia': (44.698, 10.631), 'Reims': (49.258, 4.032), 'Resende': (-22.469, -44.447),
    'Rio de Janeiro': (-22.907, -43.173), 'Salerno': (40.682, 14.768), 'Salzburg': (47.809, 13.055),
    'San Cristóbal': (7.767, -72.225), 'San Francisco': (37.775, -122.419), 'Sandvika': (59.889, 10.522),
    'Sao Paulo': (-23.551, -46.633), 'São Paulo': (-23.551, -46.633), 'Seattle': (47.606, -122.332),
    'Sevilla': (37.389, -5.984), 'Singapore': (1.352, 103.820), 'Stavern': (59.000, 10.033),
    'Ste-Hyacinthe': (45.631, -72.957), 'Stockholm': (59.329, 18.069), 'Strasbourg': (48.573, 7.752),
    'Stuttgart': (48.776, 9.183), 'Sydney': (-33.869, 151.209), 'Tokyo': (35.676, 139.650),
    'Torino': (45.070, 7.687), 'Toulouse': (43.605, 1.444), 'Tsawassen': (49.006, -123.082),
    'Vancouver': (49.283, -123.121), 'Versailles': (48.801, 2.130), 'Walla Walla': (46.065, -118.343),
    'Warszawa': (52.230, 21.012), 'Zaandam': (52.439, 4.826), 'Århus': (56.163, 10.204),
}

# rows in one city spread a little round its centre (rowid: up to about 1 km each way), so their pins do not lie
# on top of each other
SPREAD = '((rowid % 5) - 2) * 0.004'
SPREAD_LON = '((rowid / 5 % 5) - 2) * 0.006'

# invented: Northwind's shippers have only a name and a phone (area code 503: Portland, Oregon)
SHIPPERS = {
    1: (45.590, -122.593),    # Speedy Express - by Portland's airport
    2: (45.556, -122.716),    # United Package - the North Portland docks
    3: (45.484, -122.645),    # Federal Shipping - south-east Portland
}

NAMES = {
    'als': {'customer': 'Customer', 'supplier': 'Supplier', 'shipper': 'Shipper', 'shipperKey': 'Id'},
    'classic': {'customer': 'Customers', 'supplier': 'Suppliers', 'shipper': 'Shippers', 'shipperKey': 'ShipperID'},
}


def sql_text(naming, alter=True):
    n = NAMES[naming]
    out = ['-- Latitude and Longitude for Northwind (written by tools/geo_locations.py; do not edit - edit the script)',
           '-- A city\'s centre for each customer and supplier, rows in one city spread up to about 1 km round it: approximate.',
           '-- The shippers\' places are invented: Northwind has no address for them.', '']
    if alter:
        for t in (n['customer'], n['supplier'], n['shipper']):
            out.append(f'ALTER TABLE "{t}" ADD COLUMN "Latitude" REAL;')
            out.append(f'ALTER TABLE "{t}" ADD COLUMN "Longitude" REAL;')
        out.append('')
    out.append('BEGIN;')
    for t in (n['customer'], n['supplier']):
        for city in sorted(CITIES):
            lat, lon = CITIES[city]
            out.append(f'UPDATE "{t}" SET "Latitude" = {lat} + {SPREAD}, "Longitude" = {lon} + {SPREAD_LON} WHERE "City" = \'{city}\';')
    for key, (lat, lon) in sorted(SHIPPERS.items()):
        out.append(f'UPDATE "{n["shipper"]}" SET "Latitude" = {lat}, "Longitude" = {lon} WHERE "{n["shipperKey"]}" = {key};   -- invented')
    out.append('COMMIT;')
    out.append('')
    out.append('-- the rows still without a location (no city, or a city not in the list): none in Northwind but those with no City')
    for t in (n['customer'], n['supplier'], n['shipper']):
        out.append(f'SELECT \'{t}\', * FROM "{t}" WHERE "Latitude" IS NULL;')
    return '\n'.join(out) + '\n'


def naming_of(db):
    tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    if {'Customer', 'Supplier', 'Shipper'} <= tables:
        return 'als'
    if {'Customers', 'Suppliers', 'Shippers'} <= tables:
        return 'classic'
    raise SystemExit('no Customer / Supplier / Shipper tables (nor Customers / Suppliers / Shippers) in that database')


def apply(path):
    db = sqlite3.connect(path)
    naming = naming_of(db)
    n = NAMES[naming]
    for t in (n['customer'], n['supplier'], n['shipper']):
        columns = {r[1] for r in db.execute(f'PRAGMA table_info("{t}")')}
        for c in ('Latitude', 'Longitude'):
            if c not in columns:
                db.execute(f'ALTER TABLE "{t}" ADD COLUMN "{c}" REAL')
    script = sql_text(naming, alter=False)
    db.executescript(script.split('-- the rows still without')[0])
    db.commit()
    return db, naming


def test(path):
    problems = []
    for out, naming in ((OUT_ALS, 'als'), (OUT_CLASSIC, 'classic')):
        if not os.path.exists(out) or open(out, encoding='utf-8').read() != sql_text(naming):
            problems.append(f'{os.path.relpath(out, REPO)} is not up to date: tools/geo_locations.py --write')
    for lat, lon in list(CITIES.values()) + list(SHIPPERS.values()):
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            problems.append(f'out of range: {lat}, {lon}')
    if path:
        work = os.path.join(tempfile.mkdtemp(), 'copy.sqlite')
        shutil.copy(path, work)
        db, naming = apply(work)
        apply(work)                                         # twice: the columns are there, nothing fails
        n = NAMES[naming]
        for t in (n['customer'], n['supplier'], n['shipper']):
            missing = db.execute(f'SELECT COUNT(*) FROM "{t}" WHERE "Latitude" IS NULL AND COALESCE("City", \'\') != \'\'' if t != n['shipper'] else f'SELECT COUNT(*) FROM "{t}" WHERE "Latitude" IS NULL').fetchone()[0]
            placed = db.execute(f'SELECT COUNT(*) FROM "{t}" WHERE "Latitude" IS NOT NULL').fetchone()[0]
            print(f'  {t}: {placed} placed, {missing} with a city and no location')
            if missing:
                problems.append(f'{t}: {missing} rows with a city not in the list')
            if placed == 0:
                problems.append(f'{t}: no row placed')
        # a known place: Seattle's customer is near Seattle
        if naming == 'als':
            row = db.execute('SELECT "Latitude", "Longitude" FROM "Customer" WHERE "City" = \'Seattle\'').fetchone()
            if row is None or abs(row[0] - 47.6) > 0.1 or abs(row[1] + 122.3) > 0.1:
                problems.append(f'the Seattle customer is at {row}')
    for p in problems:
        print('  PROBLEM', p)
    print('geo_locations: ' + ('ok' if not problems else f'{len(problems)} problem(s)'))
    return 1 if problems else 0


def main(argv):
    if len(argv) >= 2 and argv[1] == '--write':
        for out, naming in ((OUT_ALS, 'als'), (OUT_CLASSIC, 'classic')):
            with open(out, 'w', encoding='utf-8') as f:
                f.write(sql_text(naming))
            print('wrote', os.path.relpath(out, REPO))
        return 0
    if len(argv) >= 3 and argv[1] == '--apply':
        apply(argv[2])
        print('Latitude and Longitude added and filled in', argv[2])
        return 0
    if len(argv) >= 2 and argv[1] == '--test':
        return test(argv[2] if len(argv) >= 3 else None)
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
