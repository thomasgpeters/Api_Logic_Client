# Web Toolkit for FutureBasic (working name): web apps written in FB

Status: **version 0.9, a preview, being readied for the FB list** (2026-12-02). Tried on a Mac (2026-11-28): FB serving
a page and its clicks (`Web Server Test.fb`), the FastCGI connection behind nginx (`FastCGI Test.fb`), and most of the
Orders example. Tested here on every change: the FastCGI core compiled and run behind a real nginx, `web.js` in
headless Chromium against a Python reference of the protocol, the layout rules and the Layout Tool. The 0.9 release
pass on a Mac: TEST_SCENARIOS H-04 (all), H-04a (the template from scratch, following its README), H-05, H-07. What 0.9
is for, and its known limitations: `src/WebToolkit/README.md`. The design and its reasons: `docs/design/Web Toolkit
Design.md`.

The author, 2026-11-26: a widget library for every HTML control, with event handlers sent back to FutureBasic and
bound to the database. "FutureBasic would become the middleware and the business application would run in the
FutureBasic code, but we would be serving up a webpage that acts and behaves as any normal webpage does."
In the same session the author also asked for:
- every widget asynchronous (AJAX);
- a page lifecycle, so data is saved back to FB and the database;
- an FB app template for the events in and out of FastCGI;
- a core that is dynamic and tied to no data model, because App Builder will target a desktop app or a web app.

## Free, and what App Builder adds (author, 2026-11-26)

The Web Toolkit is a free module (MIT), like the SQL Generator and LogicBank for FutureBasic:
- **The module:** the widgets, the template, the Layout Tool, the Orders example and its user guide
  (`src/WebToolkit/User Guide.txt`, also the module's page on fb.imagery-business-systems.com).
- **The post for the FutureBasic list:** `src/WebToolkit/ANNOUNCEMENT.md` (a draft, as the SQL Generator's; the
  downloads leave both drafts out).
- **With the module alone,** you write your own pages: the widgets or layouts, the bindings, the event functions.
- **App Builder (subscription)** builds them from the model: a page per entity, laid out as `.webxib`, with its
  bindings and rules. Pricing: `docs/design/Licensing Design.md` -> Pricing.

The Orders example has the About Imagery Business Systems window, as the other free modules' examples do (its
application menu). The template's `Pages.incl` gained three small functions for the app's own menus and windows:
`AppMenusBuild`, `AppMenu` and `AppDialog`.

## How it works

```
Browser ──HTTPS──> nginx ──FastCGI──> the FB app (long-running, 127.0.0.1:9010)
Browser ──HTTP───────────────────────> the FB app itself (development: 127.0.0.1:8090, WebServeBrowsers)
  web.js: sends events (fetch, JSON),    Web Events.incl: the page, or an event -> the app's FB function
  applies the updates in place           Web Widgets / Render: what changed, as updates (or HTML)
                                         Web Binding.incl (optional): forms and tables <-> LogicBank <-> data
```

1. **The first GET of the page** creates a session: a random id in an `HttpOnly`, `SameSite=Strict` cookie, and a token in the
   page's `<meta>`. The app's `BuildPage` makes the widget tree once. The whole tree is rendered as HTML (Bootstrap 5's
   class names), with `web.js` and `web.css`.
2. **The user acts:** a click, a change, typing, Enter, a row chosen, a form submitted. `web.js` POSTs
   `{ token, widget, event, value, values }` to `fbweb/event`. `values` holds every field on the page.
3. **The FB app** puts the values into the widgets and calls the function the app connected (`WebOn`). The function
   changes properties, adds or removes widgets, or saves through the rules.
4. **The answer** is `{ updates: [...] }`: only what changed, which `web.js` applies in place. The page never reloads.
   Events are queued, so FB sees them in the order the user made them. A thin bar shows when an answer is slow.

### The files (`src/WebToolkit/`)

