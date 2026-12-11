# Professional edition: every feature asked for, and where it stands

Compiled 2026-12-10 from `docs/BACKLOG.md`, `docs/ROADMAP.md`, `docs/DEVELOPMENT_LOG.md`, `docs/features/`,
`docs/design/` (Editions, Page Designer, iOS, PDF Designer, Map View, Licensing), `src/AppBuilder/Edition.incl` and
`src/AppBuilder/Licence.incl`. The section "Announced vs built" at the end compares this with what the site and the
posts say.

App Builder for FutureBasic is one app in two editions. **Lite** is free and needs no licence: it builds a two-tier
Mac app over a SQLite database, with the rules run in the app by LogicBank for FutureBasic. **Professional** needs a
licence (`Licence.incl`: feature bits 2-8; `Edition.incl`: `EditionProfessionalAvailable` is
`_licenceFeatureProfessionalRuntime`). It keeps everything Lite does (author, 2026-12-05, "P2") and adds three tiers:
the app reads an existing API Logic Server (ALS) project and does every list, save and delete through its JSON:API,
with the server's sign-in and rules (`App Data Professional.incl`, `ALS Client.incl`, `App Sign In.incl`,
`App Settings Server.incl`), plus the page designer, the Professional web app and, later, mobile, documents and
server-side rule features.

Status labels:

- **Built, verified on a Mac** - the docs say the author ran it on a Mac, or a Mac test passed.
- **Built, Mac test pending** - built and checked here (lint, Python references, headless tests), no Mac result yet.
- **Doing** - in progress.
- **Planned** - designed or agreed, not started.
- **Idea** - mentioned, not planned.

Most "pending" items are in the author's Professional test project (MyNW, Northwind on ALS with security on), which
builds and was "smoke tested" (author, 2026-12-10); the numbered scenarios (`docs/TEST_SCENARIOS.md` S-29 to S-47)
have no results recorded yet, so each feature is marked pending until its scenario or a report names it.

## Data and server (ALS)

| Feature | Asked | Status | Where |
|---|---|---|---|
| Professional data layer: list (paged to `meta.total`), get, insert, update, delete through ALS's JSON:API, one request at a time, answers on the main thread | 2026-11-25 ("we must not fall behind" on multi-user, three tiers); P3+P4 2026-12-05 | **Built, verified on a Mac** (MyNW's Invoice page shows an order and its lines through ALS, author 2026-12-07: "that fixed it") | `features/PROFESSIONAL_DATA_FEATURE.md`; BACKLOG Professional edition |
| P2: a Professional app keeps every Lite feature; only the data layer, Settings part and rules differ | 2026-12-05 | **Built, Mac test pending** (S-31) | `design/Editions Design.md` P2 |
| Optimistic locking: `S_CheckSum` kept per record and sent with each update; the server's answer merged | 2026-12-05 | **Built, Mac test pending** | `features/PROFESSIONAL_DATA_FEATURE.md` |
| A stale checksum explained to the user (another user changed the record); Refresh re-reads the server | 2026-11-25 list | **Planned** | BACKLOG Professional edition ("Multi-user") |
| Read an existing ALS project: its folder, its model file (`database/models.py`, `app_model.yaml` / `admin.yaml`), a public GitHub repository | 2026-11-25 | **Built, Mac test pending** (BACKLOG "Doing"; the reader is tested here against SQLAlchemy) | `features/ALS_PROJECT_FEATURE.md` |
| ALS project from another Git server (cloned with git) - a tab on the API Logic Server Project page | 2026-12-05 | **Built, Mac test pending** | DEVELOPMENT_LOG 2026-12-05 "Folder or File, and Git" |
| New project from a running server: sign in with the typed credentials, `/metadata`, then the server's `admin.yaml` for relationships, keys and display columns | 2026-12-06 ("we're not getting the relationships using the /metadata URL") | **Built, Mac test pending** (a crash on sign-in was fixed after the author's report) | DEVELOPMENT_LOG 2026-12-06 (three entries) |
| The server's base URL in the generated app's Settings (Use, Default), changeable without regenerating | 2026-12-05 (P5); 2026-12-06 ("repointed at another API Logic Server of the same model") | **Built, Mac test pending** (S-30, S-34 step 9) | BACKLOG Professional edition P5; `App Settings Server.incl` |
| `POST /api/imagery/save-all`: a page's upserts and deletes, any entities, one transaction with the project's LogicBank rules (an ALS extension, `install.sh`) | 2026-12-07 ("the rows are then also saved in the transaction"; "should be an upsert") | **Built, Mac test pending** (12 checks pass here against a live ALS 17.5.55 Northwind; the app's use of it waits on S-35) | `features/PAGE_EDITS_FEATURE.md`; `src/Professional/als-extensions` |
| The SQL Generator's JSON:API side (`DataObject_JSONAPI.incl`): the same statement dictionaries as ALS requests | 2026-11-25 | **Built, Mac test pending** (not in a generated app's runtime list) | BACKLOG Professional edition; `src/Professional/` |
| The ALS contract measured against a running server | 2026-11-25 | **Built, Mac test pending** (a document and a Python test that run here; no Mac needed, listed for completeness) | `design/ALS Contract.md`, `tools/als_contract.py` |
| Lookups narrowed by a parent filter (today all rows are read) | 2026-12-05 | **Planned** | `features/PROFESSIONAL_DATA_FEATURE.md` "Not yet" |
| From the LogicBank Studio review: a client key on every POST (UUID / text keys on PostgreSQL), empty text and dates as JSON null, no `filter[x]=null`, server errors in plain words | 2026-12-05 (author asked for the review) | **Planned** | BACKLOG "From Imagery LogicBank Studio's ALS client" |
| *Model > Refresh Model from API Logic Server*: read `alsSource` again, keep the design | 2026-11-25 list | **Planned** | BACKLOG Professional edition |
| Private GitHub repositories: a token in the Keychain; GitHub read without blocking the window | 2026-11-25 list | **Planned** | BACKLOG Professional edition |
| `admin.yaml` titles as the attributes' Titles | 2026-11-25 list | **Planned** | BACKLOG Professional edition; ROADMAP phase 1 |
| Kafka: through ALS's own integration first, then a plain-HTTP messaging module in FB | 2026-11-25 list | **Planned** | BACKLOG Professional edition |

