#!/usr/bin/env python3
"""
make_fb_brief - "FutureBasic, for many more people": the off-list brief for Brian and Bernie, as a PDF (a title page and 5 pages)

    python3 tools/make_fb_brief.py            writes docs/brief/FutureBasic for Many More People.pdf

The opener (the author's words), what exists today, screenshots and the hybrid design. Screenshots:
    docs/brief/mac-app.png        a generated FutureBasic business app on the Mac       - the author's (from the Mac)
    docs/brief/orders-web.png     the Orders example (Web Toolkit) in a desktop browser - the author's (from the Mac);
                                  without it, the Web Toolkit's test page, rendered here from the real web.js and web.css
    docs/brief/web-iphone.png     a Web Toolkit page at an iPhone's size               - rendered here every time
Also writes docs/brief/pages/page-N.png, each page as a thumbnail (where pdftoppm is installed).
A missing Mac screenshot leaves a marked slot, so the PDF can be checked before it is sent; drop the PNG in and run
this again. Needs node and Playwright (here); the diagrams are docs/design/Hybrid *.svg (tools/make_hybrid_svg.py).
"""
import html
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BRIEF = os.path.join(ROOT, 'docs', 'brief')
DESIGN = os.path.join(ROOT, 'docs', 'design')
OUT = os.path.join(BRIEF, 'FutureBasic for Many More People.pdf')
LOGO = os.path.join(ROOT, 'src', 'Shared', 'imagery_logo.png')
# the title page's contact block (the author's own details, for this brief only)
AUTHOR = 'Thomas Peters'
COMPANY = 'Imagery Business Systems, LLC'
EMAIL = 'thomas.g.peters@imagery-business-systems.com'
SITE = 'FutureBasic site: thomasgpeters.github.io/imagery-fb-site'
DATE = 'November 2026'
sys.path.insert(0, HERE)

SHOOT = r"""
const { chromium } = require('playwright');
const [url, out] = process.argv.slice(2);
(async () => {
  const browser = await chromium.launch();
  const phone = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 });
  let page = await phone.newPage();
  await page.goto(url); await page.waitForLoadState('networkidle');
  await page.evaluate(() => document.querySelector('#fb-people').scrollIntoView({ block: 'start' }));
  await page.screenshot({ path: out + '/web-iphone.png' });
  const desk = await browser.newContext({ viewport: { width: 1100, height: 760 }, deviceScaleFactor: 2 });
  page = await desk.newPage();
  await page.goto(url); await page.waitForLoadState('networkidle');
  await page.screenshot({ path: out + '/web-desktop-test.png' });
  await browser.close();
})();
"""

PRINT = r"""
const { chromium } = require('playwright');
const [src, out] = process.argv.slice(2);
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto('file://' + src);
  await page.waitForLoadState('networkidle');
  await page.pdf({ path: out, format: 'Letter', printBackground: true, margin: { top: '0.55in', bottom: '0.6in', left: '0.7in', right: '0.7in' },
                   displayHeaderFooter: true, headerTemplate: '<span></span>',
                   footerTemplate: '<div style="font: 8px Helvetica, Arial, sans-serif; color: #6a7380; width: 100%; padding: 0 0.7in; display: flex; justify-content: space-between;"><span>FutureBasic, for many more people - for Brian and Bernie, not for the list yet</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>' });
  await browser.close();
})();
"""


def node_run(script, *args):
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False) as f:
        f.write(script)
    try:
        subprocess.run(['node', f.name, *args], check=True)
    finally:
        os.remove(f.name)


def screenshots():
    import web_toolkit_reference
    srv = web_toolkit_reference.serve(0)
    try:
        node_run(SHOOT, f'http://127.0.0.1:{srv.server_address[1]}/', BRIEF)
    finally:
        srv.shutdown()


