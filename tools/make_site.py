#!/usr/bin/env python3
"""Builds Imagery's FutureBasic site - https://fb.imagery-business-systems.com/ - as static files, from this repository.

    python3 tools/make_site.py [out-folder]          default: ./site (not kept in git)

Upload the folder to any web server (it is plain HTML, CSS, pictures and zip files). Everything is made from what the
repository already holds, so the site and the apps never disagree:
    /                         the home page: the free modules, App Builder, the samples
    /sql-generator/           the SQL Generator: its README, the download, its Help
    /logicbank/               LogicBank for FutureBasic: the same
    /help/sql-generator/      the example apps' user guides (User Guide.txt), as web pages - what their Help shows
    /help/logicbank/
    /samples/, /samples/<name>/   the sample applications: their READMEs, their downloads
    /responsive-window/       the small examples for the FB list (SMALL_EXAMPLES): a summary with the download; readme.html
    /app-builder/             App Builder: Lite and Professional, registration on the Imagery License Server
    /app-builder/editions.html  the editions compared, feature by feature (EDITION_FEATURES), each with its status
    /downloads/*.zip          each module's example app (MIT), each sample; the SQL Generator's module alone with a one-file demo;
                              named for what they are and dated: <what>-<purpose>-<YYYY-MM-DD>.zip, the date of the last
                              commit that changed its folder (released())
    /downloads/Test-Scenario-Guide.pdf   the test scenario guide (docs/TEST_SCENARIOS.pdf)
    /downloads/App-Builder-Professional-One-Design-Three-Apps.pdf   the Professional web app in two pages (tools/make_pro_brochure.py)
    /videos/*.mp4             the videos (VIDEOS), played on the home page: they live only in the site's repository
                              (too big for this one), so a build keeps the folder and shows each video it finds there
    /examples/, /downloads/<Name>-Example-<date>.dmg   apps App Builder made, free and open source: the app, its source
                              and its database in one DMG (tools/make_example_dmg.sh, on the Mac, into dist/); the newest
                              in dist/, else the one the site already has (a build here, without the DMG, keeps it)
Published (2026-11-28) by GitHub Pages from the repository thomasgpeters/imagery-fb-site, at
https://thomasgpeters.github.io/imagery-fb-site/ until the fb.imagery-business-systems.com name points there: build
into a clone of that repository (python3 tools/make_site.py ../imagery-fb-site/ - its README.md and .nojekyll are kept),
commit, push to the working branch; the author merges into its main, which Pages serves (live since 2026-11-28).
Standard library only (no packages to install). Imagery's name and logos are not licensed for reuse.
"""
import html
import urllib.parse
import os
import re
import shutil
import subprocess
import sys
import time
import fnmatch
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..'))
BROCHURE = os.path.join(ROOT, 'docs', 'brochure', 'App Builder Professional - One Design, Three Apps.pdf')
BROCHURE_NAME = 'App-Builder-Professional-One-Design-Three-Apps.pdf'
# the brochure's screenshots on the Professional page, in the order the story goes
PRO_GALLERY = (
    ('page-designer.png', 'The Page Designer: the Invoice page (an order and its lines) and the Product page it opens'),
    ('pro-desktop-invoice.png', 'The Mac app: the Invoice page App Builder generated from that design'),
    ('generate-web.png', 'Generate Web App: the same design, generated for the web'),
    ('pro-web-invoice.png', 'The web app: the same Invoice page in a browser, signed in through API Logic Server'),
    ('lite-desktop-northwind.png', 'Lite: a Mac app from a SQLite database, free'),
)
SITE_URL = 'https://thomasgpeters.github.io/imagery-fb-site/'   # fb.imagery-business-systems.com once its name points there
# App Builder is not released until it can be paid for (author, 2026-11-28): its pages say so and offer no registration.
APP_BUILDER_RELEASED = False
YEAR = '2026'

# each module's landing page (author, 2026-12-05: "make landing pages for the free modules too"): a lead, a picture,
# what it does, what each download holds; the README moves to readme.html
MODULE_PAGES = {
    'sql-generator': {
        # the module's version (author, 2026-12-05: "put a version number ... increment the version number"): also in
        # DataObject.glbl's header, the example's README and Info.plist; raise all four together
        'version': '1.1',
        'new': ['Lists in one call: AddTablesToQuery, AddColumnsToQuery, AddFiltersToQuery, AddOrdersToQuery, '
                'AddAssociationsToQuery, AddColumnsToInsert, AddColumnsToUpdate',
                'A whole query from JSON or a dictionary: QueryFromJSON, QueryFromDictionary',
                'Values as one string, the SQL way ("\'Personal\', \'O\'\'Brien\', 0, NULL"): text in quotes, numbers and NULL bare',
                'IN and NOT IN write one placeholder per value',
                'Dates (NSDate) stored as SQLite text; images as BLOBs, with base64 in and out',
                'Quotes from outside data handled: SQLQuoteText for text written into a list',
                'Results as CSV: ResultsToCSV, column names first, every value quoted',
                'Eighteen examples in the app, each naming the module functions it calls'],
        'lead': 'Use a SQL database from FutureBasic without writing the SQL yourself. Describe each statement with '
                'dictionaries and arrays (its tables, columns, joins and filters) and the SQL Generator writes safe, '
                'parameterized SQL for SQLite.',
        'picture': ('src/SQLGeneratorExample/SQL Generator Diagram.png', 'The SQL Generator: a query is a dictionary of arrays of dictionaries'),
        'shows': ['SELECT, INSERT (one row or many), UPDATE and DELETE, described as dictionaries',
                  'Joins and filters, with AND and OR',
                  'Every value bound to a placeholder, never pasted into the SQL',
                  'Table and column names quoted for you',
                  'An UPDATE or DELETE with no filter is refused: it never changes a whole table',
                  'Rows come back as an array of dictionaries'],
        'downloads': [('The module and a one-file demo', 'the module\'s four files and a demo of about 40 lines: run it and '
                       'watch the SQL it wrote and the rows it read back'),
                      ('The example app', 'a complete project: eighteen examples on a CRM database, each showing the FB, the SQL '
                       'it produced, its values and the result; a Help window with the user guide')],
    },
    'logicbank': {
        'lead': 'Business rules for your FutureBasic app, declared once and enforced on every save. Say what must be true '
                '(an order\'s total is the sum of its items; a balance never goes over the credit limit) and the engine '
                'keeps it true, whatever changes and in whatever order.',
        'picture': ('src/LogicBankExample/LogicBank Diagram.png', 'LogicBank for FutureBasic: the example\'s rules'),
        'shows': ['Sums and counts kept up to date on the parent, as children are added, changed or deleted',
                  'Formulas, and values copied from a parent',
                  'Constraints: a save that breaks one is refused and rolled back, with a message you can show',
                  'Parent checks and delete actions (prevent, or delete the children)',
                  'Rules written as FB functions; the engine is FB too',
                  'Works with data in memory or in SQLite (with the SQL Generator)'],
        'downloads': [('The example app', 'the module and an example on Customer, Order and Item with no database: the rules '
                       'in plain words, and a story of thirteen saves run a step at a time; a Help window with the user guide')],
    },
    'web-toolkit': {
        'lead': 'Web applications written in FutureBasic. You write FB, the widgets of a page and the functions their events '
                'call, and the toolkit serves the page to any browser. Clicks reach your FB code in the background; the page '
                'never reloads.',
        'picture': ('docs/brief/orders-web.png', 'The Orders example in a browser'),
        'shows': ['Pages built from widgets in FB: fields, buttons, tables, tabs, messages',
                  'Events answered in the background (AJAX): only what changed comes back',
                  'A page lifecycle, sessions, and light and dark themes',
                  'Pages laid out in XIB files, with the Layout Tool',
                  'Your business logic in FB on the server: LogicBank\'s rules, the SQL Generator\'s queries',
                  'Behind nginx (FastCGI); a preview, version 0.9'],
        'downloads': [('The module', 'the toolkit\'s files, its web.js and web.css, the app template, the Layout Tool and the '
                       'user guide'),
                      ('The Orders example', 'customers, orders and items on a web page, every save through LogicBank\'s '
                       'rules, kept in SQLite; how to run it with nginx')],
    },
}
MODULES = [
    {'slug': 'sql-generator', 'name': 'SQL Generator', 'folder': 'src/SQLGeneratorExample', 'zip': 'SQL-Generator-Example-App',
     # the gentle start (author, 2026-11-27): the module's four files and the one-file demo, nothing more
     'small_zip': 'SQL-Generator-Module',
     'small_files': ['DataObject.glbl', 'DataObject_Super.incl', 'DataObject.incl', 'SQL Generator SQLite.incl',
                     'SQL Generator - Smallest Program.fb', 'LICENSE'],
     'small_readme': 'SQL Generator for FutureBasic\n\n'
                     'The module (four files) and a one-file demo.\n\n'
                     '1. Keep the files together in one folder.\n'
                     '2. Open "SQL Generator - Smallest Program.fb" in FutureBasic and run it.\n'
                     '3. Watch the NSLog window: the SQL it wrote, and the rows it read back.\n\n'
                     'In your own program, include the four files in the same order as the demo does,\n'
                     'and add -lsqlite3 to Build Settings > Compiler options.\n\n'
                     'More examples, the user guide and the full example app:\n'
                     + SITE_URL + 'sql-generator/\n\n'
                     'MIT License. See LICENSE.\n',
     'blurb': 'Describe a SELECT, INSERT, UPDATE or DELETE as a dictionary (its tables, columns, filters and joins) and get safe, '
              'parameterized SQL for SQLite. Names are quoted for you, and every value is bound rather than pasted into the SQL.'},
    {'slug': 'logicbank', 'name': 'LogicBank for FutureBasic', 'folder': 'src/LogicBankExample', 'zip': 'LogicBank-for-FutureBasic-Example-App',
     'blurb': 'Your business logic, looked after in one place. Sums, counts, formulas, copies, constraints and delete actions are '
              'declared once and enforced on every save. It works like your bank: what you put in, you can take out, and the arithmetic is done for you.'},
    {'slug': 'web-toolkit', 'name': 'Web Toolkit for FutureBasic', 'folder': 'src/WebToolkit', 'zip': 'Web-Toolkit-Module',
     'example': 'src/WebToolkitExample', 'example_zip': 'Web-Toolkit-Orders-Example-App',
     'blurb': 'Web applications written in FutureBasic, with widgets, events answered in the background (AJAX), a page lifecycle, '
              'and pages you can lay out in XIB files with the Layout Tool. Your business logic runs in FB, on the server, behind nginx.'},
]
# small single-file examples for the FB list (author, 2026-12-05): a landing page each - a few lines, what is in the
# download, the button (the author: "when people click on a link in one of my posts they get my branding") - and the
# README on its own page. A picture named Screenshot.png in the folder is shown on the landing page (and ships in the zip).
SMALL_EXAMPLES = [
    {'folder': 'src/ResponsiveWindowExample', 'slug': 'responsive-window', 'zip': 'Responsive-Window-Example',
     'title': 'Responsive Window',
     'blurb': 'A window laid out in a XIB that follows its size: fields that scale, buttons that float right, '
              'no frame arithmetic in the code. One .fb, one XIB, a README.',
     'lead': 'A FutureBasic window laid out in a XIB that keeps its layout as you resize it. There is no frame arithmetic '
             'in the code, not one CGRectMake: Cocoa does the layout, from what the XIB says.',
     'shows': ['A white tile that fills the window and keeps its margins',
               'Fields that widen and narrow with the window',
               'Fixed-size fields (State, Postcode) pinned to the right while City scales',
               'A Save button that floats right and keeps to the bottom',
               'Light and dark mode with no code',
               'Every view named, so the hierarchy reads in Xcode\'s Document Outline'],
     'contents': [('Responsive Window.fb', 'the program, about 50 lines: it loads the window and answers the button'),
                  ('Window.xib', 'the window: every view nested, each with its autoresizing mask'),
                  ('README.md', 'how it works, the rules, and where each setting is in Interface Builder')],
     'how': 'Unzip, open Responsive Window.fb in FutureBasic and run it: a single-file build, no project. '
            'FB finds Window.xib beside it. Then resize the window.'},
    {'folder': 'src/OutputWindowExample', 'slug': 'output-window', 'zip': 'Output-Window-Example',
     'title': 'Output Window',
     'blurb': "Which window FB's tag functions look in, shown with three XIB windows - and a four-function include "
              'that names the window, so a read never lands in the wrong one.',
     'lead': "FB's tag functions look for a tag in one window: the output window. Open a second window and a read "
             'by tag can find the wrong field, or none. Three small windows show it, and an include fixes it.',
     'shows': ["A read that gets another window's field with the same tag - with no error",
               'A read that stops with "Control 10 does not exist in window 3"',
               "The same reads from a timer, as a server's answer would run",
               'The output window shown after every event',
               'The fix: name the window for the call, then put the one before back'],
     'contents': [('Output Window.fb', 'the page: three windows, six buttons, the reads'),
                  ('Output Window.incl', 'the fix: OutputWindowBegin / End, OutputWindowStringValue, OutputWindowSetStringValue'),
                  ('Main.xib, Inspector.xib, Settings.xib', 'the three windows'),
                  ('README.md', 'what the output window is, the steps to try, and the habit')],
     'how': 'Unzip, open Output Window.fb in FutureBasic and run it: a single-file build, no project. '
            'FB finds the include and the XIBs beside it. Then follow the steps in the README.'},
]
SAMPLES = [('Telecom', 'A mobile carrier\'s travel plans, priced from its roaming agreements.'),
           ('Customs', 'Automated customs clearance, set in Bermuda: duty, risk lanes, release and the port gate.'),
           ('FlightPlanner', 'VFR flight planning: wind, weight and balance, runways, weather and a go / no-go decision.')]
