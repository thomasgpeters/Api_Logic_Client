#!/usr/bin/env python3
"""
make_hybrid_svg - draws the hybrid iOS app's two architecture diagrams (light and dark mode):

    docs/design/Hybrid Lite.svg            the native shell on the phone; the FB Web Toolkit app, its rules and SQLite
                                           on a Mac server - every part free and open source
    docs/design/Hybrid Simple.svg          five boxes, for a first conversation (the FB team, a post)
    docs/design/Delivery Simple.svg        the three ways to deliver, in order: standalone (Lite), Professional, mobile
    docs/design/Hybrid Professional.svg    the same shell; the FB Web Toolkit app as an API Logic Server client; the
                                           rules, sign-in and PostgreSQL on the server tier

    python3 tools/make_hybrid_svg.py

Edit the boxes and arrows here and run it again; the SVGs are never edited by hand. Design: docs/design/iOS Design.md.
"""
import html
import os
import sys

if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
    print(__doc__)
    sys.exit(0)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1560, 970

STYLE = '''
<style>
  :root { --bg:#ffffff; --fg:#1d2430; --muted:#5a6473; --panel:#f4f6f9; --line:#c9d1dc; --accent:#2f5d8a;
          --phone:#e7f0fa; --native:#eef7ef; --web:#ffffff; --server:#fbf1e6; --data:#f6f1e7; --pro:#f7eef6; --free:#2e7d4f; }
  @media (prefers-color-scheme: dark) {
    :root { --bg:#16191d; --fg:#e6e9ee; --muted:#9aa3ae; --panel:#1e2329; --line:#3a434e; --accent:#8db6dd;
            --phone:#1d2a38; --native:#1f2e24; --web:#232a32; --server:#33291f; --data:#2d281f; --pro:#2f2330; --free:#7fd0a0; }
  }
  .bg { fill: var(--bg); }
  text { font-family: -apple-system, "SF Pro Text", "Helvetica Neue", Helvetica, Arial, sans-serif; fill: var(--fg); }
  .h1 { font-size: 24px; font-weight: 600; }
  .sub { font-size: 13px; fill: var(--muted); }
  .col { font-size: 12px; font-weight: 600; letter-spacing: .08em; fill: var(--accent); }
  .h3 { font-size: 14px; font-weight: 600; }
  .h4 { font-size: 12.5px; font-weight: 600; }
  .small { font-size: 11.5px; fill: var(--muted); }
  .tiny { font-size: 10.5px; fill: var(--muted); }
  .lbl { font-size: 11px; fill: var(--accent); }
  .free { font-size: 11.5px; font-weight: 600; fill: var(--free); }
  rect { stroke: var(--line); stroke-width: 1; }
  .panel { fill: var(--panel); }
  .phone { fill: var(--phone); stroke: var(--accent); stroke-width: 1.5; }
  .native { fill: var(--native); } .web { fill: var(--web); } .server { fill: var(--server); }
  .data { fill: var(--data); } .pro { fill: var(--pro); }
  .arr, .arr2, .arr3 { fill: none; stroke: var(--accent); stroke-width: 1.4; }
  .arr2 { stroke-dasharray: 5 3; }
  .arr3 { stroke: var(--muted); stroke-dasharray: 2 3; }
  .head { fill: var(--accent); }
  .on-dark { display: none; }
  @media (prefers-color-scheme: dark) { .on-light { display: none; } .on-dark { display: inline; } }
</style>
<defs>
  <marker id="head" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" class="head"/></marker>
  <marker id="tail" viewBox="0 0 10 10" refX="1" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" class="head"/></marker>
</defs>'''


