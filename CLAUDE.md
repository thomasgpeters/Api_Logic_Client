# Api Logic Client — App Builder for FutureBasic

The product's name is **App Builder for FutureBasic** (shown in the app; `Branding.incl`).
The Studio's Application Support folder is `App Builder for FutureBasic` (author, 2026-11-26:
the product is "App Builder for FutureBasic", without "Imagery" - the FB community knows the tool,
not the company; earlier folders, `Imagery LogicBank Studio for FutureBasic` and `Api_Logic_Client`,
are moved over on first launch). Imagery LogicBank Studio is a different product (C++/Wt). The built app
is **Studio for FB** (`src/AppBuilder/Studio for FB.fbeproj`, author 2026-11-26). The repository keeps
the name Api_Logic_Client until the author renames it (backlog).

A **FutureBasic** (FBE, macOS/Cocoa) generator. It reads an API Logic Server
(ALS) project's model (`/metadata?include=attributes`) and generates a complete
FutureBasic app for it: XIB screens, an ALS JSON:API client, and logic binding
the API to the UI. Northwind is only the test model; any ALS project is the target.

The author's general preferences mention C++/Wt and Bootstrap — they do **not**
apply here. What carries over: keep code modular, and keep appearance
theme-able (generated XIBs use macOS system/catalog colors, so light and dark
mode work without extra code).