SKIP = {'__pycache__', '.DS_Store', 'ANNOUNCEMENT.md'}   # the draft list posts stay out of the downloads
# FutureBasic's build output on the Mac (.gitignore): build_temp_<Project>/ holds FB's translated runtime - FB-team code
# with no redistribution licence, never published - and <Project>.app is the built app; nginx's run files too
SKIP_PATTERNS = ('build_temp_*', '*.app', 'nginx.pid', 'nginx-error.log')


def skipped(name):
    return name in SKIP or any(fnmatch.fnmatch(name, pattern) for pattern in SKIP_PATTERNS)

# App Builder's editions, feature by feature (the page app-builder/editions.html). Keep it true with
# docs/design/Editions Design.md and docs/ROADMAP.md: each row's status is honest - Available (built and tried on a
# Mac), In testing (built, being tried on a Mac), In development, Planned. No prices here.
EDITION_FEATURES = [
    ('Projects', [
        ('One New Project: a SQLite database makes a Lite project, an API Logic Server project a Professional one', True, True, 'In testing'),
        ('A project from a SQLite database', True, True, 'Available'),
        ('A project from an API Logic Server project: its folder, its model file, a GitHub repository, another Git server or a running server', False, True, 'In testing'),
        ('Entity definitions: titles, controls, widths, form columns, icons; your changes kept', True, True, 'Available'),
        ('The model diagram: entities, relationships and rules', True, True, 'Available'),
        ('Generate App, with its steps shown as it works', True, True, 'Available'),
        ('Right-click menus and a Project menu that names what it acts on', True, True, 'In testing'),
    ]),
    ('The apps it builds', [
        ('A complete FutureBasic project: windows, forms, lists, data binding, your starting files kept', True, True, 'Available'),
        ('The app frame: navigation bar, header, footer, light and dark mode, Mac-style buttons', True, True, 'Available'),
        ('Lists as a grid or as tiles', True, True, 'In testing'),
        ('The record navigator: first, previous, next, last, "Customer 3 of 91"', True, True, 'In testing'),
        ('A toolbar: New, Save and Delete when they apply; Search by any field, by value or by date', True, True, 'In testing'),
        ('Related records: dropdowns, auto-complete, the details in a popover', True, True, 'In testing'),
        ('Related records shown by name in lists, and found by name when you type one in a grid', True, True, 'In testing'),
        ('Lists a page at a time (Max rows); long text wraps and the row grows', True, True, 'In testing'),
        ('Dates, times, money and percentages in the Mac\'s own style; a Format choice per field', True, True, 'In testing'),
        ('An action bar on every page: New, Delete, Refresh, Cancel Changes, Save', True, True, 'In testing'),
        ('Fields a rule computes are read-only; fields in the order you give them', True, True, 'In testing'),
        ('Settings in every app: where its database is kept', True, False, 'In testing'),
        ('Generate Web App: the same project in a browser (Web Toolkit for FutureBasic)', True, True, 'In testing'),
        ('The app\'s tests: a test plan, a test app for every table and rule, a Testing Harness suite', True, True, 'In testing'),
        ('The page designer: pages built from several entities (an order with its customer and its lines), linked by their relationships', False, True, 'In testing'),
        ('Pages edited as a whole: a page\'s parts saved in one transaction, rows edited in the grid or the Row Editor', False, True, 'In testing'),
        ('Section headers and footers, labels and paragraphs on a page', False, True, 'In testing'),
        ('The web app from the pages designed', False, True, 'In testing'),
        ('Links between pages: Open a page from a row, Back to where you were', False, True, 'In testing'),
        ('The page flow diagram', False, True, 'Planned'),
        ('Mobile: the pages as a storyboard on a phone, in an app with location, camera and files', False, True, 'Planned'),
        ('Print and Export on every page: a PDF, Mail, Messages', False, True, 'Planned'),
        ('A Map part: a List\'s records with a location as pins on Apple\'s map, a pin chooses the record', False, True, 'In testing'),
        ('Moving points on the map from a live feed', False, True, 'Planned'),
    ]),
    ('Data', [
        ('The app and its SQLite database, on the Mac (two tiers)', True, True, 'Available'),
        ('Three tiers: the app, API Logic Server, the database; many users, sign-in', False, True, 'In testing'),
        ('A sign-in window with your logo; the password remembered in the Keychain', False, True, 'In testing'),
        ('Settings in every app: point it at another API Logic Server with the same model', False, True, 'In testing'),
    ]),
    ('Business rules', [
        ('LogicBank for FutureBasic in every app: formulas, constraints, sums, counts, copies, parent checks, delete actions, events', True, True, 'Available'),
        ('The Rules page: write and check rules', True, True, 'In testing'),
        ('Rules as plain sentences, translated by AI with your own key', True, True, 'In testing'),
        ('A rule explained in plain words', True, True, 'Planned'),
        ('Rules exchanged with API Logic Server (declare_logic.py, both ways)', False, True, 'Planned'),
        ('Rules enforced on the server for every user (API Logic Server\'s own rules)', False, True, 'In testing'),
        ('Integration and scheduled rules: web services, mail, messaging', False, True, 'Planned'),
        ('Authorization: row-level security, grants by role', False, True, 'Planned'),
        ('Rule governance: versions, sign-off, an audit trail', False, True, 'Planned'),
        ('AI through API Logic Server\'s genai-logic, shared by a team', False, True, 'Planned'),
    ]),
    ('Included', [
        ('The free modules in every app: the SQL Generator and LogicBank for FutureBasic (MIT)', True, True, 'Available'),
        ('The test scenario guide: every feature, step by step', True, True, 'Available'),
        ('Licence', 'free, no licence needed', 'paid', ''),
    ]),
]