class Drawing:
    def __init__(self):
        self.out = []

    def t(self, x, y, s, cls='small', anchor='start'):
        self.out.append(f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{html.escape(s)}</text>')

    def box(self, x, y, w, h, cls='web', r=10):
        self.out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" class="{cls}"/>')

    def card(self, x, y, w, h, title, lines, cls='web'):
        self.box(x, y, w, h, cls)
        self.t(x + 14, y + 24, title, 'h3')
        for i, line in enumerate(lines):
            self.t(x + 14, y + 44 + i * 17, line, 'small')

    def chip(self, x, y, w, title, detail):
        self.box(x, y, w, 46, 'native', 8)
        self.t(x + 10, y + 19, title, 'h4')
        self.t(x + 10, y + 36, detail, 'tiny')

    def arrow(self, points, cls='arr', label=None, lx=None, ly=None, both=False, anchor='middle'):
        d = 'M ' + ' L '.join(f'{x} {y}' for x, y in points)
        self.out.append(f'<path d="{d}" class="{cls}" marker-end="url(#head)"' + (' marker-start="url(#tail)"' if both else '') + '/>')
        if label:
            self.t(lx, ly, label, 'lbl', anchor)

    def image(self, x, y, w, h, path, cls=''):
        """A PNG drawn into the SVG (base64, so the SVG stands alone: in a PDF, a page, a README)."""
        import base64
        data = base64.b64encode(open(path, 'rb').read()).decode()
        c = f' class="{cls}"' if cls else ''
        self.out.append(f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet"{c} '
                        f'href="data:image/png;base64,{data}"/>')

    def svg(self, title):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
                f'aria-label="{html.escape(title)}">\n<title>{html.escape(title)}</title>' + STYLE +
                f'\n<rect class="bg" x="0" y="0" width="{W}" height="{H}" style="stroke:none"/>\n' + '\n'.join(self.out) + '\n</svg>\n')


