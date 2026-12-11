# Web App - Generate Web App, Lite and Professional

Author, 2026-12-08: "we need to generate web application ... for both a light build and a professional build.
Obviously, the professional build is enriched by the page designer and the light edition is a simple web application
with the same capabilities as the other as a desktop."

## What the user sees

- **In App Builder:** *Generate > Generate Web App* (shift-command-G; titled *Generate Lite Web App* or *Generate
  Professional Web App* by the project's edition). A progress sheet ticks the steps; the web app is written into
  `<project>/WebApp Lite/` or `WebApp Professional/` (each edition its own folder, beside `FBapp Lite/` /
  `FBapp Professional/`: building one never overwrites the other - author, 2026-12-11). Open `<project>.fbeproj` there
  in FutureBasic and build it, then double-click **`Start.command`**: it starts the app (Professional: the API Logic
  Server first, when it does not answer and its project is on this Mac) and opens the browser on
  `http://127.0.0.1:8090/` - the app answers browsers itself, nothing else to install (author, 2026-12-11: "the Web app
  should have all the content needed built into the app, so we can run it as a developer in dev mode"; "add the start
  and stop scripts so I can just run it" - Lite too). **`Stop.command`** quits the app and stops what Start started.
  On a server nginx goes in front for HTTPS (its `nginx.conf` is in the folder), as for any Web Toolkit app
  (`docs/features/WEB_TOOLKIT_FEATURE.md`, `src/WebToolkit/README.md`).
- **In the menu bar:** the app's icon (`MenuBarIcon.png`, written once, yours to replace) and its menu, as Imagery
  LogicBank Studio's (author, 2026-12-11): the state line, Open, Stop / Start, Show Control Window, Start at Login,
  About, Quit (`Server Window.incl`, `docs/features/WEB_TOOLKIT_FEATURE.md`; UAT W-06b).
- **In the background** (author, 2026-12-11: "A generated WebApp should be able to run in the background without the
  need to keep the window opened"): the app starts with no window and no Dock icon (an accessory app,
  `AppSetActivationPolicy`; the control window made hidden, `window -_serverWindow`) - only the menu bar item. Show
  Control Window brings the window, the Dock icon and the app's menus; closing the window puts the app back in the
  background, still serving. A start that fails, or the app opened again from the Finder, shows the window.
  Start.command says so, and the Terminal window can be closed.
- **In the browser:**
  - **The frame** (author, 2026-12-11: "Do not constrain the page with, let it be full width, and make the stile of the navigation be deep blue like the Professional app and let there be a stationary page header and put logout button, user profile (float right) and theme in the header, also put a stationary footer with Imagery copyright. We need a customized logo for the page header (left)"; "also put the customization logo (default to Imagery logo) into the login screen."; "page content should be responsive as well, and resize to the constraints of the container (window)"): the whole width
    of the window. A header that stays at the top: the logo on the left (`HeaderLogo.png`, `HeaderLogoDark.png` in
    the dark theme: Project Settings' logo for both, else Imagery's), the title and tag-line; on the right the theme
    (as the system, Light, Dark, Colourful, Base) and, Professional with sign-in, the user signed in (initial and
    name) and **Sign Out**. The pages down the left in deep blue (the desktop app's `#112854`; `#071024` in dark). A
    footer that stays at the bottom: the project's copyright and "© <year> Imagery Business Systems, LLC.", centred; black in the
    light themes, the navigation's dark blue in dark (`--fb-footer-bg`; author, 2026-12-11: "can you make the footer black in
    light mode and center the copyright text"). The Sign
    In card carries the sign-in logo (`SignInLogo.png`: Project Settings' sign-in logo, else its logo, else Imagery's).
    The page follows the window: the navigation narrows (`clamp(160px, 18vw, 240px)`), a Form's three columns become
    two under 1280 px and one under 960 px, a wide List scrolls inside its card, and under 600 px the page buttons sit
    above the page. The words are Web Pages.json's `"brand"` (`tagline`, `copyright`, `imagery`: `WebGenBrand`,
    reference `web_app_reference.brand`); the images go into the page as `data:` URIs (`WebResourceImage`, the
    toolkit), since the app answers with text only.
  - **A card's title row:** the icon and title on the left; an edited grid's **Add Row** / **Delete Row** on the right,
    above the grid (`cardtitle`, `cardactions`). The page's title and each card's carry a recommended icon by the
    entity's name (`WebAppIcon`, reference `recommended_icon`: receipt, person, box, truck, tag, pin; else form or
    list), drawn by `web.css` as an SVG mask in the theme's primary colour. The navigation stays in view while a long
    page scrolls (sticky, its own height; the shell paints the blue column).
  - **Lite:** one page per table, as the desktop Lite app: a search field, the List, and the Form of the row chosen,
    with New, Save and Delete (Delete asks: click it again). The data is the project's SQLite database and the business
    rules run in the web app (LogicBank for FutureBasic): what a rule refuses is shown in the Form's message band.
  - **Professional:** the pages designed in App Builder: their parts in order, each in a card with its header (else
    "Orders Details" / "Orders List") and footer, the labels and paragraphs between them. The first part drives the page
    (a List with the search above it, or a Detail with the record navigator First / Previous / n of N / Next / Last);
    a part that follows another shows the records of the current record (children, its parent, the same record). A
    page has one set of New / Save / Delete, on its first edited Form (author, 2026-12-11: a Product and its Supplier
    "gives two (2) sets of buttons ... we only need, and only want one set of buttons"), in that card's title row on the
    right ("These should be above the section but floating right. this will also save space"); Save saves every Form of the
    page that changed, more than one in one transaction (`WebAppButtonPart`, `WebAppPageSavesAsOne`; reference
    `button_part`, `saves_as_one`); a
    new record in a part of children takes the chosen record's key (a new line of the chosen order). A part that is not
    editable shows its fields without buttons. The data is the API Logic Server's: the rules run on the server, a
    refused save shows the rule's message. When the ALS project has security on, each visitor signs in on a Sign In
    card first; the token is kept in their session, and a token that ends brings the card back.
  - Tiles are shown as a List on the web; a part linked "through" a join table shows every record of its entity.
  - **A Map part** (author, 2026-12-11: "web app, add the map with Leaflet and OpenStreetMap"): the map alone, as on the desktop,
    its List and pager hidden (author, 2026-12-11: a Map and a Supplier Detail "linked 1 to 1": the Detail shows the one
    record; a List the designer adds as a part of its own, scrolled in its own box on a map's page)
    (`WebMap`: Leaflet, OpenStreetMap's tiles), a pin per row of the List (`WebAppMapPoints`: the location found by name
    as the designer's `PagesLocationKeys`; the label the first shown field that is not a key or the location, and the
    next); a pin clicked chooses its row (`WebAppMapClicked`: the List turns to its page, the followers are read), the
    row chosen selects its pin (`WebAppShowRows`, `WebAppRowSelected`). Generate Web App keeps `"display": "map"` and
    puts `leaflet.js`, `leaflet.css` and `Leaflet LICENSE.txt` in a Professional project (its resources). An entity
    without a location: the List alone. Not yet: a Map following a List of the same entity showing all its records.
  - **The Form looks like the desktop's** (author, 2026-12-11: "needs tightening-up and not just single column form
    elements, but 2 column and 3 column as well"): 1, 2 or 3 columns as the desktop Form (Model.json `formColumns`:
    the designer's choice, else 1 up to 10 fields, 2 up to 24, then 3), the fields down the first column, then the
    next; each label beside its field, right-aligned, with a colon; numbers to the right; a read-only value as plain
    text; closer rows. Three columns become two on a narrow window, one on a phone (labels above). The navigator reads
    "Invoice 8 of 830" (the page's title). An edited grid's cells show their values plain until pointed at or typed in.
  - A Form's drop-downs of parent records (Customer ID, Employee ID) are read again when the page loads, until they
    have records: the page is built before a visitor signs in, when the server gives nothing.
  - **Every List a page at a time** (author, 2026-12-08: "We should be able to page longer lists of data within a list
    ... enable paging, exposes a field called max rows"): under it the rows shown ("Rows 1-50 of 830"; "12 rows" when
    they fit), First / Previous / Next / Last (dimmed when they do not apply) and **Max rows** (50 at first; a number and
    Return; empty or 0: every row on one page; at most 1000). A record chosen elsewhere (the search, a save) turns the
    List to its page. Kept per visitor and List for the session.
  - **Edited grids and the page's one Save** (Professional, PD-5; `docs/features/PAGE_EDITS_FEATURE.md`): a List part
    that follows another and is ticked *Editable* in the page designer (an order's lines) has its cells typed over -
    not its keys, the key it follows by, or what a rule computes; a foreign key's cell takes the parent's name ("Chai",
    found as the desktop's lookups find it: exactly, then the one that starts with it, then the one that contains it).
    **Add Row** adds a line to the record followed (its OrderID from the order; a new order not saved yet: the line
    takes its key when it is written), **Delete Row** removes the row chosen. Nothing is written until **Save**: on a
    page with an edited grid, every Save is the page's - the driver's Form (changed or new), the other edited Forms that
    changed (an extension of the driver in the driver's one operation), and every changed, new and deleted row, as one
    list of operations, saved in **one transaction with the rules**. Refused: "The changes were not saved." and the
    rule's message; every edit stays on the page. Saved: "Saved (n changes, one transaction)." and the page read again,
    so what the rules derived (an order's total) shows. The page asks before it is left with a grid changed.

## The files

| In `<project>/WebApp Lite/` (`WebApp Professional/`) | From | When |
|---|---|---|
| `<project>.fbeproj` | `Settings2.plist` (`src/Templates/Project`), `data.fbproj` generated | every time (Settings2 when missing) |
| `Model.json` | the model (as the desktop app's) | every time |
| `Web Pages.json` | the pages: one per entity (Lite) or the designed pages (Professional) | every time |
| `Pages.incl` | generated: `AppTitle`, `AppStarting` (Lite: `DataOpen`, `DeclareStudioRules`, `DeclareRules`, `LogicActivate`; Professional: `WebDataServerUse( server, security )`; then the developer's `AppOwnStarting`), `BuildPage` -> `WebAppBuild`, then `AppPageBuilt`. It says at the top it is regenerated and where the developer's code goes | every time |
| `EventHandlers.incl` (the developer's: `AppOwnStarting`, `AppPageBuilt`, `AppMenusBuild`, `AppMenu`, `AppDialog`, `SessionEnded`, each with a `CUSTOMIZE:` comment; before `Pages.incl` in the build order) | `src/Templates/Web` (App Builder's own: the toolkit's app template has the developer write `Pages.incl`) | when missing |
| `README.md` (the files, which are regenerated and which are the developer's, *Where to customize*) | generated (`WebGenReadme`) | every time |
| the Web Toolkit, `web.js`, `web.css`, `Web App Pages.incl`, the data layer | `src/Runtime` (through the workspace) | every time |
| `Web App.glbl` (`CUSTOMIZE:` the ports, your windows' tags, your globals), `Web App.main`, `Info.plist`, `nginx.conf`, `fastcgi_params`, `com.example.webapp.plist` | `src/Templates/Web` | when missing |
| (Professional) the API Logic Server stopped | the part's message band: "The API Logic Server at ... did not answer ... Start it, then reload this page." (`WebDataServerProblem`; author, 2026-12-11) | each read |
| `Info.plist`'s `CFBundleExecutable` and `CFBundleName` | the project's name (`WebGenNameInfoPlist`: FB builds `<project>.app/Contents/MacOS/<project>`; author, 2026-12-11: "Could not launch") | every time |
| `Server Window.incl` (the app's controls: the menu bar item and the control window; it serves browsers on 8090 and nginx on 9010) | `src/Templates/Web` | every time (nothing of the app's own in it) |
| `Start.command`, `Stop.command` (shell scripts, executable) | generated (`WebGenStartScript`, `WebGenStopScript`) | every time |
| `Rules.incl`, `Studio Rules.incl` (Lite) | `src/Templates/App`; the Studio's rules (Rules Bridge.incl) | when missing; Studio Rules every time |

The data layers have the same function names, so `Web Binding.incl` and `Web App Pages.incl` are the same in both:

- **Lite** - `Data SQLite`, `DataObject*`, `Data Model`, `Data Records`, `Logic Rules`, `Logic Row`, `Logic Engine`
  and `Web Data Lite.incl` (no sign-in; `WebDataSaveAll`: a page's Save, every operation through LogicBank for
  FutureBasic - the rules fire - in ONE SQLite transaction, `DataBegin` ... `LogicFinish`).
- **Professional** - `Data Model`, `ALS Client` and `Web Data Professional.incl`: `DataFetch` (GET, page by page until
  `meta.total`), `DataFetchOne` (GET by id when the filter is the key), `LogicInsert` (POST), `LogicUpdate` (PATCH with
  the S_CheckSum the record was read with), `LogicDelete`, `LogicMessage`, the sign-in; `WebDataSaveAll`: a page's
  Save to `POST /api/imagery/save-all` (one transaction in the API Logic Server, where its rules fire; each update with
  its S_CheckSum), or - a server without the endpoint - one JSON:API request at a time, the rules on each, stopping at
  the first refusal (it says how many were saved).
- Both: `Page Edits.incl` (the desktop's, unchanged) before the data layer: a grid's edits and the operations a Save
  sends.

**Who writes the data** (author, 2026-12-08: "we're using FB in the WebApp to connect the Web App to the Database (lite)
or to ApiLogicServer (professional)"; "for Lite, all transactions go through FB and fire rules. For Professional all
transactions go through ALS and fire rules"): the browser only sends what the user did (a cell's new text, a click);
the FB web app keeps the edits and writes them - Lite through LogicBank for FutureBasic, Professional through the API
Logic Server. Nothing in `web.js` knows the data.

`Web Pages.json`:

```
{ "title": "Northwind", "edition": "lite" | "professional",
  "pages": [ { "title": "Order Entry", "icon": "doc.text",
               "parts": [ { "entity": "Orders", "display": "detail" | "list" | "listDetail",
                            "attributes": [ ... ] (absent: the entity's shown fields),
                            "follows": null | { "part": 0, "how": "children" | "parent" | "same", "fks": [], "parentKeys": [] },
                            "editable": true | false, "edit": "form" | "grid" | null,
                            "header": "...", "footer": "..." } ],
               "texts": [ { "id": "t1", "style": "label" | "paragraph", "text": "...", "at": 0 } ] } ] }
```

## Decisions

- **The pages are data, not generated code.** The desktop app's pages are generated FB (`App Pages.incl`); the web
  app's are built by one runtime file from `Web Pages.json`. The page designer's model reaches the web as it is, and a
  change to how pages behave is made once, in `Web App Pages.incl`, for every app.
- **One runtime, two data layers.** Lite and Professional differ only in the data layer (author, 2026-12-05:
  "Professional ... should not have the Lite edition functionality turned off").
- **A request that waits.** A web event is answered while the browser waits (one event, one answer, on the main
  thread), so the Professional data layer waits for the API Logic Server's answer. FB's toolbox has URLSession tasks
  with a completion handler only; `WebDataSyncRequest` (C, in `Web Data Professional.incl`) is that gap: the task and
  a semaphore, 30 seconds for the request.
- **Each visitor signs in for themselves.** The token is in the visitor's session (`WebSessionData`), never shared; the
  password is never kept. S_CheckSums are kept per visitor too, so another user's save is refused, not overwritten.
- **The designed pages go all or none.** The Studio checks Pages.json as a whole (as for the desktop app); with a
  problem left, the web app gets the Lite pages and the user is told.
- **Paging pages the rows the page has read** (as the desktop's List Paging.incl): no request per page.
- **Edited cells in the toolkit, not in the app:** a table column with `"input"` (text, number, date, time,
  datetime-local, checkbox) is drawn with an input in each cell (`Web Render.incl`), and `web.js` sends the table's
  `edited` event `{ row, column, value }` when a cell changes (Return or leaving it); `WebCellEdit` reads it. Any Web
  Toolkit app can edit a table's cells; the toolkit stays free of any data model.
- **Edit modes come from the Studio** (`"edit"`: `PagePartEditMode`, an extension of the driver its Form), so the web
  app edits what the desktop app edits.
- **Rules:** Lite runs them in the web app (the Studio's from `Rules.json`, then the developer's `Rules.incl`);
  Professional's run on the server.

## Links between pages and the navigation

The author, 2026-12-11: "user can not navigate to Product from the Invoice Line. Navigation from page to Page should be
a left hand navigation, not buttons along the top. The Product page navigation should not be visible when the link is
associated with detail row item." As the desktop's PD-1 / PD-1b (`pages_reference.py` `in_navigation`, `app_links`,
`row_link_column`, `open_link`):

- `Web Pages.json`: each page's `"inNav"` (a start page, or one marked to stay; page 0 when none is) and `"links"`
  (`{fromPart, page, title, how, fks, parentKeys, column}`; `column`: the foreign key a row's button sits beside, for a
  parent link through one key). `web_app_reference.web_links`; the generator's `WebGenLinks`.
- The frame: the `app` container is a `shell` - `nav` (`sidebar`: a button `nav<i>` only for a page in the navigation,
  the theme under them) beside `main` (the pages' sections). `web.css` `.fb-shell` / `.fb-sidebar`; one column on a phone.
- A part with links: an **Open <Page>** button (`p<n>_<k>_open_<j>`) on its card for each link with no button in its
  rows (`WebAppLinkOnCard`, reference `card_links`; author, 2026-12-11: "webapp Invoice Details, has buttons: at bottom, these should be above the grid, and float right.  Title: Invoice Details needs an ICON (recommended), and title : Invoice need an icon as well (recommended).  We do not also need the Open Product button as a separate button, because it's redundant."), and the link's column in its
  table gets `"link"`: the toolkit draws a small button in each cell (`data-fb-link`), and `web.js` sends `linked`
  `{row, column}`; the row is chosen and the link followed.
- Following a link: no record (or a key without a value) says *Choose a row first: the page opens on it.*; otherwise the
  page left goes on the session's trail, the target's filter (`p<n>_linkFilter`, `WebAppLinkFilter`) is kept, and the
  target's driver reads only those records (`WebAppPageFilter`: the List's and the Detail's fetch). **Back** (`p<n>_back`)
  pops the trail and shows that page as it was left (its section shown, not read again). A left arrow ("Back" its
  tool tip, `WebSetToolTip`: "rather than the word 'Back' can we use an icon Left facing arrow?"), first in the page's
  title row, the icon and the title after it on the same line (author, 2026-12-11: "if the back button is visible, then
  it should be first and the ICON and Title come after, not above to save space on the page"). A page's button on the left
  drops the trail and that page's filter.

## How it works

- Reference: `tools/web_app_reference.py` - `web_pages` (the file the generator writes), `part_filter`,
  `new_child_values`, `widget_id`, `field_widget`, `search_rows`, `part_header` / `part_footer`, `grid_cell_input`,
  `pager` / `page_rows` (`pages_reference.list_page`), `cell_edited`, `page_save` (`pages_reference.save_operations`);
  `--test` on the Northwind fixture.
- Runtime: `src/Runtime/Web App Pages.incl` (the pages, their events), `Web Data Lite.incl`, `Web Data Professional.incl`;
  copies of the Web Toolkit's files (kept identical to `src/WebToolkit`: `tools/check_web_app.py`).
- Generator: `src/AppBuilder/Web Generator.incl` (`WebGenerate`, `WebGenPages`, `WebGenPagesSource`,
  `WebGenProjectFile`); the command: `GenerateWebApp` in `Project Actions.incl`; the menu item in `Menus.incl`.
- Widget ids: `nav`, `main`, `nav<n>`, `p<n>`, `p<n>_back`, `p<n>_search`, `p<n>_<part>_links / _open_<j>`, `p<n>_<part>_table / _form / _f<field> / _msg / _new / _save /
  _delete / _first / _previous / _next / _last / _where`, the pager `_pager / _pfirst / _pprevious / _pnext / _plast /
  _rows / _max`, an edited grid's `_rowsbar / _addrow / _delrow`, `p<n>_t<k>`; the Sign In card: `signIn`, `signInUser`,
  `signInPassword`, `signInMsg`, `signInGo`.

## Verification

- `python3 tools/web_app_reference.py --test` - the pages from the model and the designed pages, the following parts'
  records as `pages_reference.resolve_page` gives them, the ids, the fields, the search.
- `python3 tools/web_toolkit_reference.py --test` - an edited table in headless Chromium: a cell typed in and Return
  sends `edited` with its row, column and value; a check box cell 0 / 1; the table marked changed and the page asking
  before it is left; a click in a cell chooses its row once; a cell's link button sends `linked` with its row and
  column, without choosing the row.
- `python3 tools/check_web_app.py` - plays the generator's `Pages.incl` and `data.fbproj`, assembles a Lite and a
  Professional web project from the runtime and the templates (the lines edited in their grid), and runs `fblint` on
  each; checks the keys the generator writes are the reference's and the runtime reads them; the page's Save through
  `PageEditsOperations` to `WebDataSaveAll` (Lite: LogicBank in one transaction; Professional: save-all, else one
  request at a time), the pager and the grid's events wired.
- `check_web_app.py` also plays `Start.command` and `Stop.command`: valid bash, shellcheck clean, then run here with
  stand-ins (a built app that serves port 8090, an ALS project whose server Start starts from the model file's
  folder, `open` and `osascript`): nothing built -> "build it first"; the server started, then the app, the browser on
  8090; again -> "already running"; a newer build -> the old app stopped and the new started, with a note when the build
  is older than the last generation (its `Web Pages.json` differs); Stop -> the app and the server Start started both gone; Lite -> no server.
- `python3 tools/check_http_core.py` - the app's own HTTP server (Web Server.incl's HTTP core).
- On a Mac (not possible here): Generate Lite Web App on Northwind, build `WebApp Lite/Northwind.fbeproj`, double-click
  Start.command, see the site on 8090; Stop.command; nginx with the folder's `nginx.conf`; then a Professional project against a running API Logic Server, with
  security on and off. Test scenarios S-45, S-46 and S-47 (`docs/TEST_SCENARIOS.md`).

## Not yet

- Still unlike the desktop app (the author's two screenshots, 2026-12-11; backlog): an amount or percentage being
  typed shows the stored number ("148.33", not "$32.38"); the lookup's (i) record popover; the sidebar of pages and
  the window's toolbar (Search, New, Save, Delete, Refresh, Cancel Changes) - the web has the Form's buttons under it;
  the navigator's icon buttons at the foot; + / - under the grid
  and the pager on one line; numeric column titles to the right.
- Cascade deletes, the looks of headers and texts, the record popover, Auto
  Complete, record tiles, a grid's row opened on its own (the desktop's Row Editor): the desktop app has them; the web
  app has the List (paged; foreign keys shown by the parent's name), the Form (drop-downs for lookups), edited grids
  with the page's one Save, and the Delete that asks twice.
- As on the desktop: choosing another record (or a search) reads the grid again - its changes not saved are left
  behind; a row is added only to a grid of another part's children.