CSS = """:root { --bg:#ffffff; --fg:#1d1d1f; --soft:#5f6368; --line:#d2d2d7; --card:#f5f5f7; --accent:#0a63c9; --code:#f0f0f3; }
@media (prefers-color-scheme: dark) { :root { --bg:#161618; --fg:#f2f2f4; --soft:#a1a1a6; --line:#3a3a3c; --card:#1f1f22; --accent:#4c9bff; --code:#26262a; } }
* { box-sizing: border-box; }
body { margin:0; background:var(--bg); color:var(--fg); font:16px/1.55 -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif; }
header, main, footer { max-width: 960px; margin: 0 auto; padding: 0 20px; }
header { display:flex; align-items:center; gap:16px; padding-top:24px; padding-bottom:12px; border-bottom:1px solid var(--line); flex-wrap:wrap; }
header img { height:44px; } header .site { font-weight:700; font-size:18px; color:var(--fg); text-decoration:none; }
nav { margin-left:auto; display:flex; gap:18px; flex-wrap:wrap; } nav a { color:var(--soft); text-decoration:none; } nav a:hover { color:var(--accent); }
main { padding-top:28px; padding-bottom:48px; } h1 { font-size:34px; line-height:1.2; margin:0 0 12px; } h2 { margin-top:36px; } h3 { margin-top:24px; }
a { color:var(--accent); } p, li { max-width: 760px; } .lead { font-size:19px; color:var(--soft); max-width:760px; }
.cards { display:grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap:16px; margin-top:20px; }
.card { background:var(--card); border:1px solid var(--line); border-radius:14px; padding:20px; }
.card h3 { margin-top:0; } .tag { display:inline-block; font-size:12px; font-weight:600; padding:2px 8px; border-radius:999px; border:1px solid var(--line); color:var(--soft); }
.button { display:inline-block; background:var(--accent); color:#fff; text-decoration:none; padding:9px 18px; border-radius:999px; font-weight:600; margin:6px 8px 6px 0; }
.button.secondary { background:transparent; color:var(--accent); border:1px solid var(--accent); }
.button.disabled { background:var(--card); color:var(--soft); border:1px solid var(--line); cursor:default; pointer-events:none; }
pre { background:var(--code); border:1px solid var(--line); border-radius:10px; padding:14px; overflow-x:auto; font-size:13px; line-height:1.45; }
code { font-family: ui-monospace, Menlo, monospace; font-size:0.92em; } p code, li code, td code { background:var(--code); padding:1px 4px; border-radius:4px; }
table { border-collapse:collapse; margin:16px 0; width:100%; font-size:15px; display:block; overflow-x:auto; } th, td { border:1px solid var(--line); padding:6px 10px; text-align:left; vertical-align:top; } th { background:var(--card); }
img.figure { max-width:100%; border:1px solid var(--line); border-radius:10px; background:#fff; }
.gallery { display:grid; grid-template-columns:repeat(auto-fit, minmax(300px, 1fr)); gap:18px; margin:12px 0 18px; }
.gallery figure { margin:0; }
.gallery figcaption { font-size:.9em; color:var(--soft); margin-top:6px; }
p.note { border-left:4px solid var(--accent); padding:8px 12px; background:var(--card); border-radius:6px; }
img.splash { width:100%; height:auto; border-radius:14px; margin:4px 0 20px; display:block; }
.editions td:nth-child(2), .editions td:nth-child(3), .editions th:nth-child(2), .editions th:nth-child(3) { text-align:center; width:110px; }
.editions td.group { background:var(--card); font-weight:700; } .yes { color:var(--accent); font-weight:700; } .no { color:var(--soft); }
.status { display:inline-block; font-size:12px; font-weight:600; padding:1px 8px; border-radius:999px; border:1px solid var(--line); color:var(--soft); white-space:nowrap; }
.video { margin:28px 0 8px; } .video video { width:100%; max-width:860px; border:1px solid var(--line); border-radius:14px; background:#000; display:block; }
.video p { color:var(--soft); font-size:15px; margin-top:8px; }
.status.available { color:#1a7f37; border-color:#1a7f37; } .status.testing { color:var(--accent); border-color:var(--accent); }
footer { border-top:1px solid var(--line); padding-top:16px; padding-bottom:32px; color:var(--soft); font-size:14px; }
"""


def esc(text):
    return html.escape(text, quote=False)


def inline(text):
    """**bold**, *italic*, `code`, [text](url) - links to the web kept, links into the repository shown as text"""
    parts = re.split(r'(`[^`]*`)', text)
    out = []
    for part in parts:
        if part.startswith('`') and part.endswith('`') and len(part) > 1:
            out.append('<code>' + esc(part[1:-1]) + '</code>')
            continue
        s = esc(part)
        s = re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)', r'<a href="\2">\1</a>', s)
        s = re.sub(r'\[([^\]]+)\]\((#[\w-]+)\)', r'<a href="\2">\1</a>', s)   # a link to a heading on the same page
        s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'\1', s)
        s = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', s)
        s = re.sub(r'(?<![\w*])\*([^*\n]+)\*(?![\w*])', r'<em>\1</em>', s)
        out.append(s)
    return ''.join(out)


def heading_id(text):
    """a heading's anchor, as GitHub makes it: 'Set it up in Interface Builder' -> set-it-up-in-interface-builder"""
    return re.sub(r'[^\w\- ]', '', text.replace('`', '').lower()).replace(' ', '-')


def markdown_to_html(text):
    """the Markdown our READMEs use: headings, paragraphs, lists (nested by indent), fenced code, tables, quotes"""
    lines = text.replace('\r\n', '\n').split('\n')
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        if line.startswith('```'):
            j = i + 1
            while j < len(lines) and not lines[j].startswith('```'):
                j += 1
            out.append('<pre><code>' + esc('\n'.join(lines[i + 1:j])) + '</code></pre>')
            i = j + 1
            continue
        m = re.match(r'(#{1,6})\s+(.*)', line)
        if m:
            level = min(len(m.group(1)) + (0 if len(m.group(1)) > 1 else 0), 6)
            out.append(f'<h{level} id="{heading_id(m.group(2))}">{inline(m.group(2))}</h{level}>')
            i += 1
            continue
        if line.strip().startswith('|'):
            rows = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                rows.append([c.strip() for c in lines[i].strip().strip('|').split('|')])
                i += 1
            body = [r for r in rows if not all(re.fullmatch(r':?-{2,}:?', c) for c in r)]
            out.append('<table><thead><tr>' + ''.join(f'<th>{inline(c)}</th>' for c in body[0]) + '</tr></thead><tbody>'
                       + ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>' for r in body[1:]) + '</tbody></table>')
            continue
        if re.match(r'\s*([-*]|\d+\.)\s+', line):
            out.append(list_block(lines, i))
            while i < len(lines) and (re.match(r'\s*([-*]|\d+\.)\s+', lines[i]) or (lines[i].startswith('  ') and lines[i].strip() and not lines[i].strip().startswith('|'))):
                i += 1
            continue
        if line.startswith('>'):
            out.append('<blockquote>' + inline(line.lstrip('> ')) + '</blockquote>')
            i += 1
            continue
        if not line.strip():
            i += 1
            continue
        para = [line]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r'(#|```|\s*\||\s*([-*]|\d+\.)\s+|>)', lines[i]):
            para.append(lines[i])
            i += 1
        out.append('<p>' + inline(' '.join(p.strip() for p in para)) + '</p>')
    return '\n'.join(out)