## Sign-in and security

| Feature | Asked | Status | Where |
|---|---|---|---|
| ALS security detected (`SECURITY_ENABLED` in `config.py`, `default.env`, `.env`) and kept in `Project.json` `alsSecurity` | 2026-12-05 (P6) | **Built, Mac test pending** (S-32) | DEVELOPMENT_LOG 2026-12-05 Group C |
| The generated app signs in with ALS's login, sends the token on every call; no request before sign-in; after a sign-in the page asks for its lookups, records and associated parts again | 2026-12-05 (P6) | **Built, verified on a Mac** (MyNW with security on: the author's log and screenshots 2026-12-06, fixed and confirmed 2026-12-07) | `features/PROFESSIONAL_DATA_FEATURE.md`; DEVELOPMENT_LOG 2026-12-06, 2026-12-07 |
| A 401 drops the token and asks to sign in again ("Your session has expired"); a server without login told apart from a wrong password | 2026-12-05 (P6) | **Built, Mac test pending** | `App Data Professional.incl`; S-32 |
| The sign-in window branded: the project's sign-in logo (Project Settings), Imagery's by default, a small copyright | 2026-12-05 ("branded with a imagery logo and a small copyright. The logo should be in the preferences") | **Built, Mac test pending** | `App Sign In.incl`; DEVELOPMENT_LOG 2026-12-05 Group C |
| "Remember the password" in the macOS Keychain only; ALS keeps its own hash and authenticates | 2026-12-05 ("This password needs to be stored as encrypted") | **Built, Mac test pending** | `App Sign In.incl` |
| Other login providers (OIDC, Keycloak) | 2026-12-05 | **Planned** | BACKLOG Professional edition P6 "Later" |
| Users and roles (Admin, Editor, Viewer) deciding who may see, edit, delete each entity; Professional: the server's users; then an audit trail | 2026-11-24 | **Planned** | BACKLOG "The generated app (Lite)" |
| Authorization rules: row-level security, grants by role (licence bit 6) | 2026-11-26 | **Planned** | `design/Editions Design.md` rules table |

## Page Designer