| File | Holds | Depends on |
|---|---|---|
| `Web Server.incl` | the FastCGI server: C (sockets, records, GCD on the main queue) + ObjC glue; `FastCGIServerStart`. And the app's own HTTP server, `HTTPServerStart`: each HTTP/1.x request made into the parameters nginx would pass (`REQUEST_METHOD`, `DOCUMENT_URI` decoded, `QUERY_STRING`, `HTTP_COOKIE`, ...), so the same FB function answers it; one request per connection, no chunked bodies, 1 MB | - |
| `Web Session.incl` | sessions: id, token, widgets, updates, the app's data (`WebSessionData`); `@fn` callers | Server |
| `Web Widgets.incl` | the widgets, their properties, reading values, removing, focus, navigation, theme; `WebOn`, `WebFire` | Session |
| `Web Render.incl` | HTML for every widget (escaped), the page, the updates of an answer | Widgets |
| `Web Events.incl` | requests in, answers out (CGI), the lifecycle, `WebStart`, `WebUseStylesheet`, `WebOnSessionEnd`; `WebResourceImage( name, ext )`: an image in the app's bundle as a `data:` URI for `WebImage` (the answers are text; 2026-12-11) | Render |
| `Web Layout.incl` | pages laid out in XIB files: `WebLoadLayout` (Objective-C reads the XIB; FB makes the widgets) | Widgets |
| `Web Binding.incl` | **optional**: forms and tables bound to Model.json entities through LogicBank for FutureBasic | Events + LogicBank's Data / Logic |
| `Resources/web.js` | the browser's half: AJAX events, updates, the lifecycle, unsaved-changes guard | - |
| `Resources/web.css` | themes as tokens: light, dark (or the visitor's system), colourful, base; rows in twelfths | - |
| `Layout Tool/Layout Tool.html` | the layout tool: XIBs laid out, previewed as the web shows them, saved | - |

**The core knows no data model.** Server, Session, Widgets, Render and Events have no entity, attribute or database.
`Web Binding.incl` plugs into the core's lifecycle through two hooks, set when a form is first bound. An app that binds
its own way leaves the file out.

### Widgets

| Call | HTML | Events |
|---|---|---|
| `WebContainer( s, parent, id, layout )` | `div` / `form` / `section`; layout: row, column, card, form, section, toolbar | submitted (form) |
| `WebSetFormColumns( s, form, columns, labelChars )` | a form as a desktop form: 1-3 columns filled down, labels beside fields (7, 9.5 or 12 em by the longest label); one column on a phone (author, 2026-12-11) | - |
| `WebHeading( s, parent, id, text, level )`, `WebText( ..., look )`, `WebLabel`, `WebDivider`, `WebImage` | `h1`-`h6`, `p`, `label`, `hr`, `img` | clicked |
| `WebLink( s, parent, id, text, address )` | `a`; address "" = an action link | clicked |
| `WebMessage( s, parent, id, text, role )` | `.alert` band; empty hides it | - |
| `WebButton( s, parent, id, title, role )` | `button.btn.btn-<role>` | clicked |
| `WebField( s, parent, id, label, type, hint )` | `input`: text, email, password, number, date, time, datetime-local, color, range, search, tel, url | changed, typed, entered |
| `WebTextArea`, `WebCheckbox`, `WebRadioGroup`, `WebSelect` | `textarea`, check box, radio `fieldset`, `select` (choices `{ code, title }`) | changed, typed |
| `WebTable( s, parent, id, columns )`, `WebList` | `table.table-hover` (columns `{ key, title, align }`; `note: true` shows long text as a small note symbol, the note in an overlay with Done - `web.js`), `ul.list-group` | selected (row number) |
| `WebMap( s, parent, id )`, `WebSetMapPoints( s, id, points )`, `WebSetMapSelected( s, id, row )` | `div.fb-map` (points as JSON in `data-fb-map`: `{ lat, lng, title, detail, row }`), drawn by Leaflet with OpenStreetMap's tiles; `WebUseMapTiles( address, credit )` for another provider | selected (the pin's row) |
| `WebNativeButton( s, parent, id, title, role, service )` | `button[data-fb-native]`: location, photo, scan, faceid, share, haptic | captured (JSON), failed (reason) |

- **Set:** `WebSetText`, `WebSetValue`, `WebSetChecked`, `WebSetEnabled`, `WebSetVisible`, `WebSetToolTip` (hover text and screen-reader name: `title`, `aria-label`), `WebSetMessage`,
  `WebSetOptions`, `WebSetRows`, `WebSetSelectedRow`, `WebSetProperty`, `WebRemove`, `WebClear`, `WebFocus`,
  `WebNavigate`, `WebSetTheme`.