def list_block(lines, i):
    """a list and its nested lists, by indent; a line indented under an item continues it"""
    items, j = [], i
    while j < len(lines):
        m = re.match(r'(\s*)([-*]|\d+\.)\s+(.*)', lines[j])
        if m:
            items.append([len(m.group(1)), m.group(2)[-1] == '.', m.group(3)])
        elif lines[j].startswith('  ') and lines[j].strip() and not lines[j].strip().startswith('|') and items:
            items[-1][2] += ' ' + lines[j].strip()
        else:
            break
        j += 1
    html_out, stack = [], []
    for indent, ordered, content in items:
        while stack and indent < stack[-1][0]:
            html_out.append('</li></' + stack.pop()[1] + '>')
        if not stack or indent > stack[-1][0]:
            tag = 'ol' if ordered else 'ul'
            stack.append((indent, tag))
            html_out.append(f'<{tag}><li>')
        else:
            html_out.append('</li><li>')
        html_out.append(inline(content))
    while stack:
        html_out.append('</li></' + stack.pop()[1] + '>')
    return ''.join(html_out)


def guide_to_html(text, picture_prefix):
    """an example's User Guide.txt (Rich Text.incl's markup) -> HTML: the page the app's Help shows on the web"""
    lines = text.replace('\r\n', '\n').replace('\r', '\n').split('\n')
    out, i, in_list = [], 0, False
    def close_list():
        nonlocal in_list
        if in_list:
            out.append('</ul>')
            in_list = False
    while i < len(lines):
        line = lines[i]
        if line.startswith('```'):
            close_list()
            j = i + 1
            while j < len(lines) and not lines[j].startswith('```'):
                j += 1
            out.append('<pre><code>' + esc('\n'.join(lines[i + 1:j])) + '</code></pre>')
            i = j + 1
            continue
        if line.startswith('## '):
            close_list()
            out.append('<h2>' + inline(line[3:]) + '</h2>')
        elif line.startswith('# '):
            close_list()
            out.append('<h1>' + inline(line[2:]) + '</h1>')
        elif line.startswith('- '):
            if not in_list:
                out.append('<ul>')
                in_list = True
            out.append('<li>' + inline(line[2:]) + '</li>')
        elif re.fullmatch(r'!\[(.+)\]', line.strip()):
            close_list()
            name = re.fullmatch(r'!\[(.+)\]', line.strip()).group(1)
            out.append(f'<p><img class="figure" src="{picture_prefix}{urllib.parse.quote(name)}.png" alt="{html.escape(name)}"></p>')
        elif line.strip():
            close_list()
            out.append('<p>' + inline(line) + '</p>')
        i += 1
    close_list()
    return '\n'.join(out)


def after_title(body_html, insert):
    """insert just after the page's first heading (the README's title)"""
    at = body_html.find('</h1>')
    return body_html[:at + 5] + '\n' + insert + body_html[at + 5:] if at >= 0 else insert + body_html


def page(title, body, depth, description=''):
    up = '../' * depth
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} &middot; Imagery Business Systems for FutureBasic</title>
<meta name="description" content="{html.escape(description or title)}">
<link rel="stylesheet" href="{up}styles.css"><link rel="icon" type="image/png" href="{up}images/favicon.png"></head>
<body>
<header><a href="{up}index.html"><picture><source srcset="{up}images/imagery_logo_white.png" media="(prefers-color-scheme: dark)"><img src="{up}images/imagery_logo.png" alt="Imagery Business Systems"></picture></a>
<a class="site" href="{up}index.html">FutureBasic tools</a>
<nav><a href="{up}sql-generator/index.html">SQL Generator</a><a href="{up}logicbank/index.html">LogicBank</a><a href="{up}web-toolkit/index.html">Web Toolkit</a><a href="{up}app-builder/index.html">App Builder</a><a href="{up}samples/index.html">Samples</a></nav></header>
<main>
{body}
</main>
<footer>&copy; {YEAR} Imagery Business Systems, LLC. The SQL Generator, LogicBank for FutureBasic and the Web Toolkit for FutureBasic are free and open source (MIT).
The Imagery name and logos are not licensed for reuse. FutureBasic is the work of its own authors.</footer>
</body></html>
"""


def landing(tag, title, lead, buttons, picture, sections, closing):
    """a landing page's body (author, 2026-12-05: "summary information, very high-level, and a button to download
    ... so when people click on a link in one of my posts they get my branding"): the tag, the title, a lead, the
    buttons, a picture, short sections (heading, HTML), the download again, a closing line. page() adds the branding."""
    return (f'<span class="tag">{tag}</span>\n<h1>{esc(title)}</h1>\n<p class="lead">{esc(lead)}</p>\n<p>{buttons}</p>\n'
            + (f'<p><img class="figure" src="{picture[0]}" alt="{html.escape(picture[1])}"></p>\n' if picture else '')
            + ''.join(f'<h2>{esc(h)}</h2>\n{body}\n' for h, body in sections)
            + f'<p>{buttons.split("</a>")[0]}</a></p>\n<p>{closing}</p>')


def bullets(items):
    return '<ul>' + ''.join(f'<li>{item}</li>' for item in items) + '</ul>'


def write(out, rel, text):
    path = os.path.join(out, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


def released(path):
    """a download's release date (YYYY-MM-DD): the last commit that changed its folder, so the name changes only when
    the contents do; today when git has no answer (a folder not committed yet)"""
    try:
        day = subprocess.run(['git', '-C', ROOT, 'log', '-1', '--format=%cs', '--', path],
                             capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        day = ''
    return day or time.strftime('%Y-%m-%d')


def with_dates(m):
    """a module's downloads named for what they are and dated: SQL-Generator-Module-2026-11-28.zip"""
    m = dict(m)
    day = released(m['folder'])
    m['zip_top'] = m['zip']                      # the folder inside each zip: named as the zip, without the date
    m['zip'] = f'{m["zip"]}-{day}.zip'
    if m.get('example'):
        m['example_top'] = m['example_zip']
        m['example_zip'] = f'{m["example_zip"]}-{released(m["example"])}.zip'
    if m.get('small_zip'):
        m['small_top'] = m['small_zip']
        m['small_zip'] = f'{m["small_zip"]}-{day}.zip'
    return m


def zip_folder(folder, zip_path, top):
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
        for base, dirs, files in os.walk(folder):
            dirs[:] = sorted(d for d in dirs if not skipped(d))
            for f in sorted(files):
                if skipped(f):
                    continue
                full = os.path.join(base, f)
                z.write(full, os.path.join(top, os.path.relpath(full, folder)))


def zip_files(folder, names, zip_path, top, readme=None):
    """a few files of a folder, in a zip (and a short README.txt when given)"""
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
        for name in names:
            z.write(os.path.join(folder, name), os.path.join(top, name))
        if readme:
            # dated as the newest file it goes with, not the build: an unchanged site rebuilds to the same bytes
            newest = max(os.path.getmtime(os.path.join(folder, name)) for name in names)
            info = zipfile.ZipInfo(os.path.join(top, 'README.txt'), time.localtime(newest)[:6])
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, readme)


def licence_server():
    text = open(os.path.join(ROOT, 'src', 'AppBuilder', 'Licence.incl'), encoding='utf-8').read().replace('\r', '\n')
    server = re.search(r'#define LICENCE_SERVER\s+@"([^"]+)"', text).group(1)
    page_path = re.search(r'#define LICENCE_PAGE\s+@"([^"]+)"', text).group(1)
    return server + page_path


# kept when the site is built into a clone of the repository that serves it (GitHub Pages)
# briefs/: documents stored on the site with no link to them (the off-list brief for Brian and Bernie, 2026-11-29)
KEEP = {'.git', '.nojekyll', '.gitignore', 'README.md', 'CNAME', 'briefs', 'videos'}

# the videos on the home page (author, 2026-12-06: "We need the video on the Welcome page of the site"), in order: the
# file in the site's videos/ folder (put there and pushed by the author; never in this repository), its title, a line
# under it. A video whose file is not there is left out, so a build into an empty folder still works.
VIDEOS = [
    ('Paper_to_Digital_Animation.mp4', 'From paper to digital', 'A short animation: a paper process becoming a digital one.'),
]

# apps App Builder made, shared with their source (tools/make_example_dmg.sh): the name the DMG carries, and a line
EXAMPLES = [('Northwind', 'The classic Northwind database as a native Mac app: customers, orders, products, suppliers and '
             'employees, with their lists, forms and business rules. Free and open source (MIT).')]