def phone(d, professional):
    """The left column: the device, the shell, the web view, the bridge and the services."""
    d.t(30, 112, 'ON THE IPHONE OR IPAD', 'col')
    d.box(30, 124, 500, 788, 'phone', 28)
    d.card(52, 146, 456, 112, 'Imagery Shell (Swift, SwiftUI)', [
        'the App Store app: icon, launch screen, name, colours (Shell.json)',
        'loads only its own server (HTTPS; other links open in Safari)',
        'a page of its own when the server cannot be reached; Retry',
        'the session kept in the Keychain' + (' - Face ID unlocks the sign-in' if professional else '')], 'web')
    d.card(52, 274, 456, 112, 'WKWebView: the FutureBasic app\'s pages', [
        'HTML from the server, web.css (light, dark, colourful),',
        'web.js (events by AJAX, the page lifecycle) - responsive:',
        'one column on a phone, the List beside the Form on an iPad',
        'the same pages Safari and desktop browsers get'], 'web')
    d.card(52, 402, 456, 96, 'The native bridge: native.js and Swift', [
        'page -> shell: postMessage( { id, service, args } )',
        'shell -> page: ImageryNative.done( id, result ); only the server\'s own',
        'origin is heard. In Safari: the browser\'s own (file input, geolocation)'], 'native')
    d.arrow([(280, 386), (280, 402)], 'arr', both=True)
    d.t(52, 524, 'iOS services, through the bridge', 'h4')
    services = [
        ('Camera and photos', 'AVFoundation, PhotosUI'), ('Location', 'CoreLocation'),
        ('Barcodes and QR codes', 'VisionKit'), ('Face ID / Touch ID', 'LocalAuthentication'),
        ('Notifications', 'UserNotifications, APNs'), ('Share and files', 'share sheet, Files'),
        ('Haptics', 'UIFeedbackGenerator'), ('Contacts, calendar', 'Contacts, EventKit (asked first)'),
    ]
    for i, (title, detail) in enumerate(services):
        d.chip(52 + (i % 2) * 232, 536 + (i // 2) * 56, 224, title, detail)
    d.arrow([(280, 498), (280, 536)], 'arr', both=True)
    d.t(52, 784, 'Each service asks the user once (Info.plist explains why);', 'tiny')
    d.t(52, 800, 'Shell.json says which services this app may use.', 'tiny')
    d.card(52, 818, 456, 74, 'Other clients of the same server', [
        'Safari and Chrome on a Mac or PC, Android browsers:',
        'the same pages, without the native services'], 'web')


def lite():
    d = Drawing()
    d.t(30, 44, 'The hybrid iPhone app (a native wrapper), with the Lite edition', 'h1')
    d.t(30, 70, 'A native shell on the phone; inside it, a FutureBasic Web Toolkit app served from a Mac. The rules run in the FB app, '
                'over its own SQLite database.', 'sub')
    d.t(30, 90, 'Every part is free and open source (MIT): the Web Toolkit, LogicBank for FutureBasic, the SQL Generator, the shell template.', 'free')
    phone(d, professional=False)

    # the network
    d.arrow([(530, 330), (720, 330)], 'arr', both=True, label='HTTPS', lx=625, ly=306)
    d.t(625, 320, 'pages, events (AJAX)', 'lbl', 'middle')
    d.arrow([(530, 450), (720, 450)], 'arr', label='a photo, a place, a code', lx=625, ly=440)
    d.t(625, 470, 'arrive as events,', 'tiny', 'middle')
    d.t(625, 484, 'like a click', 'tiny', 'middle')

    # the server
    d.t(720, 112, 'THE SERVER: A MAC (YOUR OWN, OR HOSTED)', 'col')
    d.box(720, 124, 810, 788, 'panel', 14)
    d.card(744, 146, 762, 94, 'nginx', [
        'HTTPS (a certificate from Let\'s Encrypt), static files (web.css, web.js, native.js, images)',
        'rate limits, security headers; FastCGI to the FB app on 127.0.0.1:9010',
        'started at boot (LaunchDaemon); logs rotated'], 'server')
    d.arrow([(1125, 240), (1125, 262)])
    d.box(744, 262, 762, 430, 'server', 12)
    d.t(758, 286, 'The FutureBasic app (Web Toolkit for FutureBasic)', 'h3')
    d.t(758, 304, 'one FB program, no window: it answers FastCGI requests; built in FutureBasic on the Mac', 'small')
    parts = [
        ('Web Server, Session', 'FastCGI, cookies, one session per user'),
        ('Widgets, Render, Events', 'pages as FB code or .webxib layouts'),
        ('Pages.incl', 'the developer\'s pages (App Builder later)'),
        ('Web Native.incl', 'camera, location, scan as FB widgets'),
    ]
    for i, (title, detail) in enumerate(parts):
        d.chip(758 + (i % 2) * 370, 318 + (i // 2) * 56, 360, title, detail)
    d.box(758, 438, 734, 238, 'data', 10)
    d.t(772, 462, 'Data and rules, in the same program (Lite)', 'h3')
    rules = [
        ('Web Binding.incl', 'forms and tables bound to entities'),
        ('LogicBank for FutureBasic', 'formulas, sums, counts, checks on every save'),
        ('Data Records, Data Model', 'fetch, parent, children, insert, update'),
        ('SQL Generator', 'parameterised SQL from statement dictionaries'),
    ]
    for i, (title, detail) in enumerate(rules):
        d.chip(772 + (i % 2) * 360, 476 + (i // 2) * 56, 350, title, detail)
    d.t(772, 608, 'Rules.json from App Builder\'s Rules page -> the same rules as the Mac app', 'small')
    d.t(772, 626, 'a refused save comes back to the page as the rule\'s message', 'small')
    d.arrow([(1125, 692), (1125, 726)], 'arr', both=True, label='SQLite (transactions)', lx=1190, ly=714, anchor='start')
    d.card(744, 726, 762, 76, 'SQLite database', [
        'one file on the server Mac (schema.sql, lookup data); backed up on a schedule',
        'many users at once: one FB process writes at a time (enough for a team; Professional for more)'], 'data')
    d.card(744, 818, 762, 74, 'Who it suits', [
        'a team, a shop, a club: tens of users, one Mac, nothing to license',
        'the same model and rules as the Lite Mac app App Builder generates'], 'web')
    return d.svg('The hybrid iPhone app (a native wrapper), with the Lite edition')


def professional():
    d = Drawing()
    d.t(30, 44, 'The hybrid iPhone app (a native wrapper), with the Professional edition', 'h1')
    d.t(30, 70, 'The same native shell; inside it, the FutureBasic Web Toolkit app as a client of API Logic Server. '
                'The rules, sign-in and security run on the server tier, for every client at once.', 'sub')
    d.t(30, 90, 'Licensed: App Builder Professional and its runtime. The shell and the Web Toolkit stay open source.', 'free')
    phone(d, professional=True)

    d.arrow([(530, 330), (640, 330)], 'arr', both=True, label='HTTPS', lx=585, ly=306)
    d.t(585, 320, 'pages, events', 'lbl', 'middle')
    d.arrow([(530, 450), (640, 450)], 'arr', label='photo, place,', lx=585, ly=426)
    d.t(585, 440, 'code', 'lbl', 'middle')

    # the web tier
    d.t(640, 112, 'WEB TIER: A MAC', 'col')
    d.box(640, 124, 410, 788, 'panel', 14)
    d.card(658, 146, 374, 94, 'nginx', [
        'HTTPS, static files, rate limits,',
        'security headers; FastCGI to the FB app',
        'on 127.0.0.1:9010'], 'server')
    d.arrow([(845, 240), (845, 262)])
    d.box(658, 262, 374, 430, 'server', 12)
    d.t(672, 286, 'The FutureBasic app (Web Toolkit)', 'h3')
    d.t(672, 304, 'no data and no rules of its own:', 'small')
    d.t(672, 321, 'it shows pages and asks the server', 'small')
    parts = [
        ('Session, Widgets, Events', 'one session per user'),
        ('Pages.incl, Web Native.incl', 'pages; camera, location, scan'),
        ('App Data Professional', 'list, save, remove, login'),
        ('DataObject_JSONAPI', 'statements -> JSON:API requests'),
        ('The user\'s token', 'kept in the session, per user'),
    ]
    for i, (title, detail) in enumerate(parts):
        d.chip(672, 334 + i * 56, 346, title, detail)
    d.card(658, 708, 374, 94, 'The rules preview (optional)', [
        'LogicBank for FutureBasic checks a form',
        'before it is sent: quicker messages;',
        'the server still decides'], 'web')
    d.card(658, 818, 374, 74, 'Many web servers', [
        'the FB app holds no data: add Macs',
        'behind nginx as users grow'], 'web')

    d.arrow([(1032, 470), (1128, 470)], 'arr', both=True, label='JSON:API', lx=1080, ly=460)
    d.t(1080, 490, 'JWT', 'tiny', 'middle')

    # the server tier
    d.t(1110, 112, 'SERVER TIER (PROFESSIONAL)', 'col')
    d.box(1110, 124, 420, 788, 'panel', 14)
    d.box(1128, 146, 384, 392, 'pro', 12)
    d.t(1142, 170, 'API Logic Server (Python)', 'h3')
    d.t(1142, 188, 'generated from the database; JSON:API under /api', 'small')
    srv = [
        ('Sign-in and security', 'JWT, users, roles, row filters'),
        ('LogicBank rules', 'declare_logic.py - from Rules.json'),
        ('Events', 'Kafka, or a call to send a push'),
        ('Admin app, Swagger', 'for the people who run it'),
    ]
    for i, (title, detail) in enumerate(srv):
        d.chip(1142, 202 + i * 56, 356, title, detail)
    d.t(1142, 446, 'every client\'s save goes through the same rules:', 'small')
    d.t(1142, 463, 'the phone, the browser, the Mac app, other systems', 'small')
    d.t(1142, 490, 'App Builder exports the rules to declare_logic.py', 'tiny')
    d.t(1142, 506, 'with each rule\'s sentence as a comment', 'tiny')
    d.arrow([(1320, 538), (1320, 566)], 'arr', both=True)
    d.card(1128, 566, 384, 76, 'PostgreSQL (or SQLite)', [
        'one database for every user and client;',
        'backups, replicas as the database allows'], 'data')
    d.card(1128, 658, 384, 112, 'Push notifications', [
        'an event on the server (an order shipped)',
        '-> APNs (Apple\'s push service)',
        '-> the shell shows it; tapping it opens',
        'the page it names'], 'web')
    d.card(1128, 786, 384, 106, 'Other clients', [
        'the Professional Mac app App Builder',
        'generates (FB, native)',
        'other systems, through the same API'], 'web')
    d.arrow([(1128, 714), (1090, 714), (1090, 940), (280, 940), (280, 912)], 'arr2', label='push notifications (APNs), around the web tier', lx=685, ly=932)
    return d.svg('The hybrid iPhone app (a native wrapper), with the Professional edition')


def simple():
    """Five boxes, for a first conversation: the phone, the Mac server, the data (Lite or Professional), and App Builder."""
    global W, H
    saved = (W, H)
    W, H = 1200, 560
    d = Drawing()
    d.t(40, 50, 'FutureBasic apps on the iPhone and iPad', 'h1')
    d.t(40, 76, 'Write the app once in FutureBasic. It runs on a Mac server; a small native app puts it on the phone.', 'sub')
    d.box(40, 120, 300, 250, 'phone', 28)
    d.t(190, 170, 'iPhone / iPad', 'h3', 'middle')
    d.t(190, 196, 'a small native app (Swift)', 'small', 'middle')
    d.t(190, 230, 'shows the FutureBasic app', 'small', 'middle')
    d.t(190, 250, 'and gives it the phone:', 'small', 'middle')
    d.t(190, 276, 'camera · location · Face ID', 'h4', 'middle')
    d.t(190, 296, 'barcodes · notifications', 'h4', 'middle')
    d.arrow([(340, 245), (450, 245)], 'arr', both=True, label='internet', lx=395, ly=235)
    d.box(450, 120, 300, 250, 'server', 14)
    d.t(600, 170, 'A Mac server', 'h3', 'middle')
    d.t(600, 196, 'your FutureBasic app', 'small', 'middle')
    d.t(600, 216, '(Web Toolkit for FutureBasic)', 'small', 'middle')
    d.t(600, 250, 'pages, buttons, events:', 'small', 'middle')
    d.t(600, 270, 'all FutureBasic', 'h4', 'middle')
    d.t(600, 296, 'also in any web browser', 'small', 'middle')
    d.arrow([(750, 200), (840, 160)], 'arr', both=True)
    d.arrow([(750, 290), (840, 330)], 'arr', both=True)
    d.box(840, 110, 320, 110, 'data', 12)
    d.t(856, 136, 'Lite: free and open source', 'h3')
    d.t(856, 160, 'the rules (LogicBank for FutureBasic)', 'small')
    d.t(856, 180, 'and a SQLite database, inside', 'small')
    d.t(856, 200, 'the FutureBasic app', 'small')
    d.box(840, 270, 320, 110, 'pro', 12)
    d.t(856, 296, 'Professional', 'h3')
    d.t(856, 320, 'API Logic Server: the rules, sign-in,', 'small')
    d.t(856, 340, 'security, for every user;', 'small')
    d.t(856, 360, 'PostgreSQL', 'small')
    d.box(450, 420, 300, 100, 'native', 12)
    d.t(600, 452, 'App Builder for FutureBasic', 'h3', 'middle')
    d.t(600, 476, 'from a database to a working app:', 'small', 'middle')
    d.t(600, 496, 'screens, data, rules (written as sentences)', 'small', 'middle')
    d.arrow([(600, 420), (600, 370)], 'arr2', label='generates (Mac apps today; the web app next)', lx=612, ly=400, anchor='start')
    svg = d.svg('FutureBasic apps on the iPhone and iPad')
    W, H = saved
    return svg


def delivery():
    """Three ways to deliver, in the author's order (2026-11-29): standalone apps (Lite), Professional apps for many
    users, mobile apps on the iPhone and iPad - with App Builder generating the FutureBasic app in each."""
    global W, H
    saved = (W, H)
    W, H = 1200, 700
    d = Drawing()

    def centred(x, y, w, h, cls, title, lines, r=12):
        d.box(x, y, w, h, cls, r)
        top = y + h / 2 - (len(lines) * 19 + 22) / 2 + 16
        d.t(x + w / 2, top, title, 'h3', 'middle')
        for i, line in enumerate(lines):
            d.t(x + w / 2, top + 24 + i * 19, line, 'small', 'middle')

    d.t(40, 50, 'Delivering business apps with FutureBasic', 'h1')
    d.t(40, 76, 'One model, three ways to deliver it: standalone on the Mac, Professional for many users, and on the iPhone and iPad.', 'sub')

    logo = os.path.join(ROOT, 'src', 'Shared', 'imagery_logo.png')
    logo_white = os.path.join(ROOT, 'src', 'Shared', 'imagery_logo_white.png')
    leaf = os.path.join(ROOT, 'docs', 'design', 'images', 'futurebasic_leaf.png')   # FutureBasic's own icon (the editor's)

    def fb_badge(x, y):
        d.image(x + 10, y + 8, 30, 28, leaf)

    # App Builder, beside all three: Imagery's logo above its name
    d.box(40, 120, 210, 520, 'native', 14)
    d.image(80, 230, 130, 112, logo, 'on-light')
    d.image(80, 230, 130, 112, logo_white, 'on-dark')
    d.t(145, 372, 'App Builder', 'h3', 'middle')
    d.t(145, 392, 'for FutureBasic', 'h3', 'middle')
    for i, line in enumerate(('from a database', 'to a working app:', 'screens, data, rules', '(rules written', 'as sentences)')):
        d.t(145, 422 + i * 19, line, 'small', 'middle')

    # 1. standalone (Lite)
    d.t(300, 132, '1  STANDALONE APPS  ·  LITE, FREE', 'col')
    centred(300, 146, 400, 110, 'server', 'A Mac app, in FutureBasic', ['the screens, the data code and the rules', '(LogicBank for FutureBasic), all in the app'])
    fb_badge(300, 146)
    d.arrow([(700, 201), (790, 201)], 'arr', both=True)
    centred(790, 146, 370, 110, 'data', 'SQLite database', ['on the same Mac', 'one user, no server needed'])
    d.arrow([(250, 201), (300, 201)], 'arr2')

    # 2. Professional
    d.t(300, 302, '2  PROFESSIONAL APPS  ·  MANY USERS', 'col')
    centred(300, 316, 280, 110, 'server', 'Mac apps and web pages', ['in FutureBasic,', 'for many users at once'])
    fb_badge(300, 316)
    d.arrow([(580, 371), (660, 371)], 'arr', both=True, label='internet', lx=620, ly=361)
    centred(660, 316, 280, 110, 'pro', 'API Logic Server', ['the rules, sign-in and security,', 'once, for every user'])
    d.arrow([(940, 371), (990, 371)], 'arr', both=True)
    centred(990, 316, 170, 110, 'data', 'PostgreSQL', ['one database', 'for everyone'])
    d.arrow([(250, 371), (300, 371)], 'arr2')

    # 3. mobile
    d.t(300, 472, '3  MOBILE APPS  ·  IPHONE AND IPAD', 'col')
    centred(300, 486, 280, 110, 'phone', 'iPhone / iPad', ['a small native wrapper (Swift):', 'camera · location · Face ID'], r=22)
    d.arrow([(580, 541), (660, 541)], 'arr', both=True, label='internet', lx=620, ly=531)
    centred(660, 486, 280, 110, 'server', 'A Mac server', ['your FutureBasic app', '(Web Toolkit for FutureBasic)'])
    fb_badge(660, 486)
    d.image(880, 628, 22, 21, leaf)
    d.t(908, 643, 'written in FutureBasic', 'small')
    d.arrow([(940, 541), (990, 541)], 'arr', both=True)
    centred(990, 486, 170, 110, 'data', 'Lite or Professional', ['SQLite inside, or', 'API Logic Server'])
    d.arrow([(250, 620), (800, 620), (800, 596)], 'arr2', label='generates: Mac apps today; the web app next', lx=262, ly=642, anchor='start')

    svg = d.svg('Delivering business apps with FutureBasic')
    W, H = saved
    return svg


def main():
    for name, svg in (('Hybrid Lite.svg', lite()), ('Hybrid Professional.svg', professional()), ('Hybrid Simple.svg', simple()),
                      ('Delivery Simple.svg', delivery())):
        path = os.path.join(ROOT, 'docs', 'design', name)
        with open(path, 'w') as f:
            f.write(svg)
        print('wrote', path)


if __name__ == '__main__':
    main()
