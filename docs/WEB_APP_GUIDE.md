# The Web App - a User's Guide

App Builder for FutureBasic: generating, starting and using the web app, Lite and Professional

<!--
  Screenshots: every picture is a file in docs/images/web/. Until a real one is taken, a grey placeholder with its
  name stands there (python3 tools/make_screenshot_placeholders.py writes the missing ones and never touches a real
  one). To add a screenshot, save it over the placeholder with the same name (PNG, a Retina capture is fine).
  Keep this guide true when the web app changes (CLAUDE.md, Workflow); the testers' guide is docs/WEB_APP_UAT.md.
-->

## Contents

1. [What the web app is](#1-what-the-web-app-is)
2. [What you need](#2-what-you-need)
3. [Generate the web app](#3-generate-the-web-app)
4. [Build it and start it](#4-build-it-and-start-it)
5. [Find your way around](#5-find-your-way-around)
6. [Lists, a page at a time](#6-lists-a-page-at-a-time)
7. [Records: add, change, delete (Lite)](#7-records-add-change-delete-lite)
8. [Professional: sign in, designed pages, edited grids](#8-professional-sign-in-designed-pages-edited-grids)
9. [Stop it](#9-stop-it)
10. [Put it on a server](#10-put-it-on-a-server)
11. [Troubleshooting](#11-troubleshooting)
12. [What is not there yet](#12-what-is-not-there-yet)

## 1. What the web app is

App Builder makes a Mac app from your model. *Generate Web App* makes the same app for the browser: the same tables,
the same rules, written in FutureBasic with the Web Toolkit for FutureBasic. The web app is an ordinary Mac program;
while it runs it answers browsers itself, so anyone on your Mac (and, behind nginx, anyone on the web) can use it.

How the Professional web app fits together (the browser, the FutureBasic web app, API Logic Server, the database):
[the diagram](design/Web%20App%20Professional.svg) (drawn by `tools/make_web_app_svg.py`).

| | Lite | Professional |
|---|---|---|
| Pages | one per table: search, the List, the Form | the pages you designed in App Builder |
| Data | the project's SQLite database | the API Logic Server |
| Business rules | run in the web app (LogicBank for FutureBasic) | run on the API Logic Server |
| Sign in | none | when the API Logic Server's security is on |
| Edited grids, one Save for the page | - | yes |

Lite and Professional are generated into folders of their own (`WebApp Lite/`, `WebApp Professional/`), so making one
never overwrites the other.

## 2. What you need

- A Mac with macOS 15 or later, FutureBasic 7, and App Builder for FutureBasic.
- A project in App Builder (a SQLite database for Lite, an API Logic Server project for Professional).
- Professional only: a Professional licence, and the API Logic Server project. If it is on this Mac, Start starts its
  server for you; otherwise start it yourself first.
- Nothing else: no web server, no nginx, no Python for the web app itself.

## 3. Generate the web app

1. Open your project in App Builder.
2. Choose *Generate > Generate Web App* (⇧⌘G). The menu says *Generate Lite Web App* or *Generate Professional Web App*,
   after the project's edition.

![The Generate menu with Generate Lite Web App](images/web/01-generate-menu.png)

3. A sheet ticks the steps as they are done; **Done** closes it.

![The Generate Web App progress sheet, every step ticked](images/web/02-generate-progress.png)

The web app is in your project's folder in the workspace (*Project > Show in Finder*):

```
<project>/
  FBapp Lite/            the desktop app (Lite)
  WebApp Lite/           the web app (Lite)
    <project>.fbeproj    open this in FutureBasic
    Start.command        double-click to run it
    Stop.command         double-click to stop it
    Pages.incl, Web Pages.json, Model.json, ...
  WebApp Professional/   the web app (Professional), the same files
```

![The WebApp Lite folder in Finder: the project, Start.command and Stop.command](images/web/03-webapp-folder.png)

Generate again whenever the model, the rules or the pages change: the files App Builder owns are written again, the
ones that are yours (`Web App.glbl`, `Web App.main`, `nginx.conf`, Lite's `Rules.incl`) are kept.

## 4. Build it and start it

1. Double-click `<project>.fbeproj` in the folder; FutureBasic opens it. Build it (⌘B). You do this once, and again after
   each generation.

![The web app's project in FutureBasic, built](images/web/04-fb-build.png)

2. Double-click **`Start.command`**. A Terminal window says what it does:
   - Professional: *The API Logic Server answers: http://...* - or, when it does not answer and its project is on this
     Mac, *Starting the API Logic Server in ... (its log: ALS Server.log)*.
   - *Starting .../\<project\>.app*, then *Opening http://127.0.0.1:8090/*.
   - Run it again while the app runs: *The web app is already running.*, and the browser opens.
   - After you generate and build again, Start stops the app still running from the older build (*Stopping ...*) and
     starts the new one, so the browser shows what you generated last. When the app was built before the last Generate
     Web App, Start says *build it again in FutureBasic (Command-B)*. Another web app on port 8090 (the Lite one beside
     a Professional one, say): Start asks you to run its Stop.command first.

![Terminal: Start.command starting the app and opening the browser](images/web/05-start-terminal.png)

3. The app runs in the background: no window and no Dock icon, only its icon in the menu bar (below). You can close the
   Terminal window. **Show Control Window** in that menu brings the app's small window (and its Dock icon while the
   window is open); close it and the app goes on serving in the background. The window shows what it serves: *Serving http://127.0.0.1:8090/ - and nginx on 127.0.0.1:9010*, the
   requests answered and the sessions open. **Open in Browser** opens the site again; **Stop** stops answering (and
   **Start** answers again); **Log to NSLog** writes what happens to FutureBasic's log window (for a problem).

   The app puts its icon in the menu bar, at the top right of the screen (Imagery's **ib** until you put your own
   `MenuBarIcon.png` in the project folder). Click it for its menu:

   | Item | What it does |
   |---|---|
   | *Northwind is running (web 8090, nginx 9010)* | where it answers (greyed: it is a line to read); *is stopped* after Stop |
   | **Open Northwind** | the site in your browser |
   | **Stop Northwind** / **Start Northwind** | stop answering browsers (the app, its menu and the visitors' sessions stay), or answer again |
   | **Show Control Window** | the app's window, in front (closing the window never stops the app) |
   | **Start at Login** | the app opens when you log in (ticked when on); macOS may ask you to allow it in System Settings > General > Login Items |
   | **About Northwind** | the app's About window |
   | **Quit Northwind** | quits the app (as Stop.command does) |

![The web app's window: Serving http://127.0.0.1:8090/](images/web/06-server-window.png)

4. Your browser opens on **http://127.0.0.1:8090/**. Any browser on this Mac can open that address.

> macOS may ask before it runs a downloaded `.command` file the first time: Control-click it, choose Open, then Open.

**Your own code.** In FutureBasic, search the project for **`CUSTOMIZE:`**: every place meant for your own code is
marked, in the files that are yours - written once, never overwritten by Generate Web App:

| To change | Where |
|---|---|
| the app's start (settings, a timer, another database) | `EventHandlers.incl`: `AppOwnStarting` |
| the page: your own buttons, texts and fields, and what they do | `EventHandlers.incl`: `AppPageBuilt` (each page is a section `p0`, `p1` ...; the navigation is `nav`) |
| the server app's menus and windows; a visitor's session ending | `EventHandlers.incl`: `AppMenusBuild`, `AppMenu`, `AppDialog`, `SessionEnded` |
| the business rules | Lite: `Rules.incl` (`DeclareRules`); Professional: the API Logic Server's logic; both: App Builder's Rules page |
| the ports, your globals, logging | `Web App.glbl` |
| the pages, their parts, fields and links | App Builder, then Generate Web App |

Everything else - `Pages.incl`, `Web Pages.json`, the runtime - is written again each time, and says so at its top.
`README.md` in the folder lists every file.

## 5. Find your way around

![The Lite web app: the title, page buttons, theme, search, List and Form](images/web/07-lite-page.png)

The app fills the whole window and follows it as it changes size: the navigation narrows, a Form's three columns
become two and then one, a wide List scrolls inside its card, and on a phone the page buttons move above the page.

- **The header, at the top** (it stays there while the page scrolls): on the left the logo (the one chosen in App
  Builder's Project Settings, else Imagery's; a white one in the dark theme), the app's title and its tag-line; on the
  right the **Theme** (*As the system*, *Light*, *Dark*, *Colourful*, *Base* - the page follows at once) and,
  Professional with sign-in, the user signed in (their initial in a circle and their name) and **Sign Out**.
- **Down the left, in deep blue** (as the desktop app's): a button for each page (Lite: each table; Professional: the
  pages you start from - a page that another page opens, such as Product from an order's line, has no button of its
  own: you reach it through its link). The page shown is marked.
- **Titles with icons:** the page's title and each card's title carry an icon chosen from the entity's name (an invoice
  or order a receipt, a customer or employee a person, a product a box, a supplier or shipper a truck, a category a tag,
  a region a pin; otherwise a form for a Detail, a list for a List), in the theme's colour.
- **The footer, at the bottom** (always in view; black, or dark blue in the dark theme): your copyright (Project Settings) and Imagery's, centred.

![The same page in the Dark theme](images/web/08-themes.png)

- **Search**, above a List: type part of a name or a number and press Return; the rows that match are shown and the
  first is chosen.
- **The List:** click a row to choose it; its record fills the Form. A foreign key shows the parent's name (an order's
  customer by name, not by key).

## 6. Lists, a page at a time

Under every List:

![The pager: Rows 1-50 of 830, First, Previous, Next, Last and Max rows](images/web/09-pager.png)

- *Rows 1-50 of 830* - the rows shown, and how many there are (*12 rows* when they all fit).
- **First**, **Previous**, **Next**, **Last** turn the pages; a button that does not apply is dimmed.
- **Max rows** - how many rows a page holds (50 at first). Type a number and press Return. Empty or 0: every row on one
  page. At most 1000.
- A record chosen another way (a search, a save) turns the List to its page.
- A note (Notes, Comments, Memo: long text) shows as a small note symbol, not its text. Click it: the row is chosen
  and the note shows beside the symbol, with **Done** (Escape or a click elsewhere closes it too). In an edited grid
  the overlay is a text box: Done keeps the change, which Save writes with the page.

## 7. Records: add, change, delete (Lite)

The Form shows the record chosen in the List.

- **New** - an empty Form; fill it and **Save**: *Added.*, and the new row is in the List.
- **Save** - writes the Form (*Saved.*). The business rules run first: what a rule computes (a total, a balance) is shown, and
  what a rule refuses is not saved - its message is shown in the band under the Form.

![A rule refusing a save: its message under the Form](images/web/10-rule-message.png)

- **Delete** - asks first: the button reads *Delete - Sure?* and the band *Click Delete again to delete this record.*
  Click it again to delete; anything else leaves the record. A rule can refuse a delete too (a customer with orders).

![Delete asking: Delete - Sure?](images/web/11-delete-sure.png)

Professional pages have the same buttons in each card that can be edited.

## 8. Professional: sign in, designed pages, edited grids

**Signing in.** When the API Logic Server's security is on, the Sign In card comes first. Type your user name and
password (the API Logic Server's users) and **Sign In**. *The user name or password is not right.* asks again. Each
visitor signs in for themselves; when the sign-in ends, *Your sign-in has ended: please sign in again.*

![The Sign In card](images/web/12-sign-in.png)

**Designed pages.** A page shows the parts you designed, in order, each in a card with its header and footer, and
your labels and paragraphs between them.

- The first part drives the page: a List with the search above it, or a Detail with the record navigator (First /
  Previous / *n of N* / Next / Last).
- A part that follows another shows the records of the record chosen there: an order's lines, its customer.
- A new record in a part of children belongs to the record chosen (a new line of the chosen order).

**Links between pages.** A page you marked *Opened from* another page is opened from it, as in the desktop app:

- A small button beside a row's linked column (the product of an order's line) opens that page on the row's record.
- **Open <Page>** on the part's card only where the rows have no such button (a link to the children's page, such as a
  customer's orders): it opens the page for the row chosen; with none chosen: *Choose a row first: the page opens on it.*
- **Back**, at the top of the page opened, returns to the page you came from, as you left it (not read again).
- A page button down the left starts afresh: all the page's records, and no Back.

![A designed page: Order Entry, the order's Detail with its navigator and its lines below](images/web/13-pro-page.png)

**Maps.** A part shown as *Map* (an entity with a latitude and a longitude: Supplier, Customer) is a map, as in the
desktop app: a pin for every record (a record without a location has none). Its records are chosen on the map, and the
parts that follow it show the record chosen - a Supplier Detail under it shows one supplier. Want a List as well? Add
one to the page in App Builder; on a page with a map, a List scrolls in its own box, so the map stays on screen.

Every List shows about eight rows and scrolls inside its own box when it has more, its column headings kept at the top,
so the record's details under it stay in the window.

- Point at a pin: its name, and the next field under it. Click it: that record is chosen, and the parts that follow
  show it.
- The record chosen is its pin drawn larger, in the theme's colour for the chosen one; the map moves to it when it is
  out of view.
- Drag to move the map, the + and - buttons to zoom (the mouse wheel scrolls the page, not the map).
- The map is OpenStreetMap's (its credit at the bottom right); the browser needs the Internet to show it. The pins
  and the List work without it.

![A Map part: the suppliers as pins above their List](images/web/17-map.png)

**Edited grids and the page's one Save.** A part ticked *Editable* that lists another part's rows (an order's lines)
is edited in its grid:

- Type over a cell and press Return (or leave it). Keys and what a rule computes are not cells you can type in.
- A foreign key's cell takes the parent's name: type the first letters of a product - one match takes it; several:
  *type more of the name*; none: *No Products matches ...*.
- **Add Row** adds a line to the record chosen; **Delete Row** removes the line chosen. Both are on the right of the
  card's title row, above the grid.
- The band says *Changed - not saved yet: Save saves the page.* Leaving the page now asks first.

![An edited grid: a quantity changed, a new row, the band saying not saved yet](images/web/14-grid-edit.png)

- **Save** saves the whole page - the order and every line changed, added or deleted - in **one transaction**,
  through the server's rules: *Saved (3 changes, one transaction).* The page is read again, so what the rules derived
  (the order's total) shows.

![Saved (3 changes, one transaction), the order's total changed](images/web/15-saved.png)

- A rule that refuses: *The changes were not saved.* and the rule's message. Nothing is written; your edits stay on the
  page, so you can fix them and Save again.

![The changes were not saved, with the rule's message](images/web/16-refused.png)

## 9. Stop it

Double-click **`Stop.command`**: it quits the web app and stops the API Logic Server if Start started it (a server you
started yourself is left running), then says *Stopped.* Quitting the app (⌘Q in its window, or **Quit** in its menu
bar menu) stops it too. **Stop** in the menu bar menu (or the window) only stops it answering: the app stays, and
**Start** answers again.

![Terminal: Stop.command, Stopped.](images/web/17-stop-terminal.png)

## 10. Put it on a server

On a server the web app runs the same way, with nginx in front for HTTPS and a public address. The folder's
`nginx.conf` passes requests to the app on `127.0.0.1:9010`; `com.example.webapp.plist` starts the app at login with
launchd. The Web Toolkit's README (`src/WebToolkit/README.md`) has the steps.

## 11. Troubleshooting

| You see | Do |
|---|---|
| *The web app is not built yet: open ....fbeproj in FutureBasic, build it (Command-B), then run Start again.* | Build the project in the folder, then Start. |
| *The API Logic Server does not answer at ...* | Start the server in its project (`python api_logic_server_run.py`), then Start. |
| *The API Logic Server did not answer within a minute - see ALS Server.log.* | Read `ALS Server.log` in the folder. |
| *The web app did not answer on http://127.0.0.1:8090/* | Look at the app's window; turn on Log to NSLog and try again. |
| The window says *port 8090 is in use* | Another program uses 8090 (an older copy of the app?). Stop it, or use the nginx address the window gives. |
| *This app has no pages: generate it again in App Builder.* | Generate Web App again, then build. |
| *Choose the record these rows belong to first.* | Choose a record in the part the grid follows, then Add Row. |
| *The server did not answer in time.* | The API Logic Server is slow or stopped: check it, then try again. |

## 12. What is not there yet

The desktop app has some things the web app does not yet: the record popover, Auto Complete, tiles (Lists are shown instead), a Map following a List of the same entity with all the List's records (it shows the record chosen), a grid's row in a window of its own, cascade deletes. The
list is kept in `docs/features/WEB_APP_FEATURE.md`, *Not yet*.
