# App Builder for FutureBasic - release notes

## 1.1 - Lite edition (December 2026)

The web app runs on its own, and a project built in both editions keeps each.

### New since 1.0

- **Generate Web App needs nothing else to try it.** The web app answers your browser itself on
  `http://127.0.0.1:8090/`: no nginx while you develop (nginx is only for a server, for HTTPS).
- **Start.command and Stop.command** in the web app's folder: double-click Start to run the built app and open the
  browser; Stop to quit it.
- **One folder per edition.** The desktop app goes to `<project>/FBapp Lite/` (`FBapp Professional/`), the web app to
  `WebApp Lite/`, the tests to `Tests Lite/`, so a project built in both editions never overwrites one with the
  other. A folder from 1.0 (`FBapp/`) is moved to its edition's name the first time.
- **The Generate progress sheet** keeps its bar and Done button inside its margins; a long message wraps.
- **Guides for the web app**: a user's guide (`docs/WEB_APP_GUIDE.md`) and a test guide with Pass / Fail
  (`docs/WEB_APP_UAT.pdf`).

### Known limits
- macOS 15 or later; built and tested with FutureBasic 7.1.6.
- If you generated an app with 1.0, generate it again: its folder is now `FBapp Lite/`.

## 1.0 - Lite edition (December 2026)

The first numbered release. The Lite edition is free and needs no licence or registration. The version is in the
`VERSION` file; `tools/make_dmg.sh` stamps it into the app (About, Get Info) and the DMG's name
(`App-Builder-for-FutureBasic-Lite-1.0-<date>.dmg`).

What 1.0 does: point it at a SQLite database and it writes a complete FutureBasic project, a native Mac app with a list
and a form for every table, its data binding, and its business rules (LogicBank for FutureBasic). You open the project
in FutureBasic and build it.

### New since the first Lite download (December 6)

In the apps it builds:
- **An action bar on every page**: New, Delete, Refresh, Cancel Changes, Save, with a note of what happened.
- **Lists a page at a time**: First, Previous, Next, Last, "Rows 1-50 of 830", and a Max rows field. Long text wraps, and
  the row grows to fit.
- **Related records by name in lists**: an order line shows its product's name, not its key. A name typed in a grid
  cell or the Row Editor finds the record.
- **Dates, times, money and percentages** shown in the Mac's own style (`$1,234.50`, `15%`, `Jul 4, 1996`) in forms,
  lists and tiles. App Builder chooses the format from the column; the Format popup changes it.
- **Computed fields are read-only**: a field a rule computes (a sum, a formula) can't be typed over, in a form or a grid.
- **The order of fields is yours**: drag them, or use Move Up / Move Down. Forms, tiles and grids follow that order.
- **The window opens taller**, and grows to fit a page's lists.

New in App Builder:
- **Generate Web App**: the same project as a web app, with the Web Toolkit for FutureBasic. A page per table, the same
  database and the same rules, served to a browser behind nginx. *In testing.*
- **The app's tests**: Generate App also writes `<project>/Tests/`. It holds a test plan to tick through (Markdown and
  HTML), a test app that lists, adds, reads back, changes and deletes a record in every table and checks each sum and
  count rule on a copy of the database, and a suite for the Imagery Testing Harness. *In testing.*

### Known limits
- The app isn't notarized by Apple yet. The first time you open it, macOS stops it: System Settings > Privacy &
  Security > Open Anyway (once).
- macOS 15 or later; built and tested with FutureBasic 7.1.6.
- Features marked *In testing* on the site are built and being tried on more Macs; tell us what breaks.

### Professional
Professional (designed pages, API Logic Server, many users, sign-in) is not on sale yet. What it holds and where each
feature stands: `docs/PROFESSIONAL_FEATURES.md` and the site's editions page.