# each example's landing page: its picture (a screenshot of the app, from the repository) and what it shows
EXAMPLE_PAGES = {
    'Northwind': {
        'picture': 'docs/brief/mac-app.png',
        'lead': 'The classic Northwind database as a native Mac app, written in FutureBasic: customers, orders, products, '
                'suppliers and employees. The app, its full source and its database in one DMG. Free and open source (MIT).',
        'shows': ['A list and a form for every table, laid out in XIB files',
                  'A navigation bar of the business objects, and a toolbar: Search, New, Save, Delete, Refresh',
                  'Related records picked from a list (an order\'s customer, a product\'s supplier), their details a click away',
                  'Lists as a grid or as tiles; the record navigator: "Customer 6 of 91"',
                  'SQLite through the SQL Generator, business rules through LogicBank for FutureBasic',
                  'Light and dark mode with no code'],
        # with the web app (a <Name>-Lite-Apps DMG)
        'lead_web': 'The classic Northwind database as a native Mac app and as a web app, both written in FutureBasic and both '
                    'made by App Builder Lite from the same database: customers, orders, products, suppliers and employees. The two '
                    'apps, their full source and the database in one DMG. Free and open source (MIT).',
        'blurb_web': 'The classic Northwind database as a native Mac app and as a web app, both from App Builder Lite: lists, forms '
                     'and business rules, the source of both. Free and open source (MIT).',
        'shows_web': ['The web app: the same pages in your browser - a page per table, its List and the Form of the row chosen, '
                      'New, Save and Delete, the rules refusing what they should; themes, light and dark'],
    },
}


VERSION = open(os.path.join(ROOT, 'VERSION')).read().strip()   # App Builder's version (VERSION; make_dmg.sh stamps it in the app)


def release_news(version=VERSION):
    """the bullets of docs/RELEASE_NOTES.md's 'New since ...' for this version, as plain text (the site's 'New in')"""
    text = open(os.path.join(ROOT, 'docs', 'RELEASE_NOTES.md')).read()
    section = re.search(r'^## ' + re.escape(version) + r'\b.*?(?=^## |\Z)', text, re.M | re.S)
    news = re.search(r'^### New since.*?(?=^### |\Z)', section.group(0), re.M | re.S) if section else None
    if news is None:
        return []
    items, current = [], None
    for line in news.group(0).splitlines()[1:]:
        if line.startswith('- '):
            current = line[2:]
            items.append(current)
        elif line.startswith('  ') and items:
            items[-1] += ' ' + line.strip()
    return [re.sub(r'[*`]', '', item) for item in items]


def professional_news():
    """the bullets of docs/RELEASE_NOTES.md's 'What Professional 1.0 adds', as plain text (the Professional page)"""
    text = open(os.path.join(ROOT, 'docs', 'RELEASE_NOTES.md')).read()
    section = re.search(r'^## Professional (\S+).*?(?=^## |\Z)', text, re.M | re.S)
    news = re.search(r'^### What Professional.*?(?=^### |\Z)', section.group(0), re.M | re.S) if section else None
    if news is None:
        return None, []
    items = []
    for line in news.group(0).splitlines()[1:]:
        if line.startswith('- '):
            items.append(line[2:])
        elif line.startswith('  ') and items:
            items[-1] += ' ' + line.strip()
    return section.group(1), [re.sub(r'[*`]', '', item) for item in items]


LITE_DMG = 'App Builder Lite'   # example_dmgs' key for App Builder's own Lite DMG


def example_dmgs(out):
    """{name: path} for each example's newest DMG: dist/ first, else the site's own downloads/ (moved aside, as the build
    clears the folder)"""
    found = {}
    # App Builder's Lite DMG (tools/make_dmg.sh) too, under LITE_DMG: never a -TEST one (it carries the TEST licence key)
    # an example's DMG: <Name>-Example-<date>.dmg (the desktop app), or <Name>-Lite-Apps-<date>.dmg (the Lite desktop and
    # web apps, author 2026-12-12) - the newest, and on the same day the one with both apps
    for name, pattern in [(n, re.escape(n) + r'-(?:Example|Lite-Apps)-\d{4}-\d{2}-\d{2}\.dmg') for n, _ in EXAMPLES] + \
            [(LITE_DMG, r'App-Builder-for-FutureBasic-Lite-(?:\d+(?:\.\d+)*-)?\d{4}-\d{2}-\d{2}\.dmg')]:
        for folder in (os.path.join(ROOT, 'dist'), os.path.join(out, 'downloads')):
            # the newest by its date (a release DMG carries its version before the date: -Lite-1.0-2026-12-10.dmg)
            dmgs = sorted((f for f in os.listdir(folder) if re.fullmatch(pattern, f)), key=lambda f: (f[-14:], '-Lite-Apps-' in f)) \
                if os.path.isdir(folder) else []
            if dmgs:
                found[name] = os.path.join(folder, dmgs[-1])
                break
    return found