## Repo layout
- `src/AppBuilder/` — the FB project (`Studio for FB.fbeproj`, which builds Studio for FB.app): open it in the FB
  editor. Its `data.fbproj` (inside the `.fbeproj` bundle) is the build order: an
  `.incl` must come *before* any file that calls it (FB needs definition before use).
  - `Pill Buttons.incl` — Mac-style pill (capsule) push buttons: AppKit's capsule on macOS 26, drawn by the layer on 15; identical to `src/Runtime`'s copy.
  - `Branding.incl` — the product name and the Imagery logo (`ImageryLogo` follows light/dark); `imagery_logo.png` / `imagery_logo_white.png` are the canonical files, never edited.
  - `API Interface.incl` — ALS connectivity for the generator itself (metadata fetch).
  - `SQLite Access.incl` — our own minimal SQLite declarations (open read-only, prepare, step, columns).
  - `SQLite Model.incl` — the model from a SQLite file: columns, keys (`keyKind`), relationships.
  - `Type Mapping.incl` — the rules: control kind, FB type, size, Title, widths, plus the designer's adjustments (`design` per attribute, saved in `Design.json`).
  - `Page Parts.incl` — a page's parts as the generated app names them (Professional): `PagePartName`, `PagePartNib`, the part tag constants; `PagesRows` (a page's parts and text blocks in order).
  - `XIB Generator.incl` — Form and List parts per entity, and per page part (`XibGeneratePart`); `Model Tags.incl`; model entries. When the app is made of the pages designed (`XibDesignedPagesUsed`, Professional) only the parts' XIBs are written and listed (author, 2026-12-06); the entities' tags stay in `Model Tags.incl` for the bindings.
  - `Binding Generator.incl` — `<Entity> Binding.incl` (record ↔ Form, records → List; the `...At` functions take a Form's or table's tag, so a page part uses the entity's binding).
  - `Studio Library.incl` — the runtime and templates in the workspace (`workspace/Runtime`, `workspace/Templates`): installed from the repository folder, updated from the Model menu; also `AppSupportFolderURL`.
  - `Licence.incl` — the licence: ES256, verified offline (Security framework; its calls declared at the top of `Licence.incl` itself, since FB's `Tlbx Security.incl` is newer than the author's FB), kept in the Keychain, `LicenceAllows( feature )`; `Licence Window.incl` — the Licence page (a page of the Studio's window: who, edition, dates, what it includes; Get the Free Lite Edition, a licence taken from the clipboard in one click, Enter Licence…, Upgrade, Renew) and the one Licence… menu item, `LicenceGate` on licensed commands (`docs/features/LICENSING_FEATURE.md`). The production public key is in `Licence.incl` (2026-12-07; its private half outside the repository, never here); the TEST key pair (`tools/licence_test_keys`) only signs the tests' licences.
  - `Edition.incl` — which edition the Studio generates: Professional when the licence includes it.
  - `App Generator.incl` — `AppGenerate`: Generate XIBs / XIB / Binding Code / App; `AppPageSpecs`: the app's pages - the pages designed (Professional, the navigation lists only them) or one per entity. Writes `App Pages.incl` and `App Associations.incl` (a designed page's associations: the parts filled from an earlier part's record).
  - `Web Generator.incl` — Generate > Generate Web App: `<project>/WebApp Lite/` (`WebApp Professional/`), a Web Toolkit app that answers browsers itself on 127.0.0.1:8090 (nginx only on a server), with `Start.command` / `Stop.command` - `Web Pages.json` (a page per entity, or the pages designed: Professional), `Pages.incl` (regenerated), `EventHandlers.incl` (the developer's, written once: every hook marked `CUSTOMIZE:`), `README.md`, the project file, the toolkit and the edition's web data layer (`docs/features/WEB_APP_FEATURE.md`; checked by `tools/check_web_app.py`).
  - `App Tests Generator.incl` — Generate App's tests, `<project>/<project>/Tests/`: the test plan (`Test Plan.md` / `.html`), the test project (`<App> Tests.fbeproj`: the app's data runtime with `src/Runtime/App Tests.incl`), `testharness.json`; templates `src/Templates/Tests/` (`docs/features/APP_TESTS_FEATURE.md`; reference `tools/app_tests_reference.py`, checked by `tools/check_app_tests.py`).
  - `Generate Progress.incl` — Generate App's progress sheet (the steps ticked, a bar, Done when finished).
  - `Project Workspace.incl` — workspace folders (`<project>/`, `<project>/FBapp Lite/` or `FBapp Professional/`: one folder per edition, `Edition.incl` `EditionFolderURL`, author 2026-12-11) and `Project.json` (project settings).
  - `Pages Model.incl` — the page designer's model (Professional): `Pages.json`, the parts, the associations proposed on a drop and between pages, the check; the FB port of `tools/pages_reference.py`.
  - `Page Designer State.incl` — the Pages view's one state (Professional): the pages, the page and part picked, the page focused, the line at the foot; every change through its fns, which save, check and post `PAGES_DID_CHANGE` - the list, the buttons and the canvas observe it.
  - `Page Designer Canvas.incl` — the Pages view's canvas (the `ViewSC` in `PagesView.xib`): the pages as white cards (the title at the top right, the entities in bold; start page or opened from), connectors for the navigations, only the page focused and its navigations when one is; draws the state and observes it.
  - `Page Editor.incl` — the Page editor, `PageEditor.xib`, a sheet: Add Page…, Add Entity…, Change Entity…, Page Details… (title, primary entity, opened from, shown as, navigation, follows, header, footer, tags, attributes as checkboxes made in code), Add Text… / Edit Text… (a label or paragraph and its position); OK changes the state.
  - `Page Designer.incl` — the Pages view (Professional, Project > Customize > Pages; `PagesView.xib`): the Pages list (not editable; a click focuses the page, a double-click opens Page Details…, right-click: Page Details…, Delete Page…), the buttons (Add Page…, Add Entity…, Show All), the canvas's mouse and right-click menu, the commands; FB and its Cocoa toolbox only (author, 2026-12-06).
  - `New Project.incl` — the New Project view (`NewProjectView.xib`): name + SQLite database → a project (the lite edition's catalyst); the ALS form is one button away.
  - `Project Settings.incl` — the Project Settings view (`ProjectSettingsView.xib`): the About text (≤ 250 chars, the app's `Credits.rtf`) and branding (logo, tag-line, copyright for the app shell).
  - `Derived Attributes.incl` — the attributes a rule computes (Rules.json, an ALS project's logic read as text, kept as `ALS Model/logic.py`), marked `"derived"`: Read-only in the app, never sent on a save (`tools/derived_reference.py`).
  - `Rules Bridge.incl` — Import / Export Rules (declare_logic.py; still "coming") and `Studio Rules.incl` on Generate App, from `Rules.json` (rules that no longer fit the model written switched off).
  - `AI Connector.incl` — Claude through Anthropic's Messages API: the key in the Keychain, the request (structured output, fallbacks), the answer.
  - `Rules Model.incl` — rules as sentences: the model as text for the prompt, the answer's rules, the check, `Rules.json`, `Studio Rules.incl` with its helpers (the FB port of `tools/rules_ai_reference.py` and `rules_bridge.py generate`).
  - `Rules Page.incl` — the Rules page (Project > Customize > Business Rules, ⌘4): a sentence, Translate, approve; the project's rules (`docs/features/RULES_AS_SENTENCES_FEATURE.md`).
  - `ERD Generator.incl` — Model > Show Model Diagram: `<project>/Model ERD.html` from the `Templates/ERD` page, the model and `Rules.json`.
  - `Project Tiles.incl` — the Welcome page's projects as tiles (three across: the target's icon, name, description, created and author) and the search above them; a List / Tiles switch.
  - `Recent Projects.incl` — the Recent Projects list (`Recent Projects.json` in Application Support, 200 kept), shown on the Welcome view, filtered by the search.
  - `Settings Window.incl` — App Builder > Settings… (⌘,): the Workspace (its folder: Choose…, Default, Show in Finder; `StudioWorkspaceURL`) and the Default project view (List or Tiles).
  - `ALS Model.incl` — an ALS project's model, parsed as text (never run): `database/models.py`, else `app_model.yaml` / `admin.yaml` (attributes, keys, relationships, display column).
  - `ALS Project.incl` — where that model is: an ALS project folder, a model file, or a public GitHub repository (raw.githubusercontent.com); the copy in `<project>/ALS Model/`; the ALS model -> the Studio's.
  - `Open ALS Project.incl` — the API Logic Server Project view (`ALSProjectView.xib`): point at the ALS project (tabs: Folder or File - Choose… or drop on a subclassed view; Git - GitHub or another Git server, cloned with git; Running Server) → a project (the Professional catalyst).
  - `Project Actions.incl` — Open Project, model loading, entity definitions, design load/save, generate commands.
- `src/CleanApp/` — a project the FB editor created (author, 2026-11-24): the reference for project
  settings (`Settings2.plist`: SDK, architecture, minimum macOS) and the starting point of new example
  projects (its Hello button and menu were removed at the author's request, 2026-11-25). Keep the
  Studio's, the template's and Test_Xib_View's settings in step with it.
- `src/SQLGeneratorExample/` — the SQL Generator shared on its own (MIT): the module, a SQLite runner,
  eighteen examples on a CRM database (lists, JSON, quotes, dates, an image and CSV among them, each annotated with the module functions it calls), a Help window and About box; README, LICENSE, a draft post for the FB
  list (`docs/features/SQL_GENERATOR_FEATURE.md`). Its module files stay identical to `src/Runtime`'s
  and Test_Xib_View's (`run_tests.sh` checks).
- `src/LogicBankExample/` — LogicBank for FutureBasic shared on its own (MIT): the module (Logic *.incl, Data Model.incl,
  identical to `src/Runtime`'s - `run_tests.sh` checks), `Data Memory.incl` (the data layer in memory), an example on
  Customer / Order / Item with no database, a Help window with the user guide, README, LICENSE
  (`docs/features/LOGICBANK_MODULE_FEATURE.md`; its story is checked by `tools/logicbank_example_reference.py`).
- `src/Shared/` — files shared by the free modules' sample apps, identical in each (`run_tests.sh` checks): `About Imagery.incl`
  + `About Imagery.txt` + the logos - the *About Imagery Business Systems* window (`docs/design/Free Modules Design.md`).
- `src/WebToolkit/` — Web Toolkit for FutureBasic (working name, MIT): web apps in FB behind nginx (FastCGI). The core
  (`Web Server/Session/Widgets/Render/Events.incl`) knows no data model; `Web Binding.incl` (optional) binds forms and
  tables through LogicBank for FutureBasic; `Resources/web.js` (AJAX, the page lifecycle) and `web.css` (themes);
  `Template/` (the app template: the developer writes `Pages.incl`). `src/WebToolkitExample/` (Orders) is built from it.
  `Web Layout.incl`: pages laid out in XIB files (`.webxib`), rules in `tools/web_layout_reference.py`, its Objective-C
  compiled here with GNUstep (`tools/check_web_layout.py`); `Layout Tool/Layout Tool.html` lays them out (`tools/check_layout_tool.py`).
  Copies are identical (`run_tests.sh`); `tools/web_toolkit_reference.py` tests web.js (`docs/features/WEB_TOOLKIT_FEATURE.md`).
- `src/RecordFilesExample/` — Record Files for FutureBasic (working name, MIT): `Record File.incl` (fixed-size records in
  random-access files, FB's `open "R"`), `Record Index.incl` (B-tree index files; C between the markers "record index
  core", tested by `tools/check_record_index.py`), `Record Memo.incl` (long text beside a record file: 512-byte blocks
  chained, a free list - no 255-character limit; an order's note), Customer / Order / Item timed against SQLite. Formats and the App
  Builder option: `docs/design/Record Files Design.md`; `tools/record_files_reference.py` reads the three formats (`--test`: the memo file).
- `src/CollectionViewExample/` — Collection View for FutureBasic (MIT, for the FB list): repeating views the Apple way -
  `Collection View.incl` (an NSCollectionView's data source, flow layout and selected ring in a small Objective-C class;
  `CVTilesMake` / `CVTilesSetItems` / `CVTilesSetActions` / `CVTilesSetColumns` in FB), `TileItem.xib` (one
  `NSCollectionViewItem`, its fields bound to `representedObject`), twelve sample tiles. FB's toolbox wraps the view
  but not its data source (`docs/reference/XIB Reference.md` -> *Repeating views*; LESSONS 12b).
- `src/iOSShell/` — Imagery Shell (MIT): a Swift / SwiftUI app with a WKWebView that shows a Web Toolkit app and
  answers its phone-service buttons (location, photo, scan, Face ID, share, haptic) through the bridge web.js calls;
  configured by `Shell.json`; made into an Xcode project as its README says (not compiled here). Design:
  `docs/design/iOS Design.md`. The developer's side stays FB: `WebNativeButton` in `Web Widgets.incl`.
- `src/ResponsiveWindowExample/` — Responsive Window (MIT, for the FB list): a plain window laid out in a XIB that
  follows its size - one `.fb` (single-file build), its `Window.xib` (Address and Contact Information groups, each a
  read-only heading over its fields; Save pinned to the bottom right), a README with the hierarchy and the rules; the
  post: `docs/FB List Post - Responsive Window.txt`. `tools/check_xib_layout.py` checks its XIB.
- `src/OutputWindowExample/` — Output Window (MIT): which window FB's tag functions look in, with three windows in three
  XIBs (`Main.xib`, `Inspector.xib` with its own tag 10, `Settings.xib` with none): a naive read gets the wrong text or
  "Control 10 does not exist in window 3"; `Output Window.incl` names the window (`OutputWindowBegin` / `End`,
  `OutputWindowStringValue`). One page (`Output Window.fb`, single-file build), the include, the XIBs, a README.
- `testing-harness/` — Imagery Testing Harness, a git submodule of **thomasgpeters/Imagery-Test-Harness** (public, MIT;
  C++17 and ncurses, its own CMake project; pinned to a commit on its `main`, author 2026-12-06: "I want it as a sub
  module"; `tools/update.sh` and `git submodule update --init` fetch it; change it in its own repository, then move the
  pointer here): each application is a testing suite (App Builder, Studio, Service Center, ...), loaded one at a
  time or many at once from a folder; its test cases imported (testharness.json, Python unittest / pytest, ctest, test
  scripts, make, npm) into categories (Unit, UI, Lint, Database, Integration, End-to-end, Build, Other) and run from one
  screen: badges, a spinner, a progress bar, FIGlet banners (ALL PASSED / N FAILED). Its README says how;
  `ctest --test-dir testing-harness/build` tests it. This repository's own `testharness.json` makes it the App Builder
  Testing Suite (22 cases, each `tools/run_tests.sh --only TEXT`).
- `src/MacTests/` — single-file FB programs that answer a question on a Mac before a feature is built on it (`MapKit Points Test.fb`: how FB serves MapKit's point views); see `docs/TESTING.md`.
- `src/Professional/` — the Professional edition, in this repository for now (author, 2026-11-25; a private
  repository when it is sold): `DataObject_JSONAPI.incl` (the SQL Generator's JSON:API side: the same
  statement dictionaries -> ALS requests, on the model `src/AppBuilder/ALS Model.incl` reads). The contract: `docs/design/ALS Contract.md`;
  references and tests: `tools/als_contract.py`, `tools/jsonapi_reference.py`, `tools/models_py_reference.py`.
  `als-extensions/` - what a Professional app needs in the ALS project, installed once (`install.sh`): `api_discovery/imagery_save_all.py`,
  `POST /api/imagery/save-all`, a designed page's Save (header and rows, any entities) in one transaction with the rules (Python: it runs
  in the ALS server, not in anything FB builds; `docs/features/PAGE_EDITS_FEATURE.md`, tested by `tools/check_save_all.py`).
- `src/Runtime/` — our FB code copied into every generated app. Not bundled into the Studio
  (author, 2026-11-24): `Studio Library.incl` copies `src/Runtime` and `src/Templates` into the
  workspace (`workspace/Runtime`, `workspace/Templates`) the first time they are needed, and on
  *Generate > Update Runtime and Templates*, and on every Generate App while the Studio runs from its
  repository (so apps never get a stale runtime) - a released app carries its own copy in `Contents/Resources/Library` (`tools/make_dmg.sh`); generation copies from there. The list is `AppRuntimeFiles`:
  - data runtime — `Data SQLite.incl` (our SQLite declarations, transactions), the author's
    DataObject query builder (`DataObject.glbl`, `DataObject_Super.incl`, `DataObject.incl`,
    kept identical to Test_Xib_View's), `Data Model.incl` (Model.json entities),
    `Data Records.incl` (fetch / parent / children / insert / update / delete), `Display Formats.incl` (a value as
    Model.json's `format` shows it: date, time, date and time, currency, percentage; `DisplayText` / `DisplayValue`,
    reference `tools/display_formats_reference.py`). The rules engine builds on it.
  - LogicBank for FutureBasic (clean-room) — `Logic Rules.incl` (declare, activate, order),
    `Logic Row.incl` (what a rule reads), `Logic Engine.incl` (LogicInsert / LogicUpdate /
    LogicDelete). Rules are FB functions registered with `@fn` and called through a C cast.
  - `App Data Lite.incl` — the app's data interface (list / save / remove / login, answers in `AppDataDone`), Lite edition: SQLite + the rules engine.
  - `App Shell.incl` — the generated app's frame: nav bar, header, footer, pages, theme menu (`features/APP_SHELL_FEATURE.md`); a part's header and footer, a page's labels and paragraphs (`ShellTextBlock`, `features/PAGE_TEXTS_FEATURE.md`); a page opened from another: the Open <Page> button on a card (`ShellCardLink`), Back (`ShellSetBack`), `ShellAddPage`'s nav flag; its buttons are pills (`Pill Buttons.incl`, `gThemePillButtons`).
  - `App Settings.incl` — the app's Settings… (⌘,): the window; its part is the edition's - `App Settings Database.incl` (Lite: the database's folder - Choose…, Default, Show in Finder; user default `Database Folder`, read by `Data Model.incl`) or `App Settings Server.incl` (Professional: the API Logic Server's address - Use, Default; user default `Server URL`); it answers through callbacks, so the app's templates need nothing.
  - the web app (Generate Web App): `Web App Pages.incl` (the pages from `Web Pages.json`, their events), `Web Data Lite.incl` (no sign-in; the data is Data Records and LogicBank), `Web Data Professional.incl` (the same data functions over the API Logic Server, a request that waits, the Sign In card); copies of the Web Toolkit's files and `web.js` / `web.css` (identical to `src/WebToolkit`'s, `tools/check_web_app.py`); `leaflet.js` / `leaflet.css` / `Leaflet LICENSE.txt` (Leaflet 1.9.4, BSD-2-Clause, as published; a Professional web app's Map part, `WebMap`).
  - `App Data Professional.incl` — the app's data interface, Professional edition (the same functions as `App Data Lite.incl`): every list, save and delete through the API Logic Server (`ALS Client.incl`), one request at a time, S_CheckSum on updates; the rules run on the server (`docs/features/PROFESSIONAL_DATA_FEATURE.md`). A Professional app's runtime: `Data Model.incl`, `ALS Client.incl`, this file, the shared files (`Edition.incl` lists them).
  - `App Sign In.incl` — the Professional app's sign-in (when the ALS project has security on, `Project.json` `alsSecurity`): branded with the project's sign-in logo (Project Settings; Imagery's by default, `Templates/App/SignInLogo.png`) and copyright; ALS's login gives the token; a password the user asks to remember is kept in the macOS Keychain only, while ALS keeps its own hash and does the authentication.
  - `App Tests.incl` — the app's automated tests (Generate App's `<project>/Tests/`): every entity's list, a record added, read back, changed and deleted, sum and count totals, through the app's data interface; `App Tests Lite.incl` (a copy of the database, the rules) / `App Tests Professional.incl` (the server, sign-in).
  - `Binding Support.incl`; `Auto Complete.incl` (a foreign key as a text field that finds the parent record as you type: the list under or over the field, the key kept behind the scenes; its settings in App Builder's row under the Control popup); `Record Popover.incl` (a lookup Dropdown's info button: the chosen parent's details in a popover); `List Notes.incl` (a notes column - long text, a Text area - as a small note symbol, the note in a popover with Done; the web: Web Render.incl's note cells and web.js's overlay; `features/LIST_NOTES_FEATURE.md`); `List Lookups.incl` (a List's foreign key shown by its parent's name, and a name typed over it in a grid or the Row Editor finds the key); `List Paging.incl` (a List a page at a time: First / Previous / Next / Last, "Rows 1-50 of 830", the Max rows field; long text wraps, the row grows); `Record Tiles.incl` (a List's records as tiles, three or four across: the name as a subheading, other fields smaller; a Grid / Tiles switch in the List card's title row); `Record Map.incl` (Professional apps only: a Map part - a List part's records as pins on Apple's map over its List, a pin clicked chooses the record, the record chosen selects its pin; a Map following the driver by "same" shows all the driver's records); `Page Links.incl` (a designed page's parts: the records a part shows for the record of the part it follows - children, parent, same); `Page Edits.incl` (PD-5: an editable grid's rows, the operations a page's Save sends - upserts and deletes, one transaction: `AppDataSaveAll`); `Row Editor.incl` (a grid's row double-clicked, in a window of its own, saved on its own). `ALS Client.incl` is copied into Professional apps; `ALS Binding.incl` and `ALS App.incl` are not (the first ALS app shell, kept for the record).
- `src/Templates/Web/` — the web app's starting files (`Web App.glbl`, `Web App.main`, `Server Window.incl`, `Info.plist`, `nginx.conf`, `fastcgi_params`, the launchd plist), identical to `src/WebToolkit/Template`'s; copied only when missing.
- `src/Templates/AI/` — the Rules page's prompt (`Rules Prompt.md`) and the answer's JSON schema, copied into the workspace with the other templates so the prompt can be tuned there.
- `src/Templates/` — starting files for generated apps, copied only when missing
  (from `workspace/Templates`, see above): `ERD/Model ERD.html` (the model diagram page), `Project/Settings2.plist`, `App/EventHandlers.incl`,
  `App/Menus.incl`, `App/Theme.incl` (the colours), `App/Rules.incl` (the app's business rules). `Windows.incl` is generated from the model the same way (only when missing).
- `docs/research/` — domain research behind the samples (flight planning, customs clearance), with sources.
- `docs/design/` — `Web Toolkit Design.md` (feasibility: a standalone web server and UI in FB, replacing Wt; proof: `src/MacTests/Web Server Test.fb`), `Free Modules Design.md` (the SQL Generator and LogicBank for FutureBasic: free, each with a sample app and the About Imagery window; App Builder licensed), `Derived Attributes Design.md` (a rule's attribute stored in the database or computed in memory), `PDF Designer Design.md` (Professional module: templates designed in the FB app or Imagery MyDocuments, rendered by Imagery ECM (headless, no Wt), each template with its data format), `Page Designer Design.md` (Professional: pages composed from entities, a List or a Detail each, linked by the model's relationships), `Editions Design.md` (Lite and Professional: one app, two data layers, which rules belong to which edition), `Licensing Design.md` (one app, signed licences from the Imagery License Server, the Licence menu and upgrade), `Distribution Design.md` (the signed, notarized DMG: the Developer ID and notary steps; the Mac App Store: sandbox, Professional as an in-app purchase), `AI Assistant Design.md` (rules as sentences in the model's names, translated by AI into LogicBank for FutureBasic and ALS's declare_logic.py; controls suggested), `Flight Service Filing Design.md` (Professional: the simulated FAA filing interface in ALS), `App Shell Design.md` (the generated app), `Generator App Design.md` (the generator: workspace, settings, git), `Logic Engine Design.md` (LogicBank rewritten for FB: rules as FB code, the runtime engine, Imagery Logic Studio in the generator), `iOS Design.md` (FB apps on the iPhone: a hybrid app now - a Swift shell, the FB Web Toolkit app inside, the phone's services through a bridge; diagrams `Hybrid Lite.svg` and `Hybrid Professional.svg` drawn by `tools/make_hybrid_svg.py`; an iOS target generated from the same model later; FB's logic for iOS a question for the FB team).
- `docs/reference/` — `FB Coding Rules.md`, `FB Documentation Map.md`, `FB Reference Index.md`, `XIB Reference.md` (what a XIB is, FB's nib statements, how we write and check them).
- `docs/design/architecture.svg` — the end-to-end diagram, drawn by `tools/make_architecture_svg.py` (edit the script, not the SVG).
- `docs/controls/` — `Controls Catalog.md` (native controls, FB toolboxes, readiness).
- `docs/LESSONS_LEARNED.md` — the subtle problems we were caught by (symptom → cause → guard) and the hand-over checklist; read it before handing FB code over, add to it after every surprise (author, 2026-11-29).
- `docs/DOC_ONE_PAGER.md` — the one-page introduction (keep it true with the user guide).
- `docs/FB List Post.md` — the one post to the FutureBasic list for all the free modules (author: one post, not one each).
- `docs/USER_GUIDE.md` — the user guide (keep it true when what a user sees or can do changes).
- `docs/TEST_SCENARIOS.md` → `docs/TEST_SCENARIOS.pdf` (`tools/make_test_guide.py`) — the test scenario guide for testers: every feature, step by step, Pass / Fail (keep it true with the features).
- `docs/WEB_APP_GUIDE.md` (the web app for users: generate, start, use, stop) and `docs/WEB_APP_UAT.md` → `.pdf` (its
  user acceptance tests, `make_test_guide.py --source`); their screenshots are `docs/images/web/NN-name.png`, grey
  placeholders (`tools/make_screenshot_placeholders.py`) until the author saves real ones over them.
- `docs/features/` — one `<NAME>_FEATURE.md` per feature (how it works, where, decisions, verification).
- `docs/archive/` — kept for the record, not maintained (the first LinkedIn post, a dated summary report).
- `docs/ROADMAP.md` (phases), `docs/BACKLOG.md` (open items), `docs/DEVELOPMENT_LOG.md`
  (what was done and learned, newest first, with commits).
- `tools/` — `fblint.py` (checks FB sources and generated projects against the coding rules),
  `sqlite_model.py` (reference implementation of the SQLite model reader),
  `logic_reference.py` (reference logic engine + acceptance scenarios: `--test <db.sqlite>`),
  `make_logic_test.py` (builds the FB test project for the same scenarios, to run on a Mac),
  `rules_bridge.py` (declare_logic.py import / export, Rules.json check, FB rule generation),
  `make_hybrid_svg.py` (draws the hybrid iOS app's diagrams: Lite, Professional, five boxes for a first conversation, and `Delivery Simple.svg`: standalone, Professional, mobile),
  `make_web_app_svg.py` (draws `docs/design/Web App Professional.svg`: the Professional web app simplified - browser, FB web app, API Logic Server, database, App Builder),
  `make_pro_brochure.py` (One Design, Three Apps: the two-page PDF on the Professional web app, `docs/brochure/`, a download on the site's Professional page),
  `make_fb_brief.py` (the off-list brief for Brian and Bernie, `docs/brief/`: the opener, screenshots, the hybrid design; at most 5 pages),
  `rules_ai_reference.py` (rules as sentences: the AI request, its answer, the check; `--live` sends one with ANTHROPIC_API_KEY),
  `check_erd_page.py` (test: the model diagram page in headless Chromium),
  `check_app_pages.py` (test: the generated App Pages.incl lints with the runtime),
  `web_app_reference.py` (the web app: Web Pages.json, the parts' records, ids, fields), `check_web_app.py` (test: Generate Web App's project, Lite and Professional, lints with the runtime),
  `update.sh` (on the Mac, FB quit: the project files FB rewrites put back, other changes stashed, up to date with main),
  `make_dmg.sh` (on the Mac: the Lite DMG - the runtime and templates inside the app, signed (Developer ID or ad hoc), `dist/`; refuses the TEST licence key),
  `make_app_icon.py` (App Builder's icon, `src/AppBuilder/AppIcon.icns`, and the site's favicon, from the canonical logo's ib mark),
  `publish_site.sh` (on the Mac: the site built, checked, shown, then committed to imagery-fb-site's main and pushed - one step for new content),
  `make_site.py` (Imagery's FutureBasic site, fb.imagery-business-systems.com, built from the repository into `site/`; the videos on its home page (`VIDEOS`) live only in the site's repository, kept through a rebuild; tested by `check_site.py`), `licence_reference.py` (licences: issue, verify, the Mac test program), `logicbank_example_reference.py` (the LogicBank example's model, rules and story on the reference engine), `make_logicbank_svg.py` (its Help diagram),
  `make_sql_generator_svg.py` (draws `docs/design/SQL Generator Object Model.svg`), `svg_to_png.js` (an SVG as a 2x PNG, light colours: the example's Help diagram),
  `als_contract.py` (test: the API Logic Server contract, against a running server),
  `jsonapi_reference.py` (the SQL Generator's JSON:API side; test: same rows as SQL, against a server),
  `models_py_reference.py` (an ALS project's `database/models.py` read as text; test: against SQLAlchemy),
  `als_project_reference.py` (the Open ALS Project screen: folders, files, GitHub, the Studio model),
  `pages_reference.py` (the page designer, Professional: `Pages.json`, associations and links proposed, a page resolved, the page flow diagram; `tools/fixtures/northwind.sql`),
  `run_tests.sh` (every check that runs without a Mac). How to run each test: `docs/TESTING.md`.
- `samples/Northwind/metadata.json` — sample ALS `/metadata` response. `samples/Northwind/locations.sql` (ALS names) and
  `locations_classic.sql` add Latitude / Longitude to Customer, Supplier, Shipper (written and tested by `tools/geo_locations.py`);
  `NW_with_geolocation.sqlite` is the ALS Northwind with them applied (the Map part's test data).
- `samples/<Name>/` — the sample applications (author, 2026-11-26), one use case each: `Telecom` (a mobile carrier's travel
  plans priced from roaming agreements, 39 rules), `Customs` (Bermuda customs clearance, automated: FOB duty, manifest, risk
  lanes, release, bond, the port gate, 93 rules), `FlightPlanner` (VFR flights in New England: wind triangle, weight and balance, runways, weather, currency, go / no-go, 104 rules). Each: `schema.sql`; `lookup.sql` (reference data that stays) and `sample.sql` (the demo scenario) apart,
  as on the C++ side, with `purge_sample.sql`; `build_db.py` (every row through the rules, `--lookup-only`); the rules
  (`<name>_rules.py`, tested by `test_rules.py` and `--prove`) and the same rules in FB (`Rules.incl`).
  `samples/sample_loader.py` replays the SQL files through the rules.

One concern per file, aptly named — in `src/` and in what the generator emits.

Generated apps go to `~/Library/Application Support/App Builder for FutureBasic/workspace/<project>/FBapp Lite/` (or `FBapp Professional/`); the project's settings (`Project.json`, `Design.json`) to `<project>/`; settings will live in `~/Library/Application Support/App Builder for FutureBasic/`, secrets in the Keychain (see `docs/design/Generator App Design.md`). The app bundle is never written to. macOS only.

## Related repositories
- **thomasgpeters/FutureBasic_Documentation** (private) — the FB reference. See References.
- **thomasgpeters/Test_Xib_View** — the author's SQLite + XIB app ("Modern CRM"):
  the record/view pattern generated apps should follow, and the test bed for
  FB 7.1.x fixes. Its `Database/` folder builds `contacts.sqlite` from
  `schema.sql`/`seed.sql` or from an ALS model (`build_db.py --als`).
- **thomasgpeters/Domain-Driven-Design-Book** (private, read-only here) — the
  author's book on AI-assisted, domain-driven development. Its principles
  govern the generator: the model is the source of truth and generated code is
  disposable (§20.4), ubiquitous language (§2.2), the layer dependency rule
  (§5.3), Lite tier first then an infrastructure rewrite (§5.1, §10.1).
  See `docs/design/App Shell Design.md` → Principles.
- `futurebasic-apis` — outdated (pre-7.0.35); don't rely on it.

## Tools are FutureBasic; no Python in anything FB builds
The Studio's features and tools are written in FB (author, 2026-11-24). **No Python artifact goes
into the Studio's bundle or into a generated app** — no `.py` resource, no call to `python3`.
Python in `tools/` is only for references and tests that run here, where FB cannot
(`logic_reference.py`, `sqlite_model.py`, `rules_bridge.py`, `check_*.py`, `fblint.py`);
`rules_bridge.py` is the reference for its FB port (backlog).

## FB code rules (summary — full list with sources in `docs/reference/FB Coding Rules.md`)
These apply to hand-written code **and to everything the generator emits**.
- A fn that returns a value declares its type (`local fn X(...) as Type`); FB 7.1.4+
  treats untyped fns as `void` and rejects `end fn = value` in them.
- Comments are `//`, `/* */`, `///` or `rem`. Never `'` comments, never `'~'1`
  divider lines — the current translator rejects both.
- No `#build` in projects (single-file `.fb` programs only); compiler options
  such as `-lsqlite3` go in Build Settings.
- FB and its Cocoa toolbox first: Objective-C / C (`BeginCFunction`) only for what the toolbox lacks, the gap named in its comment (author, 2026-12-05).
- Verify every toolbox name/signature in FutureBasic_Documentation's headers, and check the header's date: a `Tlbx` header
  dated 2026 may be newer than the author's FB (declare the calls ourselves, as the top of `Licence.incl` does).
- Strings are NSString objects, never Pascal strings (255-character limit): `@"text"`, `@[ @"a", @"b" ]`,
  `CFStringRef`; no `Str255` / `Str63` types, no `a$` / `left$`. Only where FB needs one (`open "R"`, a fixed-size
  record's field, `include`). `fblint` reports each.
- `View…` functions take a view tag, never a window tag — use `_windowContentViewTag`.
- Cast CF types passed to `ObjectRef` parameters: `fn ObjectClassName( (ObjectRef)dta )`.
- `alert` button titles are an array; don't quit a Cocoa app with `end`.
- Avoid deprecated syntax (`globals "file"`, `proc`, `def*` letter ranges, `index$`, `TextLabelWithTag`).
- FB source files use classic-Mac **CR** line endings (convert to LF to edit,
  back to CR before committing). XIB, JSON, SQL and Python use LF.
- **A global does not keep its value alive** (FB's CF types are plain pointers): use a local when one function is enough;
  otherwise keep the value with the module's Kept fn (`LicenceKept`, `DataKept`, `WebKept`). `fblint` reports an object global set from a fn and not kept.
- **Style** (for readers in other editors; the FB editor indents): a header comment in every file; spaces inside a
  call's and a condition's parentheses (`fn Name( a )`, `if ( x )`); no tabs; a space after `//`; no commented-out code.
  `fblint` reports each (`docs/reference/FB Coding Rules.md`, Style).
- Logging is gated: every `NSLog` - errors too - is `if ( isLoggingOn ) then NSLog( ... )`. `isLoggingOn` is NO by default,
  declared in the app's own globals (generated apps: `App Globals.glbl`, a template; the Studio: `My Globals.glbl`;
  the examples: their `.glbl`). `fblint` reports an ungated `NSLog` (single-file `.fb` tests, whose output is their log, are exempt).

## Data rules (SQLite and ALS)
- `sqlite3_open` silently **creates an empty file** when the database is
  missing: create the schema first (or check for the tables), or every query
  fails to prepare ("statement is NULL").
- Queries must match the schema exactly; keep the schema in one place
  (`schema.sql`) and add columns to existing databases with
  `ALTER TABLE … ADD COLUMN` (harmless when it already exists).
- When a prepare fails, log `fn SQL3ErrorMsg( db )` and the SQL text, not just "NULL".
- Numeric columns (SQLite REAL/INTEGER, ALS numbers) arrive as NSNumber and
  JSON nulls as NSNull: show them with `ControlSetObjectValue`, not `ControlSetStringValue`.
- ALS: JSON:API under `/api/<Resource>`; login tries `/api/auth/login`, then
  `/api/authentication-User/login`; `/metadata` carries no primary-key information.

## Licensing
- Never copy FB toolbox files into generated projects or other public repos —
  they are FB-team code with no redistribution license; generated apps use the
  user's FB install. Generated projects contain only our own code.

## Workflow
- **Show the work as a checklist** (author, 2026-12-06: "nice checklist, can you use that from now on?"): any piece of work
  with more than one step gets the session's task checklist, one item per step, marked in progress and done as it goes.
- **Nothing can be compiled here.** The author builds in FutureBasic on a Mac
  and pastes the Build Log or run-time alerts; treat those as the test results.
  Before handing over FB changes, run `tools/run_tests.sh` (lint, logic scenarios, every rule
  proven, the FB test project) — `docs/TESTING.md` lists every test, also the Mac-only ones.
  Then go through the checklist at the top of `docs/LESSONS_LEARNED.md`.
- Work on branch `claude/dazzling-darwin-awec2o` in each repo; the author merges
  via pull requests. After a merge, bring the branch up to date by merging
  `origin/main` into it (force-pushing is not allowed), then push.
- **To update the author's Mac after a merge, give one instruction: quit FutureBasic (Command-Q), then
  `tools/update.sh`** (author, 2026-11-29: "more explicit instructions ... I am in a time crunch"). It refuses while
  FB runs, puts back the projects' `data.fbproj` / `Window.plist` (FB writes its in-memory file list over them when
  it saves, dropping files added since: "Unknown function"), stashes other local changes, and fast-forwards to
  origin/main. If a report repeats errors already fixed, the checkout is stale or FB rewrote the project: the same
  instruction.
- Fix root causes in the shared pattern too: a bug found in Test_Xib_View
  usually exists in `src/AppBuilder/` or `src/Runtime/` (and vice versa).
- Keep the docs current with each change: add or update the feature's
  `docs/features/<NAME>_FEATURE.md`, add a `docs/DEVELOPMENT_LOG.md` entry (newest
  first, with commit hashes and discoveries), tick or add `docs/BACKLOG.md` items,
  and move `docs/ROADMAP.md` status.

## References
- **Primary: https://github.com/thomasgpeters/FutureBasic_Documentation**
  (private, ~54 MB): the current FB reference manual (`FBHelp/`), all toolbox
  headers (`Toolboxes/Headers/`) and 587 examples (`FB Examples/`), FutureBasic 7.1.6 (the author's FB since
  2026-12-04; the previous set in `older/`; the latest help pages, 2026-12-11, in `FBHelp/Resources/English.lproj`, the ones before in `Old English.lproj`). Clone it
  beside this repo and read it in chunks; `docs/reference/FB Documentation Map.md` says
  where things are.
- `docs/reference/FB Reference Index.md` maps keywords to reference pages (same page names
  locally). The online manual is the fallback:
  https://www.brilorsoftware.com/fb/documentation/FBHelp/FBHelp.htm (bot
  protection; fetch single pages only; needs the `Api_Logic_Client` environment).
- FB release notes (breaking changes):
  https://www.brilorsoftware.com/fb/pdfs/releasenotes.pdf.