| Feature | Asked | Status | Where |
|---|---|---|---|
| The Pages view (Project > Customize > Pages): the Pages list, pages as cards on a canvas, navigations drawn between cards, the Page editor sheet (Add Page, Add Entity, Page Details), FB and its toolbox only | 2026-11-27; the nine points 2026-12-06 | **Built, verified on a Mac** (the author designed MyNW's Invoice page with it; "Cards stay where they are put" from the author's use, 2026-12-06) | `design/Page Designer Design.md`; BACKLOG Waiting on the author |
| Parts shown as Detail, List, Tiles or List with detail; each part's own XIBs and tags; bindings' `...At` functions | 2026-11-27, 2026-12-05 | **Built, verified on a Mac** (the Invoice page: Order as a Detail, Order Details as a List) | `features/XIB_PARTS_FEATURE.md`; Page Designer Design phase 3 |
| The generated app shows the pages designed: the navigation bar lists only the pages, parts stacked in cards, the driver with navigator, search, New / Save / Delete | 2026-12-06 ("They only need to see the Pages in the left hand navigation") | **Built, verified on a Mac** (2026-12-07) | DEVELOPMENT_LOG 2026-12-06 "PD-1 started" |
| Associations: a part filled from an earlier part's record (children, parent, same), down the chain; named "Association" with a cardinality | 2026-11-27; the word 2026-12-06 | **Built, verified on a Mac** (PD-4, the Order Details following the record browser, 2026-12-07) | `App Associations.incl`; `Page Links.incl` |
| A Professional app of designed pages carries only their XIBs | 2026-12-06 | **Built, Mac test pending** | DEVELOPMENT_LOG 2026-12-06 |
| PD-5: each part editable or read-only; an edited grid (+ / -, cells typed over), a row double-clicked in a Row Editor; the page's Save in one transaction (Professional: save-all, else one request at a time) | 2026-12-06, 2026-12-07 ("this functionality will be enabled for a page ... Entities on a page will be set to read-only, or editable") | **Built, Mac test pending** (S-35; two build errors fixed from the author's builds) | `features/PAGE_EDITS_FEATURE.md` |
| The page action bar: New, Delete, Refresh, Cancel Changes, Save on every page | 2026-12-08 ("a shared architype element") | **Built, Mac test pending** (BACKLOG "In testing") | `features/APP_SHELL_FEATURE.md` |
| The same entity twice on a page (an Invoice header and footer): one read, one save operation | 2026-12-08 | **Built, Mac test pending** (S-36) | `features/PAGE_EDITS_FEATURE.md` |
| Pages with the same top entity keep the record (Customer with Orders, then with Service Requests) | 2026-12-08 | **Built, Mac test pending** (S-37) | DEVELOPMENT_LOG 2026-12-08 |
| A page's Delete cascades to the related rows, with a warning (Delete / Cancel), one transaction | 2026-12-08 ("it should cascade delete the related rows as well") | **Built, Mac test pending** (S-38) | DEVELOPMENT_LOG 2026-12-08 |
| Sections of the same record apart on a page | 2026-12-08 | **Built, Mac test pending** (S-42) | `features/LIST_PAGING_FEATURE.md` |
| A section's header and footer; labels and paragraphs on a page | 2026-12-08 ("A section on a page needs a Header and footer ... static label and paragraph") | **Built, Mac test pending** (S-43, S-44) | `features/PAGE_TEXTS_FEATURE.md` |
| The Page editor in dependency order, in sections (Entity, Display, Card, Attributes); Shown as proposed from the association | 2026-12-08 | **Built, Mac test pending** | DEVELOPMENT_LOG 2026-12-08 |
| PD-1: Open <Page> from a row (a button on the card and in the row), Back to where you were, the navigation bar listing the start pages; links through a join table | 2026-11-27 ("drag and drop a relationship or an association between pages") | **Built, Mac test pending** (S-48; the crumb trail and join-table links planned) | BACKLOG PD-1; DEVELOPMENT_LOG 2026-12-10, 2026-12-11 |
| Show Page Flow Diagram in the Studio | 2026-11-27 ("they should see the application's logical flow between the pages") | **Planned** (Python reference and example SVG only) | Page Designer Design "The page flow diagram" |
| PD-2 canvas follow-ups: parts' order follows the cards, page links on All Pages, stale part XIBs removed | 2026-12-05 | **Planned** | BACKLOG Priority PD-2 |
| PD-3 filtering on pages: fixed filters on parts and links, the user's filter at run time | 2026-12-05 ("we'll work on filtering at a later step") | **Planned** | BACKLOG Waiting on the author |
| The page mockup: the page drawn as the app shows it, handles on sections and text blocks, fonts and positions; paragraphs re-wrapped on resize | 2026-12-08 | **Planned** | BACKLOG Waiting on the author; Page Designer Design phase 6 |

## Generated desktop app (Professional parts)

| Feature | Asked | Status | Where |
|---|---|---|---|
| P1, simplified (author, 2026-12-11): one Project > New Project…; a SQLite database makes a Lite project, an ALS project a Professional one; *Generate App* named by the project's edition | 2026-12-05, 2026-12-11 ("we should just have a single create project") | **Built, Mac test pending** (S-29) | `design/Editions Design.md` P1; USER_GUIDE 4, 16 |
| A Professional app has no SQLite and no rule files; its runtime is Data Model, Display Formats, ALS Client, Page Edits, App Data Professional | 2026-12-05 | **Built, verified on a Mac** (MyNW builds and runs) | `Edition.incl` `EditionRuntimeFiles` |
| Derived attributes read-only in Forms and grids, from the ALS project's logic (`Rule.sum/count/formula/copy`), never sent on a save | 2026-12-08 | **Built, Mac test pending** | `Derived Attributes.incl`; BACKLOG "In testing" |
| The app's tests in `<project>/Tests/`: Professional runs them against its server, with sign-in | 2026-12-10 ("generating test cases for the generated app") | **Built, Mac test pending** (G-31) | `features/APP_TESTS_FEATURE.md` |
| Generate App (Professional): `declare_logic.py` from the project's rules | 2026-11-25 list | **Planned** | BACKLOG Professional edition |