def build(out):
    out = os.path.abspath(out)      # a relative out (../imagery-fb-site/) must still match the DMG it already holds
    examples_found = example_dmgs(out)
    aside = os.path.join(os.path.dirname(os.path.abspath(out)), '.examples-aside')
    for name, path in list(examples_found.items()):
        if path.startswith(os.path.abspath(out)):           # the site's own copy: keep it through the clear-out
            os.makedirs(aside, exist_ok=True)
            examples_found[name] = shutil.move(path, os.path.join(aside, os.path.basename(path)))
    if os.path.exists(out):
        for name in os.listdir(out):
            if name in KEEP:
                continue
            path = os.path.join(out, name)
            if os.path.isdir(path) and not os.path.islink(path):
                shutil.rmtree(path)
            else:
                os.remove(path)
    os.makedirs(os.path.join(out, 'images'))
    os.makedirs(os.path.join(out, 'downloads'))
    modules = [with_dates(m) for m in MODULES]
    write(out, 'styles.css', CSS)
    for logo in ('imagery_logo.png', 'imagery_logo_white.png'):
        shutil.copy(os.path.join(ROOT, 'src', 'Shared', logo), os.path.join(out, 'images', logo))
    # the favicon: the app icon at 64 points (tools/make_app_icon.py)
    shutil.copy(os.path.join(ROOT, 'docs', 'design', 'App Icon 64.png'), os.path.join(out, 'images', 'favicon.png'))

    # the modules: README, download, Help. Each download: what it is, then its release date (released()).
    for m in modules:
        folder = os.path.join(ROOT, m['folder'])
        zip_folder(folder, os.path.join(out, 'downloads', m['zip']), m['zip_top'])
        readme = open(os.path.join(folder, 'README.md'), encoding='utf-8').read()
        if m.get('example'):
            # a module with its example apart: the module (its template and tools), and the example
            zip_folder(os.path.join(ROOT, m['example']), os.path.join(out, 'downloads', m['example_zip']), m['example_top'])
            buttons = (f'<p><a class="button" href="../downloads/{m["zip"]}">Download the module (zip)</a>'
                       f'<a class="button secondary" href="../downloads/{m["example_zip"]}">Download the example (zip)</a>'
                       f'<a class="button secondary" href="../help/{m["slug"]}/index.html">Read the user guide</a></p>')
        elif m.get('small_zip'):
            # the small download first: the module and a one-file demo; the example app for later
            zip_files(folder, m['small_files'], os.path.join(out, 'downloads', m['small_zip']), m['small_top'], m.get('small_readme'))
            buttons = (f'<p><a class="button" href="../downloads/{m["small_zip"]}">Download the module and a one-file demo (zip)</a>'
                       f'<a class="button secondary" href="../downloads/{m["zip"]}">Download the example app (zip)</a>'
                       f'<a class="button secondary" href="../help/{m["slug"]}/index.html">Read the user guide</a></p>'
                       f'<p>New to it? Start with the small download: the module\'s four files and a demo of about 40 lines. '
                       f'The example app shows eighteen examples, each with the FB, the SQL it wrote and the result.</p>')
        else:
            buttons = (f'<p><a class="button" href="../downloads/{m["zip"]}">Download the example (zip)</a>'
                       f'<a class="button secondary" href="../help/{m["slug"]}/index.html">Read the user guide</a></p>')
        readme_buttons = buttons.replace('</p><p>', '</p>\n<p>').split('</p>')[0] + \
            f'<a class="button secondary" href="index.html">Back to the summary</a></p>'
        write(out, f'{m["slug"]}/readme.html', page(m['name'] + ': README', after_title(markdown_to_html(readme), readme_buttons), 1, m['blurb']))
        info = MODULE_PAGES[m['slug']]
        picture = None
        if os.path.exists(os.path.join(ROOT, info['picture'][0])):
            os.makedirs(os.path.join(out, m['slug']), exist_ok=True)
            shutil.copy(os.path.join(ROOT, info['picture'][0]), os.path.join(out, m['slug'], 'Picture.png'))
            picture = ('Picture.png', info['picture'][1])
        first = buttons.split('</p>')[0][len('<p>'):]
        landing_buttons = first.replace('<a class="button secondary" href="../help/',
                                        '<a class="button secondary" href="readme.html">Read the README</a><a class="button secondary" href="../help/', 1)
        version = f' &middot; version {info["version"]}' if info.get('version') else ''
        new = [(f'New in {info["version"]}', bullets(esc(t) for t in info['new']))] if info.get('new') else []
        body = landing('free module &middot; MIT' + version, m['name'], info['lead'], landing_buttons, picture,
                       [('What it does', bullets(esc(t) for t in info['shows']))] + new + [
                        ('The downloads', bullets(f'<strong>{esc(t)}</strong>: {esc(d)}' for t, d in info['downloads']))],
                       'Free, MIT: use it in free or commercial apps, change it, share it. Made by Imagery Business Systems, LLC, '
                       'along with the <a href="../index.html">other FutureBasic tools</a> on this site.')
        write(out, f'{m["slug"]}/index.html', page(m['name'], body, 1, m['blurb']))
        help_dir = os.path.join(out, 'help', m['slug'])
        os.makedirs(help_dir, exist_ok=True)
        for f in os.listdir(folder):
            if f.endswith('.png') and 'logo' not in f:
                shutil.copy(os.path.join(folder, f), os.path.join(help_dir, f))
        guide = open(os.path.join(folder, 'User Guide.txt'), encoding='utf-8').read()
        write(out, f'help/{m["slug"]}/index.html',
              page(m['name'] + ': User Guide', guide_to_html(guide, '') + f'\n<p><a class="button" href="../../downloads/{m["zip"]}">Download (zip)</a></p>', 2))

    # the small examples: a landing page (summary, download) and the README on its own page
    small_cards = []
    for x in SMALL_EXAMPLES:
        folder = os.path.join(ROOT, x['folder'])
        zip_name = f'{x["zip"]}-{released(x["folder"])}.zip'
        zip_folder(folder, os.path.join(out, 'downloads', zip_name), x['zip'])
        size = f'{os.path.getsize(os.path.join(out, "downloads", zip_name)) / 1024:.0f} KB'
        picture = ''
        if os.path.exists(os.path.join(folder, 'Screenshot.png')):
            os.makedirs(os.path.join(out, x['slug']), exist_ok=True)
            shutil.copy(os.path.join(folder, 'Screenshot.png'), os.path.join(out, x['slug'], 'Screenshot.png'))
            picture = 'Screenshot.png'
        body = landing('free example &middot; MIT', x['title'], x['lead'],
                       f'<a class="button" href="../downloads/{zip_name}">Download the example (zip, {size})</a>'
                       f'<a class="button secondary" href="readme.html">Read the README</a>',
                       ('Screenshot.png', x['title']) if picture else None,
                       [('What it shows', bullets(esc(t) for t in x['shows'])),
                        ('In the download', '<table><thead><tr><th>File</th><th>What it is</th></tr></thead><tbody>'
                         + ''.join(f'<tr><td><code>{esc(f)}</code></td><td>{esc(d)}</td></tr>' for f, d in x['contents'])
                         + '</tbody></table>'),
                        ('Run it', f'<p>{esc(x["how"])}</p>')],
                       'Free, MIT. Made by Imagery Business Systems, LLC, along with the <a href="../index.html">other FutureBasic tools</a> on this site.')
        write(out, f'{x["slug"]}/index.html', page(x['title'], body, 1, x['blurb']))
        readme = open(os.path.join(folder, 'README.md'), encoding='utf-8').read()
        write(out, f'{x["slug"]}/readme.html', page(x['title'] + ': README', after_title(markdown_to_html(readme),
              f'<p><a class="button" href="../downloads/{zip_name}">Download the example (zip, {size})</a>'
              f'<a class="button secondary" href="index.html">Back to the summary</a></p>'), 1, x['blurb']))
        small_cards.append(f'<div class="card"><span class="tag">example &middot; MIT</span><h3><a href="{x["slug"]}/index.html">{esc(x["title"])}</a></h3>'
                           f'<p>{esc(x["blurb"])}</p><p><a href="downloads/{zip_name}">Download</a> &middot; <a href="{x["slug"]}/readme.html">README</a></p></div>')

    # the samples
    cards = []
    for name, blurb in SAMPLES:
        folder = os.path.join(ROOT, 'samples', name)
        zip_name = f'{name}-Sample-{released(os.path.join("samples", name))}.zip'
        zip_folder(folder, os.path.join(out, 'downloads', zip_name), f'{name}-Sample')
        readme = open(os.path.join(folder, 'README.md'), encoding='utf-8').read()
        body = after_title(markdown_to_html(readme), f'<p><a class="button" href="../../downloads/{zip_name}">Download the sample (zip)</a></p>')
        write(out, f'samples/{name.lower()}/index.html', page(name + ' sample', body, 2, blurb))
        cards.append(f'<div class="card"><h3><a href="{name.lower()}/index.html">{esc(name)}</a></h3><p>{esc(blurb)}</p></div>')
    write(out, 'samples/index.html', page('Sample applications', '<h1>Sample applications</h1>\n<p class="lead">We built these to show what LogicBank for FutureBasic does on a real problem. '
          'Each one is a SQLite database with its business rules and its tests, and the same rules in FutureBasic.</p>\n'
          f'<div class="cards">{"".join(cards)}</div>', 1))

    # the test scenario guide (docs/TEST_SCENARIOS.pdf, tools/make_test_guide.py): a download, linked below
    guide_pdf = os.path.join(ROOT, 'docs', 'TEST_SCENARIOS.pdf')
    if os.path.exists(guide_pdf):
        shutil.copy(guide_pdf, os.path.join(out, 'downloads', 'Test-Scenario-Guide.pdf'))
    # the Professional web app in two pages (tools/make_pro_brochure.py): a download on the Professional page
    shutil.copy(BROCHURE, os.path.join(out, 'downloads', BROCHURE_NAME))

    # the examples: apps App Builder made, each a DMG with the app, its source and its database
    example_cards = []
    for name, blurb in EXAMPLES:
        path = examples_found.get(name)
        if path is None:
            continue
        dmg = os.path.basename(path)
        shutil.copy(path, os.path.join(out, 'downloads', dmg))
        size = f'{os.path.getsize(path) / 1048576:.0f} MB'
        info = EXAMPLE_PAGES.get(name, {})
        picture = None
        if info.get('picture') and os.path.exists(os.path.join(ROOT, info['picture'])):
            os.makedirs(os.path.join(out, 'examples', name.lower()), exist_ok=True)
            shutil.copy(os.path.join(ROOT, info['picture']), os.path.join(out, 'examples', name.lower(), 'Screenshot.png'))
            picture = ('Screenshot.png', f'{name}, the app')
        with_web = '-Lite-Apps-' in dmg      # the Lite desktop and web apps (tools/make_example_dmg.sh)
        in_dmg = bullets([
            f'<strong>{esc(name)}.app</strong>: the {"desktop " if with_web else ""}app, built and ready to open. Drag it to Applications.',
            f'<strong>{esc(name)} Source</strong>: the FutureBasic project App Builder generated. Open it in FutureBasic (7.1 or later) and build it yourself.']
            + ([f'<strong>{esc(name)} Web.app</strong>: the web app - the same data in your browser, served by the app itself on '
                'this Mac (http://127.0.0.1:8090/). It runs in the background; its menu bar icon has Open and Quit.',
                f'<strong>{esc(name)} Web Source</strong>: the web app\'s FutureBasic project, built with the Web Toolkit for FutureBasic.']
               if with_web else [])
            + [f'The {esc(name)} database (SQLite), inside the app{"s" if with_web else ""} and beside the source. The first time '
               f'{"an" if with_web else "the"} app runs it copies the data to ~/Library/Application Support/{esc(name)}/, and your changes '
               f'stay there.',
               'LICENSE (MIT), NOTICE (where the data comes from), and a Read Me.'])
        lead = info.get('lead_web' if with_web else 'lead', info.get('lead', blurb))
        shows = info.get('shows', []) + (info.get('shows_web', []) if with_web else [])
        body = landing('free apps with source &middot; MIT' if with_web else 'free app with source &middot; MIT', name, lead,
                       f'<a class="button" href="../../downloads/{dmg}">Download (DMG, {size})</a>'
                       f'<a class="button secondary" href="../../app-builder/index.html">About App Builder</a>',
                       picture,
                       ([('What it shows', bullets(esc(t) for t in shows))] if shows else [])
                       + [('In the DMG', in_dmg),
                          ('Open it', f'<p>Open the DMG and drag the app{"s" if with_web else ""} to Applications. macOS may say the first time that it cannot '
                                      'check an app: open System Settings, Privacy &amp; Security, and click Open Anyway. '
                                      + ('Open the web app, then Open in its menu bar icon\'s menu: your browser shows it. ' if with_web else '')
                                      + 'No part of FutureBasic is in the DMG; to build the source you need FutureBasic on your Mac.</p>'),
                          ('How it was made', '<p>App Builder for FutureBasic read the database (its tables, keys and relationships) '
                                              'and wrote every window, list, form and binding, with the business rules in '
                                              '<a href="../../logicbank/index.html">LogicBank for FutureBasic</a> and the queries through the '
                                              '<a href="../../sql-generator/index.html">SQL Generator</a>. Both modules are free on this site.</p>')],
                       'Free, MIT. Made by Imagery Business Systems, LLC. <a href="../index.html">All examples</a> &middot; '
                       '<a href="../../index.html">other FutureBasic tools</a> on this site.')
        write(out, f'examples/{name.lower()}/index.html', page(name + ' example app', body, 2, blurb))
        card_blurb = info.get('blurb_web', blurb) if with_web else blurb
        example_cards.append(f'<div class="card"><span class="tag">free &middot; MIT</span><h3><a href="examples/{name.lower()}/index.html">{esc(name)}</a></h3>'
                             f'<p>{esc(card_blurb)}</p><p><a href="downloads/{dmg}">Download (DMG)</a></p></div>')
    if example_cards:
        write(out, 'examples/index.html', page('Example apps', '<h1>Example apps</h1>\n<p class="lead">Apps App Builder for FutureBasic made, '
              'free and open source: each DMG holds the app, its FutureBasic source and its database.</p>\n'
              f'<div class="cards">{"".join(c.replace("examples/", "") for c in example_cards).replace("downloads/", "../downloads/")}</div>', 1))

    # App Builder
    register = licence_server()
    lite_path = examples_found.get(LITE_DMG)
    if lite_path is not None:
        # Lite is free and needs no licence (author, 2026-11-28): its button is the DMG itself, as soon as a release DMG
        # (made by tools/make_dmg.sh, which refuses the TEST key) is in dist/ or already on the site (author, 2026-12-07:
        # "can we enable the lite edition download button on the site?"); Professional waits for payments
        lite_dmg = os.path.basename(lite_path)
        shutil.copy(lite_path, os.path.join(out, 'downloads', lite_dmg))
        lite_button = (f'<a class="button" href="../downloads/{lite_dmg}">Download Lite (free, DMG, '
                       f'{os.path.getsize(lite_path) / 1048576:.0f} MB)</a>')
    else:
        lite_button = '<span class="button disabled" aria-disabled="true">Lite: Coming Soon</span>'
    if APP_BUILDER_RELEASED:
        get_it = (f'<p><a class="button" href="{register}">Download Lite (free)</a>'
                  f'<a class="button secondary" href="{register}">Professional</a>')
    else:
        # not shipping: the same buttons, disabled, saying so (author, 2026-11-28)
        get_it = (f'<p>{lite_button}'
                  '<span class="button disabled" aria-disabled="true">Professional licence: available soon</span>')
    write(out, 'app-builder/index.html', page('App Builder for FutureBasic', f"""<h1>App Builder for FutureBasic</h1>
<p class="lead">A Mac app that builds a complete FutureBasic application from your database: the windows and forms, the lists,
the data binding and the business rules, ready for you to open in the FutureBasic editor and build.</p>
{get_it}<a class="button secondary" href="lite.html">The Lite edition</a><a class="button secondary" href="professional.html">The Professional edition</a><a class="button secondary" href="editions.html">Compare the editions</a></p>
<table><thead><tr><th></th><th>Lite</th><th>Professional</th></tr></thead><tbody>
<tr><td>Licence</td><td>free, no licence needed</td><td>paid</td></tr>
<tr><td>Start from</td><td>a SQLite database</td><td>an API Logic Server project (a SQLite project stays Lite)</td></tr>
<tr><td>The app</td><td>runs on your Mac, its rules with it (LogicBank for FutureBasic)</td><td>three tiers: many users, the rules enforced on the server, sign-in and security</td></tr>
<tr><td>Rules</td><td>LogicBank for FutureBasic in every app; a Rules page to write and check them (in testing)</td><td>the same, and API Logic Server's rules on the server; shared with your Python project (declare_logic.py, planned)</td></tr>
<tr><td>AI assistant (in testing)</td><td>rules from sentences in your model's names, with your own key</td><td>also through API Logic Server's genai-logic (planned)</td></tr>
</tbody></table>
<p>Every feature, edition by edition, with where each one stands: <a href="editions.html">Lite and Professional compared</a>.</p>
<p>App Builder stands on the free modules, and every app it builds carries the SQL Generator and LogicBank for FutureBasic.
With the modules on their own, you write your rules by hand. App Builder builds the app around them, and its Rules page (in testing)
writes them for you from plain sentences and checks them against your model; Generate App writes a test for every sum and count rule.</p>
<p>The same works for the web (in testing). With the Web Toolkit on its own you write each page yourself; Generate Web App builds the
pages from your model (lists, forms, bindings and rules) for a web app beside the Mac app, or in its place.</p>
<h2>Test it yourself</h2>
<p>The test scenario guide walks you through every feature of App Builder, the apps it builds and the free modules, one
step at a time: what to do, what you should see, and a box to tick. It's how we check a release, and you're welcome to use it.</p>
<p><a class="button" href="../downloads/Test-Scenario-Guide.pdf">Download the test scenario guide (PDF)</a></p>""", 1, 'Build a complete FutureBasic app from your database.'))

    # App Builder: Lite and Professional, feature by feature
    def mark(value):
        if value is True:
            return '<span class="yes" aria-label="yes">&#10003;</span>'
        if value is False:
            return '<span class="no" aria-label="no">&mdash;</span>'
        return esc(value)
    rows = []
    for group, features in EDITION_FEATURES:
        rows.append(f'<tr><td class="group" colspan="4">{esc(group)}</td></tr>')
        for name, lite, pro, status in features:
            badge = (f'<span class="status {"available" if status == "Available" else "testing" if status == "In testing" else ""}">'
                     f'{esc(status)}</span>') if status else ''
            rows.append(f'<tr><td>{esc(name)}</td><td>{mark(lite)}</td><td>{mark(pro)}</td><td>{badge}</td></tr>')
    write(out, 'app-builder/editions.html', page('Lite and Professional', f"""<h1>Lite and Professional</h1>
<p class="lead">Both editions are the same App Builder: your licence decides which one a project uses. Lite builds an app that runs on
your Mac with its SQLite database and its rules. Professional adds three tiers, many users and the rules on a server, with API
Logic Server, and the page designer.</p>
{get_it}</p>
<table class="editions"><thead><tr><th>Feature</th><th>Lite</th><th>Professional</th><th>Status</th></tr></thead><tbody>
{''.join(rows)}
</tbody></table>
<p><span class="status available">Available</span> built and in use &middot; <span class="status testing">In testing</span> built, being
tried on a Mac before release &middot; <span class="status">In development</span> being built &middot; <span class="status">Planned</span>
designed, not yet built. A Lite project moves to Professional with its rules unchanged.</p>
<p><a href="lite.html">The Lite edition</a> &middot; <a href="professional.html">The Professional edition</a> &middot; <a href="index.html">Back to App Builder</a></p>""", 1, 'App Builder for FutureBasic: the Lite and Professional editions compared, feature by feature.'))

    # App Builder: the Lite edition's landing page (author, 2026-12-07) - its splash (docs/posts/LinkedIn Lite.png: the same
    # card, a Lite app beside it: Northwind, SQLite) and what Lite holds, from EDITION_FEATURES
    shutil.copy(os.path.join(ROOT, 'docs', 'posts', 'LinkedIn Lite.png'), os.path.join(out, 'app-builder', 'LinkedIn-Lite.png'))
    lite_rows = ''.join(f'<tr><td>{esc(name)}</td><td><span class="status {"available" if status == "Available" else "testing" if status == "In testing" else ""}">{esc(status)}</span></td></tr>'
                        for group, features in EDITION_FEATURES for name, lite, pro, status in features if lite is True)
    write(out, 'app-builder/lite.html', page('App Builder for FutureBasic, Lite', f"""<img class="splash" src="LinkedIn-Lite.png" width="1200" height="627"
alt="App Builder for FutureBasic, Lite Edition, free: the Imagery and FutureBasic logos beside the Northwind app App Builder built">
<h1>App Builder for FutureBasic, Lite Edition</h1>
<p><span class="tag">Version {VERSION}</span></p>
<p class="lead">Free, with no licence needed. Point App Builder at a SQLite database and it builds a complete, native Mac app in
FutureBasic: a list and a form for every table, the data binding, and the business rules, with LogicBank for FutureBasic built in.
The app runs on your Mac with its database, in plain FutureBasic you can read, change and keep.</p>
{get_it}<a class="button secondary" href="professional.html">The Professional edition</a><a class="button secondary" href="editions.html">Compare the editions</a></p>
<h2>See one it built</h2>
<p>The Northwind example is a Lite app: the classic Northwind database as a native Mac app, with its full source and its database.
It is free to download now: <a href="../examples/northwind/index.html">the Northwind example</a>.</p>
<h2>New in {VERSION}</h2>
{bullets(esc(t) for t in release_news())}
<h2>What Lite includes</h2>
<table><thead><tr><th>Feature</th><th>Status</th></tr></thead><tbody>
{lite_rows}
</tbody></table>
<p><span class="status available">Available</span> built and in use &middot; <span class="status testing">In testing</span> built, being
tried on a Mac before release &middot; <span class="status">Planned</span> designed, not yet built. A Lite project moves to
<a href="professional.html">Professional</a> with its rules unchanged.</p>
<p>You'll need FutureBasic, free from Brilor Software: <a href="https://www.brilorsoftware.com/fb/pages/downloads.html">FutureBasic downloads</a>.</p>
<p><a href="index.html">Back to App Builder</a></p>""", 1, 'App Builder for FutureBasic, Lite Edition: free; a native Mac app in FutureBasic from your SQLite database, its business rules built in.'))

    # App Builder: the Professional edition's landing page - the splash (docs/posts/LinkedIn Professional.png, the card the
    # LinkedIn post introduced it with) and what Professional adds, from EDITION_FEATURES (author, 2026-12-07)
    for picture in ('LinkedIn Professional.png', 'MyNW Invoice Page.png'):
        shutil.copy(os.path.join(ROOT, 'docs', 'posts', picture), os.path.join(out, 'app-builder', picture.replace(' ', '-')))
    # the brochure's screenshots (docs/brochure/images), shown on the page (author, 2026-12-11: "add the new images to the
    # Professional edition webpage, and allow people to grab the PDF")
    for picture, _ in PRO_GALLERY:
        shutil.copy(os.path.join(ROOT, 'docs', 'brochure', 'images', picture), os.path.join(out, 'app-builder', picture))
    gallery = ''.join(f'<figure><img class="figure" src="{picture}" alt="{esc(caption)}" loading="lazy"><figcaption>{esc(caption)}</figcaption></figure>\n'
                      for picture, caption in PRO_GALLERY)
    pro_rows = ''.join(f'<tr><td>{esc(name)}</td><td><span class="status {"available" if status == "Available" else "testing" if status == "In testing" else ""}">{esc(status)}</span></td></tr>'
                       for group, features in EDITION_FEATURES for name, lite, pro, status in features
                       if lite is False and pro is True)
    # the release's news, from docs/RELEASE_NOTES.md (author, 2026-12-11: "write the release notes and site page");
    # Professional is not on sale until the Mac test pass and the licence sales are done, so the page says so
    pro_version, pro_news = professional_news()
    pro_news_html = (f'<h2>Professional {esc(pro_version)}</h2>\n<p><span class="tag">Version {esc(pro_version)}</span></p>\n'
                     '<p>Built and checked; being tried on a Mac before it goes on sale. <em>Verified on a Mac</em>: the author '
                     'has built and used it; <em>in testing</em>: built, its Mac scenario not reported yet.</p>\n'
                     f'{bullets(esc(t) for t in pro_news)}') if pro_version else ''
    write(out, 'app-builder/professional.html', page('App Builder for FutureBasic, Professional', f"""<img class="splash" src="LinkedIn-Professional.png" width="1200" height="627"
alt="App Builder for FutureBasic, Professional Edition: the Imagery and FutureBasic logos beside an invoice page App Builder built">
<h1>App Builder for FutureBasic, Professional Edition</h1>
<p class="lead">Rapid application development for the Mac, on Apple's Cocoa library, without having to learn Objective-C. App Builder
builds complete, business-friendly Mac apps modeled straight from your database, in plain FutureBasic you can read, change and keep.
Professional adds pages designed from several entities, and three tiers with API Logic Server.</p>
{get_it}<a class="button" href="../downloads/{BROCHURE_NAME}">Download the PDF: One Design, Three Apps</a><a class="button secondary" href="editions.html">Compare the editions</a></p>
<p class="note">Licences for Professional will be available soon. Lite is free to download now, and everything you build in it
carries over.</p>
<h2>Pages designed from your model</h2>
<p>Compose each page from your entities. The Invoice page below was designed in App Builder: an order and its lines on one page,
the lines following the record browser as you move from order to order, the customer and employee chosen by name.</p>
<p><img class="figure" src="MyNW-Invoice-Page.png" alt="The Invoice page of an app App Builder built: an order's details above its order lines"></p>
<h2>One design, three apps</h2>
<p>The pages you design become the Mac app and the web app, and Lite builds both from a SQLite database: the same model, fields,
rules and branding. Two pages on the Professional web app, for reading or passing on:</p>
<div class="gallery">
{gallery}</div>
<p><a class="button" href="../downloads/{BROCHURE_NAME}">Download: One Design, Three Apps (PDF, 2 pages)</a></p>
{pro_news_html}<h2>What Professional adds</h2>
<table><thead><tr><th>Feature</th><th>Status</th></tr></thead><tbody>
{pro_rows}
</tbody></table>
<p>Everything in <a href="lite.html">Lite</a> is in Professional too: <a href="editions.html">the editions compared, feature by feature</a>.
<span class="status testing">In testing</span> built, being tried on a Mac before release &middot; <span class="status">In development</span>
being built &middot; <span class="status">Planned</span> designed, not yet built.</p>
<p>You'll need FutureBasic, free from Brilor Software: <a href="https://www.brilorsoftware.com/fb/pages/downloads.html">FutureBasic downloads</a>.</p>
<p><a href="index.html">Back to App Builder</a></p>""", 1, 'App Builder for FutureBasic, Professional Edition: native Mac business apps from your database, with pages designed from your model and API Logic Server.'))

    if os.path.isdir(aside):        # the DMGs moved aside are copied back by now (the examples, App Builder Lite)
        shutil.rmtree(aside)

    # the home page
    videos = ''.join(f'<section class="video"><h2>{esc(title)}</h2>'
                     f'<video controls preload="metadata" playsinline src="videos/{urllib.parse.quote(name)}">'
                     f'<a href="videos/{urllib.parse.quote(name)}">{esc(title)} (MP4)</a></video><p>{esc(line)}</p></section>\n'
                     for name, title, line in VIDEOS if os.path.isfile(os.path.join(out, 'videos', name)))
    module_cards = ''.join(f'<div class="card"><span class="tag">free &middot; MIT</span><h3><a href="{m["slug"]}/index.html">{esc(m["name"])}</a></h3>'
                           f'<p>{esc(m["blurb"])}</p><p><a href="downloads/{m.get("small_zip", m["zip"])}">Download</a> &middot; <a href="help/{m["slug"]}/index.html">User guide</a></p></div>'
                           for m in modules)
    write(out, 'index.html', page('FutureBasic tools', f"""<h1>Tools for FutureBasic programmers</h1>
<p class="lead">I'm Thomas Peters. I've started a new business, Imagery Business Systems, LLC, and we build business applications
in several fields: transportation fleet management, education, and service centers for big trucks. As the work has grown, I've
found myself reaching for FutureBasic more often than not.</p>
<p>These are the tools that came out of it: three free modules for your own FB apps, each with a sample app that shows it at work,
and the sample applications we built to prove them on real problems.</p>
{videos}<h2>App Builder for FutureBasic</h2>
<div class="cards"><div class="card"><span class="tag">{"Lite free &middot; Professional licensed" if APP_BUILDER_RELEASED else "Lite free &middot; Professional coming soon" if lite_path else "Coming Soon"}</span><h3><a href="app-builder/index.html">App Builder</a></h3>
<p>Windows, forms, lists, data binding and business rules (LogicBank for FutureBasic), generated from your database.</p>
<p>{f'<a href="{register}">Download Lite (free)</a> &middot; ' if APP_BUILDER_RELEASED else f'<a href="downloads/{lite_dmg}">Download Lite (free)</a> &middot; ' if lite_path else ''}<a href="app-builder/index.html">Lite and Professional</a></p></div>
{''.join(example_cards)}<div class="card"><span class="tag">samples</span><h3><a href="samples/index.html">Sample applications</a></h3>
<p>{", ".join(esc(n) for n, _ in SAMPLES)}: real problems, each with its database, rules and tests.</p></div>
<div class="card"><span class="tag">PDF</span><h3><a href="downloads/Test-Scenario-Guide.pdf">Test scenario guide</a></h3>
<p>Every feature, step by step: what to do, what you should see, and a box to tick. Use it to try things out, or to check a release.</p>
<p><a href="downloads/Test-Scenario-Guide.pdf">Download the PDF</a></p></div>
<div class="card"><span class="tag">PDF</span><h3><a href="downloads/{BROCHURE_NAME}">One Design, Three Apps</a></h3>
<p>App Builder Professional in two pages: the pages you design become a Mac app, a web app and a Lite app.</p>
<p><a href="downloads/{BROCHURE_NAME}">Download the PDF</a></p></div></div>
<h2>Free modules</h2>
<div class="cards">{module_cards}</div>
<h2>Small examples</h2>
<div class="cards">{''.join(small_cards)}</div>""", 0,
        'Free FutureBasic modules (the SQL Generator, LogicBank for FutureBasic and the Web Toolkit) and App Builder for FutureBasic.'))
    return out


if __name__ == '__main__':
    target = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'site')
    print('built', build(target), 'for', SITE_URL)
