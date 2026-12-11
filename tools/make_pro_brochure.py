#!/usr/bin/env python3
"""
make_pro_brochure - "One design, three apps": a two-page PDF on the Professional web app, for download from the site
(author, 2026-12-11: "let's put together 2 page PDF available for dowload to highlight Professional WebApp features -
show that these screens are share between multiple targets (Professional Desktop, WebApp and Lite)")

    python3 tools/make_pro_brochure.py        writes docs/brochure/App Builder Professional - One Design, Three Apps.pdf

The screenshots are the author's, from the Mac, in docs/brochure/images/:
    page-designer.png             App Builder's Page Designer: the Invoice page and the Product page it opens
    pro-desktop-invoice.png       the Invoice page in the Professional Mac app
    pro-web-invoice.png           the same page in the Professional web app (docs/posts/Web App Invoice Page.png)
    lite-desktop-northwind.png    a Lite app: a page per table, from a SQLite database
Save a newer screenshot over one of them and run this again. tools/make_site.py copies the PDF to the site's downloads.
Every claim carries its status (Available, In testing), as the site's pages do. Needs node and Playwright (here).
"""
import base64
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FOLDER = os.path.join(ROOT, 'docs', 'brochure')
IMAGES = os.path.join(FOLDER, 'images')
OUT = os.path.join(FOLDER, 'App Builder Professional - One Design, Three Apps.pdf')
LOGO = os.path.join(ROOT, 'src', 'Shared', 'imagery_logo.png')
SITE = 'thomasgpeters.github.io/imagery-fb-site'
YEAR = '2026'

PRINT = r"""
const { chromium } = require('playwright');
const [src, out] = process.argv.slice(2);
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto('file://' + src);
  await page.waitForLoadState('networkidle');
  await page.pdf({ path: out, format: 'Letter', printBackground: true, margin: { top: '0', bottom: '0', left: '0', right: '0' } });
  await browser.close();
})();
"""

CSS = """
@page { size: Letter; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; font: 9.6pt/1.34 -apple-system, "Helvetica Neue", Helvetica, Arial, sans-serif; color: #1d2330; }
.page { width: 8.5in; height: 11in; padding: 0.42in 0.6in 0.6in; position: relative; overflow: hidden; page-break-after: always; }
.page:last-child { page-break-after: auto; }
.band { display: flex; align-items: center; justify-content: space-between; border-bottom: 3px solid #112854; padding-bottom: 8px; }
.band img { height: 0.48in; }
.band .product { text-align: right; color: #112854; font-weight: 600; font-size: 10pt; line-height: 1.3; }
.band .product span { display: block; font-weight: 400; color: #5a6475; font-size: 8.6pt; }
h1 { font-size: 24pt; line-height: 1.1; margin: 12px 0 5px; color: #112854; letter-spacing: -0.3px; }
h2 { font-size: 12.5pt; margin: 10px 0 5px; color: #112854; }
p { margin: 0 0 7px; }
.lead { font-size: 10.4pt; color: #33405a; }
.status { display: inline-block; font-size: 7.6pt; font-weight: 600; padding: 1px 6px; border-radius: 9px; vertical-align: 1px;
          background: #fff4d6; color: #7a5200; border: 1px solid #f0d58a; white-space: nowrap; }
.status.available { background: #e2f6e8; color: #17603a; border-color: #a9dfbd; }
.flow { display: grid; grid-template-columns: 1.15fr 0.25fr 1fr 1fr 1fr; align-items: stretch; gap: 0; margin: 12px 0 4px; }
.box { border: 1px solid #c9d2e3; border-radius: 9px; padding: 8px 10px; background: #f6f8fc; font-size: 8.8pt; line-height: 1.32; }
.box b { display: block; font-size: 9.6pt; color: #112854; margin-bottom: 2px; }
.box.source { background: #112854; color: #e8edf7; border-color: #112854; }
.box.source b { color: #fff; }
.arrow { display: flex; align-items: center; justify-content: center; color: #112854; font-size: 20pt; }
.targets { display: contents; }
.target { margin-left: 8px; }
.shot { width: 100%; border-radius: 7px; border: 1px solid #c9d2e3; display: block; }
.cap { font-size: 8.3pt; color: #5a6475; margin: 4px 0 0; }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.designer { display: grid; grid-template-columns: 1.25fr 1fr; gap: 16px; align-items: start; margin-top: 6px; }
ul { margin: 0 0 6px; padding-left: 16px; }
li { margin: 0 0 3px; }
table { border-collapse: collapse; width: 100%; font-size: 8.4pt; margin-top: 4px; }
th, td { border-bottom: 1px solid #dfe4ee; padding: 3px 6px; text-align: left; vertical-align: top; }
th { background: #112854; color: #fff; font-weight: 600; }
th:first-child { border-top-left-radius: 6px; } th:last-child { border-top-right-radius: 6px; }
td:first-child { font-weight: 600; color: #112854; width: 22%; }
.yes { color: #17603a; font-weight: 600; }
.side { display: grid; grid-template-columns: 1.1fr 1fr; gap: 14px; align-items: start; }
.features { columns: 2; column-gap: 22px; font-size: 8.9pt; }
.features li { break-inside: avoid; }
.lite { display: grid; grid-template-columns: 2in 1fr; gap: 14px; align-items: center; background: #f6f8fc; border: 1px solid #dfe4ee;
        border-radius: 9px; padding: 10px 12px; margin-top: 8px; }
.foot { position: absolute; left: 0.6in; right: 0.6in; bottom: 0.28in; display: flex; justify-content: space-between;
        font-size: 7.8pt; color: #5a6475; border-top: 1px solid #dfe4ee; padding-top: 5px; }
"""