Shared by both editions and also part of Professional (attribute order, list paging, foreign keys shown by name,
display formats, record tiles, auto-complete, record popover) are listed in the "Announced vs built" Lite table.

## Web app

| Feature | Asked | Status | Where |
|---|---|---|---|
| Generate Web App, Professional: the pages designed (parts, associations, headers, footers, texts), the data through ALS, a Sign In card per visitor, the token in the session | 2026-12-08 ("the professional build is enriched by the page designer") | **Built, Mac test pending** (S-46) | `features/WEB_APP_FEATURE.md` |
| The web app's Lists a page at a time; edited grids and the page's one Save (Professional through ALS: save-all with `S_CheckSum`, else one request at a time) | 2026-12-08 ("For Professional all transactions go through ALS and fire rules") | **Built, Mac test pending** (S-47) | `features/WEB_APP_FEATURE.md` |
| The web app as the desktop app: cascade delete with its count, header and text looks, record popover, Auto Complete, tiles, a row opened on its own | 2026-12-08 | **Planned** | BACKLOG Web Toolkit |
| The web app: links between pages (a row's button, Open <Page>, Back) and the navigation down the left, start pages only | 2026-12-11 | **Built**, Mac test pending | WEB_APP_UAT W-12, S-48 step 8 |
| Server push (long poll or WebSocket) for another visitor's changes | 2026-11-26 | **Planned** | BACKLOG Web Toolkit |
| Hosting a public app: HTTPS (certbot), unattended LaunchDaemon, hardening, sign-in with PBKDF2, a security review | 2026-11-28 | **Planned** (HTTPS on hold: "I don't have access to my firewall yet", 2026-12-03) | BACKLOG Web Toolkit - hosting |

## Mobile and hybrid

| Feature | Asked | Status | Where |
|---|---|---|---|
| *Mobile enabled (storyboard)* checkbox on a Professional project's web app: on a phone each designed part is a screen, pushed and popped by the parts' links | 2026-12-10 ("highly enriched web applications, mobile enabled business applications in a hybrid wrapper") | **Doing** (BACKLOG says Doing; no code for it in `src/` yet) | BACKLOG iOS, route 1 |
| Imagery Shell: a Swift / SwiftUI app with a WKWebView around the web app, configured by `Shell.json` | 2026-11-29 | **Doing** (written, not compiled; Xcode and an iPhone next) | `src/iOSShell/`; `design/iOS Design.md` |
| Web pages that fit a phone and an iPad (safe areas, 44-point controls, rows as cards) | 2026-11-29 | **Built, Mac test pending** (20 checks in headless Chromium; H-07 in Safari's Responsive Design Mode) | BACKLOG iOS |
| Location and camera through the shell's bridge (`ImageryNative` in web.js, `WebNativeButton`: location, photo, scan, Face ID, share, haptic) | 2026-11-29; 2026-12-10 ("touch location services, camera, files") | **Built, Mac test pending** (browser fall-backs tested here; never run in the shell on an iPhone, H-08) | `features/WEB_TOOLKIT_FEATURE.md` |
| Files through the bridge (pick and send a file from the phone) | 2026-12-10 ("files") | **Planned** (not in the bridge's services; the web toolkit's upload / download is also Planned) | BACKLOG iOS; BACKLOG Web Toolkit widgets |
| Offline mode: pages and last records kept, edits queued and sent through the server's rules when the network returns | 2026-12-10 ("we can put the off-line mode piece into the backlog") | **Planned** (conflicts to be decided with the author first) | BACKLOG iOS |
| Face ID unlocks the stored sign-in; the shell keeps the sign-in in the Keychain; push notifications (APNs) | 2026-11-29 | **Planned** | BACKLOG iOS |
| App Builder writes `Shell.json` and the icon; a web app manifest for Add to Home Screen | 2026-11-29 | **Planned** | BACKLOG iOS |
| Shipping: TestFlight first, App Store Guideline 4.2 checked | 2026-11-29 | **Planned** (Apple Developer Program parked) | BACKLOG iOS; Licensing 4c |
| Route 2: Generate iOS App (Xcode project from Model.json, Design.json, Pages.json), Professional first as an ALS client | 2026-11-29 | **Planned** | BACKLOG iOS route 2 |
| Route 3: FB's logic compiled for iOS (a question for the FB team) | 2026-11-29 | **Idea** | BACKLOG iOS route 3 |

## Rules and AI

| Feature | Asked | Status | Where |
|---|---|---|---|
| Rules page: a sentence in the model's names, translated by Claude with the user's own key (Keychain), checked, approved; `Studio Rules.incl` on Generate (every edition) | 2026-11-26 ("rules as natural language"); 2026-11-29 | **Built, Mac test pending** (in the Studio's build since 2026-11-29 and the Studio builds; the page itself not reported, S-24, E-02 to E-05) | `features/RULES_AS_SENTENCES_FEATURE.md` |
| Import / Export Rules (`declare_logic.py`, both ways) in FB | 2026-11-26 | **Planned** (Python reference `tools/rules_bridge.py` built; the FB commands answer "coming") | BACKLOG Rules; `Rules Bridge.incl` |
| RB-1: an ALS project's rules imported when the Studio points at it (who owns them, preview, Lite from ALS) | 2026-12-06 | **Idea** (brainstorm; questions listed) | BACKLOG Rules RB-1 |
| Translation through the ALS project's `genai-logic`, shared by a team (licence bit 8) | 2026-11-26 | **Planned** | BACKLOG AI Assistant; Editions Design |
| The client previews the rules locally while the server decides | 2026-11-26 | **Planned** | BACKLOG AI Assistant; Editions Design |
| Integration and scheduled rules: web services, mail, messaging (licence bit 5) | 2026-11-26 | **Planned** | Editions Design rules table |
| Rule governance: versions, sign-off, audit trail (licence bit 7) | 2026-11-26 | **Planned** | Editions Design rules table |
| The FB and ALS rules proven equal (the same scenarios against both) | 2026-11-26 | **Planned** | Editions Design rules table |
| Professional rules written in Imagery LogicBank Studio, living in ALS | 2026-12-05 ("It's possible for a business to ...") | **Idea** (recorded as a possibility, nothing built here) | Editions Design |
| Flight Service filing, simulated inside the ALS project | 2026-11-26 | **Planned** | `design/Flight Service Filing Design.md` |

## Documents (PDF, print, export)

| Feature | Asked | Status | Where |
|---|---|---|---|
| Print button on every Professional page: the page as a PDF, the print panel | 2026-12-10 ("each page in a professional app ... should have a print button and that page print should print a PDF") | **Planned** (study ECM's banded templates, Journeyman's `PdfGenerator`, MyDocuments' builder first) | BACKLOG PDF Designer |
| Export (share, up-arrow) button: Save as PDF, save to the desktop, Mail with the PDF attached, Messages / SMS | 2026-12-10 ("the up arrow typical export button ...") | **Planned** | BACKLOG PDF Designer |
| PDF Designer for FutureBasic (canvas, palette, inspector, data panel, Preview through ECM) and `ECM Client.incl`, `PDF Data.incl` | 2026-11-29 | **Planned** (design complete) | `design/PDF Designer Design.md` |
| Save as PDF Template from the Pages view, then Update from Page | 2026-11-29 | **Planned** | PDF Designer Design "From the Page Designer" |
| Project > Reports, the ECM connection, `<Entity> Report.incl`, licence bit 10 | 2026-11-29 | **Planned** | BACKLOG PDF Designer; Licensing 4d |
| Document template library in the workspace, per project, copied into the app; Import from / Export to ECM | 2026-12-03 | **Planned** | BACKLOG PDF Designer |
| One template, three products (App Builder, MyDocuments, ECM): a conformance set | 2026-12-03 | **Planned** | PDF Designer Design decision 6 |
| Imagery ECM headless (its own repository) | 2026-11-29 | **Planned** | BACKLOG PDF Designer |

## Maps

| Feature | Asked | Status | Where |
|---|---|---|---|
| Map view (MapKit decided): a page's Map part (Professional) - a List's records with latitude / longitude as pins, a pin chooses the record, the record chosen selects its pin; List / Map in Lite apps planned | 2026-11-25 | **Built, Mac test pending** (Professional Map part); Lite **Planned** | `features/MAP_VIEW_FEATURE.md`; DEVELOPMENT_LOG 2026-12-11 |
| The MapKit Mac test (`src/MacTests/MapKit Points Test.fb`): which mode shows coloured markers and bubbles | 2026-11-25 | **Built, Mac test pending** | BACKLOG Modern look 0b |
| Interactive points: an icon per row, a bubble with details, a menu of actions; layers per entity; clustering, directions later | 2026-11-25 | **Planned** | Map View Design |
| Add Location Columns (Professional: instructions for the server's database) and Locate (geocoding) | 2026-11-25 | **Planned** | Map View Design |
| Moving points from a live feed (a phone in a plane or a car): position, heading, speed, altitude kept on the record (Professional: a POST per fix to ALS), the point moved on the map, an optional trail | 2026-12-10 ("an entity on the map linked to an external feed from an iPhone in an airplane or somebody driving a car constantly updating") | **Planned** | BACKLOG Modern look, Map view 7 |
| Aircraft on a map with heading and altitude (Flight planner); oil and gas assets on a map with IoT | 2026-11-26 | **Idea** | BACKLOG Ideas |

## Licensing and delivery

| Feature | Asked | Status | Where |
|---|---|---|---|
| One app, Professional by a signed licence (ES256, verified offline, kept in the Keychain), `LicenceAllows`; Professional hidden until licensed; the Licence page and menu item | 2026-11-26 | **Built, verified on a Mac** (Licensing 3 and 4 Complete; the author runs Professional with a licence signed by the production key, 2026-12-07) | `features/LICENSING_FEATURE.md`; BACKLOG Licensing |
| The production key pair (made on the author's Mac, public half in `Licence.incl`) | 2026-12-07 | **Built, verified on a Mac** | DEVELOPMENT_LOG 2026-12-07 |
| `src/MacTests/Licence Verify Test.fb`: the 10 cases say PASS | 2026-11-26 | **Built, Mac test pending** | Licensing 2 |
| Selling Professional: the License Server issues `app_builder_fb` licences, payments (Stripe in test mode done there, PayPal), the licence delivered back to the app | 2026-11-26 | **Doing** (in the License Server's repository; the site says Professional "Coming Soon") | BACKLOG Licensing 6 |
| Pricing tiers as developer seats; the Licence page shows tier and seats | 2026-11-26 | **Planned** (tiers decided) | `design/Licensing Design.md` |
| Seats on the local network (Bonjour) and online activation per Mac, "Release this Mac" | 2026-11-26 | **Planned** | BACKLOG Web Toolkit / Licensing |
| The `appbuilderfb://` URL scheme and the `.fblicence` document type; the edition in the About box | 2026-11-26 | **Planned** | BACKLOG Licensing 3a, 5 |
| The private repository for Professional and the paid build; public repositories for the free modules | 2026-11-25 | **Planned** | BACKLOG Licensing 7; ROADMAP phase 4 |
| Developer ID, notarization, the Mac App Store | 2026-11-28 | **Planned** (parked by the author) | BACKLOG Licensing 4c |

## Other

| Feature | Asked | Status | Where |
|---|---|---|---|
| Marketing: what Lite gives, what Professional adds, the upgrade path (the Professional landing page and LinkedIn post exist, 2026-12-07) | 2026-12-05 ("we're gonna have to add some marketing materials at a later date") | **Planned** | BACKLOG Professional edition |
| Git for generated apps: GitHub or the developer's own git server, a repository per app, commit and push on Generate (both editions) | 2026-12-05 | **Planned** | BACKLOG After delivery; Priority G-1 |
| User guide as a book: one for Lite, one for Professional | 2026-12-05 | **Planned** | BACKLOG Priority D-1 |
| The generated tests drive the pages themselves; constraints and formulas exercised automatically | 2026-12-10 | **Planned** | `features/APP_TESTS_FEATURE.md` "Next" |
| Automatic release in ALS (the samples' rules) | 2026-11-26 | **Planned** | BACKLOG Sample applications |
| An Imagery menu bar launcher | 2026-11-27 | **Idea** | BACKLOG Ideas |

## Open questions for the author

What the docs record as waiting on the author for Professional:

1. **Mac results** for S-29 to S-47 (editions, server Settings, data, sign-in, designed pages, PD-5, header and
   footer, paging, cascade delete, the web app), H-07 / H-08 (phone), G-31 (tests), the licence test program and the
   MapKit test. Most "Built, Mac test pending" rows move on these.
2. **Offline mode:** how to handle a conflict when a queued edit meets a record another user changed (S_CheckSum).
3. **Moving points:** the feed's route (the shell posts to ALS, or a small relay), its rate, who may see whom.
4. **Map view:** location columns for Northwind's test data (or a test database that has them), the column names,
   layer colours, the bubble's details and its menu's actions.
5. **Print and Export:** a page's PDF before its template is designed - the page as drawn, or a generated shell?
   SMS - Messages on the Mac, or a phone number and a text service?
6. **PDF Designer:** its name; MyDocuments Professional as a new edition or part of the free app for ECM customers;
   ECM hosted by Imagery for subscribers; how an app renders a template it keeps (proposed: `/render` takes the spec);
   whether Lite apps print.
7. **iOS:** Swift and SwiftUI or UIKit for route 2; which edition generates iOS apps (Professional only, or a Mobile
   edition); iPhone only or iPad too; TestFlight or the App Store first; the shell template's licence (proposed MIT).
8. **RB-1, rules of an ALS project:** who owns an imported rule (ALS or the Studio); show only or preview in the app;
   untranslatable rules; exporting Studio rules into `declare_logic.py` and who deploys it; automatic or a command;
   whether App Builder reads Imagery LogicBank Studio's rules and sign-offs.
9. **Derived attributes:** stored in the database or computed in memory (the two open questions in
   `design/Derived Attributes Design.md`).
10. **Licensing:** the private key to the License Server; payments live before Professional's download; the Apple
    Developer Program (parked); making this repository private and the free modules' repositories public.
11. **Git Server:** whether the Mac App Store app offers an API to create a repository.
12. **Marketing material** for the Lite-to-Professional path, "at a later date".

## Announced vs built

*2026-12-10, after this review: the site's labels (`tools/make_site.py` EDITION_FEATURES and the App Builder page), the
one-pager (Markdown and HTML) were corrected - the Rules page and AI rules In testing, declare_logic.py exchange Planned,
server-side rules In testing, Generate Web App In testing, three tiers In testing; the built-but-unannounced features
added as rows. The tables below are the state before that correction. Still open: the one-pager's PDF (printed again
on the Mac), the first FB list post and the LinkedIn post (already sent).*

Announcements read: the site (`tools/make_site.py`: `EDITION_FEATURES`, and the App Builder, Lite and Professional
pages' text), `docs/FB List Post - App Builder Lite.txt`, `docs/posts/LinkedIn Post - Professional.md`,
`docs/DOC_ONE_PAGER.md`, `docs/FB List Post.md` (the free modules only; its one App Builder-adjacent claim, the Web
Toolkit "early", is true). The site's labels: Available (built and in use), In testing (built, being tried on a Mac),
In development, Planned.

Gap: **none**; **label wrong** (the status shown is out of step with the code); **overclaimed** (said to exist or be
further along than it is); **underclaimed** (built, but announced as Planned or coming); **missing** (built, not
announced anywhere).

### Lite

| Claim | Where | Announced | Real status | Gap |
|---|---|---|---|---|
| A project from a SQLite database | site editions / Lite | Available | built, on the author's Mac | none |
| Entity definitions: titles, controls, widths, form columns, icons | site | Available | built; parts still Doing (form layout popup bug T-02) | none (one known bug) |
| The model diagram | site; one-pager ("drag, fold, search, export to SVG") | Available | built, ROADMAP "done" | none |
| Generate App with its steps shown | site | Available | Complete (tried on a Mac 2026-11-27) | none |
| Right-click menus, a Project menu that names what it acts on | site | In testing | BACKLOG Doing (S-27) | none |
| A complete FB project, starting files never overwritten | site; FB post; one-pager | Available | built, on the Mac | none |
| The app frame: nav bar, header, footer, light and dark, pill buttons | site; FB post; one-pager | Available | built; cards "built" in ROADMAP | none |
| Lists as a grid or as tiles | site (In testing); FB post and one-pager (no label) | In testing | BACKLOG Doing (S-19) | none on the site; the post and one-pager state it without a label (the post does point at the Lite page for status) |
| Record navigator; toolbar with Search | site; FB post | In testing | BACKLOG Doing (S-20) | none |
| Related records: dropdowns, auto-complete, popover | site; FB post | In testing | BACKLOG Doing (S-18, S-21) | none |
| The app and its SQLite database (two tiers) | site | Available | built | none |
| LogicBank for FutureBasic in every app | site; FB post; one-pager | Available | engine proven in the Python reference; the 70 FB scenarios on a Mac (`make_logic_test.py`) and the Telecom rules (S-11 to S-17) still Doing | none on use; the FB engine's own scenario run on a Mac is not yet reported |
| The Rules page: write, check and explain rules | site editions / Lite | Planned | `Rules Page.incl` built 2026-11-29, in the Studio's build, the Studio builds on the Mac; S-24 not reported; Explain not built | underclaimed (should be In testing, without "explain") |
| Rules as plain sentences, translated by AI with your own key | site editions / Lite; App Builder page "AI assistant (coming)" | Planned / coming | `AI Connector.incl` (Claude, key in the Keychain) built 2026-11-29, same state as the Rules page | underclaimed |
| "a Rules page to write, check and test them (coming)" | site App Builder page | coming | write and check built; testing each rule from the page not built | underclaimed on write / check; "test" correctly future |
| "Review each entity's fields ... import or write the business rules" | one-pager, How it works | stated as present | Import Rules answers "Import Rules is coming" (`Rules Bridge.incl`) | overclaimed (import) |
| The free modules in every app; the test scenario guide | site | Available | true | none |
| Free, no licence; one DMG, no registration | site; FB post | released 2026-12-07 | Lite DMG on the site | none |
| "We're working on the same for the web, though it isn't ready yet ... App Builder will build the pages" | site App Builder page | future | Generate Web App (Lite: a page per table, SQLite and the rules) built 2026-12-08, with paging and edited grids; S-45 not reported | underclaimed (should be In testing) |
| Lists a page at a time (Max rows, First / Previous / Next / Last), long text wraps | nowhere | - | built 2026-12-08 (S-40, S-41) | missing |
| A List's foreign key shown by the parent's name, a name typed finds the key | nowhere | - | built 2026-12-08 (S-39) | missing |
| Display formats: dates, times, currency, percentages in forms, lists, tiles, the web app | nowhere | - | built 2026-12-10 (G-32) | missing |
| The app's tests generated in `<project>/Tests/` (plan, test app, Testing Harness suite) | nowhere | - | built 2026-12-10 (G-31) | missing |
| Derived attributes read-only; the attributes' order dragged and kept | nowhere | - | built 2026-12-08, BACKLOG "In testing" | missing |
| The page action bar (Save, Cancel Changes on every page) | nowhere | - | built 2026-12-08, every app | missing |
| The generated app's Settings: the database's folder | nowhere | - | built 2026-12-05 | missing |

### Professional

| Claim | Where | Announced | Real status | Gap |
|---|---|---|---|---|
| A project from an ALS project: its folder, its model file, a public GitHub repository | site; one-pager | In testing | built, BACKLOG Doing | none |
| (also: from another Git server, and from a running server with its admin.yaml) | nowhere | - | built 2026-12-05 / 06, Mac test pending | missing |
| The page designer: pages from several entities, linked by their relationships | site (In testing); LinkedIn post; Professional page with the MyNW Invoice screenshot | In testing | Pages view and designed pages running on the author's Mac (2026-12-07) | none |
| Links between pages, and the page flow diagram | site | In testing / Planned | Open <Page> and Back built (PD-1, S-48); the Studio's flow diagram not built | split on the site (2026-12-11) |
| Three tiers: the app, ALS, the database; many users, sign-in | site (In testing); LinkedIn post; App Builder page (no label) | In testing | data layer and sign-in running on the author's Mac; a stale checksum is not yet explained to the user | none (multi-user messaging still Planned) |
| "Three-tier Professional apps that talk to the server's JSON:API" | one-pager, At a glance | In development | built and running on the Mac | label wrong (stale; should be In testing) |
| "Professional: API Logic Server projects, rules shared with declare_logic.py" | one-pager, At a glance (no label on the row) | implied present | Import / Export Rules are stubs in FB; Python reference only | overclaimed |
| Settings in every app: point it at another ALS with the same model | site (In testing); LinkedIn post | In testing | built, S-30 not reported | none |
| Rules exchanged with ALS (declare_logic.py, both ways) | site | In development | Python reference built; FB port not started (BACKLOG Planning) | label wrong (slightly ahead; Planned in FB) |
| Rules enforced on the server for every user | site (Planned); App Builder page ("the rules enforced on the server", no label); LinkedIn ("the server's business rules") | Planned / present | a Professional app saves only through ALS, so the server's own LogicBank rules run on every save (save-all tested live); what is not built is App Builder writing the project's rules to the server | label wrong (underclaimed on the site; the three announcements disagree) |
| Integration and scheduled rules; authorization; rule governance; genai-logic | site | Planned | licence bits defined, nothing built (ALS sign-in is built) | none |
| Licence: paid, "Coming Soon" | site; LinkedIn post | Coming Soon | payments and licence issuing in the License Server, Doing | none |
| Editable parts saved in one transaction (PD-5), the Row Editor, the save-all ALS extension | nowhere | - | built 2026-12-07 (S-35) | missing |
| Same entity twice; pages keeping their record; cascade delete with a warning | nowhere | - | built 2026-12-08 | missing |
| Section headers and footers; labels and paragraphs on a page | nowhere | - | built 2026-12-08 | missing |
| Generate Web App, Professional (designed pages, ALS, a Sign In card per visitor) | nowhere (the App Builder page says the web is "not ready yet") | future | built 2026-12-08 (S-46, S-47) | underclaimed |
| Branded sign-in window, the password remembered in the Keychain | nowhere ("sign-in" only) | - | built 2026-12-05 | missing (detail) |
| Generated tests that run against the server | nowhere | - | built 2026-12-10 | missing |
| Mobile, hybrid shell, maps, PDF and print | not announced on the site or in the posts | - | Doing / Planned (above) | none (nothing claimed) |