def figure(path, caption, height, slot_text=None):
    """An image with its caption, or a marked slot when the author's screenshot is not in yet."""
    if os.path.exists(path):
        body = f'<img src="file://{html.escape(path)}" style="max-height:{height}in">'
    else:
        body = f'<div class="slot" style="height:{height}in"><b>Screenshot to add</b><span>{html.escape(slot_text or "")}</span></div>'
    return f'<figure>{body}<figcaption>{caption}</figcaption></figure>'


def page_html():
    mac = os.path.join(BRIEF, 'mac-app.png')
    orders = os.path.join(BRIEF, 'orders-web.png')
    web = orders if os.path.exists(orders) else os.path.join(BRIEF, 'web-desktop-test.png')
    web_caption = ('The Orders example, written in FutureBasic with the Web Toolkit, in a desktop browser.' if os.path.exists(orders)
                   else 'A Web Toolkit page in a desktop browser (the toolkit\'s test page: every widget, written in FutureBasic).')
    svg = lambda name: f'file://{os.path.join(DESIGN, name)}'
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>FutureBasic, for many more people</title><style>
  @page {{ size: Letter; }}
  :root {{ --ink:#1b2330; --muted:#566173; --line:#d9e0ea; --accent:#2f5d8a; --avail:#2e7d4f; --testing:#a26a12; --designed:#6a4c93; }}
  body {{ margin:0; color:var(--ink); font: 10.5pt/1.5 -apple-system, "Helvetica Neue", Helvetica, Arial, sans-serif; }}
  section {{ break-after: page; }}
  section:last-child {{ break-after: auto; }}
  .eyebrow {{ font-size:8.5pt; letter-spacing:.12em; text-transform:uppercase; color:var(--accent); font-weight:600; }}
  h1 {{ font-size:24pt; line-height:1.15; margin:4pt 0 8pt; }}
  h2 {{ font-size:14pt; margin:14pt 0 5pt; color:var(--accent); }}
  h2:first-child {{ margin-top:0; }}
  p {{ margin:0 0 7pt; }}
  .lead {{ font-size:12pt; color:var(--muted); }}
  ul, ol {{ margin:0 0 8pt; padding-left:16pt; }} li {{ margin:0 0 3pt; }}
  figure {{ margin:8pt 0; text-align:center; }}
  figure img {{ max-width:100%; border:1px solid var(--line); border-radius:6pt; }}
  figcaption {{ font-size:8.5pt; color:var(--muted); margin-top:4pt; }}
  .pair {{ display:flex; gap:14pt; align-items:flex-start; }}
  .pair figure {{ flex:1; }}
  .slot {{ border:1.5px dashed var(--accent); border-radius:6pt; display:flex; flex-direction:column; justify-content:center; align-items:center; gap:4pt; color:var(--accent); background:#f3f6fa; padding:12pt; }}
  .slot span {{ font-size:9pt; color:var(--muted); max-width:4.5in; }}
  .status {{ list-style:none; padding:0; border-top:1px solid var(--line); }}
  .status li {{ display:flex; justify-content:space-between; gap:12pt; padding:5pt 0; border-bottom:1px solid var(--line); margin:0; }}
  .status small {{ display:block; color:var(--muted); font-size:9pt; }}
  .pill {{ font-size:8pt; font-weight:600; border:1px solid currentColor; border-radius:99pt; padding:1pt 7pt; white-space:nowrap; align-self:center; }}
  .avail {{ color:var(--avail); }} .testing {{ color:var(--testing); }} .designed {{ color:var(--designed); }}
  pre {{ font: 8.5pt/1.45 Menlo, monospace; background:#f3f6fa; border-radius:5pt; padding:7pt 9pt; margin:6pt 0 8pt; white-space:pre-wrap; }}
  .note {{ background:#f3f6fa; border-radius:6pt; padding:9pt 12pt; }}
  .sign {{ color:var(--muted); }}
  .title-page {{ display:flex; flex-direction:column; height:9.15in; }}
  .title-page .logo {{ width:1.6in; margin:0.1in 0 0.35in; }}
  .title-page h1 {{ font-size:32pt; margin:6pt 0 10pt; }}
  .title-page .subtitle {{ font-size:14pt; color:var(--muted); margin:0 0 0.3in; line-height:1.4; }}
  .title-page .opening {{ border-left:3pt solid var(--accent); padding-left:14pt; margin:0 0 0.25in; }}
  .title-page .summary {{ font-size:11.5pt; line-height:1.6; margin:0 0 10pt; }}
  .title-page .ask {{ font-size:11.5pt; line-height:1.55; font-style:italic; margin:0; }}
  .title-page .ask-by {{ font-style:normal; font-weight:600; font-size:10.5pt; }}
  .title-page .inside {{ font-size:10pt; color:var(--muted); }}
  .title-page .inside li {{ margin:0 0 2pt; }}
  .title-page .contact {{ margin-top:auto; border-top:1px solid var(--line); padding-top:12pt; font-size:10.5pt; line-height:1.55; }}
  .title-page .contact b {{ font-size:12pt; }}
</style></head><body>

<section class="title-page">
  <img class="logo" src="file://{html.escape(LOGO)}" alt="Imagery Business Systems">
  <div class="eyebrow">For Brian and Bernie, before anything goes to the list</div>
  <h1>FutureBasic, for many more people</h1>
  <p class="subtitle">App Builder for FutureBasic, the free modules,<br>and FutureBasic apps on the web, the iPhone and the iPad</p>
  <div class="opening">
  <p class="summary">FutureBasic already builds real Mac apps. With App Builder for FutureBasic and three free modules,
    someone who knows their business and their data can start from a database and have a working FutureBasic app the
    same day: native on the Mac, served on the web, and on the iPhone and iPad through a small native shell. Every app
    is ordinary FutureBasic, built with the developer's own copy of FB, so each new user of these tools is a new
    FutureBasic user. This brief shows what exists today, what it looks like, and the design that takes it to the
    phone.</p>
  <p class="ask">Brian, Bernie: I'm asking for about half an hour of your time, to go through these ideas with you and
    hear what you think.<br><span class="ask-by">Thomas Peters</span></p>
  </div>
  <ul class="inside">
    <li>Why I'm writing, and the idea in one picture</li>
    <li>What exists today, who it brings to FutureBasic, and a few questions</li>
    <li>Business apps on the Mac; the same apps on the web and the phone</li>
    <li>The hybrid design: a native wrapper on the iPhone, with either edition behind it</li>
  </ul>
  <div class="contact">
    <b>{html.escape(AUTHOR)}</b><br>
    {html.escape(COMPANY)}<br>
    {html.escape(EMAIL)}<br>
    {html.escape(SITE)}<br>
    <span style="color:var(--muted)">{html.escape(DATE)}</span>
  </div>
</section>

<section>
  <h1 style="font-size:20pt">A different way to rapidly deliver business applications using FutureBASIC</h1>
  <p class="lead">I'd like to talk with you about how FutureBasic could reach a much larger audience: people who know
    their business and their data, and want a real Mac app, on the web and on the phone, without first becoming Cocoa
    experts.</p>
  <h2>Why I'm writing</h2>
  <p>I've come back to FutureBasic more often than not. Over the past months I've built a set of tools on it, some
    already free for the FB community, so that someone can start from a database and get to a working FutureBasic app
    the same day. I think these could put FB in the hands of hundreds, perhaps a thousand, more people than use it
    today, and let them go live with what they build. I wanted you both to see it first, before I bring anything to
    the list.</p>
  <h2>The idea in one picture</h2>
  {figure(os.path.join(DESIGN, 'Delivery Simple.svg'), 'One model, three ways to deliver: standalone, Professional, mobile. Every app is written in FutureBasic.', 3.7)}
  <ol>
    <li><b>Standalone apps (Lite, free).</b> A native Mac app with its rules and a SQLite database inside it: one Mac,
      no server.</li>
    <li><b>Professional apps.</b> Mac apps and web pages for many users at once; API Logic Server enforces the rules,
      sign-in and security in one place.</li>
    <li><b>Mobile apps.</b> The FutureBasic web app on the iPhone and iPad, inside a small native wrapper that gives it
      the camera, location and Face ID.</li>
  </ol>
</section>

<section>
  <h2>What exists today</h2>
  <ul class="status">
    <li><span>SQL Generator for SQLite<small>SQL built from dictionaries, parameterised; free (MIT)</small></span><span class="pill avail">Available</span></li>
    <li><span>LogicBank for FutureBasic<small>business rules declared once, enforced on every save; free (MIT)</small></span><span class="pill avail">Available</span></li>
    <li><span>Web Toolkit for FutureBasic<small>web apps written in FB, served behind nginx; free (MIT)</small></span><span class="pill avail">Available</span></li>
    <li><span>App Builder for FutureBasic<small>from a database to a native Mac app: screens, data, rules written as plain sentences</small></span><span class="pill testing">In testing</span></li>
    <li><span>Web Toolkit pages on the iPhone and iPad, with the phone's services<small>pages fit the phone; location, photo, scan buttons; the Swift shell written, its first Xcode build next</small></span><span class="pill testing">In testing</span></li>
    <li><span>App Builder generating the web app too<small>the same model and rules, as a Web Toolkit app</small></span><span class="pill designed">Designed</span></li>
  </ul>
  <h2>Who it brings to FutureBasic</h2>
  <ul>
    <li>Business architects and consultants who know the data and the rules, and want an app they can hand over.</li>
    <li>Small-business developers who need a Mac app, a web app and a phone app from one piece of work.</li>
    <li>FB developers today, who get to the interesting part sooner.</li>
  </ul>
  <p>Every app they make is built with FutureBasic, on their own copy of FB. Generated projects carry only our code,
    never FB's own files, so each new App Builder user is a new FutureBasic user.</p>
  <h2>A few small questions</h2>
  <ol>
    <li>Would you look at the code App Builder generates and tell me what you'd do differently?</li>
    <li>Is there anything coming in FutureBasic that I should line up with?</li>
    <li>When App Builder ships, would you be open to a mention or a link among FB's resources?</li>
    <li>A technical one, for later: could the translator's output for a module with no windows ever build for iOS?</li>
  </ol>
  <div class="note"><b>Next step.</b> Half an hour on a call, at a time that suits you. I'll show App Builder going
    from a database to a running app, and we can talk about what would help FutureBasic most.
    <p class="sign" style="margin:6pt 0 0">Thomas Peters, Imagery Business Systems, LLC</p></div>
</section>

<section>
  <h2>App Builder for FutureBasic</h2>
  <p>App Builder is a Mac app, written in FutureBasic, that turns a database into a working FutureBasic application.
    Point it at a SQLite database (or, in the Professional edition, an API Logic Server project) and it reads the
    tables, keys and relationships, proposes a screen for each entity, a list and a form with a fitting control for
    each field, and lets you adjust titles, controls and layout before anything is written.</p>
  <p>Generate App writes an ordinary FutureBasic project: XIB screens, the data code, the business rules (LogicBank
    for FutureBasic) and an app shell with navigation, themes and a record navigator. You open it in FutureBasic,
    build it and change what you like; the files meant for your own code, marked with notes on where to customise,
    are never overwritten. The Lite edition will be free; Professional adds API Logic Server for many users.</p>
  <h2>Demo: a business app on the Mac</h2>
  {figure(mac, 'Northwind, generated by App Builder from the Northwind database and built in FutureBasic: the entities on the left, each with its list and its form.', 3.9, 'docs/brief/mac-app.png: a generated app on the Mac (for example the Orders or Telecom sample), the List and the Form.')}
  <ul>
    <li><b>Rules as sentences.</b> "An Order's AmountTotal is the sum of its OrderDetail Amount." App Builder turns
      the sentence into a LogicBank for FutureBasic rule, checked against the database, for the developer to approve.</li>
    <li><b>Three sample applications</b> (a mobile carrier, customs clearance, flight planning) with 236 rules between
      them, each rule proven by a test.</li>
  </ul>
</section>

<section>
  <h2>Demo: the same apps on the web, and on the phone</h2>
  <p>The Web Toolkit lets an FB program serve web pages: widgets, events and rules in FutureBasic, the browser kept up
    to date without reloading. The same pages now fit an iPhone and an iPad, and can use the phone.</p>
  {figure(web, web_caption, 3.3)}
  <div class="pair">
    <div style="flex:0 0 2.1in">{figure(os.path.join(BRIEF, 'web-iphone.png'), 'At an iPhone\'s size: rows as cards, finger-sized controls, the phone buttons.', 3.9)}</div>
    <div style="flex:1; min-width:0; padding-top:8pt">
      <p>Asking the phone for something is three lines of FutureBasic; the answer arrives as an ordinary event:</p>
      <pre>fn WebNativeButton( session, @"page", @"whereBtn",
     @"Where am I?", @"secondary", @"location" )
fn WebOn( session, @"whereBtn", @"captured", @fn WhereCaptured )
fn WebOn( session, @"whereBtn", @"failed", @fn WhereFailed )</pre>
      <p>In WhereCaptured, <code>fn WebNativeDouble( eventValue, @"latitude" )</code> reads the answer.</p>
      <p>No JavaScript, no Swift, no C for the FB developer. In Safari the browser answers what it can; in the iPhone
        app the phone does: location, camera, barcodes, Face ID, sharing.</p>
    </div>
  </div>
</section>

<section>
  <h2>The hybrid design: a native wrapper on the iPhone</h2>
  <p>Hybrid means one thing here: a small native iPhone and iPad app (Swift) wraps the FutureBasic web app and gives it
    the phone's camera, location and the rest. One wrapper serves both the iPhone and the iPad, and both get the
    mobile pages. The wrapper is the same whichever edition runs on the Mac server; the two diagrams show it with each.</p>
  {figure(os.path.join(DESIGN, 'Hybrid Lite.svg'), 'The wrapper with the Lite edition behind it: every part free and open source; the rules and a SQLite database live inside the FB app.', 3.6)}
  {figure(os.path.join(DESIGN, 'Hybrid Professional.svg'), 'The same wrapper with the Professional edition behind it: the FB app as a client of API Logic Server, which holds the rules, sign-in and security for every user.', 3.6)}
</section>

</body></html>"""


def page_count(pdf):
    data = open(pdf, 'rb').read()
    return len(re.findall(rb'/Type\s*/Page[^s]', data))


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
        print(__doc__)
        return 0
    os.makedirs(BRIEF, exist_ok=True)
    screenshots()
    with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, dir=BRIEF) as f:
        f.write(page_html())
        src = f.name
    try:
        node_run(PRINT, src, OUT)
    finally:
        os.remove(src)
    pages = page_count(OUT)
    print(f'wrote {OUT}: {pages} pages')
    # each page as a thumbnail, to use elsewhere (docs/brief/pages/page-N.png), where pdftoppm is installed
    thumbs = os.path.join(BRIEF, 'pages')
    if subprocess.run(['which', 'pdftoppm'], capture_output=True).returncode == 0:
        os.makedirs(thumbs, exist_ok=True)
        for old in os.listdir(thumbs):
            os.remove(os.path.join(thumbs, old))
        subprocess.run(['pdftoppm', '-r', '80', '-png', OUT, os.path.join(thumbs, 'page')], check=True, capture_output=True)
        print(f'wrote {thumbs}: {len(os.listdir(thumbs))} page thumbnails')
    return 0 if pages <= 6 else 1


if __name__ == '__main__':
    sys.exit(main())
