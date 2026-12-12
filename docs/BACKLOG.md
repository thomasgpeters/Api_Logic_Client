# Backlog

Open items and ideas, grouped by area, with a proposed order at the top. The phase plan is in
`ROADMAP.md`; what was done and learned is in `DEVELOPMENT_LOG.md`; each feature's page is in
`features/`. Reviewed in full on 2026-11-29 (author: "make sure anything that's been completed is taken care of ...
any new items ... make sure the backlog has a status: planning, doing, complete").

**Status of every item:**

| Status | Means |
|---|---|
| **Complete** | done: built and tried on the author's Mac, or (for designs, decisions, documents and tools that run here) finished |
| **Doing** | in progress: being built, or built here and waiting for the author's Mac (the Start here test cases, `TEST_SCENARIOS.md` area S, say how to try it) |
| **Planning** | designed or agreed, not started; or waiting on the author's decision |

## Priority list (2026-12-05 - the author decides; work through it one by one)

Each item's detail is further down in this file (or the document named). IDs stay with an item when the order changes.

| # | ID | Item | In short |
|---|---|---|---|
| 1 | T-01 | Test on the Mac | Merge, `tools/update.sh`, the Start here cases S-01 to S-33 (S-26: pages, the canvas; S-29 to S-32: editions, the Professional app, sign-in; S-33: responsive window design) |
| 2 | T-02 | Form layout popup bug | It "pops back to automatic"; needs its log lines |
| 3 | P1 | ~~New Lite / New Professional Project~~ (built, Mac test S-29) | Edition chosen at creation; menus, views and Generate follow the project |
| 4 | P3+P4 | ~~Professional data layer~~ (built, Mac test S-31) | Read an existing ALS project; the app does everything through the API |
| 5 | P2 | ~~Professional keeps Lite~~ (built with P3+P4) | Only Professional features added, under a valid licence |
| 6 | P5 | ~~Server URL in the app's Settings~~ (built, Mac test S-30) | The ALS base URL, changeable without regenerating |
| 7 | P6 | ~~Security and sign-in~~ (built, Mac test S-32) | Detect ALS security; login, token on every call, 401 signs in again; branded window, password in the Keychain |
| 8 | PD-1 | Page designer, phase 4 | Started 2026-12-06: the navigation bar lists only the pages, parts stacked, the followers filled (S-34). Next: Go to / Back between pages, through links, Save on the part with the focus. Author, 2026-12-10 (Invoice -> OrderDetail -> Product page, opened from OrderDetail.ProductId): "It does not have a link available to make the navigation" - a row of the part the page is opened from gets an Open <Page> action (a button on the part's card and the row's right-click), the page shows that record, with Back; a page opened from another leaves the navigation bar unless marked to stay (the design's default). **Built 2026-12-10** (S-48): the Open <Page> button on the source part's card (parent, children, same links), the page on that row's record, Back (a trail of pages), the nav bar with start pages and pages ticked *Also in the app's navigation bar*. **PD-1b, 2026-12-11** (author: "the product page should link from the invoice row, a small button next to the product name ... the back button on the transition page is missing, and when going back, the system should not re-query the API"): a small arrow button in each row right after the link's key column (parent links through one key); Back enabled and in front of the bar; Back shows the page from the records already read and chooses the row again. Still open: the row's right-click item, through (join table) links, the links in the web app, Save on a part other than the first. |
| 9 | PD-2 | Canvas follow-ups | Parts' order follows the cards; page links drawn on All Pages; stale part XIBs removed; the pages reordered by dragging them in the list (dropped with the Objective-C, 2026-12-06) |
| 10 | PD-3 | Filtering on pages | Fixed filters on parts and links; the user's filter at run time |
| 11 | T-03 | Objective-C to FB toolbox | Port the Studio's `BeginCFunction` blocks (the Pages view done, 2026-12-06; the others next) |
| 12 | G-1 | Git for generated apps | Git on / off, server URL in Settings, a repository per app (GitHub or Git Server) |
| 13 | D-1 | User guide as a book | Markdown -> PDF, one book for Lite, one for Professional |
| 14 | PDF-1 | PDF Designer with the Page Designer | ECM headless, the FB client, Save as PDF Template |
| 15 | R-1 | Lite release | Payments, signed licences, the production key, DMG, FB list post |
| 16 | M-1 | Marketing: Lite as the seed | What Lite gives, what Professional adds, the upgrade path |
| 17 | UI-1 | Modern look controls | Toggle, combo box, date display, calendar and colour pickers; then the Map view |
| 18 | UI-2 | Responsive window design | The rest of the Studio's pages, then the generated apps (a page XIB per page, a split view) |

## From Imagery LogicBank Studio's ALS client (C++, reviewed 2026-12-05)

The author asked for a review of how the C++ Studio connects to API Logic Server. It does not generate apps: it is
a rules tool whose hand-written Wt screens run over its own ALS, and it reads a customer's ALS project from its
folder (`src/Project.cpp`, `src/ModelPy.cpp`). What it learned against live servers, for the Professional data layer
(`DataObject_JSONAPI.incl`, `ALS Client.incl`) and the ALS project screen:

- [ ] **A client key on every POST** - ALS on PostgreSQL fails a create with a UUID/text key unless the client sends
  one (as `data.id` and `attributes.id`); ALS ignores it on auto-number tables, so read the id back from the answer
  (Studio: `withClientKey`, `src/JsonApi.cpp`; `src/TestRunner.cpp`). `GenerateJSONAPIInsert` sends none.
- [ ] **Empty text and dates go as JSON null, never ""** (Studio: `src/JsonApi.cpp`).
- [ ] **`filter[x]=null` is the text "null" to SAFRS** - an "is NULL" filter must be refused or done on the client
  (Studio filters unread notifications on the client).
- [ ] **Errors for the user** - `errors[0].detail`, else `title`; an answer carrying SQL or a Python traceback
  replaced by a plain sentence; 401 after sign-in: "Your session has expired. Sign in again." (no refresh token in
  stock ALS) (Studio: `src/ApiClient.cpp`).
- [ ] **Is it an ALS project?** - Studio's test: `api_logic_server_run.py` plus at least three of `database/models.py`,
  `logic/declare_logic.py`, `config/default.env`, `api/expose_api_models.py`; the version from
  `api_logic_server__version`. Compare with `ALS Project.incl` and say which the user sees.
- [ ] **`docs/db.dbml` as a model source** - Studio reads it after `models.py`, before `app_model.yaml`
  (`src/ModelDbml.cpp`); `ALS Model.incl` does not.

## After delivery (`docs/USER_GUIDE.md` 12.1, 2026-12-05)

- [ ] **Delivered databases upgraded** - a new version of an app finds the user's copy of the database (Application
  Support, or the folder chosen in its Settings) on the old schema: the runtime makes the copy once and never changes
  it. Proposed: a schema version in `Model.json`; at open, `Data Model.incl` compares it with the database's
  (`PRAGMA user_version`) and adds the columns new in the model (`ALTER TABLE ... ADD COLUMN`, as the data rules
  say), a backup made first; removed and renamed columns left to the developer. Reference and test in Python first.
- [ ] **Git for generated apps: GitHub or the developer's own git server** (author, 2026-12-05: "I'm using a local
  git server on my Mac, which allows me to create repositories and execute all of the standard git operations ...
  each generated app has its own repository. All of that should work whether it's GitHub or a local generic git
  server.")
  - **App Builder → Settings…, a Git group:** *Use Git* (on / off); the **server's base URL** - GitHub
    (`https://github.com/<account>`) or a generic server (`http://localhost:3000/<user>`, `ssh://git@host/<user>`,
    any URL git accepts); the credential, if one is needed, in the Keychain (never in a file, never shown again).
  - **Each project its own repository:** a *Repository* name in Project Settings, saved in `Project.json`, defaulted
    from the project's name; the remote is base URL + `/` + name (+ `.git`).
  - **On Generate App,** with Git on: `git init` in `FBapp/` the first time (with a `.gitignore` for build output),
    the remote added, a commit of what was generated ("Generated by App Builder: <what changed>"), and a push. The
    developer's own commits sit between, so a regeneration is a reviewable diff and a hand edit to a generated file
    is never lost.
  - **Creating the repository:** GitHub through its REST API with the token; a generic server through its own API
    the author's is the Mac App Store app **Git Server** (2026-12-05; not Gitea): repositories and users made in
    its own window, git over HTTP with basic authentication (a Git Server user and password, kept in the Keychain).
    No API for creating a repository is known, so with it the developer creates the project's repository once in
    Git Server and App Builder only pushes (check on the Mac whether it offers more); other servers the same. Every other operation is plain
    `git` (`/usr/bin/git`, NSTask), the same for both.
  - Design first in `Generator App Design.md` (Git), FB only (no Python); a failed push never fails Generate App -
    the sheet says so. Until it is built the user guide (12.1) tells the developer to keep `FBapp/` under git.

## PDF Designer (`docs/design/PDF Designer Design.md`)

Decided 2026-11-29 (author): Imagery ECM renders (its engine is not shared), ECM drops Wt and becomes headless, and the
designer moves to the clients: Imagery MyDocuments Professional (Wt) and an FB module App Builder Professional builds
into generated apps. Every template carries its data format. Included in Professional (a reason to upgrade from Lite);
also sold on its own by the year, with a user guide, for developers' own apps.
- [x] **Complete** - The design: the route, ECM without Wt (feasible), the data format, the gallery, Save as PDF
      Template, licensing and the offer (2026-11-29).
- [ ] **Planning** - The author's answers: the name; MyDocuments Professional (a new edition, or the free app for ECM
      customers); ECM hosted by Imagery for subscribers with no server.
- [ ] **Planning** - **Imagery ECM** (its repository; plan in its `tasks/TODO.md` first): the 7 endpoints onto a small
      embedded HTTP server, the Wt console removed, an admin CLI, ALS's admin app for the tables; `data` and `columns`
      in the spec; the gallery's ten templates.
- [ ] **Planning** - `ECM Client.incl` (render, templates, versions, publish, documents, content, previews; token in the
      Keychain) and `tools/ecm_client_reference.py` against a running ECM.
- [ ] **Planning** - `PDF Data.incl`: `PDFDataNew` / `PDFDataSet` / `PDFDataAddRow` / `PDFDataCheck`; Export Data Code.
- [ ] **Planning** - A sample app printing the invoice through ECM, and the module's user guide (for developers
      embedding it in their own apps: install, connect, design, fill, print, every call with an example).
