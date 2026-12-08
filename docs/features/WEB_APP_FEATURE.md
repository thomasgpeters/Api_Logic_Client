# Web App - Generate Web App, Lite and Professional

Author, 2026-12-08: "we need to generate web application ... for both a light build and a professional build.
Obviously, the professional build is enriched by the page designer and the light edition is a simple web application
with the same capabilities as the other as a desktop."

## What the user sees

- **In App Builder:** *Generate > Generate Web App* (shift-command-G; titled *Generate Lite Web App* or *Generate
  Professional Web App* by the project's edition). A progress sheet ticks the steps; the web app is written into
  `<project>/WebApp/`, beside the desktop app's `FBapp/`. Open `WebApp/<project>.fbeproj` in FutureBasic and build it;
  nginx in front of it (its `nginx.conf` is in the folder) serves the pages, as for any Web Toolkit app
  (`docs/features/WEB_TOOLKIT_FEATURE.md`, `src/WebToolkit/README.md`).
- **In the browser:**
  - The app's title, a row of page buttons, the theme (as the system, Light, Dark, Colourful, Base), the page shown.
  - **Lite:** one page per table, as the desktop Lite app: a search field, the List, and the Form of the row chosen,
    with New, Save and Delete (Delete asks: click it again). The data is the project's SQLite database and the business
    rules run in the web app (LogicBank for FutureBasic): what a rule refuses is shown in the Form's message band.
  - **Professional:** the pages designed in App Builder: their parts in order, each in a card with its header (else
    "Orders Details" / "Orders List") and footer, the labels and paragraphs between them. The first part drives the page
    (a List with the search above it, or a Detail with the record navigator First / Previous / n of N / Next / Last);
    a part that follows another shows the records of the current record (children, its parent, the same record); a
    new record in a part of children takes the chosen record's key (a new line of the chosen order). A part that is not
    editable shows its fields without buttons. The data is the API Logic Server's: the rules run on the server, a
    refused save shows the rule's message. When the ALS project has security on, each visitor signs in on a Sign In
    card first; the token is kept in their session, and a token that ends brings the card back.
  - Tiles are shown as a List on the web; a part linked "through" a join table shows every record of its entity.

## The files

| In `<project>/WebApp/` | From | When |
|---|---|---|
| `<project>.fbeproj` | `Settings2.plist` (`src/Templates/Project`), `data.fbproj` generated | every time (Settings2 when missing) |
| `Model.json` | the model (as the desktop app's) | every time |
| `Web Pages.json` | the pages: one per entity (Lite) or the designed pages (Professional) | every time |
| `Pages.incl` | generated: `AppTitle`, `AppStarting` (Lite: `DataOpen`, `DeclareStudioRules`, `DeclareRules`, `LogicActivate`; Professional: `WebDataServerUse( server, security )`), `BuildPage` -> `WebAppBuild` | every time |
| the Web Toolkit, `web.js`, `web.css`, `Web App Pages.incl`, the data layer | `src/Runtime` (through the workspace) | every time |
| `Web App.glbl`, `Web App.main`, `Server Window.incl`, `Info.plist`, `nginx.conf`, `fastcgi_params`, `com.example.webapp.plist` | `src/Templates/Web` | when missing |
| `Rules.incl`, `Studio Rules.incl` (Lite) | `src/Templates/App`; the Studio's rules (Rules Bridge.incl) | when missing; Studio Rules every time |

The data layers have the same function names, so `Web Binding.incl` and `Web App Pages.incl` are the same in both:

- **Lite** - `Data SQLite`, `DataObject*`, `Data Model`, `Data Records`, `Logic Rules`, `Logic Row`, `Logic Engine`
  and `Web Data Lite.incl` (no sign-in).
- **Professional** - `Data Model`, `ALS Client` and `Web Data Professional.incl`: `DataFetch` (GET, page by page until
  `meta.total`), `DataFetchOne` (GET by id when the filter is the key), `LogicInsert` (POST), `LogicUpdate` (PATCH with
  the S_CheckSum the record was read with), `LogicDelete`, `LogicMessage`, the sign-in.

`Web Pages.json`:

```
{ "title": "Northwind", "edition": "lite" | "professional",
  "pages": [ { "title": "Order Entry", "icon": "doc.text",
               "parts": [ { "entity": "Orders", "display": "detail" | "list" | "listDetail",
                            "attributes": [ ... ] (absent: the entity's shown fields),
                            "follows": null | { "part": 0, "how": "children" | "parent" | "same", "fks": [], "parentKeys": [] },
                            "editable": true | false, "header": "...", "footer": "..." } ],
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
- **Rules:** Lite runs them in the web app (the Studio's from `Rules.json`, then the developer's `Rules.incl`);
  Professional's run on the server.

## How it works

- Reference: `tools/web_app_reference.py` - `web_pages` (the file the generator writes), `part_filter`,
  `new_child_values`, `widget_id`, `field_widget`, `search_rows`, `part_header` / `part_footer`; `--test` on the
  Northwind fixture.
- Runtime: `src/Runtime/Web App Pages.incl` (the pages, their events), `Web Data Lite.incl`, `Web Data Professional.incl`;
  copies of the Web Toolkit's files (kept identical to `src/WebToolkit`: `tools/check_web_app.py`).
- Generator: `src/AppBuilder/Web Generator.incl` (`WebGenerate`, `WebGenPages`, `WebGenPagesSource`,
  `WebGenProjectFile`); the command: `GenerateWebApp` in `Project Actions.incl`; the menu item in `Menus.incl`.
- Widget ids: `nav<n>`, `p<n>`, `p<n>_search`, `p<n>_<part>_table / _form / _f<field> / _msg / _new / _save /
  _delete / _first / _previous / _next / _last / _where`, `p<n>_t<k>`; the Sign In card: `signIn`, `signInUser`,
  `signInPassword`, `signInMsg`, `signInGo`.

## Verification

- `python3 tools/web_app_reference.py --test` - the pages from the model and the designed pages, the following parts'
  records as `pages_reference.resolve_page` gives them, the ids, the fields, the search.
- `python3 tools/check_web_app.py` - plays the generator's `Pages.incl` and `data.fbproj`, assembles a Lite and a
  Professional web project from the runtime and the templates, and runs `fblint` on each; checks the keys the
  generator writes are the reference's and the runtime reads them.
- On a Mac (not possible here): Generate Lite Web App on Northwind, build `WebApp/Northwind.fbeproj`, run nginx with
  the folder's `nginx.conf`, open the site; then a Professional project against a running API Logic Server, with
  security on and off. Test scenarios S-45 and S-46 (`docs/TEST_SCENARIOS.md`).

## Not yet

- Paging of long lists (the List shows every record), editable grids and the page's one Save (PD-5), cascade
  deletes, the looks of headers and texts, links between pages ("opened from"), the record popover, Auto Complete and
  record tiles: the desktop app has them; the web app has the List (foreign keys shown by the parent's name), the Form
  (drop-downs for lookups) and the Delete that asks twice.