- **A List scrolls in its own box** (author, 2026-12-12: "constrained to a grid that is large enough for 5 to 8
  records, any more than that the section should have a scrollbar"): every table is about eight and a half rows high
  (`--fb-list-rows`), its header kept in view, so the Form under it stays in the window; a shorter List has no
  scrollbar; on a phone, 60% of the screen. Beside a map (2026-12-11: "the scroll should be on the list embedded into
  the page, not the whole page") it takes the height the map leaves. Drawn again it keeps its place, then shows the row
  chosen (web.js `listInView`).
- **The map** (author, 2026-12-11: "web app, add the map with Leaflet and OpenStreetMap"): web.js loads `fbweb/leaflet.js`
  and `leaflet.css` (the app answers them from its Resources: Leaflet 1.9.4, BSD-2-Clause, `Leaflet LICENSE.txt` beside
  it) when a page first has a map, and draws it once it has a size (a page not shown yet waits). Pins are circle markers
  in the theme's `--fb-map-pin` (the chosen one larger, `--fb-map-pin-chosen`), their labels set as text. New points or
  a new choice move the pins in place: the map is kept, its view moved only when the points change. Tiles come from
  `tile.openstreetmap.org` with the site's address as referrer (OpenStreetMap's policy asks for it, and for the credit
  the map shows); it is for light use - an app with many visitors names a provider with `WebUseMapTiles`. The page's
  Content-Security-Policy already allows `https:` images. Tested in Chromium by `tools/web_toolkit_reference.py --test`.
- **Read:** `WebValue`, `WebDoubleValue`, `WebChecked`, `WebSelectedRow`, `WebSelectedRecord`, `WebProperty`; a phone's
  answer: `WebNativeText`, `WebNativeDouble`, `WebNativePhoto` (the JPEG's bytes).

### The phone (author, 2026-11-29: "a shell that can support utilizing the iOS services such as the camera and location")

- **Pages fit a phone and an iPad.** `viewport-fit=cover` and safe-area padding (the notch, the home bar); 44-point
  controls and 16px fields on a touch screen (Safari does not zoom); on a phone a table's rows become cards, each value
  beside its column's title (`td data-label`), and a row of widgets one column; an iPad keeps columns side by side.
  The Home Screen tags let a page added to it open full screen.
- **The phone's services.** `WebNativeButton` names a service; web.js (`ImageryNative`) asks the iOS shell
  (`src/iOSShell`, `window.webkit.messageHandlers.imagery`) or, in a browser, the browser (location; a photo from its
  picker, scaled to 1280 pixels and decoded in memory, which the CSP allows; share; vibrate). The answer is the button's
  `captured` event as JSON text (a photo under the 1 MB an event carries), or `failed` with the reason. All FB on the
  developer's side: no C, no JavaScript, no Swift.
- **Verification here:** `tools/web_toolkit_reference.py` - 20 checks at an iPhone's and an iPad's size, with a
  stand-in shell, the browser's location and photo picker (a 2000 x 1000 picture arrives as a 1280 x 640 JPEG), and
  the failures. On a Mac and an iPhone: `docs/TEST_SCENARIOS.md` H-07, H-08.

An event function: `void local fn Name( session as WebSessionRef, widgetId as CFStringRef, eventValue as CFStringRef )`.

### The page's lifecycle

Events on the widget `page`, plus the app's session-end function:

| Phase | When | The toolkit first | The app (typical) |
|---|---|---|---|
| created | a new session | - | `BuildPage` builds the widgets |
| shown | the page is sent: "first", or "again" on a reload | - | refresh data |
| hidden | tab or window switched away | saves auto-saving forms with unsaved changes | - |
| visible | back again | - | refresh data (other users' changes) |
| leaving | page closed or left (a beacon: no answer awaited) | saves auto-saving forms | keep work in progress |
| ended | idle for `WEB_SESSION_IDLE` (2 hours) | saves auto-saving forms | `WebOnSessionEnd` |

- **Keeping the session:** while the page is visible, `web.js` keeps it alive. A session that has ended anyway shows a
  notice and the page starts again.
- **Unsaved changes:** a bound form is dirty from the first change until it is saved or shown again; it is marked at
  once in the browser. The browser asks before the page is left while a form that does not save itself is dirty.

### Binding (`Web Binding.incl`)

- **Forms:** `WebFormBind( s, form, entity, messageId )` and `WebBindField( s, form, field, attribute )`.
  - Showing and reading: `WebFormShowRecord`, `WebFormNew`, `WebFormRecord` (numbers by the model's column type; an
    empty field is null).
  - Saving: `WebFormSave` (`LogicInsert` / `LogicUpdate`; the rules run, the stored record is read back) and
    `WebFormDelete` (`LogicDelete`). The form fires "saved" or "deleted"; a refusal shows the rule's message and keeps
    what was typed.
  - `WebFormAutoSave`, `WebFormIsDirty`, `WebFormSetRecordValue` (a value no field shows).
- **Tables and choices:** `WebTableShowEntity( s, table, entity, filter, order )`, `WebTableRefresh` (the selection
  kept), and `WebChoicesFromEntity` (a lookup drop-down).

### Security

- **Escaping:** every text is escaped by the server, and `web.js` sets text with `textContent`.
- **No inline script:** the Content-Security-Policy allows only the server's own scripts, so nothing injected can run.
- **Forged events:** each event must carry the session's token; a page on another site has the cookie but not the token.
- **Limits:** nginx limits the body (1 MB); the FastCGI core limits records and parameters.
- **Logging:** every NSLog is gated (`isLoggingOn`).

## The app template (`src/WebToolkit/Template/`)

A project to copy: `Web App.fbeproj` and the toolkit's files.
- **`Pages.incl`** is the one file the developer writes: `AppTitle`, `AppStarting` (open the database, declare the
  rules), the event functions, the lifecycle functions, and `BuildPage`.
- **`Server Window.incl`** is the same in every app: it starts the server; its menu bar item (author, 2026-12-11, after
  Imagery LogicBank Studio's: "there is a menu added for Imagery Logic Bank Studio that shows how I want The WebApp to
  behave, and it should be added to the menu, with the favicon and enable the same types of menu options to start and
  stop the WebApp, and about window, as well as control window") shows `MenuBarIcon.png` (Imagery's ib mark, 44 x 44;
  the app's name when there is none) and a menu - *<App> is running (web 8090, nginx 9010)*, Open, Stop / Start, Show
  Control Window, Start at Login, About, Quit; the control window shows requests and sessions, Open in Browser, Stop /
  Start, Log to NSLog. The app keeps serving when the window is closed. Stop is `WebStopListening` (Web Events.incl:
  `FastCGIServerStop` and `HTTPServerStop` in Web Server.incl cancel the listening sockets; a request being answered
  finishes; the sessions stay), Start `WebListenAgain` and `WebServeBrowsers`. Start at Login is macOS's
  `SMAppService` (macOS 13+), declared in the file itself: FB's `Tlbx ServiceManagement.incl` is newer (2026-11-23)
  than many FB installs. The status item is kept with `WebKept` (the menu bar does not keep it). Its menu is number
  1001 (FB keeps 0-100 for the menu bar; the app's own menus start at 10).
- **Running it:** `nginx.conf` for testing, and `com.example.webapp.plist` (a LaunchAgent) to keep it running.

## The example (`src/WebToolkitExample/`)

Orders on Customer / Order / Item, in SQLite (2026-12-03), with the LogicBank example's rules. Built from the template.
- **The data:** the data runtime App Builder's generated apps use (`Data SQLite.incl`, the SQL Generator's
  `DataObject*.incl`, `Data Model.incl`, `Data Records.incl`; identical copies, `run_tests.sh`), linked with
  `-lsqlite3`. `Orders Database.incl` makes the database the first time in the app's Application Support folder, from
  `Orders Schema.sql` (the one place the tables are written down; held to `Model.json` by `tools/check_orders_schema.py`,
  which also runs the sample data through the rules on it), and the sample data goes in only into an empty database.
  Data > Start Over with the Sample Data makes it again.
- **The page:** Customers, Orders and Items tables with forms; a theme menu.
- **The rules on the web:** a balance over the credit limit is refused, and the message is shown; totals and balances
  follow every save.
- **Ship Today** moves the balance.
- **The Item form saves itself** when the page is hidden.
- **Shared data:** every visitor sees the same data; switching tabs refreshes.

## Two targets from one model (App Builder, planned)

The author: App Builder will offer **Desktop app** or **Web app** as the target. Both are compiled by FutureBasic,
over the same model, the same LogicBank for FutureBasic rules and the same data layer; only the UI layer and its
event model differ.

| | Desktop | Web |
|---|---|---|
| UI | XIB windows and views (XIB Generator.incl) | Web widgets (`Pages.incl`, generated) |
| Events | FB's `on dialog` / `on menu` / `on appevent` | FastCGI events through `WebOn` |
| Binding | `<Entity> Binding.incl` | `Web Binding.incl` |
| Runs | on the user's Mac | on a Mac server, behind nginx; any browser |

## XIB layouts and the layout tool (author, 2026-11-26: "go ahead with the XIB templates and layout tool")

A page can be laid out in a XIB: the file Interface Builder edits and a desktop app loads. One layout serves both
targets.

```
fn WebContainer( session, @"page", @"customersPanel", @"section" )
fn WebLoadLayout( session, @"customersPanel", @"CustomerPanel" )      // CustomerPanel.webxib, in Resources
fn WebOn( session, @"customerSave", @"clicked", @fn CustomerSave )     // widgets found by their Identifiers
```

### The rules (`tools/web_layout_reference.py` is the reference)

1. **Controls.** Each XIB element becomes one control. Frames are measured from the top-left (XIBs measure from the
   bottom-left). Plain nested views are see-through: their controls join the parent's.

   | XIB | Widget |
   |---|---|
   | editable text field (number formatter: number), secure, search, combo box | field (text, number, password, search) |
   | wrapping text field taller than 30 pt, a scroll view holding a text view | text area |
   | label (text style largeTitle / title1-3 / headline) | heading 1-4 |
   | label | text (secondary colour: muted) - or a field's label (step 2) |
   | **empty label with an Identifier** | **message band** (where WebSetMessage and bound forms speak) |
   | date picker | date, time or datetime-local field |
   | slider, colour well | range, colour field |
   | check box | check box |
   | radio buttons alone in a view, or one radio button | radio group |
   | pop-up button | drop-down (item tags as codes, else titles) |
   | scroll view holding a table view | table (column identifiers as keys, header titles, right alignment as `end`) |
   | box | card, or a **form** when it holds inputs; its title becomes a heading |
   | separator box, image view | divider, image |
   | push button (Return: primary); an image-only button | button; nothing |

2. **Labels.** A label just left of an input (in the same band, within 40 pt), or just above it (within 12 pt, left
   edges within 16 pt), becomes that input's label, without its colon.
3. **Rows.** Controls whose frames overlap by at least half the smaller height form a row, left to right.
   - A row of buttons is a toolbar, placed at the end when it starts past the middle.
   - Otherwise each control spans its share of 12 columns (`data-fb-span`). On a phone they stack one under another.
4. **Ids.** A widget's id is its Identifier (Interface Builder: Identity > Identifier), else `tag<n>` from its tag,
   else the XIB's own id. Rows are named `<parent>-r<n>`.

### Three implementations, held to one reference

| Where | What | Tested by |
|---|---|---|
| `Web Layout.incl` | Objective-C (`NSXMLDocument`) between the "XIB layout core" markers, plus FB: `WebLoadLayout`, `WebLoadLayoutView`, `WebLayoutBuild` (the tree -> the widget calls) | `tools/check_web_layout.py`: compiles exactly that text with GNUstep and compares its trees with the reference on 16 XIBs |
| `Layout Tool/Layout Tool.html` | JavaScript: the web preview | `tools/check_layout_tool.py`: the same comparison, in Chromium |
| `tools/web_layout_reference.py` | Python: the rules, readable | its own tests (a layout with one of everything; the repository's XIBs) |

**The file name:** FutureBasic compiles a `.xib` resource into a nib, which has no XML left to read. So the web app
carries the same XIB under the name `.webxib`; `WebLoadLayout` also reads a `.xib` that was copied unchanged. The
layout tool saves both names.

### The layout tool (`src/WebToolkit/Layout Tool/Layout Tool.html`)

One HTML file, with no network use: open it in any browser.

- **Design.** Open a `.xib` or `.webxib` (or drop one), or start a new layout.
  - Add controls from the palette: heading, label, message band, text field, number field, password, text area, date
    picker, check box, radio group, pop-up, push button, table, box, separator, image. A control added while a box
    is selected goes inside the box.
  - Drag to move and drag the corner to resize, on a 4 pt grid. Arrow keys nudge (Shift: 10 pt); Delete removes;
    Cmd/Ctrl+D duplicates; Cmd/Ctrl+Z undoes.
  - The inspector edits the Identifier (checked for being unique and valid), text, style (body, muted, headings),
    placeholder, default button, pop-up items (`code=Title`), radio choices, table columns (`Attribute: Title`),
    box title, the frame, hidden and disabled.
- **Web Preview.** The page as the web app will show it, with `web.css`: Desktop or Phone width, any theme.
- **FB Code.** The functions for the layout's buttons, tables and forms; `BuildPage` with `WebLoadLayout` and the
  `WebOn` lines; the `WebFormBind` / `WebBindField` lines to fill in.
- **Save .xib** (Interface Builder, a desktop app) and **Save .webxib** (the web app's Resources).
  - An opened XIB keeps everything the tool does not edit, so Interface Builder still opens it.
  - XIBs the tool writes use Interface Builder's own element forms, the same as App Builder's XIB generator.

The Orders example is laid out this way: `CustomerPanel.webxib`, `OrderPanel.webxib` and `ItemPanel.webxib`, each a
table beside a form, bound in `Pages.incl`.

**Next (BACKLOG):**
- App Builder opens the layout tool on an entity's Form (in a web view, saving into the project);
- the web target generates `.webxib` files from the generated Form XIBs;
- tab views and split views.

## Verification

- **Here** (`tools/run_tests.sh`):
  - fblint on every file (CR line endings, typed fns, keywords, gated NSLog, the toolbox names);
  - the HTTP core - the app answering browsers itself (author, 2026-12-11: "the Web app should have all the content
    needed built into the app, so we can run it as a developer in dev mode (self-contained)") - compiled with
    `-Wall -Werror`, 28 checks by hand (parameters, a request split across reads, refused requests, CGI answers into
    HTTP responses) and 7 with a real HTTP client against a server built from the same core
    (`tools/check_http_core.py`);
  - the FastCGI core, compiled and run behind nginx (`tools/check_fastcgi_core.py`, which also checks that the
    module's core is the tested one);
  - the copies identical in the module, the template and the example;
  - `tools/web_layout_reference.py --test`, `tools/check_web_layout.py` (the Objective-C, compiled with GNUstep),
    `tools/check_layout_tool.py` (the tool in Chromium: preview = reference on 16 XIBs, editing, undo, saving, FB code);
  - `tools/web_toolkit_reference.py --test`: 30 checks of `web.js` and the protocol in headless Chromium - AJAX
    without reloads, order, values, every event kind, append / redraw / remove, focus, enabled, theme, escaping, the
    lifecycle (shown first / again, hidden with an auto-save, visible, leaving by beacon), the unsaved-changes guard,
    a forged event refused, an ended session restarting, no inline script.
- **On a Mac:** passed 2026-11-28: `Web Server Test.fb`, `FastCGI Test.fb`, the Orders example's page, a customer, a
  refused credit limit, totals, Ship Today, the themes (a crash after a refused save, fixed in bd55a86). The 0.9 pass
  (TEST_SCENARIOS H-04, H-04a, H-05, H-07) covers the rest:
  1. Build the template and the example in FB.
  2. Start nginx with the project's `nginx.conf` and open http://127.0.0.1:8088/.
  3. Check that FB copies the `.webxib` resources unchanged (the page shows three panels; if not, the log says
     "no layout ...").
  4. Work through the example: a refused credit limit, Ship Today, two browsers, a reload, a switched tab saving the
     Item form.
  5. Open `src/WebToolkit/Layout Tool/Layout Tool.html` in Safari; open `CustomerPanel.webxib`; move a field; save;
     open the saved `.xib` in Xcode (Interface Builder).
  6. Send the Build Log and anything odd.