def data_uri(path):
    kind = 'png' if path.endswith('.png') else 'jpeg'
    with open(path, 'rb') as f:
        return f'data:image/{kind};base64,' + base64.b64encode(f.read()).decode('ascii')


def image(name):
    path = os.path.join(IMAGES, name)
    if not os.path.exists(path):
        sys.exit(f'make_pro_brochure: missing {path}')
    return data_uri(path)


def footer(number):
    return (f'<div class="foot"><span>&copy; {YEAR} Imagery Business Systems, LLC &middot; {SITE}</span>'
            f'<span>{number} / 2</span></div>')


def html():
    band = (f'<div class="band"><img src="{data_uri(LOGO)}" alt="Imagery Business Systems">'
            '<div class="product">App Builder for FutureBasic<span>Professional Edition &middot; the web app</span></div></div>')
    page1 = f"""<div class="page">{band}
<h1>One design. Three apps.</h1>
<p class="lead">App Builder reads your model - an API Logic Server project, or a SQLite database - and you compose the pages
from its entities once. <b>Generate App</b> writes the native Mac app; <b>Generate Web App</b> writes the web app. Both come from
the same design, the same rules and the same branding, in plain FutureBasic you can read, change and keep.</p>

<div class="flow">
  <div class="box source"><b>Your project in App Builder</b>the model (entities, keys, relationships), the pages you designed,
  the fields' titles, controls and formats, the business rules, your logo and copyright</div>
  <div class="arrow">&#10148;</div>
  <div class="box target"><b>Professional, on the Mac</b>a native Cocoa app, three tiers with API Logic Server
  <br><span class="status">In testing</span></div>
  <div class="box target"><b>Professional, on the web</b>the same pages in any browser, served by a FutureBasic app
  <br><span class="status">In testing</span></div>
  <div class="box target"><b>Lite, Mac and web</b>a page per table on a SQLite database, the rules in the app
  <br><span class="status available">Available, free</span></div>
</div>

<div class="designer">
  <div><img class="shot" src="{image('page-designer.png')}" alt="App Builder's Page Designer">
  <p class="cap">The Page Designer: the Invoice page (an order and its lines) and the Product page it opens from a line.</p></div>
  <div>
  <h2 style="margin-top:0">Designed once</h2>
  <ul>
    <li>Compose a page from entities: a Detail form, a List, a grid you type in, tiles or a map.</li>
    <li>Parts follow each other by the model's relationships: the lines follow the order you are on.</li>
    <li>Link pages: a line opens its product's page, and Back returns to the invoice as you left it.</li>
    <li>Titles, headers, footers and texts on the page; the fields' controls and formats per attribute.</li>
    <li>Saved in your project (<i>Pages.json</i>) and checked as you go: both generators read the same file.</li>
  </ul></div>
</div>

<h2>What every target shares</h2>
<table>
<thead><tr><th>From your project</th><th>Professional, Mac</th><th>Professional, web</th><th>Lite, Mac and web</th></tr></thead>
<tbody>
<tr><td>The model</td><td class="yes">the same</td><td class="yes">the same</td><td class="yes">the same</td></tr>
<tr><td>The pages</td><td class="yes">the pages you designed</td><td class="yes">the pages you designed</td><td>a page per table (a List and a Form)</td></tr>
<tr><td>Fields</td><td class="yes">titles, controls, formats</td><td class="yes">titles, controls, formats</td><td class="yes">titles, controls, formats</td></tr>
<tr><td>Business rules</td><td>on API Logic Server</td><td>on API Logic Server</td><td>LogicBank for FutureBasic, in the app</td></tr>
<tr><td>Data</td><td>API Logic Server (JSON:API)</td><td>API Logic Server (JSON:API)</td><td>SQLite</td></tr>
<tr><td>Branding</td><td class="yes">logo, sign-in logo, copyright</td><td class="yes">logo, sign-in logo, copyright</td><td class="yes">logo, copyright</td></tr>
<tr><td>Your own code</td><td class="yes">kept across regenerations</td><td class="yes">kept across regenerations</td><td class="yes">kept across regenerations</td></tr>
</tbody></table>
{footer(1)}</div>"""

    page2 = f"""<div class="page">{band}
<h2 style="margin-top:14px">The same Invoice page, on the Mac and in the browser</h2>
<div class="side">
  <div><img class="shot" src="{image('pro-desktop-invoice.png')}" alt="The Invoice page in the Professional Mac app">
  <p class="cap"><b>Professional, on the Mac</b> <span class="status">In testing</span><br>The order, its lines, the record
  browser (Invoice 1 of 830); the customer and employee chosen by name.</p></div>
  <div><img class="shot" src="{image('pro-web-invoice.png')}" alt="The same Invoice page in the Professional web app">
  <p class="cap"><b>Professional, on the web</b> <span class="status">In testing</span><br>Generated from the same design:
  the same parts, fields and rules, in any browser.</p></div>
</div>

<h2>What the Professional web app does</h2>
<ul class="features">
  <li><b>Your designed pages</b>, in the order you designed them, each part in a card with its icon, header and footer.</li>
  <li><b>Lookups by name</b>, not by number - a person with their title ("Buchanan - Sales Manager").</li>
  <li><b>Grids you type in</b>: Add Row, Delete Row, a product typed by its name, a line that opens its product's page.</li>
  <li><b>One Save for the page</b>: the order and every changed line in one transaction, through the server's rules.</li>
  <li><b>Rules you can see</b>: totals and counts computed by the rules; a change a rule refuses is not written, and its
  message is on the page.</li>
  <li><b>Sign-in</b> with the API Logic Server's users; the user and Sign Out in the header.</li>
  <li><b>Your branding</b>: your logo in the header and on the sign-in card, your copyright in the footer.</li>
  <li><b>Themes and any screen</b>: light, dark, colourful, base; the page follows the window down to a phone.</li>
  <li><b>No web server to install</b> while you develop: the app answers the browser itself; nginx in front for HTTPS on
  a server.</li>
  <li><b>Controls in the menu bar</b>: open, stop and start the app, open it at login.</li>
  <li><b>Plain, commented FutureBasic</b>: the places for your own code marked <i>CUSTOMIZE</i>, kept when you generate again.</li>
</ul>

<div class="lite">
  <img class="shot" src="{image('lite-desktop-northwind.png')}" alt="A Lite app: Northwind's customers">
  <div><b style="color:#112854">Start with Lite, free</b> <span class="status available">Available</span><br>
  Lite builds the same kind of app from a SQLite database: a page per table, the rules run in the app by LogicBank for
  FutureBasic, on the Mac and in the browser. Move to Professional when you need designed pages and API Logic Server:
  the model, the fields and your rules come with you.</div>
</div>
<p style="margin-top:10px;font-size:8.6pt;color:#5a6475"><span class="status">In testing</span> built, being tried on a Mac before
it goes on sale &middot; <span class="status available">Available</span> released. You need FutureBasic, free from Brilor
Software (brilorsoftware.com/fb). The Professional edition is not on sale yet.</p>
{footer(2)}</div>"""
    return f'<!doctype html><html><head><meta charset="utf-8"><title>One design, three apps</title><style>{CSS}</style></head><body>{page1}{page2}</body></html>'


def main():
    with tempfile.TemporaryDirectory() as work:
        src = os.path.join(work, 'brochure.html')
        with open(src, 'w', encoding='utf-8') as f:
            f.write(html())
        script = os.path.join(work, 'print.js')
        with open(script, 'w') as f:
            f.write(PRINT)
        subprocess.run(['node', script, src, OUT], check=True)
    print('wrote', os.path.relpath(OUT, ROOT))


if __name__ == '__main__':
    main()
