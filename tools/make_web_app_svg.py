#!/usr/bin/env python3
"""
make_web_app_svg - draws the Professional web app's architecture, simplified (light and dark mode):

    docs/design/Web App Professional.svg   the browser, the web app (FutureBasic), API Logic Server, the database,
                                           and App Builder, which generates the web app

    python3 tools/make_web_app_svg.py
    node tools/svg_to_png.js "docs/design/Web App Professional.svg" "docs/design/Web App Professional.png"

The boxes, palette and arrows are make_hybrid_svg.py's (its Drawing and STYLE), so the diagrams look alike.
Edit the boxes and arrows here and run it again; the SVG is never edited by hand. Feature: docs/features/WEB_APP_FEATURE.md.
"""
import os
import sys

if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
    print(__doc__)
    sys.exit(0)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_hybrid_svg as hybrid   # noqa: E402  (the shared Drawing and palette)

ROOT = hybrid.ROOT
TITLE = 'App Builder for FutureBasic - Professional Web App'


def chip(d, x, y, w, title, details):
    """A part inside a box: a name and one or two lines under it."""
    h = 28 + 15 * len(details)
    d.box(x, y, w, h, 'native', 8)
    d.t(x + 10, y + 19, title, 'h4')
    for i, line in enumerate(details):
        d.t(x + 10, y + 36 + i * 15, line, 'tiny')
    return y + h


def label(d, x, y, lines):
    """An arrow's label, one short line under another, centred on x."""
    for i, line in enumerate(lines):
        d.t(x, y + i * 14, line, 'lbl', 'middle')


def web_app_professional():
    hybrid.W, hybrid.H = 1330, 770
    d = hybrid.Drawing()
    d.t(40, 50, TITLE, 'h1')
    d.t(40, 76, 'The browser shows the pages; the FutureBasic web app runs them; API Logic Server keeps the data '
                'and runs the rules.', 'sub')

    # App Builder, above the web app
    d.box(460, 110, 380, 100, 'native', 12)
    d.t(650, 138, 'App Builder for FutureBasic', 'h3', 'middle')
    d.t(650, 162, 'Generate Web App: Web Pages.json (the pages designed),', 'small', 'middle')
    d.t(650, 181, 'Pages.incl, the FB project', 'small', 'middle')
    d.arrow([(650, 210), (650, 260)], 'arr2', label='generates', lx=662, ly=240, anchor='start')

    # 1. the browser
    d.box(40, 260, 250, 250, 'phone', 22)
    d.t(165, 292, 'Browser', 'h3', 'middle')
    d.t(165, 312, 'any visitor, desktop or phone', 'small', 'middle')
    y = chip(d, 54, 334, 222, 'web.js', ['sends events (clicks, typing),', 'gets back changes to the page'])
    chip(d, 54, y + 10, 222, 'web.css (Bootstrap)', ['the look: light, dark, colourful'])

    # browser <-> web app
    d.arrow([(290, 420), (460, 420)], 'arr', both=True)
    label(d, 375, 350, ['HTTP: events and', 'page updates', '127.0.0.1:8090;', 'nginx + HTTPS', 'on a server'])

    # 2. the web app
    d.box(460, 260, 380, 250, 'server', 14)
    d.t(474, 284, 'The web app (FutureBasic)', 'h3')
    d.t(474, 302, 'built from the project App Builder generated', 'small')
    y = chip(d, 474, 316, 352, 'Web Toolkit for FutureBasic', ['server, sessions, widgets, render'])
    y = chip(d, 474, y + 8, 352, 'Web App Pages.incl', ['the pages from Web Pages.json and Model.json:',
                                                         'parts, links between pages, left-hand navigation'])
    y = chip(d, 474, y + 8, 352, 'Web Data Professional.incl', ['sign-in, the data calls'])
    d.t(474, y + 22, 'One session per visitor', 'small')

    # web app <-> API Logic Server
    d.arrow([(840, 420), (1010, 420)], 'arr', both=True)
    label(d, 925, 322, ['JSON:API + JWT', 'lists, saves;', 'a page\'s Save:', 'POST /api/imagery/', 'save-all,',
                        'one transaction'])

    # 3. API Logic Server
    d.box(1010, 260, 280, 250, 'pro', 14)
    d.t(1024, 284, 'API Logic Server', 'h3')
    d.t(1024, 302, 'the ALS project', 'small')
    y = chip(d, 1024, 316, 252, 'JSON:API', ['the model\'s resources under /api'])
    y = chip(d, 1024, y + 8, 252, 'Security', ['login, the token (JWT)'])
    chip(d, 1024, y + 8, 252, 'LogicBank rules', ['run on every save,', 'for every user'])

    # API Logic Server <-> database
    d.arrow([(1150, 510), (1150, 580)], 'arr', both=True, label='SQL', lx=1162, ly=550, anchor='start')

    # 4. the database
    d.box(1010, 580, 280, 90, 'data', 12)
    d.t(1150, 614, 'Database', 'h3', 'middle')
    d.t(1150, 636, 'the ALS project\'s:', 'small', 'middle')
    d.t(1150, 654, 'PostgreSQL, SQLite, ...', 'small', 'middle')

    d.t(40, 710, 'Many visitors, one server; the rules live in API Logic Server, not in the browser.', 'small')
    d.t(40, 745, '© 2026 Imagery Business Systems, LLC.', 'tiny')
    return d.svg(TITLE)


def main():
    path = os.path.join(ROOT, 'docs', 'design', 'Web App Professional.svg')
    with open(path, 'w') as f:
        f.write(web_app_professional())
    print('wrote', path)


if __name__ == '__main__':
    main()
