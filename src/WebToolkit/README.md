# Web Toolkit for FutureBasic (working name)

**Version 0.9, a preview.** Free, MIT licence, from Imagery Business Systems, LLC.

Web applications written in FutureBasic. You write FB (the widgets of a page, and the functions their events call) and
the toolkit serves the page to any browser. Each click goes to your FB code in the background (AJAX), only what
changed comes back, and the page never reloads. Your business logic runs in FB on the server: LogicBank for
FutureBasic's rules, the SQL Generator's queries, or your own code.

```
Browser --HTTP(S)--> nginx --FastCGI--> your FB app (Web Toolkit)
```

A page is a few lines of FB:

```
void local fn GreetClicked( session as WebSessionRef, widgetId as CFStringRef, eventValue as CFStringRef )
fn WebSetMessage( session, @"greeting", fn StringWithFormat( @"Hello, %@", fn WebValue( session, @"visitorName" ) ), @"success" )
end fn

void local fn BuildPage( session as WebSessionRef )
fn WebField( session, @"page", @"visitorName", @"Your name", @"text", @"" )
fn WebButton( session, @"page", @"greet", @"Greet", @"primary" )
fn WebMessage( session, @"page", @"greeting", @"", @"info" )
fn WebOn( session, @"greet", @"clicked", @fn GreetClicked )
end fn
```

## Getting started, from nothing

You need a Mac with FutureBasic 7, and nginx (free). Fifteen minutes.

1. **Install nginx**, once. With Homebrew (https://brew.sh): `brew install nginx`. You do not need to start
   Homebrew's own nginx service; each app runs nginx with its own settings.
2. **Copy the template**: duplicate the `Template` folder in Finder and give the copy your app's name (for example
   `My Web App` on your Desktop). Everything the app needs is inside it.
3. **Build and run it**: open `Web App.fbeproj` in FutureBasic and run. A small window says
   *Serving nginx on 127.0.0.1:9010*. Leave the app running.
4. **Start nginx** for this app: in Terminal, in the copied folder,

   ```
   nginx -c "$PWD/nginx.conf" -p "$PWD"
   ```

5. **Open the page**: http://127.0.0.1:8088/ (or the window's *Open in Browser*). You see *My Web App*, a name
   field and a Greet button; click Greet and the greeting appears without the page reloading.
6. **Write your own page** in `Pages.incl`, build and run again, and reload the browser.

To stop nginx: `nginx -s stop -c "$PWD/nginx.conf" -p "$PWD"` (in the same folder). `Template/README.md` has the
details and what to do when something goes wrong. For a complete app with data and business rules, see the
[Orders example](../WebToolkitExample/README.md): customers, orders and items.

## What you get

- **Widgets** for every common HTML control: containers (row, column, card, form, section, toolbar), headings, text,
  labels, links, images, message bands, buttons, fields (text, email, password, number, date, time, colour, range,
  search, phone, web address), text areas, check boxes, radio groups, drop-downs, tables and lists.
- **Events** answered by your FB functions: clicked, changed, typed, entered, selected, submitted.
- **A page lifecycle**: shown (first / again), hidden and visible (another tab), leaving, and the session's end.
- **Themes**: light, dark, colourful and base, or the visitor's own setting; widgets have roles (primary, danger ...),
  not colours.
- **Phones and tablets**: every page fits an iPhone and an iPad with nothing to add - finger-sized controls, tables
  as cards on a phone.
- **The phone's services** (`WebNativeButton`): location, photo, barcode scan, Face ID, share, haptics. In the iPhone
  app (Imagery Shell, `src/iOSShell` in the App Builder repository) the phone answers; in a browser, the browser does
  what it can (location and photos need HTTPS on a phone).
- **Data and rules** (optional, `Web Binding.incl`): forms and tables bound to your records through LogicBank for
  FutureBasic, a rule's message shown in the form when it refuses a save, forms that save themselves when the page is
  left.
- **Pages laid out in XIB files**: open `Layout Tool/Layout Tool.html` in Safari (or use Interface Builder), save the
  layout as a `.webxib` file, add it to the project's resources, and load it with
  `fn WebLoadLayout( session, @"page", @"MyLayout" )`.
- **Security basics**: every text escaped, no inline script (Content-Security-Policy), every event carries the
  session's token, the session cookie hidden from scripts.

## What's in this folder

| | |
|---|---|
| `Web Server.incl`, `Web Session.incl`, `Web Widgets.incl`, `Web Render.incl`, `Web Events.incl`, `Web Layout.incl` | the core: it knows nothing about your data model |
| `Web Binding.incl` | optional: binds forms and tables through LogicBank for FutureBasic |
| `Resources/web.js`, `Resources/web.css` | the browser's side |
| `Template/` | the app template: start here |
| `Layout Tool/` | the layout tool |
| `User Guide.txt` | the user guide |

## Status: what has been tried

- **Tried on a Mac** (FutureBasic 7, macOS 15): a page served through nginx with its clicks answered; the FastCGI
  connection to nginx; the Orders example - a customer chosen, a credit limit refused, totals following an item,
  Ship Today, the themes.
- **Tested automatically** (in the App Builder repository, on every change): the FastCGI core compiled and run behind
  a real nginx; `web.js` against the protocol in a browser (30 checks: events, updates, the lifecycle, a forged event
  refused, escaping); the layout rules and the Layout Tool.
- **Being tried for this release**: the template built from scratch; two browsers at once; a tab switch saving a form;
  a layout saved by the Layout Tool opened in Interface Builder.

## Known limitations (0.9)

- **For your own Mac or your office network.** There is no sign-in yet, and the pages are plain HTTP. Before a page
  faces the internet it needs HTTPS in nginx, a sign-in, and the hardening on the way to 1.0 below.
- **No database in the example**: the Orders example keeps its records in memory, so they start over when the app
  restarts. Your app can use SQLite (the SQL Generator, also free); an example of it comes with 1.0.
- **No live updates between visitors**: a change another visitor makes shows when the page is shown again or the
  table refreshed, not the moment it happens.
- **Not yet**: tabs, dialogs, file upload and download, charts, maps.
- **One address per app**: the app serves its page at one address, and its views are made by changing the widgets
  (`WebClear`, new widgets), not by separate addresses - so the browser's Back button and bookmarks do not reach them.
- **Mac only**: the app is a FutureBasic program; nginx and the browser can be anywhere.

## On the way to 1.0

SQLite in the example (through the SQL Generator); HTTPS and a sign-in (salted password hashes, a new session at
sign-in); hardening (security headers and rate limits in nginx, the FastCGI parser fuzzed) and a security review;
running unattended (started at boot, logs to files, a health address, a deploy script). After 1.0: more widgets,
live updates, sessions shared by several copies of an app. App Builder for FutureBasic Professional will also write
the pages for you, from your data model.

It runs on macOS (FutureBasic builds Mac programs), with nginx (free) in front. MIT License; see `LICENSE`.
Copyright (c) 2026 Imagery Business Systems, LLC.