- [ ] **Planning** - `PDF Designer.incl`: canvas (FB view subclass), palette, inspector, data panel, Preview (ECM's PDF),
      check, save a version, publish, undo, grid.
- [ ] **Planning** - App Builder: Project > Reports, the ECM connection in project settings, `<Entity> Report.incl`, the
      Print button, licence bit 10 (`Licence.incl`, License Server product `pdf_designer_fb`).
- [ ] **Planning** - **Save as PDF Template** from the Pages view (author, 2026-11-29): a page -> a PDF shell (branding,
      the driver's fields, the parent's block, child rows as columns, totals, page numbers, single / multi-page), opened
      in the PDF Designer. First `tools/pdf_from_page_reference.py`, checked through ECM's `ecm_render_cli` on
      Northwind's Order Entry; then `PDF From Page.incl` and the sheet; then Update from Page and the Print button.
- [ ] **Planning** - **Print and Export on every page** (Professional, desktop first; author, 2026-12-10: "each page in a
      professional app ... should have a print button and that page print should print a PDF"; "the up arrow typical export
      button ... Save as PDF, save to desk[top] as PDF, save as attachment, send by email, send by SMS"): a Print button
      (the page as a PDF, the print panel) and a Share button (NSSharingServicePicker: Save as PDF, Mail with the PDF
      attached, Messages); the PDF from the page's template (above) or, until one exists, the page itself. First study the
      techniques in Imagery ECM (banded templates, `/render`), Journeyman's `PdfGenerator` and MyDocuments' template builder.
      Questions for the author: a page's PDF before its template is designed - the page as drawn, or a generated shell?
      SMS - Messages on the Mac, or a phone number and a text service?
- [ ] **Planning** - ECM spec additions (ECM's repository): `max_pages` and `{{#more:list}}`, `source`, `data`; groups
      later.
- [ ] **Planning** - **One template, three products** (author, 2026-12-03: templates identical in App Builder, MyDocuments
      and ECM): a conformance set in ECM's repository - its sample templates and data, and templates that must be
      refused - that ECM's parser, App Builder's FB check (with `tools/` reference) and MyDocuments' check each pass;
      ECM's specification the only contract (`PDF Designer Design.md`, decision 6).
- [ ] **Planning** - App Builder's document template library (author, 2026-12-03): `workspace/Document Templates/`,
      selected per project (`Project.json`), copied into the generated app's Application Support folder at Generate App
      (and its resources, installed on first launch); Import from / Export to ECM.
- [ ] **Planning** - The author's answers: how an app renders a template it keeps (proposed: ECM's `/render` takes the
      template in the request, an additive `spec`); whether Lite apps print.
- [ ] **Planning** - **Imagery MyDocuments Professional** (its repository): the template designer and document browser
      in Wt.
- [ ] **Planning** - Later: overlay templates and Acrobat form binding in both designers.

## Documentation

- [ ] **Planning** - **The user guide as a book** (author, 2026-11-29: "a technical document / users guide that describes
      the features ... a book ... professional edition, lite edition"): Markdown source, PDF delivered (`tools/make_user_guide.py`
      as the test guide is built), the same text on the site. One source, two books: Lite (without the Professional
      chapters, ending with what Professional adds) and Professional. Parts: Getting started; Designing an app;
      Business rules; The generated app; Professional; Reference. From `USER_GUIDE.md`, rewritten for customers, with
      screenshots once the Mac tests pass. Waiting for the author's go on the outline.
- [x] **Complete** - The test scenario guide, `TEST_SCENARIOS.pdf`, with area S, *Start here*: 28 test cases in order,
      the Telecom rules with exact results (2026-11-29).
- [ ] **Planning** - A commits report: `tools/make_commits_report.py` (commits by pull request, with times and purposes,
      as a PDF) - the first one made for 2026-11-26 to 29 in Api_Logic_Client; across all the author's repositories
      (the License Server, the site, imagery-business-systems, Test_Xib_View, Studio) when wanted.
- [ ] **Planning** - `DOC_ONE_PAGER.html` / `.pdf`: bring them in step with `DOC_ONE_PAGER.md` (editions, grid or tiles,
      App Builder naming), or build them from the Markdown with a tool.
      2026-12-10: the HTML's two overclaims fixed (rules imported; declare_logic.py both ways); the PDF still has them -
      print it again from the HTML on the Mac (Safari, two pages; a headless print here made six).
- [x] **Complete** - The brief for Brian and Bernie, "FutureBASIC for Everyone" (6 pages, `docs/brief/`, on the site
      unlinked) (2026-11-29).
- [x] **Complete** - `docs/LESSONS_LEARNED.md` and the hand-over checklist (2026-11-29).

## Web Toolkit for FutureBasic (`docs/features/WEB_TOOLKIT_FEATURE.md`)

- [x] **Complete** - The module: FastCGI server, sessions, widgets, rendering, events (AJAX), the page lifecycle,
      optional binding through LogicBank for FutureBasic, `web.js`, themes; the app template; the Orders example
      (2026-11-26; the Orders example ran on the author's Mac 2026-11-28).
- [ ] **Open** - **SF Symbols for the desktop apps' icons** (author, 2026-12-11: "there is a FB Sample app available
      called Symbols ... these should work for use within our Desktop and WebKit apps"): `ImageWithSystemSymbolName`,
      `ImageSymbolConfigurationWithPaletteColors` (CocoaUI `Image.incl`) for the generated desktop app's page and card icons
      and buttons (Back as `chevron.left`), and App Builder's. Not for the web app's pages: Apple's SF Symbols licence allows
      them only in apps for Apple platforms, and a browser page can be opened anywhere - the web keeps its own SVG icons
      (web.css). The Imagery Shell (iOS) may use them in its native screens. Where the categories come from: to find out
      (the SF Symbols app's metadata, or the FB sample's own list).
- [ ] **Doing** - **The generated web app runs in the background** (author, 2026-12-11: "A generated WebApp should be
      able to run in the background without the need to keep the window opened"): no window, no Dock icon at launch, the
      menu bar item only; Show Control Window brings both while open. Done here; to try on the Mac (UAT W-06b).
- [ ] **Doing** - **One set of New / Save / Delete on a web page** (author, 2026-12-11: Product and its Supplier "gives two
      (2) sets of buttons ... we only need, and only want one set of buttons"): on the first edited Form; Save saves every
      Form that changed, in one transaction. Done here; to try on the Mac.
- [ ] **Doing** - **On a Mac:** the template built and run behind nginx (the Orders example has been; the template not).
- [ ] **Doing** - **The app answers browsers itself** (author, 2026-12-11: "the Web app should have all the content
      needed built into the app, so we can run it as a developer in dev mode (self-contained)"): `HTTPServerStart` /
      `WebServeBrowsers`, http://127.0.0.1:8090/ beside FastCGI for nginx; tested here (`check_http_core.py`); to try on
      a Mac.
- [ ] **Doing** - **Start.command and Stop.command** in every generated web app, Lite and Professional (author,
      2026-12-11: "add the start and stop scripts so I can just run it"; "lite edition should also get the start cmd,
      and stop cmd"): run here with stand-ins (`check_web_app.py`); to try on a Mac (S-45 steps 2-10, S-46 steps 1, 7).
- [ ] **Doing** - **The web app's cards** (author, 2026-12-11: "webapp Invoice Details, has buttons: at bottom, these should be above the grid, and float right.  Title: Invoice Details needs an ICON (recommended), and title : Invoice need an icon as well (recommended).  We do not also need the Open Product button as a separate button, because it's redundant."): an edited grid's Add Row / Delete
      Row in the card's title row, on the right, above the grid; a recommended icon on the page's and each card's title
      (by the entity's name); no card button where the rows have one (a link to the children's page keeps it). Also:
      the navigation stays in view while the page scrolls (its buttons had scrolled away in the screenshot). Checked
      here (`check_web_app.py`, `web_app_reference.py --test`, headless Chromium); to try on the Mac (W-10, W-12).
      Not changed: the Form's New / Save / Delete stay under the Form; the desktop app keeps its Open <Page> button.
- [x] **Complete** - **A two-page PDF on the Professional web app** (author, 2026-12-11: "let's put together 2 page PDF
      available for dowload to highlight Professional WebApp features - show that these screens are share between
      multiple targets (Professional Desktop, WebApp and Lite)"): `tools/make_pro_brochure.py`, on the site's
      Professional page. To do when the screens change: newer screenshots in `docs/brochure/images/` (the Mac shot
      predates the product names in the grid).
- [ ] **Doing** - **The web app's menu bar item** (author, 2026-12-11, with a screenshot of Imagery LogicBank Studio's:
      "there is a menu added for Imagery Logic Bank Studio that shows how I want The WebApp to behave, and it should be
      added to the menu, with the favicon and enable the same types of menu options to start and stop the WebApp, and
      about window, as well as control window"): the ib icon (`MenuBarIcon.png`, yours to replace); *<App> is running
      (web 8090, nginx 9010)*, Open, Stop / Start, Show Control Window, Start at Login, About, Quit; Stop / Start in
      the control window too. Checked here (`check_web_app.py`, fblint); to try on the Mac (UAT W-06b). Not done: the
      Dock icon stays (an app with only a menu bar item, `LSUIElement`, would lose its menus - the author's call); the
      API Logic Server's port in the state line (Professional; Studio's shows "API 56..").
- [ ] **Doing** - **The web app's footer** (author, 2026-12-11: "can you make the footer black in light mode and center
      the copyright text."): black in the light themes (colourful and base too), the navigation's dark blue in dark;
      the project's copyright and Imagery's centred, wrapping centred on a phone. Also: the navigation column reaches
      the footer (no gap under it). Checked here (`check_web_app.py`); to try on the Mac (W-03 steps 1, 8).
- [ ] **Doing** - **The web app's frame** (author, 2026-12-11: "Do not constrain the page with, let it be full width,
      and make the stile of the navigation be deep blue like the Professional app and let there be a stationary page
      header and put logout button, user profile (float right) and theme in the header, also put a stationary footer
      with Imagery copyright. We need a customized logo for the page header (left)"; "also put the customization logo
      (default to Imagery logo) into the login screen."; "page content should be responsive as well, and resize to the
      constraints of the container (window)"): full width; a sticky header (logo, title, tag-line; theme, user, Sign
      Out); the navigation in deep blue; a fixed footer (the project's copyright, Imagery's); the sign-in card's logo;
      the page follows the window (navigation, Form columns, Lists, phone). Checked here (`check_web_app.py`, the CSS in
      headless Chromium at 1400, 820 and 390 px: no sideways scroll); to try on the Mac (W-03, W-08; S-46 step 9).
- [ ] **Doing** - **Start runs the newest build** (author, 2026-12-11: "the generated Professional (Web app) still
      doesn't have the link to the Product page in the Order Detail list" - the Product page opened from Invoice): the
      generator and the runtime make the link (reference and FB read through); found that Start.command said "already
      running" and kept the app from an older build serving. Now Start stops it and starts the newest build, notes when
      the build is older than the last Generate Web App (its `Web Pages.json` differs: build again), and names another
      web app holding port 8090. Checked here (`check_web_app.py`); to confirm on the Mac with the Invoice page.
- [ ] **Doing** - **One folder per edition** (author, 2026-12-11: "the lite edition should not over right the
      Professional edition app ... they should be different names"): `FBapp Lite/`, `FBapp Professional/`, `WebApp
      Lite/`, `WebApp Professional/`, `Tests Lite/`, `Tests Professional/`; an earlier `FBapp/` moved to its edition's
      folder. To try on a Mac (S-46 step 8).
- [ ] **Doing** - **The Generate sheet's margins** (author, 2026-12-11: "the button and other controls hang over to the
      right too much"): the bar and Done span the sheet inside 24-point margins, a long message wraps. To see on a Mac.
- [x] **Complete** - **The web app's user guide and UAT guide** (author, 2026-12-11: "we need a user's guide and UAT
      testing guide for users to begin testing and learning ... I can add the pics, and you just provide the
      place-holders"): `docs/WEB_APP_GUIDE.md`, `docs/WEB_APP_UAT.md` -> `.pdf`; 17 screenshots as placeholders in
      `docs/images/web/` (`tools/make_screenshot_placeholders.py`).
- [ ] **To do** - **The author's screenshots** saved over the 17 placeholders in `docs/images/web/` (same names), then
      `python3 tools/make_test_guide.py --source docs/WEB_APP_UAT.md` for the PDF.
- [ ] **To do** - **Announce the web app generator on the FB list** (author, 2026-12-11: "maybe by tomorrow, I should
      announce the web app generator and runtime ... a rich example of how [the Web Toolkit is] used"): drafted, `docs/FB List Post - Web App.txt`.
- [x] **Complete** - **The generated web app runs from the FB editor** (author, 2026-12-11: Web App Professional
      generated, Run: "Could not launch "MyNW.app""): Info.plist named the executable `WebApp`; Generate Web App now
      names it after the project every time (`check_web_app.py`). To confirm on the Mac: Generate Web App, Run.
- [x] **Complete** - **The Professional web app does not crash, with or without the API Logic Server** (author,
      2026-12-11: crash after the unstyled page; "we need to not crash, if the ALS is not running"): the request's
      answer released once (no ARC in FB); the page says the server did not answer. To confirm on the Mac: Run with ALS
      stopped (the message), then started (the records, styled).
- [x] **Complete** - **The web Form as the desktop's** (author, 2026-12-11: "not just single column form elements,
      but 2 column and 3 column as well"): 1-3 columns as the desktop Form, labels beside fields, closer rows; the
      lookups' drop-downs filled after sign-in; "Invoice 8 of 830". To confirm on the Mac: Generate Web App, Run.
- [ ] **To do** - **The web app's other differences from the desktop app** (author, 2026-12-11: "review the screen shots
      for other differences ... similar or identical look and feel as the desktop app"): amounts and percentages
      formatted while typed in ($32.38, 15%); the lookup's (i) record popover; a sidebar of pages and a toolbar (Search,
      New, Save, Delete, Refresh, Cancel Changes) as the desktop window's; the navigator's icon buttons at the foot;
      the grid's Open <Page> button on its card, + / - under it, the pager on one line at the right; numeric column
      titles to the right.
      Before sending: merge, a new Lite DMG (Start / Stop and the app's own server are not in 1.0's), the site's Lite
      page saying so.
- [x] **Complete** - **XIB files as page templates** (2026-11-26): `WebLoadLayout` (`Web Layout.incl`), the rules in
      `tools/web_layout_reference.py`; the Orders example's three `.webxib` ran on the Mac.
- [x] **Complete** - **The layout tool** (2026-11-26): `src/WebToolkit/Layout Tool/Layout Tool.html` - design, web
      preview, FB code, saving `.xib` and `.webxib`; tested in Chromium.
- [ ] **Doing** - **On a Mac:** a XIB saved by the layout tool opens in Interface Builder (FB copying `.webxib`
      unchanged: seen, the Orders example).
- [ ] **Planning** - App Builder opens the layout tool on an entity's Form (a web view; saving into the project); the
      web target writes `.webxib` from the generated Form XIBs.
- [ ] **Planning** - Layouts: tab views, split views, a stack view as a row or column; a "fill" rule for full-width
      fields.
- [x] **Complete** (not yet built on a Mac) - **Generate Web App** (2026-12-08; `docs/features/WEB_APP_FEATURE.md`):
      Lite (a page per table, SQLite and the rules in the web app) and Professional (the pages designed, the data through
      the API Logic Server, a sign-in per visitor) into `<project>/WebApp/`; the pages from `Web Pages.json` (`Web App
      Pages.incl`); tested by `tools/web_app_reference.py` and `tools/check_web_app.py`. TEST_SCENARIOS S-45, S-46.
- [x] **Complete** (not yet built on a Mac) - The web app's Lists page (Max rows; First / Previous / Next / Last; "Rows
      1-50 of 830") and edited grids with the page's one Save (2026-12-08; `docs/features/WEB_APP_FEATURE.md`): cells
      typed over (a foreign key by the parent's name), Add Row, Delete Row; Save in one transaction - Lite through
      LogicBank for FutureBasic in the web app, Professional through the API Logic Server (save-all, else one at a
      time). The Web Toolkit's tables can edit cells (`"input"` columns, the `edited` event, `WebCellEdit`).
- [ ] **Planning** - The web app, as the desktop app: the cascade delete with its count, headers' and texts' looks,
      links between pages ("opened from"), the record popover, Auto Complete, record tiles, a row opened on its own.
- [ ] **Doing** - Data through the SQL Generator (SQLite) in a web app, as in generated desktop apps: the Orders
      example on SQLite (2026-12-03: `Orders Database.incl`, `Orders Schema.sql`, the data runtime's files, Data > Start
      Over with the Sample Data; `tools/check_orders_schema.py`); not yet on a Mac (TEST_SCENARIOS H-04 steps 9-10).
- [ ] **Planning** - Server push (a long poll or WebSocket) for changes another visitor makes; for now: refresh on
      visible / shown.
- [ ] **Planning** - HTTPS without nginx (Apple's Network framework); sessions in SQLite for several app copies behind
      nginx.
- [ ] **Planning** - Widgets: tabs, a dialog, a date picker beyond the browser's, charts, a map; file upload and
      download.
- [x] **Complete** - Free (MIT), the third free module (author, 2026-11-26): its user guide, its page and downloads on
      the site, the About Imagery window in its example.
- [ ] **Doing** - **Version 0.9, a preview, for the FB list** (author, 2026-12-02: "is it at release level yet and
      what do we need to do to get it there?"). Done: the README (getting started from nothing, what has been tried,
      known limitations, the way to 1.0), the template's README (step by step, what you should see, when something goes
      wrong), the user guide (before you start, limitations), TEST_SCENARIOS H-04a (the template from scratch) and the
      added H-04 / H-05 steps. Still: the Mac pass (H-04, H-04a, H-05, H-07) and its fixes; then its page on the site
      and its place in the FB list post.
- [ ] **Planning** - The name ("Web Toolkit for FutureBasic" is a working name); its own public repository (author's
      decisions, before 0.9 is posted).
- [ ] **Planning** - **Version 1.0:** SQLite in the example (built, above); HTTPS and a sign-in; the hardening and
      the security review; running unattended (the hosting items below).
- [x] **Complete** - **Pricing decided** (author, 2026-11-26): Lite free; Professional on the company-wide tiers as
      developer seats (`docs/design/Licensing Design.md` -> Pricing); the web target is in Professional.
- [ ] **Planning** - The Licence page shows the licence's tier and seats; the License Server issues them (its L36).
- [ ] **Planning** - **Seats on the local network (Bonjour)** (author, 2026-11-26; `Licensing Design.md` -> Seats):
      copies with the same licence find each other. The newest copy past the seat count is read-only until resolved.
      Lite: one copy at a time.
- [ ] **Planning** - **Online activation per Mac:** the License Server refuses more Macs than seats, then App Builder
      works offline; "Release this Mac" frees a seat. Needs the License Server's endpoints (its L38).

## Web Toolkit - feasibility and the Orders example (author, 2026-11-26; `design/Web Toolkit Design.md`)

- [x] **Complete** - `src/MacTests/Web Server Test.fb` on a Mac: FB serves a page and takes its clicks (author,
      2026-11-28).
- [x] **Complete** - `src/MacTests/FastCGI Test.fb` behind nginx on a Mac (author, 2026-11-28; FastCGI on 9010).
- [ ] **Doing** - The Orders example behind nginx - mostly passed (author, 2026-11-28): the page, a customer chosen, a
      credit limit refused, totals and balance following an item, Ship Today, the theme menu. A save after a refused one
      crashed (fixed in bd55a86). Still to try: the fix; two browsers side by side; an item typed, then the tab switched.

## Web Toolkit - hosting: a first public app (author, 2026-11-28; `design/Web Toolkit Design.md` -> Hosting)

- [ ] **Planning** - The host Mac: a Mac mini (port forwarding or Cloudflare Tunnel) or a rented Mac; a setup checklist
      (FileVault, firewall, no automatic login, updates).
- [ ] **Planning** - **On hold (author, 2026-12-03: "I don't have access to my firewall yet").** HTTPS: a commented HTTPS server block in the template's `nginx.conf`; `certbot` and its renewal;
      HTTP to HTTPS; HSTS (the cookie's `Secure` is in place: set when nginx passes `HTTPS=on`). Also needed for the
      phone's location and camera in Safari.
- [ ] **Planning** - Unattended: a LaunchDaemon plist beside the LaunchAgent; the app runs with no window; logs to files,
      rotated; a `/health` URL.
- [ ] **Planning** - Sign-in: users with salted PBKDF2 hashes (CommonCrypto), a sign-in page, sign-out, a new session id
      at sign-in; `limit_req` on sign-in; roles later, checked on the server.
- [ ] **Planning** - Hardening: CSP, `X-Content-Type-Options`, `Referrer-Policy`, `frame-ancestors` from nginx;
      `limit_req` / `limit_conn` per address; fuzz the FastCGI parser here.
- [ ] **Planning** - A security review of the toolkit for public use, before the first public app.
- [ ] **Planning** - Data: SQLite behind the rules in a web app (`Data Records.incl`); scheduled backups and a tried
      restore.
- [ ] **Planning** - Deploying a new version: a short script (copy, `launchctl kickstart -k`) and its notes.
- [ ] **Planning** - The first public app: chosen by the author, built on all of the above.

## iOS - FutureBasic apps on the iPhone and iPad (author, 2026-11-29; `design/iOS Design.md`)

FB cannot build iOS apps (its runtime is AppKit); the model and the rules carry over, the screens are rebuilt.
- [x] **Complete** - The design, and the decision for now: the hybrid app (a native wrapper around the Web Toolkit
      app; one wrapper for iPhone and iPad, both in mobile mode) (author, 2026-11-29).
- [ ] **Planning** - Decisions (author): for route 2, Swift and SwiftUI or UIKit; which edition generates iOS apps; the
      App Store (needs the Apple Developer Program: Licensing 4c) or TestFlight first.
- Route 1, the hybrid app:
  - [x] **Complete** - Web Toolkit pages that fit a phone and an iPad (2026-11-29): safe areas, 44-point controls on
    touch screens, 16px fields, a phone's table rows as cards, one column on a phone; 20 checks in headless Chromium.
  - [x] **Complete** - The bridge's page side in web.js (`ImageryNative`), browser fall-backs, and `WebNativeButton` +
    `WebNativeText` / `Double` / `Photo` in `Web Widgets.incl` (FB, no C), tested here (2026-11-29).
  - [ ] **Doing** - The shell template (`src/iOSShell`, Swift, SwiftUI, WKWebView): written (2026-11-29), not compiled;
    built in Xcode and run on an iPhone next.
  - [ ] **Planning** - The shell keeps the sign-in in the Keychain.
  - [ ] **Doing** - The Orders example's On the phone card (Where am I?, Take a Photo, Scan a Code): built, tested in
    Chromium; on the Mac in Safari's Responsive Design Mode (TEST_SCENARIOS H-07).
  - [ ] **Planning** - The Orders example inside the shell on an iPhone and an iPad: every widget and service tried
    (H-08).
  - [ ] **Planning** - The Orders example's own pages on a phone: its forms and tables checked at an iPhone's width.
  - [ ] **Doing** - Professional: mobile-enabled web apps (author, 2026-12-10: "highly enriched web applications, mobile
    enabled business applications in a hybrid wrapper that can touch location services, camera, files"): the project's
    *Mobile enabled (storyboard)* checkbox; on a phone each designed part is a screen, pushed and popped by the parts'
    links; location, camera and files through the shell's bridge.
  - [ ] **Planning** - Professional: offline mode in the hybrid app (author, 2026-12-10: "we can put the off-line mode
    piece into the backlog"): the shell keeps the pages and the records last seen, edits are queued while there is no
    network and sent through the server's rules when it returns (a refusal shown on the record it refused); the
    question of conflicts (S_CheckSum: another user changed the record) decided with the author first.
  - [ ] **Planning** - Professional: Face ID unlocks the stored sign-in; push notifications (APNs).
  - [ ] **Planning** - App Builder writes `Shell.json` and the icon for a project; a web app manifest for *Add to Home
    Screen*.
  - [ ] **Planning** - Shipping: TestFlight first; the App Store's minimum functionality (Guideline 4.2) checked.
  - [ ] **Planning** - Decision (author): the shell template's licence (proposed: MIT, as the Web Toolkit).
- Route 2, an iOS target in App Builder (after the neutral expression language):
  - [ ] **Planning** - Generate > Generate iOS App: an Xcode project in `FBapp-iOS/`, from `Model.json`, `Design.json`,
    `Pages.json`.
  - [ ] **Planning** - Screens: an entity's List (with search), its Form, lookups as pickers, related lists as
    navigation, pages as tabs.
  - [ ] **Planning** - Professional first: the app as an API Logic Server client (JSON:API, sign-in), the rules on the
    server.
  - [ ] **Planning** - Lite: the rules as Swift from the neutral expressions, and LogicBank for FutureBasic's engine in
    Swift, held to `tools/logic_reference.py`'s scenarios.
  - [ ] **Planning** - A reference and tests here (the generated Swift checked with `swiftc -parse` where available).
- Route 3, FB's logic compiled for iOS (a question for the FB team):
  - [ ] **Planning** - The experiment on the Mac: `src/LogicBankExample`'s translated `.m` files compiled with
    `xcrun -sdk iphonesimulator clang -c -fobjc-arc`; the errors recorded.
  - [ ] **Planning** - Ask Brian and Bernie (or Raul and Ken), with that result (the brief opens the conversation).

## The Studio: projects and the Welcome page

Done: menus, toolbar, crumb trail, shortcuts; Edit menu; product name and Application Support folder; workspace,
`Project.json`, the project's database copy; Project Settings and branding; Open Project (⌘O) and Recent Projects; New
Project from SQLite; API Logic Server Project; runtime and templates in the workspace.

- [ ] **Doing** - **One New Project** (author, 2026-12-11: "is it really necessary have two menu items under create? ...
      we should just have a single create project"; "SQLlite database is naturally a lite edition project and does not
      have Page Designer feature"): *Project > New Project...* (⌘N) replaces the Create submenu; the page starts from a
      SQLite database (Lite) or, with the licence, *From an API Logic Server Project...* (Professional); Model's Open
      SQLite Database... and Open API Logic Server Metadata... removed; *Generate App* plainly named without a
      Professional licence. On the branch; S-29, A-02 on a Mac.
- [ ] **Doing** - **The menus in the User Guide** (author, 2026-12-11: "a User Documentation that describes all the menus
      and their functions"): USER_GUIDE section 16, every menu, item and key, what it does and when, the right-click
      menus, the toolbar, the keys at a glance. Keep it true when a menu changes.
- [x] **Fixed, Mac test pending** - **The web app crashed on a page with a table** (author's crash report, 2026-12-11:
      `-[__NSArrayM intValue]` in `WebCommonAttributes`): a table's column list was read as a form's column count;
      now only a container's (`Web Render.incl`, every copy; `check_web_app.py`; LESSONS 31). S-46 again on the Mac.
- [x] **Built, Mac test pending** - **The web app: links between pages and the navigation down the left** (author,
      2026-12-11: "user can not navigate to Product from the Invoice Line. Navigation from page to Page should be a left
      hand navigation, not buttons along the top. The Product page navigation should not be visible when the link is
      associated with detail row item."): page buttons down the left (start pages only); a small button beside a line's
      product and Open <Page> on the card open the page on that record; Back returns as it was left; "Save this page's
      changes first" with changes not saved. `Web Pages.json` `inNav` / `links`; the toolkit's cell link (`linked`),
      every copy. WEB_APP_UAT W-12, S-48 step 8.
- [ ] **Built, to test on a Mac** - **Links that work generically, in both Professional apps** (author, 2026-12-11:
      "We need to try everything with different scenario. Supplier, Shipper, Order and Employee"; "not just the links I
      talked about, Order, OrderDetail and Product, but generically, the links in a app should work"; "rules should apply
      to both Professional (desktop) app, and Professional (web) app"): every relationship both ways (parent, children,
      same by keys), many to many through a join table (an order's products through its lines), and a self-relationship
      (an employee's manager, their staff). `tools/pages_reference.py` / `web_app_reference.py` follow all 120 links of
      the Northwind fixture against SQL. Web: built (`Web App Pages.incl` WebAppPartRecords / WebAppThroughRecords).
      Desktop: built (`Page Links.incl` PageLinkThroughRecords, the generated AppLinkPick / AppJoinTable). Designer: self-relationships offered (`Pages Model.incl`).
- [ ] **Built, to test on a Mac** - **A many-to-many Form moves over its set; a List, Tiles or Map shows it** (author,
      2026-12-11: "if many to may target is a form, then have navigation over record set of targer entity list, if target
      is a list or tiles, or mapView, then show thos target related items in that view (list, tiles (cards) or Map."):
      `navigator` on a Detail of a set (Page Parts.incl PagePartNavigates; pages_reference part_navigates); desktop:
      Previous / "Territory 2 of 4" / Next in the card's title row (`ShellCardNavigator`, the generated AppPartNavClicked).
- [x] **Already so, now tested** - **A link only to a page that is designed** (author, 2026-12-11: "links only show when
      there is a target Entity on the page, or another Page. if that target page is not present in Page Designer, no need
      to show the link navigation, but the control (widget) should still be a dropdown or auto-complete with values
      there."): no Open button and no row button without the target page; the key stays its Dropdown / Auto-complete
      (web_app_reference: "a link only to a page made").
- [ ] **Built, to test on a Mac** - **An employee with no manager is the leader** (author, 2026-12-11: "Employee to Manager
      is an example of Self relationship. When a Person (Employee) has no manager, he is the Leader (CEO) maybe."): Open
      Manager from Fuller (ReportsTo empty) says "No Manager: its ReportsTo is empty - it is at the top (the leader)." and
      opens nothing; any other parent link with an empty key says which key is empty (pages_reference empty_key_message).
- [x] **Done** - **Where to customize, said in the generated code** (author, 2026-12-11: "make sure the designer knows where
      to customize the app with COMMENTS in the CODE once they complete the initial design."): every generated file says
      at its top whether it is regenerated (do not edit: change the design and Generate again) or the developer's (written
      once, kept: EventHandlers.incl, Menus.incl, Theme.incl, Rules.incl, Windows.incl), and the developer's files carry
      "CUSTOMIZE HERE" comments at each place meant for their code (a button's action, a rule, a page shown, a record
      saved), both apps (desktop and web: Pages.incl). A README in the generated project lists the places.
      Desktop: already so (the templates, Windows.incl, README's *Where to customize*); the bindings, App Associations,
      Model Tags and the main program now point to the files that are yours. Web: `EventHandlers.incl` (yours, new:
      AppOwnStarting, AppPageBuilt, menus, windows, SessionEnded) - `Pages.incl`, regenerated, held them before, so a
      change there was lost; `Web App.glbl` marked; `README.md` written. Checked by check_web_app / check_app_pages.
- [ ] **Doing** - **A person's title or role beside their name** (author, 2026-12-11: "Employee should have title or role
      that says who that person is."; "go ahead with the title beside the name"): a lookup's name shows the person's
      role when the parent is a person (a first or last name) with Title, JobTitle, Role or Position: "Fuller - Vice
      President, Sales" - in a List's cell, a Dropdown, the auto-complete, the info popover's title, the web app's select
      and table. Typed back as shown, or the name alone (or part of it, or of the title), finds the record. One function,
      `Display Formats.incl` `DisplayLookupName`, reference `pages_reference.py lookup_name`; checked here; to see on the
      Mac (S-39 step 7, W-09 step 4).
- [x] **Done** - **A simplified architecture diagram of the Professional web app** (author, 2026-12-11: "need an
      architecture (simplified) diagram for Web App (professional)"): `docs/design/Web App Professional.svg` / `.png`,
      drawn by `tools/make_web_app_svg.py`; linked from WEB_APP_GUIDE section 1.
- [ ] **Doing** - **Professional 1.0: release notes and the site** (author, 2026-12-11: "yes, write the release notes and
      site page"): `docs/RELEASE_NOTES.md` "Professional 1.0" (what it adds, each feature *verified on a Mac* or *in
      testing*, what is not in 1.0); the site's Professional page shows it (`professional_news`), the editions table
      updated (links between pages and the Map part in testing, the flow diagram planned, One New Project). Still Coming
      Soon on the site until the Mac test pass (S-29 to S-48) and the licence sales are done; then `APP_BUILDER_RELEASED`.
- [ ] **Doing** - **include= (Professional only)** (author, 2026-12-11: "optimize the API calls using this in both the
      desktop ... as well as Web apps"; "Lite does not need the join"): a list read brings its parents' names and the
      driver's children in one request (`tools/als_include_reference.py`). Web app written (9a02df6), taken out of Professional 1.0
      by a revert (author: "yes, undo it"). **Parked for 1.0** (author, 2026-12-11: "this is a big change, but I need v1.0 out the door"): the desktop Professional half,
      half done, is `docs/parked/desktop-include.patch` (to resume: `git revert` the revert of 9a02df6, then `git apply` the patch; still to fix: AppPageChildren lives in
      App Associations.incl, before App Pages' globals, so it takes the driver's entity; a `for ... in` over an
      expression). The patch also holds a fix the web half needs: an edited child part is not included (included
      records carry no S_CheckSum, so a save would not be checked against another user's).

- [ ] **Doing** - **The Welcome page as tiles** (2026-11-29): three across, the target's icon, the name large and bold,
      the description edited in place with the pencil, created and author; the fill a step lighter than the window;
      tiles by default; the search; the List / Tiles switch (on the branch; S-03 to S-05).
- [ ] **Doing** - A tile's name is a link: one click opens the project (2026-11-29; S-03).
- [ ] **Doing** - Each tile's parts inside its tile (2026-11-30, the author's screenshot: "stuff is not bound to the
      tiles"); not yet on a Mac.
- [ ] **Planning** - **The Welcome page's tiles the way Apple repeats views** (author, 2026-11-30: "the tiles are built
      from a xib, and then loaded ... using nibview"; "we need to learn how Apple does that with repeating views"): on
      Collection View for FutureBasic (below) once it has run on the Mac: `ProjectTileView.xib` (drafted) as the item,
      its fields bound to each project; then the generated apps' `Record Tiles.incl` the same way.
- [ ] **Doing** - **Settings... (⌘,)** with the Default project view (2026-11-29; S-06).
- [x] **Complete** - The workspace location in Settings: its path, Choose…, Default, Show in Finder (2026-12-05; S-06a).
- [ ] **Planning** - More in Settings: the repository / library folder; `Settings.plist` in
      Application Support, secrets in the Keychain; groups for ALS / APIs, AI providers, SMTP notifications.
- [ ] **Doing** - Right-click menus on Recent Projects and the Objects list; a Project menu that follows the page
      (2026-11-27; S-27, B-08).
- [ ] **Planning** - Studio review step 3: small fixes (the + / − under Objects).
- [ ] **Planning** - More project settings: version, bundle id, theme.
- [ ] **Planning** - Project backup and restore (zip the project folder; restore into the workspace).
- [ ] **Planning** - `.alcproj` document type: double-click a project in Finder; Open Recent via NSDocumentController.
- [ ] **Planning** - Git via `/usr/bin/git` (NSTask): init / commit on generation, status, push / pull; GitHub REST.
- [ ] **Planning** - Generator offers `build_db.py`-style database creation for generated apps.
- [x] **Complete** - Names (author, 2026-11-26): **App Builder for FutureBasic**, built as **Studio for FB**;
      `src/AppBuilder`; the Application Support folder follows the product name.
- [ ] **Planning** - Still to rename, when wanted: the repository (`Api_Logic_Client`) and the bundle id.
- [x] **Complete** - Generate App's progress sheet (tried on a Mac, 2026-11-27).
- [x] **Complete** - App Builder's own icon (the ib mark) and the site's favicon (2026-11-28).

## Waiting on the author

- [ ] **Built, to verify on the Mac** - PD-4: a designed page's associated part stays empty (cause: the requests before the sign-in
      were refused and only the driver's asked for again; fixed, and `App Associations.incl` made) (author's MyNW, page Invoice: Order Detail List
      under the Order; the Order's lookup Dropdowns empty too). Pages.json holds the association; logging added
      (6b3577c) - waiting on the author's log. With the fix: the generated association code in its own file,
      `App Associations.incl` (author: "there is no _Association.incl file in the project").
- [ ] **In testing** - The page action bar (author, 2026-12-08): New, Delete, Refresh, Cancel Changes and Save at the
  top of every page, one element of the app shell whatever the page holds (`App Shell.incl`, `features/APP_SHELL_FEATURE.md`).
- [ ] **In testing** - The desktop's bar as the web's title row (author, 2026-12-11: "match these recent features in the
  WebApp to features in the Desktop (Professional)"; "we're going to need some features imported into the generated Lite
  apps as well, but let's see what makes sense and pick what will work"): Back a left arrow first, the page's icon and
  title after it, every action on the right; Lite and Professional (`App Shell.incl`, `check_app_pages.py`).
- [ ] **In testing** - Derived attributes read-only (author, 2026-12-08: "properties with derived values should be read only
  in the form and columns with derived values in the grid also"): from Rules.json and the ALS project's logic
  (`Rule.sum/count/formula/copy(derive=...)`); not sent on Save (`Derived Attributes.incl`, `tools/derived_reference.py`).
- [ ] **In testing** - The attributes' order (author, 2026-12-08: "we need to be able to reorder the attributes, so the
  forms, tiles, and grids follow that order when generated"): drag or right-click in the attribute table, kept in Design.json.
- [ ] **In testing** - The same entity twice on a page, one record (author, 2026-12-08: an Invoice header and an invoice footer,
  different attributes in each): one read and one save operation; the second and third layouts extend the first
  (`features/PAGE_EDITS_FEATURE.md`, *The same entity twice*). Also between pages with the same top entity (a Customer
  with its Orders, then with its Service Requests): the record kept, no read of its own.
- [ ] **In testing** - Lists page their rows (First / Previous / Next / Last, "Rows 1-50 of 830", a Max rows field)
  and long text wraps with the row growing (author, 2026-12-08); sections of the same record need not be consecutive.
- [ ] **In testing** - A section's header and footer; labels and paragraphs on a page (author, 2026-12-08:
  "A section on a page needs a Header and footer ... static label and paragraph to a page"; `features/PAGE_TEXTS_FEATURE.md`).
- [ ] The page mockup (author, 2026-12-08): the page drawn as the app shows it, with handles on the sections and the
  text blocks - fonts, text attributes and positions changed there (the looks in `Pages.json` are ready for it). Also: a
  paragraph re-wrapped when the window is resized.
- [ ] **In testing** - A foreign key in a List shows its parent's name; a name typed in a grid or the Row Editor finds
  the key (author, 2026-12-08: "the product key in the OrderDetail table, should provide a lookup").
- [ ] **In testing** - A page's Delete cascades to the related rows (author, 2026-12-08: "it should cascade delete the
  related rows as well", "with a warning, and Delete or Cancel"): the child parts' rows, then the record, one transaction.
- [ ] **In testing** - PD-5: add, change and delete records in an associated part (author, 2026-12-06: "We'll need to be
      able to add OrderDetail records"; 2026-12-07: a page's parts each editable or read-only, the editable ones saved
      in one transaction). Built on `claude/page-designer`: the designer's checkbox, Page Edits.incl, Row Editor.incl,
      Lite's one transaction, `POST /api/imagery/save-all` (src/Professional/als-extensions), the generated app's grid
      edits, + / -, double-click and Save (`features/PAGE_EDITS_FEATURE.md`). Waiting on the author's build: S-35.

- [ ] RB-1 (Rules section): brainstorm importing an ALS project's rules - the questions are listed there.

- [ ] **Doing** - **The page designer** (author, 2026-11-27; Professional; `design/Page Designer Design.md`): phase 1
      (`tools/pages_reference.py`) and 2a (`Pages Model.incl`) done; 2b, the Pages view, built (2026-11-28), not yet on a
      Mac (S-26). Phase 3, the XIBs and tags per part and the bindings' `...At` functions, built (2026-12-05, branch
      `claude/page-designer`, S-26 steps 5-6). The Add Entity to Page sheet (the primary entity on New Page, attributes,
      Detail / List / Tiles / List with detail, navigator, the part it follows) built (2026-12-05, S-26 steps 7-10).
      The work area as a canvas of cards and connectors, as VCP's Stack Builder, in FB (`Page Designer Canvas.incl`,
      built 2026-12-05). Redone to the author's nine points (2026-12-06, S-26): the Pages list on the left, the pages
      as cards on the canvas, Add Page... / Add Next Page... / Page Settings... (Opened from) on its right-click menu, a
      link between pages drawn from a card's circle. Next: phase 4, `App Pages.incl` from `Pages.json` (parts stacked,
      linking, the focus, Go to; the navigation bar lists the pages only, never the entities, while the app keeps the
      whole model - author, 2026-12-06) - a start page's driver with the search, the filter and the navigator, an opened page
      reached by the transition from the page that opens it (point 7); Show Page Flow Diagram in the Studio, Save as
      PDF Template; a part's stale XIBs removed when its page is renamed.
- [ ] **Planning** - **Port the Studio's Objective-C to FB's toolbox** (author, 2026-12-05: FutureBasic and its Cocoa
      toolbox before any Objective-C or C): `BeginCFunction` blocks in ~~`Page Designer.incl` (the Pages view and the Add
      Entity to Page sheet)~~ (done 2026-12-06: PagesView.xib, PageEditor.xib, `Page Designer State.incl`, `Page
      Editor.incl`, FB only; S-26), `Rules Page.incl`, `Rules Model.incl`, `Licence Window.incl`, `Generate Progress.incl`,
      `Branding.incl`. For each: what the toolbox covers (headers checked), ported; what it does not, kept with the gap
      named. The Pages work area's canvas is written in FB from the start (`design/Page Designer Design.md`).
- [ ] **Planning** - **Filtering on pages** (author, 2026-12-05: "we could filter as well and we'll work on filtering at a
      later step"): a part's records narrowed beyond its relationship - a fixed filter (a status, a date range, the
      signed-in user), a filter on a link between pages (Customers -> their *open* Orders), and the user's own filter
      at run time over the search. Stored on the part or the association in `Pages.json`, shown on the connector's
      badge in the canvas, run through the SQL Generator's filters (`AddFilterToQuery`) and ALS's `filter[...]`.
      Reference first in `tools/pages_reference.py`. Design: `design/Page Designer Design.md` -> Filters (later).
- [ ] **Doing** - **Bug:** Form layout popup - choosing "3 columns" pops back to "automatic". Diagnostics are in
      (`DesignFormColumnsChosen`): send the NSLog lines "Form layout popup: item …" and "Form layout of …".
- [ ] **Doing** - A crash seen in the Studio (2026-11-24): not seen again since the crash fixes of 2026-11-27 (globals
      kept, the page change); closed when the author agrees.
- [x] **Complete** - Studio review: the generated app's toolbar (Search, New, Save, Delete, Refresh, the theme menu;
      2026-11-27).
- [ ] **Planning** - The Modern look: more controls and looks to add to the list.
- [ ] **Planning** - Map view (MapKit decided): run `src/MacTests/MapKit Points Test.fb`; layer colours; the bubble's
      details and menu actions (`design/Map View Design.md`). The Map part and Northwind's location columns: done
      (2026-12-11, `features/MAP_VIEW_FEATURE.md`).
- [x] **Complete** - Professional licensing option: decided (one app, signed licences, `Licensing Design.md`,
      2026-11-26).
- [ ] **Planning** - Proposal to Val Huber: percentage offer + the name "LogicBank for FutureBasic".

## Verify on a Mac - what was built before the Start here test cases

- [ ] **Doing** - The SQL Generator's lists and JSON, IN with a list, values as strings, dates, base64 images, results as a list (2026-12-05): the example app builds; examples 11 to 14
      as `TEST_SCENARIOS.md` H-02 says; Test_Xib_View and a generated app still build (the module changed in every copy).
- [ ] Rename `InitAssociationsDictionary` (it makes an array) - every copy of the module at once.

The Start here test cases (`TEST_SCENARIOS.md` area S) cover most of these; tick them from the test results.

The Studio
- [x] **Complete** - Builds and runs (2026-11-16; again after each fix since).
- [ ] **Doing** - After the globals sweep (2026-11-27): LogicBankExample (the Story to the end) and the SQL Generator
      example build and run without a crash (the Studio, a generated app and the Web Toolkit example have).
- [ ] **Doing** - Menus regrouped, commands enabled by project / entity / attribute, keyboard shortcuts (`USER_GUIDE.md`
      §16).
- [ ] **Doing** - Toolbar: Projects, Entities, Diagram, Generate, Settings; the crumb trail's buttons go back.
- [x] **Complete** - New Project: Choose… shows the tables; Create opens the definitions.
- [ ] **Doing** - API Logic Server Project (⇧⌘N): an ALS project folder dropped; `https://github.com/ApiLogicServer/basic_demo`
      + Read; Create; Employee's two Department keys are Dropdowns (`features/ALS_PROJECT_FEATURE.md` → Verify).
- [x] **Complete** - Pill buttons (the author's screenshots, light and dark).
- [ ] **Doing** - Definitions: editing Title / widths writes `Design.json` and it is re-applied; the regex Title split.
- [ ] **Doing** - Form designer: the Form layout popup (the bug above); a 3-column Form; a Hidden field; the read-only
      key on New / Save.
- [ ] **Doing** - Form designer: the Control popup follows the selected attribute; TIME and DATETIME round-trip.
- [ ] **Doing** - Form designer: a foreign key's Dropdown lists the parent's rows and stores the key (S-18); a
      value-list Dropdown; Radio buttons.
- [ ] **Doing** - A value list with codes (S-08: `Q = Quoted, P = Bought, X = Cancelled`): the Dropdown shows the
      label, Save stores the code.
- [ ] **Doing** - Record popover: ⓘ beside a lookup shows the parent (S-18); dimmed until a parent is chosen.
- [ ] **Doing** - Icons: the entity Icon popup and preview, the app symbol in Project Settings, the Dock icon from a
      picture.
- [ ] **Doing** - Project Settings (⌘;): counter, 250 limit, Done saves.
- [x] **Complete** - Welcome view: Open Project… and Recent Projects.
- [x] **Complete** - Resizing: pages fill and stretch (`features/RESPONSIVE_LAYOUT_FEATURE.md`).
- [ ] **Doing** - Model diagram (⇧⌘D), also for an ALS project (S-23).
- [x] **Complete** - `SQLite Access.incl` `cln` declarations compile and link (`-lsqlite3`).

A generated app
- [x] **Complete** - Generate App writes the expected files; the project opens in FB with its groups and builds;
      `nibview` places each part (the author's Northwind app).
- [x] **Complete** - The shell: navigation, header, footer with the record navigator, theme menu (the author's
      screenshots).
- [ ] **Doing** - New / Save / Delete / Refresh through the rules (S-11 to S-17: the Telecom sample's rules); the About
      box shows `Credits.rtf`.
- [ ] **Doing** - Run `tools/make_logic_test.py` on a Mac: the 70 FB logic scenarios pass.

Shared modules
- [x] **Complete** - The SQL Generator example builds and runs (2026-11-25).
- [ ] **Doing** - Test_Xib_View still works with the updated builder.

## Example apps shared with their source (author, 2026-12-04)

- [ ] **Doing** - Northwind as a free, open-source example: one DMG with the app, its source and its database, on the
      site's Examples page, and a note to the FB list (`docs/Northwind Example Post.md`). Built here:
      `tools/make_example_dmg.sh`, the Examples page (`tools/make_site.py`), the runtime finding a database shipped in
      the app (`Data Model.incl`: `DataDatabaseFound`), the MIT line on every runtime file (the author chose MIT for
      the whole source, runtime included). On the Mac: generate and build Northwind, run `tools/make_example_dmg.sh` (one command), try it on a Mac
      that never had the project (test G-30), publish the site, send the post.
- [ ] **Doing** - A Developer ID and notarization for public downloads (`SIGN_ID`, `NOTARY_PROFILE` in both DMG
      scripts), so the apps open with no Open Anyway step (author, 2026-12-11: "get it signed"). The steps:
      `docs/design/Distribution Design.md`, section 1; the DMG's Read Me follows whether it was notarized.

## The generated app (Lite)

Done: Form layout 1 / 2 / 3 columns, Hidden, read-only keys (`features/XIB_PARTS_FEATURE.md`); Time and Date-and-time
pickers, the Control popup; Radio buttons, Dropdown (value list or lookup), Checkbox; app and entity icons; the shell
with New / Save / Delete / Refresh through the rules (`features/APP_SHELL_FEATURE.md`); starting templates; a developer
README.

- [x] **Complete** - Nav bar darker in dark mode; cards on a backdrop; Forms and Lists across the full width
      (`APP_SHELL_FEATURE.md`). Note: `Theme.incl` is yours and is not overwritten; to get new colours, delete it
      before generating, or copy the new lines from `src/Templates/App/Theme.incl`.
- [ ] **Doing** - Records as tiles (`Record Tiles.incl`, 2026-11-27): the switch in each List card, three or four
      across, the navigator's ring (S-19). Made only when shown (2026-11-30: lists were slow while every list built them).
- [ ] **Doing** - The record navigator, the toolbar and the search dialog (2026-11-27; S-20).
- [ ] **Doing** - The splitter between the List and the Form, kept per page (2026-11-27; S-22).
- [ ] **Doing** - The Form scrolls when its card is shorter than its fields (2026-11-29).
- [ ] **Doing** - Auto-complete for related records and on local values (2026-11-27; S-21, G-06, G-07).
- [ ] **Doing** - Record popover and value lists with codes (above).
- [ ] **Doing** - The ib app icon on generated apps (2026-11-29; S-09, S-10).
- [ ] **Doing** - Navigation bar scrolls when there are more entities than fit (2026-11-27; G-01a).
- [ ] **Doing** - Form fields stretch and Lists fill when the window grows; full screen (2026-11-27).
- [ ] **Planning** - Choose the lookup's display column (or several: "givenName surname"); show the display value in
      the List instead of the key.
- [ ] **Planning** - Window layouts, a project setting (`design/App Shell Design.md`): Single window (built); Multiple
      windows - a window per entity, Window menu with Stack and Tile; Tabs - one per entity.
- [ ] **Planning** - Users and roles (author, 2026-11-24): sign-in, users, roles (Admin, Editor, Viewer) deciding who
      may see, edit or delete each entity; Lite: users in the app's SQLite database; Professional: the server's. Then
      an audit trail.
- [ ] **Planning** - Make `AppIcon.icns` from the Project Settings picture when there is one.
- [ ] **Planning** - Generate > Package for Release (DMG)...: the built `FBapp/<name>.app` signed ad hoc (or with a
      Developer ID) and put in a DMG with `hdiutil`, from FB (no script).
- [ ] **Planning** - Crumb trail and page stack in the app (drill-in replaces the page; back via crumbs).
- [ ] **Planning** - Related-list tabs (master-detail) and drill-in (the Page Designer covers most of it).
- [ ] **Planning** - Per-entity event handlers routed from one `on dialog` handler by tag range; per-entity hook files,
      created only if missing.
- [ ] **Planning** - Assigned keys: editable on New, read-only after.
- [ ] **Planning** - `guid` key kind: generated with `UUIDString( UUIDInit )`, stored lower-case `TEXT`.
- [ ] **Doing** - The app's tests in `<project>/Tests/` (2026-12-10; `features/APP_TESTS_FEATURE.md`, G-31): the test plan
      (Markdown and printable HTML), the automated test app (every entity's list, add, read back, change, delete, sum
      and count totals; Lite on a copy of the database, Professional on its server), `run_tests.sh`, a Testing Harness
      suite. Next: drive the pages themselves; exercise constraints and formulas automatically.
- [ ] **Planning** - Tag a Lite release once a generated app with its rules builds and runs (the Start here tests).

## Modern look - the UI transformation (author, 2026-11-25)

A modern Mac look for the Studio and for the apps it generates, and the native controls a generated app's Form can use.
Each control: a choice in the Studio's Control popup (Type Mapping), the XIB part (XIB Generator), its show / take in the
binding (Binding Generator, Binding Support), both editions. The author adds to this list.

- [x] **Complete** - Pill buttons (`features/PILL_BUTTONS_FEATURE.md`).
- [x] **Complete** - One table style everywhere: plain rows, a super-light line between them, larger headings
      (2026-11-27, the author's screenshots).
- [ ] **Planning** - Toggle switch (`NSSwitch`): a Control choice for BOOLEAN / yes-no columns, beside Checkbox.
- [ ] **Planning** - Combo box (`NSComboBox`): a value list the user can also type into.
- [x] **Complete** - Date, time, date-and-time, currency and percentage display (author, 2026-12-10), in forms, lists, tiles
      and the web app: `docs/features/DISPLAY_FORMATS_FEATURE.md`. Later: short / long / relative styles.
- [ ] **Planning** - Calendar date picker: `NSDatePicker`'s graphical style, in a popover from the date field.
- [ ] **Planning** - Colour picker (`NSColorWell`): for colour columns, stored as hex text (#RRGGBB).
- [ ] **Planning** - **Map view** (author, 2026-11-25; `design/Map View Design.md`): any result set with latitude and
      longitude columns, on a map.
  - [x] **Complete** - 0. Decided: Apple's MapKit (author, 2026-11-25).
  - [ ] **Planning** - 0b. Run `src/MacTests/MapKit Points Test.fb` on a Mac; paste its "MapTest:" log lines.
  - [x] **Complete** - 1. One entity's result set as a **Map part** (author, 2026-12-11: "the MapView should be a
    first-class section and the App Builder should suggest Map-View when it finds geolocation data in that entity.
    Professional edition only"): Shown as Map, suggested for an entity with Latitude / Longitude; `Record Map.incl`; a
    pin chooses its record. **A List or Tiles with a Map below** (author: "Map has all the points, but highlights the
    selected item in the list"; "selecting an item on the map should also highlite the same item in the list, and
    scroll to it"): the Map following the driver by same shows all its records, linked both ways
    (`features/MAP_VIEW_FEATURE.md`). Mac test: S-49.
  - [ ] **Planning** - 2. Several result sets on one map: layers, a colour each, show / hide.
  - [ ] **Planning** - 3. Any result set: a query's rows on the map.
  - [ ] **Planning** - 4. Filling the columns: *Add Location Columns* in the Studio; *Locate* in the app (Apple's
    geocoder). Done for the test data (2026-12-11, the author: "we'll need geo-location data in the Customer, Shipper &
    Supplier tables"): `tools/geo_locations.py`, `samples/Northwind/locations.sql`, `NW_with_geolocation.sqlite`.
  - [ ] **Built, to test on a Mac** - 4b. A Map on the web app (author, 2026-12-11: the Page Designer suggested Map for
    Supplier, "but the generated app shows the Supplier as a List"; then "web app, add the map with Leaflet and
    OpenStreetMap"): Leaflet 1.9.4 in the app's Resources, OpenStreetMap's tiles, a pin per row of the List, linked both
    ways (`WebMap`, `WebAppMapPoints`). Mac test: WEB_APP_UAT W-14. Still to do: a Map following a List of the same
    entity showing all its records (as the desktop's); a paid tile provider named in App Builder for apps with many
    visitors (`WebUseMapTiles` today, in EventHandlers.incl).
    Then (author, 2026-12-11): "the scroll should be on the list embedded into the page, not the whole page" - a List on
    a map's page scrolls in its own box; and a Map and a Supplier Detail "linked 1 to 1, but the bottom is not a single
    page and should be because that's what I set" - a Map is now the map alone, as on the desktop (its List hidden,
    still choosing), so the Detail under it shows one record; "that does not mean the designer wouldn't choose a list":
    a List is a part of its own.
  - [ ] **Fixed, to test on a Mac** - "Constant can't be redefined in line 410 of Model Tags.incl: productSupplierId"
    (author, 2026-12-11, a Professional desktop app): a page part's field constants are `_<part>_<Field>`; a name made
    twice is written as a comment.
  - [ ] **Fixed, to test on a Mac** - "in the Invoice screen, there are three (3) dates on Order: OrderDate,
    RequiredDate & ShippedDate but not all have the Date Widget" (author, 2026-12-12): ALS's Northwind keeps OrderDate
    and ShippedDate as VARCHAR; a text column named *Date* is now recommended a date picker and the date format. An
    empty date is shown as today, dimmed, and stays empty on Save unless the user picks a date (it wrote today before).
  - [ ] **Fixed, to test on a Mac** - the Professional desktop app crashed at launch in `RecordMapMake` (author,
    2026-12-12, a crash report): the maps' tags (1400000) were over FB's limit of 1000000; now from 980000, and a map
    that is not made leaves the page without it. The other ranges over the limit: the tiles (1100000) crashed the Lite
    desktop app at launch in `RecordTilesBuild` (author, 2026-12-12, a crash report) - **fixed, to test on a Mac**:
    the tiles now from 800000, the part navigators (50000000) from 920000; the row links (2000000) stay, set and read
    in Cocoa only. `tools/check_tag_limits.py` keeps every range under the limit and apart.
  - [ ] **Built, to test on a Mac** - "lite edition Entities should be constrained to a grid that is large enough for 5
    to 8 records, any more that that the section should have a scrollbar. this way the details does not get pushed down
    below the viewing space in the window" (author, 2026-12-12; the web app): every web List is about eight rows high
    and scrolls in its own box, header in view (web.css, every copy).
  - [ ] **Built, to run on the Mac** - "add a new DMG to the site for the downloadable Northwind lite web and lite
    desktop - apps are built" (author, 2026-12-12): `tools/make_example_dmg.sh` packs the Lite web app too
    (Northwind-Lite-Apps-<date>.dmg); the site's Northwind page offers it (G-32).
  - [ ] **Open** - a spreadsheet as the start of a project: "Dont start with an empty page; start with your own data,
    your own spread sheets and have a working App in minutes" (author, 2026-12-12, the LinkedIn campaign). Today App
    Builder reads a SQLite database; a CSV goes into one with `sqlite3`'s `.import --csv`. To build: New Project from a
    CSV (or several, one per table) or an .xlsx - the columns' types guessed, the keys proposed, the SQLite file
    written into the project. Post 3 of `docs/posts/LinkedIn Campaign - Start With Your Data.md` changes when it ships.
  - [ ] **Built, to test on a Mac** - "we have a notes fiels with a large amount of test in that column. In the lite
    edition and in the pro edition web and good for desktop too, i want that field not to display the actual text, but
    put an ICON (Symbol) for a note and have it popup an overlay near the icon that contains the note test and a done
    button" - "each new generated app shound support notes (long text in this way)" - "but needs a small Symbol, not a
    button with the word [Note]" (author, 2026-12-12): a Text area's List column is a small note symbol, its text in an
    overlay with Done - web (every toolkit copy) and desktop (List Notes.incl); long text named Notes / Comments / Memo /
    Remarks is a Text area by default (`features/LIST_NOTES_FEATURE.md`, G-33).
  - [ ] **Planning** - 5. The points: each row an icon, a bubble with more details, a menu of actions.
  - [ ] **Planning** - 6. Later: clustering; directions between rows; a small map on the Form.
  - [ ] **Planning** - 7. **Moving points** (author, 2026-12-10: "an entity on the map linked to an external feed from an
    iPhone in an airplane or somebody driving a car constantly updating"): a live position feed per record (the phone sends
    latitude, longitude, heading, speed, altitude, time - the Imagery Shell's location service in the background); the
    position kept on the record (Lite: Data Records + rules; Professional: ALS, a POST per fix); the map polls or is told
    of new fixes and moves the point, its heading shown, its trail optional; a click opens the record. Questions: the feed
    (the shell posts to ALS, or a small relay), the rate (every few seconds, fewer when still), who may see whom.
- [ ] **Planning** - Form Control choices: Image, PDF, Tokens, Thumbnails (e.g. `Employee.PhotoPath` → Image).
- [ ] **Planning** - More controls and looks (author to add): steppers and sliders, a segmented control for short value
      lists, glass / rounded panels in the shell.
- [ ] **Planning** - Theme files: CSS-like named styles (colours with light / dark values, fonts, corner radius,
      shadows) applied to parts; light, dark, colourful, base.
- [ ] **Planning** - `Toast.incl` - an in-app toast for Saved / refused.
- [ ] **Planning** - Carousel prototype in Test_Xib_View (collection view + Quick Look thumbnails).
- [ ] **Doing** - **UI-2: responsive window design - every page nested in its XIB** (author, 2026-12-05: "review all the pages in the app ... for
      this proper design trend"; "validate the design pattern is also used in the pages and views of the generated
      apps"). The pattern: page view > page card (a box) > white tiles (boxes) > controls, each with its autoresizing
      mask, so Cocoa places everything as the window changes; code sets colours only (`StudioCardAround`,
      `StudioBoxAround`, `StudioRaisedCardAround`) and makes only what varies in number (tiles, crumbs, checkboxes per
      attribute). Reviewed 2026-12-05 (two audits, the Studio's pages and the generated apps).
  - [x] **Doing** (built, Mac test) - New Lite Project, New Professional Project (57e24c4).
  - [x] **Doing** (built, Mac test) - Entity Details (`ProjectDetailView.xib`: the design row a white tile, the
    auto-complete row under it, the table in the card), Project Settings (`ProjectSettingsView.xib`: About and Branding
    tiles, the symbol and sign-in logo in the XIB), the running server form (its fields a white tile), the Welcome
    page's search field, List / Tiles switch and nothing-found line (in the card). `StudioRaisedCard`, which made a box
    in code, is gone.
  - [ ] **Planning** - The New Professional Project tab group rebuilt in the nib (author, 2026-12-05: "build the tab
    groups in the nib"): the segmented control over a tabless `NSTabView` in the white tile, one item per tab (Folder
    or File: how-line, Choose…, the drop zone; Git: how-line, radios, address, Read; Running Server: how-line,
    Connect…); `OpenALSShowTab` becomes one `TabViewSelectItemAtIndex`. Check first on the Mac that the drop zone
    (`ViewSC`) inside a tab item still gets its drag events (LESSONS 6b).
  - [ ] **Planning** - Welcome tiles from `ProjectTileView.xib` (it exists, unused; switch it from constraints to
    autoresizing masks), only the grid placement in code.
  - [ ] **Planning** - The Rules page (`RulesView.xib`: card > sentence tile > table > detail tile; every control fixed).
  - [ ] **Planning** - The Licence page (`LicenceView.xib`: status tile, Includes tile, the buttons with tags).
  - [ ] **Planning** - The Pages view (`PagesView.xib`: the three columns and the canvas as a `ViewSC` with an
    identifier; the bottom tile); the Add Entity to Page sheet's fixed rows.
  - [ ] **Planning** - The Settings window as a `nibwindow`; the main window's footer and heading icon in
    `MainWindow.xib`. Generate Progress stays in code (stack views; the steps vary).
  - [ ] **Planning** - **Generated apps.** Today each Form and List XIB is flat (no box), and the shell builds the cards
    and titles in code beside the part (`ShellCard`, `ShellPlacePart`, `ShellScrollingPart`), with a hand-made splitter
    that moves five or six sibling views (`ABSplitHandle`). The plan: (1) a page XIB per page, generated: page view >
    `NSSplitView` (`autosaveName`) > List card (scroll/table, the tiles' area and the Grid / Tiles switch) and Form
    card (title, a scroll view whose document is the Form's fields in a white tile) - one `nibview` per page, the four
    functions above removed; (2) the Form's masks fixed (labels `flexibleMaxX`, fields `widthSizable`, never both
    margins and width flexible); (3) record tiles from a tile XIB, the labels inside the tile's box; (4) `AppShell.xib`
    for the window chrome (nav bar, header, footer, navigator), code setting colours, logo, names and the nav buttons;
    (5) the sign-in and Settings windows as XIBs; (6) `ALS App.incl` retired. `features/APP_SHELL_FEATURE.md` says
    "built in code, not a XIB" and changes with it.

## Professional edition - started 2026-11-25 (author: "we must not fall behind" on multi-user, three tiers)

- [x] **Planning (1)** - **P1: New Lite Project / New Professional Project** (author, 2026-12-05). Two items in the Project
      menu; the project's `edition` set at creation (`Project.json`); the Studio's menus, screens and views follow the
      open project's edition (Professional ones only for a Professional project and a valid licence); the New Project
      window differs (SQLite database / ALS project). Done when: a Lite and a Professional project open one after the
      other each show only their own menus and views.
      *Built 2026-12-05 (Group A):* Project > New Lite Project… / New Professional Project…; the pages headed the same;
      Pages and Import / Export Rules hidden while a Lite project is open (`StudioUpdateCommands`, Menus.incl); the
      Pages view refuses a Lite project; *Generate* names the edition it makes - **Generate Lite App** / **Generate
      Professional App** (author: "the generate app menu item should be smart enough to know if the project is a light
      edition or professional edition project"). Mac test: TEST_SCENARIOS S-29. Every new Professional command follows
      the same rule: shown with the licence, and only while no project or a Professional one is open.
- [x] **Planning (2)** - **P3 + P4: the Professional data layer on the API** (author, 2026-12-05). App Builder reads an
      existing ALS project (never makes one) and generates an app whose list / get / insert / update / delete go to the
      JSON:API (`App Data Professional.incl` on `ALS Client.incl`), behind the same app data interface as Lite.
      **P2:** every Lite feature stays; only Professional features are added, under a valid Professional licence.
      Done when: the Northwind ALS project generates an app that lists, adds, changes and removes records through ALS.
      *Built 2026-12-05 (Group B):* `App Data Professional.incl` (queue, paging, S_CheckSum, merged answers),
      `App Settings Server.incl` / `App Settings Database.incl` (the Settings window split by edition), Edition.incl's
      Professional runtime list and start-up, Generate Professional App. `features/PROFESSIONAL_DATA_FEATURE.md`.
      Mac test: S-31 (with a running Northwind ALS). Not yet: lookups by parent filter (all rows today).
- [x] **Planning (3)** - **P5: the server's base URL in the generated app's Settings** (author, 2026-12-05), kept in the
      user defaults like Lite's database folder (`App Settings.incl`). Done when: changing it points the app at another
      server without regenerating.
      *Built 2026-12-05 (Groups A and B):* a Professional app's Settings show **API Logic Server** (Use, Default):
      `App Settings Server.incl`, where a Lite app has `App Settings Database.incl` (the folder). The main program's
      `AppDataServerUse( url, security )` registers the generated address (never saved); the user's choice is the user
      default `Server URL`; `App Data Professional.incl` reads `AppDataServerURL` for every request. Mac test: S-30.
- [x] **Planning (4)** - **P6: security and sign-in** (author, 2026-12-05). App Builder detects whether the ALS project has
      security on (`SECURITY_ENABLED` in its config / `.env`, a `security/` folder) and records it in `Project.json`;
      the generated app then signs in with ALS's built-in login, keeps the token and sends it as Bearer on every call;
      401 asks to sign in again; a server without login is told apart from a wrong password (Imagery LogicBank Studio's
      `ApiClient` is the pattern). More login providers later. Done when: a secured ALS project's app asks for a login,
      works with the token, and asks again when the token expires.
      *Built 2026-12-05 (Group C):* `ALS Project.incl` reads `SECURITY_ENABLED` (`config/config.py`, `config/default.env`,
      `.env`; folder, model file or GitHub) into `Project.json` `alsSecurity`; the API Logic Server Project page says
      which. `App Sign In.incl` (Professional runtime): the sign-in window, shown at start when security is on and by
      Log In; branded with a logo and a small copyright (author: "branded with a imagery logo and a small copyright.
      The logo should be in the preferences") - the logo from Project Settings (*Sign-in logo*, empty: Imagery's), the
      copyright the project's; "Remember the password" keeps it in the macOS Keychain, encrypted (author: "This
      password needs to be stored as encrypted"), never elsewhere. `App Data Professional.incl`: no request before
      sign-in, LogicBank Studio's messages (not reachable, no sign-in turned on, internal error, wrong password, session
      expired), the password dropped once sent. Mac test: S-32. Later: other login providers (OIDC, Keycloak).
- [ ] **Planning** - **Marketing: Lite as the marketplace's seed** (author, 2026-12-05: "the light edition is a seed
      application for the marketplace ... we're gonna have to add some marketing materials at a later date"). Building
      an app that integrates with API Logic Server stays Professional (`design/Editions Design.md`). Later: what Lite
      gives free, what Professional adds (ALS, three tiers, pages, AI rules), the upgrade path in the app (Licence page,
      Upgrade to Professional...), on the site and in the FB list post; the Imagery company material in the
      imagery-business-systems repository, labels honest (Available / In development / Planned).

Code in this repository for now (`src/Professional`, behind `Edition.incl`), moved to a private repository when sold.

- [x] **Complete** - The ALS contract measured against a running server (`design/ALS Contract.md`,
      `tools/als_contract.py`).
- [x] **Complete** - The SQL Generator's JSON:API side (`src/Professional/DataObject_JSONAPI.incl`).
- [x] **Complete** - The ALS model from `database/models.py`, parsed as text, tested against SQLAlchemy.
- [ ] **Doing** - API Logic Server Project page (`features/ALS_PROJECT_FEATURE.md`): built; on a Mac with a real ALS
      project next (Verify list above).
- [x] **Complete** - `Edition.incl` follows the licence (Licensing 2).
- [ ] **Planning** - **Next:** `App Data Professional.incl`: the App Data interface over ALS (list with paging, lookups,
      save with `S_CheckSum` + re-read, remove, login), answers on the main thread.
- [ ] **Planning** - Connection: the server's address, login paths; a sign-in window; the token for the session, a
      remembered password in the Keychain.
- [ ] **Planning** - Multi-user: a stale checksum explained to the user; Refresh reads the server.
- [ ] **Planning** - *Model > Refresh Model from API Logic Server*: read `alsSource` again, keep the design.
- [ ] **Planning** - Private GitHub repositories: a token in the Keychain; GitHub read without blocking the window.
- [ ] **Planning** - `admin.yaml` titles as the attributes' Titles.
- [ ] **Planning** - Generate App (Professional): `declare_logic.py` from the project's rules.
- [ ] **Planning** - The Studio's own ALS fetch (the running-server form) uses the form's base URL and credentials, and
      waits for login before fetching.
- [ ] **Planning** - Kafka: first through ALS's own Kafka integration; then a plain-HTTP messaging module in FB (Kafka's
      REST Proxy; Redis through an HTTP gateway).

## AI Assistant - rules in natural language (author, 2026-11-26; `design/AI Assistant Design.md`)

- [x] **Complete** - LogicBank for FutureBasic as a module of its own: `src/LogicBankExample` (author, 2026-11-26).
- [ ] **Doing** - LogicBank example on a Mac after its crash fix: the story matches
      `tools/logicbank_example_reference.py`; Help, Diagram, Preview, Export; About Imagery.
- [x] **Complete** - About Imagery Business Systems window (`src/Shared`).
- [x] **Complete** - The site, generated (`tools/make_site.py`) and live on GitHub Pages (2026-11-28).
- [ ] **Planning** - Web Help: the examples' Help windows load `/help/<module>/` in a web view, the bundled guide when
      offline.
- [ ] **Planning** - The neutral expression language for formulas / constraints / where (FB and Python generated from it).
- [x] **Complete** - The rules check in FB (`Rules Model.incl`), tested against the Python reference (2026-11-29).
- [ ] **Doing** - The AI connector (`AI Connector.incl`, Claude, the user's own key in the Keychain) and the Rules page
      (Project > Rules, ⌘4): built 2026-11-29, its Cocoa unbuilt (S-24, E-02 to E-05).
- [ ] **Planning** - The AI's answers saved in `<project>/AI/`.
- [ ] **Planning** - Rules page: edit a rule (today approve, switch off, remove); show the rules that fail the check.
- [x] **Complete** - The sentences for the evaluation: `samples/*/Rule Sentences.md` (Telecom 39, Customs 93, Flight
      Planner 104).
- [ ] **Planning** - Suggest Rules; the evaluation on the three samples (translate every sentence, compare, run the
      scenarios).
- [ ] **Planning** - Suggest Controls into `Design.json`.
- [ ] **Planning** - Professional: `declare_logic.py` from the same rules; translation through the ALS project's
      `genai-logic` when it has it.
- [ ] **Planning** - Professional: the client previews the rules locally while the server decides.
- [x] **Complete** - Decisions (author, 2026-11-26): every edition with the user's own key; Claude first; the rules
      split (`design/Editions Design.md`).

## Rules - LogicBank for FutureBasic (`design/Logic Engine Design.md`)

Done: the engine (formulas, constraints, sums / counts, parent references, copy, parent check, cascade, delete actions,
events, upsert) - 70 scenarios and 20 rules proven in the Python reference; the rules bridge in Python.

- [ ] **Doing** - The rules bridge in FB: `Rules.json` check and `Studio Rules.incl` (2026-11-29, with the Rules page;
      S-24).
- [ ] **Planning** - `declare_logic.py` import / export in FB (a small parser for LogicBank's `Rule.*(...)` calls).
- [ ] **Brainstorm** - RB-1: the rules of an API Logic Server project, imported when the Studio points at it (author,
      2026-12-06: "when an AppBuilder user points to an ApiLogicServer to generate an app, we should also be able to
      import the business rules at the same time. Although, that relates to having rules in lite edition."). Today a
      Lite app's rules are the Rules page's (`Rules.json` -> `Studio Rules.incl`) and the developer's `Rules.incl`; a
      Professional app has none (the server runs `declare_logic.py`); Import Rules... is a stub (`Rules Bridge.incl`),
      the working reference `tools/rules_bridge.py import`. The ALS project is already copied into `<project>/ALS
      Model/`, so `logic/declare_logic.py` is at hand. To decide together:
      - Who owns a rule once imported: the ALS project (read-only in the Studio, re-imported on Refresh Model) or the
        Studio (`Rules.json`, exported back)? Both edited is two sources of truth.
      - Professional: imported rules only shown and checked (the server enforces them), or also run in the app as a
        preview before the save goes out (the backlog's "client previews the rules locally")?
      - Lite from an ALS project: the same rules run in the app on SQLite - one model, two editions, the rules the same.
      - Rules that cannot be translated (a Python function, a library call): kept switched off with why, or left out?
      - Rules written in the Studio for a Professional project: exported into `declare_logic.py` (and who deploys it)?
      - Automatic on Open ALS Project / Refresh Model, or a command (Import Rules...) the user runs?
      - Imagery LogicBank Studio is the system of record for rules in the C++ suite: does App Builder read its
        Rules.json / sign-offs instead of the ALS file?
- [ ] **Planning** - Derived attributes stored or in memory (`design/Derived Attributes Design.md`): the two open
      questions first.
- [ ] **Planning** - Recompute command: rebuild stored sums / counts from the data.
- [ ] **Planning** - LB-42: detect dependency cycles through aggregates at activation.
- [ ] **Planning** - LB-40: round sums to the column's scale (decide).
- [ ] **Planning** - Scenarios per rule and operation; keep `--prove` at 0 unproven.
- [x] **Complete** - LogicBank 1.34.05 - 1.34.10 (2026-12-06, `design/Logic Engine Design.md` 4c): the Python
      importer switches off what our engine does not do (insert_parent, transition constraints), takes
      `child_role_name` in either form, and no longer switches off the rule before a refused one.
- [ ] **Planning** - Transition constraints (LogicBank 1.34.09): a constraint with a `when` checked only on the change
      that makes it true (a document's checks on completion); events with a `when`. Port to the FB importer too.
- [ ] **Planning** - Rule names (1.34.06): an optional name on constraints and events, shown in the logic log and in a
      constraint's failure; duplicate names on one entity refused at activation; `Rules.json` carries it.
- [ ] **Planning** - insert_parent (1.34.05, 1.34.07): a sum / count that inserts its missing parent (a daily summary
      row), reusing one inserted earlier in the same transaction; parents found by the relationship's columns.
- [ ] **Planning** - Allocate (1.34.10 adds two-row allocations): a payment allocated across open installments.
- [ ] **Planning** - Computed columns (`Customer.Balance`) need the rules: a plain app (empty `Rules.incl`) does not
      maintain them - App Builder could offer the sample's rules, or warn.

## Collection View for FutureBasic (module, for the FB list - `features/COLLECTION_VIEW_FEATURE.md`)

- [x] **Complete** - Learned and written down: repeating views are a collection view's (or a view-based table's), the
      item designed once in a XIB, each copy filled through its item (LESSONS 12b, `XIB Reference.md` -> *Repeating
      views*) (2026-11-30).
- [ ] **Doing** - The module and its example (`src/CollectionViewExample`, MIT, 2026-11-30: the data source in a small
      Objective-C class, `TileItem.xib` with bindings, twelve tiles): built here, lint clean; its first build on a Mac
      is TEST_SCENARIOS H-09.
- [ ] **Planning** - Its page and download on the site (`tools/make_site.py`), then item 4 of the FB list post
      (`docs/FB List Post.md`), after H-09 passes.
- [ ] **Planning** - A view-based table the same way (rows from a cell view in a XIB), if the list asks.

## SQL Generator (module - `features/SQL_GENERATOR_FEATURE.md`)

- [x] **Complete** - The example project builds and runs on a Mac (2026-11-25).
- [ ] **Planning** - Post to the FB list, with the other modules (one post, `docs/FB List Post.md`).
- [ ] **Planning** - `IN` / `NOT IN` with one `?` per value.
- [ ] **Planning** - UPSERT (`ON CONFLICT ( key ) DO UPDATE SET …`).
- [ ] **Planning** - INSERT omits identity keys and returns `last_insert_rowid()`; omits empty columns.
- [ ] **Planning** - The Help window could show the object model (the SVG as a PNG).

## Model diagram (`features/MODEL_DIAGRAM_FEATURE.md`)

- [ ] **Planning** - Show the diagram inside the Studio (a WKWebView window).
- [ ] **Planning** - Click a rule symbol to open it on the Rules page (the Rules page now exists).

## Installing the Studio

- [ ] **Doing** - A Lite DMG: `tools/make_dmg.sh` (the runtime and templates inside the app, signed with a Developer ID
      or ad hoc, notarized when configured, refuses the TEST key) (2026-11-28). Waits on Licensing 4a, 4b.

## Tooling

- [x] **Complete** - `tools/update.sh`: one step to update the Mac (2026-11-29).
- [x] **Complete** - fblint: one coding style, quotes in pairs in C, no leading colon, globals kept (2026-11-27 to 29).
- [ ] **Planning** - `tools/xiblint.py`: unique ids, connections that resolve, tags unique, frames inside their
      superview.
- [ ] **Planning** - On a Mac: `xcrun ibtool --errors --warnings --notices` on every XIB.
- [ ] **Planning** - fblint: check statement syntax (e.g. `tableview`'s `columnWidths`).
- [ ] **Planning** - A Python reference for Type Mapping (the definitions report).
- [ ] **Planning** - Retire or make private `futurebasic-apis`.

## Test_Xib_View

- [x] **Complete** - Logging gated; the coding style; `gDatabaseURL` kept (2026-11-26 to 27).
- [ ] **Planning** - `BuildMenu` is never called - add `fn BuildMenu` to the main program (still open 2026-11-29).
- [ ] **Planning** - Remove or keep `OpenSQLite` / `CloseSQLite` and `GetCustomers` / `GetAllCustomers`.
- [ ] **Planning** - Wire `InsertPersonRecord` / `UpdatePersonRecord` / `DeletePersonRecord` to the buttons.
- [ ] **Planning** - Run `Database/schema.sql` + `seed.sql` instead of its own copy in `CreateEmptySQLDatabase`.

## Licensing - one app, through the Imagery License Server (`design/Licensing Design.md`)

1. [x] **Complete** - The Python reference: sign and verify test licences (ES256).
2. [ ] **Doing** - `Licence.incl`: verify with Security, keep in the Keychain, `LicenceAllows( feature )`; built, the
       Studio builds with it; `src/MacTests/Licence Verify Test.fb` to run on a Mac.
3. [x] **Complete** - The Licence page and the one Licence… menu item (2026-11-28; the crash from the application menu
       fixed after the author's report).
3a. [ ] **Planning** - The edition in the About box.
4. [x] **Complete** - Lite needs no licence; Professional hidden until licensed; Help > Upgrade to Professional
       (2026-11-28).
4a. [x] **Complete** - The production public key is in `Licence.incl` (2026-12-07); the author keeps the private key; the tools are built (2026-12-07): `licence_reference.py --new-key` (on the Mac, outside the
       repository), `--set-public-key`, `--issue ... --key`; the Mac test keeps the TEST key. Waiting: the author's key. Then the
       private key goes to the License Server (its L28). Before release: the production public key in `LICENCE_PUBLIC_KEY` (`LICENCE_SERVER`:
       https://license.imagery-business-systems.com; its `/appbuilder/upgrade` and `/account` pages to build there).
4b. [x] **Complete** - **1.0 released 2026-12-11** (`App-Builder-for-FutureBasic-Lite-1.0-2026-12-10.dmg`, 1.7 MB, ad hoc signed, on the site; tag `v1.0` on main 1a55e2a). **First released 2026-12-07** (imagery-fb-site cdd214e: `App-Builder-for-FutureBasic-Lite-2026-12-06.dmg`, 1.6 MB, ad hoc signed; the Lite button live). **Lite release, a DMG** (author, 2026-12-07: "let's generate the DMG and release it"): the site's Lite
       button downloads the newest release DMG by itself; `make_dmg.sh` rebuilds the site's clone. The script is built (Installing, above). Before, still: signed Lite licences from
       the License Server, the production key, payments; then post the DMG.
4c. [ ] **Doing** - The Apple Developer Program for the LLC (D-U-N-S, Developer ID, notarization) - parked 2026-11-28,
       taken up 2026-12-11 (author: "figure out how to get it into the AppStore, and get it signed as well"). 1.1's
       DMG signed and notarized: `docs/design/Distribution Design.md`, section 1. Product images.
4e. [ ] **Planning** - **The Mac App Store** (`docs/design/Distribution Design.md`, section 2): the App Sandbox
       (workspace and chosen files through security-scoped bookmarks), Professional as an in-app purchase (StoreKit;
       App Review 2.4.5 (vi): no licence keys), git in the sandbox, generated scripts and quarantine, packaging an
       FB-built app for upload. Proposed: Lite alone first, free; the author decides.
4f. [ ] **Planning** - Staple the app itself as well as the DMG (a second notarization), so its first launch needs no
       network.
4d. [ ] **Planning** - Licence bit 10, PDF Designer (with the module).
5. [ ] **Planning** - The `appbuilderfb://` URL scheme and the `.fblicence` document type.
6. [ ] **Doing** - License Server (its own repository): App Builder and the free modules in its catalog (its L39, done,
       App Builder inactive until it can sell); Stripe payments in test mode and subscription renewals (its L3, L5, done
       2026-11-29); still: PayPal, signed `app_builder_fb` licences, the `/appbuilder` page, the licence delivered back
       to the app, activations (its L38).
7. [ ] **Planning** - The author: make this repository private; public repositories for LogicBank for FutureBasic, the
       SQL Generator and the Web Toolkit.
8. [ ] **Planning** - The release: the signed, notarized app, downloaded from the License Server.
9. [ ] **Planning** - **The gate before Professional goes on sale** (author, 2026-12-11: "before releasing a
       Professional edition, I know we need to enable License-Server for App Builder for FutureBasic license and
       payment"). In the License Server's repository: `app_builder_fb` made active; signed Professional licences
       (ES256, the private key whose public half is in `Licence.incl`); the `/appbuilder` page with its upgrade and
       account pages; Stripe (live) and PayPal; the licence delivered back to the app (link or `.fblicence` file, item
       5); activations per Mac (its L38). Here: the site's Professional button from *Coming Soon* to the order page
       (`APP_BUILDER_RELEASED` in `tools/make_site.py`), and the posts' "coming" lines changed. Until then the FB list
       post (`docs/FB List Post - App Builder Professional.txt`) introduces Professional as not yet on sale.
       The License Server's plan (2026-12-11): its `docs/plans/APP_BUILDER_FB_SALES.md`, backlog L40.
       Decided (author, 2026-12-11: "Professional includes all Professional features, subscription (monthly) paid
       annual. three tiers"): Professional `0x07FF` (bits 0-10) in every tier; three tiers by seats; priced monthly,
       billed yearly. Still open: tax, the grace days, a trial.

## Sample applications - the whole lifecycle, use case by use case (author, 2026-11-26)

Each use case is a SQLite database first; App Builder generates its app; built and run on a Mac; published on the site;
announced on the FutureBasic list. Parts per sample: `README.md` (use case, user stories, model, rules), `schema.sql`,
`lookup.sql`, `sample.sql`, `purge_sample.sql`, `build_db.py`, `<name>.sqlite`, the rules with `test_rules.py`
(`--prove`), and `Rules.incl` (the same rules in FB).

| Sample | Database | App on a Mac | On the site | Posted |
|---|---|---|---|---|
| Telecom - travel plans priced from roaming agreements | Complete (39 rules) | Doing (S-07 to S-17) | Planning | Planning |
| Flight planner - VFR in New England | Complete (104 rules) | Planning | Planning | Planning |
| National customs clearance - Bermuda | Complete (93 rules) | Planning | Planning | Planning |
| Asset management for oil and gas | Planning | Planning | Planning | Planning |

- [ ] **Doing** - Telecom on a Mac: the Start here test cases (S-07 to S-17).
- [ ] **Planning** - The site: a page per sample - what it is, its user stories, screenshots, the download.
- [ ] **Planning** - Telecom: its pages in the Page Designer (a Travel Planner page); its Map view.
- [ ] **Planning** - Professional: Flight Service filing, simulated in the ALS project
      (`docs/design/Flight Service Filing Design.md`).
- [ ] **Planning** - Automatic release in the generated app (and in ALS for Professional).
- [ ] **Planning** - Flight planner: build it on a Mac; its Map view.
- [ ] **Planning** - Customs: build it on a Mac; release the red-lane entry after an inspection.
- [ ] **Planning** - Oil and gas assets: the database and its rules; simulated devices first.
- [ ] **Planning** - Purge sample data from a generated app or the Studio (the sample's `purge_sample.sql`).

## Record Files for FutureBasic (author, 2026-11-27; `design/Record Files Design.md`)

- [x] **Complete** - The module: record files and B-tree indexes (tested here); the example timed against SQLite.
- [ ] **Planning** - Build and run `src/RecordFilesExample` on the Mac: the table of times; the reference on its files.
- [ ] **Planning** - A stop in the middle: Force Quit during a Run, open again - recovered, Check sound.
- [ ] **Planning** - Record checksums, before it is offered in App Builder.
- [ ] **Planning** - App Builder: "Record files with B-tree indexes" as a data choice beside SQLite.
- [x] **Built (2026-12-05; to test on the Mac: TEST_SCENARIOS H-06)** - Long text in record files: a memo file (`Record Memo.incl`, blocks of 512 bytes chained, a free
  list; the record keeps the first block's number), so paragraphs have no 255-character limit (author, 2026-12-05:
  a curriculum app's paragraphs). Design: `design/Record Files Design.md`, "Long text: a memo file".

## The FutureBasic site (`features/SITE_FEATURE.md`)

- [x] **Complete** - Live on GitHub Pages; honest downloads; the brief stored unlinked (2026-11-28 to 29).
- [ ] **Planning** - Download counts (GoatCounter, or GitHub Release assets).
- [ ] **Planning** - The custom name: `fb.imagery-business-systems.com` as a CNAME, then `SITE_URL` and
      `ABOUT_IMAGERY_SITE` back to it.

## Ideas (not planned yet)

- **An Imagery menu bar launcher** (author, 2026-11-27): one Imagery icon in the menu bar listing the Imagery
  FutureBasic apps installed, launching or bringing each forward. Questions: a separate app or part of the Studio;
  which apps it lists; a status item as an App Shell option.
- **National customs clearance** as a separate application (author, 2026-11-26): any country's customs service;
  pre-clearance (transponders, pre-cleared drivers, seals, registered routes).
- **Asset management for oil and gas** (author, 2026-11-26): assets on a map, maintenance, an IoT interface (simulated,
  then Raspberry Pi / Arduino).
- **Flight planner for amateur pilots** (author, 2026-11-26, with Rahul): aircraft on a MapKit map moving with heading
  and altitude.
- LogicBank for FutureBasic: offer it back to Val Huber's project (Waiting on the author).
- The ALS model's relationships make a Lite app possible from an ALS project too (its `database/db.sqlite`).
