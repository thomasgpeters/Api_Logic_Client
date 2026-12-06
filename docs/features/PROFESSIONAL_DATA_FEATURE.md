# Professional data: the SQL Generator's JSON:API side

The author's design (2026-11-25): the Professional edition uses the SQL Generator's own dictionaries
and arrays, and writes JSON:API requests for API Logic Server instead of SQL, from the ALS model.
So the pages, bindings and examples do not know which edition they run on.

## Where

| | |
|---|---|
| `src/AppBuilder/ALS Model.incl` (the Studio reads it too: `features/ALS_PROJECT_FEATURE.md`) | the model from `database/models.py` (every ALS project; the only model file from 17.04 on: `ALSModelFromModelsPy`, read as text, never run), or from `app_model.yaml` (ALS 17.3 and earlier) or `admin.yaml`; `ALSModelFromText` tells them apart by their contents: attributes, primary keys, relationships (name, direction, resource, fks), the display column (`favorite` / `user_key`). Line by line by indentation, the design of the C++ Studio's `Model::fromAppModelYaml` |
| `src/Professional/DataObject_JSONAPI.incl` | `GenerateJSONAPISelect / Insert / InsertRows / Update / Delete`, `JSONAPIPagePath`, `JSONAPIRowsFromAnswer`, `JSONAPILastError` |
| `src/Runtime/ALS Client.incl` | sends the requests (Bearer token, paging, errors) |
| `tools/jsonapi_reference.py` | the reference and its test: 19 checks against a running server |

## The generated app's data layer (built 2026-12-05: P2, P3, P4)

A Professional app is generated from a Professional project (Project > Create > New Professional Project...) with a
Professional licence. It has every Lite screen - the shell, pages, Forms, Lists, tiles, search, lookups, auto-complete,
the record popover, Settings - because those talk only to the app data interface (`AppDataList`, `AppDataSave`,
`AppDataRemove`, `AppDataLookup`, `AppDataLogin`, answers in `AppDataDone`). Only what is behind it changes:

| | Lite | Professional |
|---|---|---|
| data runtime (`EditionDataRuntimeFiles`) | Data SQLite, DataObject*, Data Model, Data Records, Logic Rules / Row / Engine, `App Data Lite.incl` | Data Model (Model.json: columns, keys), `ALS Client.incl`, `App Data Professional.incl` |
| the edition's windows (`EditionWindowRuntimeFiles`) | `App Settings Database.incl` (Settings: the folder) | `App Sign In.incl` (the sign-in), `App Settings Server.incl` (Settings: the server's address) |
| main program (`EditionMainStart`) | `DataOpen`, `DeclareStudioRules`, `DeclareRules`, `LogicActivate` | `AppDataServerUse( @"<the project's API Server>", <security> )` |
| business rules | in the app (`Studio Rules.incl`, `Rules.incl`) | on the server (Model > Export Rules to declare_logic.py); the rule files are not written |

`App Data Professional.incl`:
- **One request at a time**, queued in the order asked (a page asks for its lookups, then its records); the answer
  hops to the main thread (`dispatchmain`) and goes to the same `AppDataDone` as Lite's.
- **Lists** page by offset until `meta.total` rows have arrived. Each row becomes a record like Lite's: its
  attributes, the key filled in from the row's `id` when the attributes lack it.
- **Saves**: a new record leaves out a key the server makes (or one left empty); an update sends the entity's columns
  and the `S_CheckSum` the record was last read with (kept per `<entity>/<id>`), so a record another user saved first
  is refused ("row altered by another user"), not overwritten. The answer's record (a new key, the rules' values) is
  merged into the saved record; the page then lists again, which reads the new checksums.
- **The server's id** is the key's values joined by commas ("ALFKI", "10248", "Paris,France").
- **401 / 422**: "Your session has expired. Sign in again (Log In)."; the token is dropped, so the next request asks
  for a sign-in.
- **No server**: every request answers "No server is set: choose one in Settings…".
- The server is read for every request (`AppDataServerURL`: the user default `Server URL`, else the one registered at
  start), so a change in Settings takes effect at once.
- The SQL Generator's JSON:API side (`DataObject_JSONAPI.incl`, below) is for the developer's own queries with
  filters and joins; the pages need only list and save, so the data layer calls `ALS Client.incl` directly.

## Signing in (built 2026-12-05: P6)

App Builder reads whether the ALS project has security on (`ALS Project.incl`: `SECURITY_ENABLED` in
`config/config.py`, `config/default.env`, `.env` - the last one set wins; anything but false / no is on; the
`security/` folder every project has is no evidence) and keeps it in `Project.json` as `alsSecurity`. The main program
passes it to `AppDataServerUse( url, security )` and, when on, opens the sign-in window before the first page.

`App Sign In.incl` (Professional only; Lite's `AppDataSignIn` just answers):
- **The window**: the logo at the top (`SignInLogo.png`, `SignInLogoDark.png` in dark mode: the project's *Sign-in
  logo* from Project Settings, or Imagery's from `Templates/App`), "Sign in to <server>", User name (remembered in the
  user default `Server User`), Password, *Remember the password (in the Keychain)*, Cancel / Sign In (Return), and the
  copyright small at the bottom (the project's, else "© <year> Imagery Business Systems, LLC").
- **The password**: sent once to the server's login and dropped (`gALSPassword` cleared when the answer comes). Kept
  only when the user ticks *Remember*, and then only in the macOS Keychain, encrypted (a generic password item:
  service "<bundle id> sign-in", account "<user>@<server>"), as the Studio keeps its licence and AI key. Never in the
  user defaults, a file or the log. On the server the password is a werkzeug pbkdf2:sha256 hash in
  `app_user.password_hash`, the Imagery suite's login (Imagery LogicBank Studio's `auth_provider.py`, `studio-user.py`).
  **Two copies, two jobs** (author, 2026-12-05: "the password should be stored in the keychain for desktop
  applications, but the password needs to be in API Logic Server as well for that user record. They authenticate
  against the API Logic Server, not against the keychain, because we need a token"): the Keychain only fills in the
  field on this Mac; every sign-in is checked by ALS against its user record, and only ALS issues the token. A
  password changed on the server makes the remembered one fail ("Sign-in failed"): type the new one, Remember ticked.
- **Login**: `POST /api/auth/login`, then `/api/authentication-User/login` on a 404; the token is kept and sent as
  `Authorization: Bearer` on every request (`ALS Client.incl`).
- **Messages** (Imagery LogicBank Studio's `ApiClient`): no answer -> "The server is not reachable (<server>)."; 404 /
  405 -> "This server has no sign-in turned on (its security is off)..."; 500 and above -> an internal error; anything
  else -> "Sign-in failed. Check the user name and password."; a 401 later -> "Your session has expired. Sign in again".
- **No request before sign-in**: with security on and no token, every request but the login answers "Sign in first
  (Log In)." without going to the server.

Checked here: fblint on the runtime and on a generated project in each edition (`tools/check_app_pages.py`: a
Professional project with no SQLite or rules file resolves every call). To check on a Mac: TEST_SCENARIOS S-31 and S-32.

## The mapping

| Statement dictionary | SQL | JSON:API |
|---|---|---|
| first table | `FROM` | `/api/<resource>` |
| columns with aliases | `col AS alias` | rows renamed to the aliases; plus `id`, `S_CheckSum` |
| filters | `WHERE ... ?` | `filter=[{"name","op","val"}]` (eq ne lt le gt ge like notilike in notin; null for IS NULL) |
| OR on one column | `OR` | `in` |
| ORDER BY | `ORDER BY` | `sort=a,-b` |
| join to a parent | `WHERE child.fk = parent.key` (inner) | `include=<relationship from the model>`; rows without the parent dropped |
| INSERT / rows | `INSERT ... VALUES` | `POST` (one per row) |
| UPDATE / DELETE with one `=` key filter | `UPDATE ... WHERE` / `DELETE ... WHERE` | `PATCH` / `DELETE /api/<resource>/<id>` |

Refused (NULL, `JSONAPILastError`): OR across columns, a filter or sort on a joined parent, a join
the model has no relationship for, an UPDATE or DELETE without one `=` filter. Names are resource
names (Northwind: `Category` is table `CategoryTableNameTest`).

## Decisions

- **The model is API Logic Server's, never FutureBasic's** (author, 2026-11-25). The Studio points
  at the ALS project the app is built from (its folder or repository) and reads the model ALS
  generated there: `database/models.py` (every project: types, primary keys, foreign keys,
  relationship names), else `ui/app/app_model.yaml` (ALS 17.3 and earlier), with `ui/admin/admin.yaml`
  for the display column. Built: Open ALS Project (`features/ALS_PROJECT_FEATURE.md`). Read as text (as the C++ Studio does), never run.
- **From a public GitHub repository** (author, 2026-11-25): the repository's address (and a branch,
  `main` by default) is enough. The Studio reads the model file over plain HTTPS, no sign-in:
  `https://raw.githubusercontent.com/<owner>/<repo>/<branch>/<path>`, trying `database/models.py`,
  then `ui/app/app_model.yaml`, then `ui/admin/admin.yaml` (a path can be given), and `master` when
  `main` is not there. Checked from the cloud session: a raw file answers 200; GitHub's API
  (`api.github.com`) is not needed (it refused here, 403, and is rate-limited without a token).
  The copy is kept in `<project>/ALS Model/` with its address and date in `Project.json`; *Refresh
  Model* fetches it again. Raw files can lag a push by a few minutes (GitHub's cache). A private
  repository needs a token (the Keychain) - later.
- **No repository access? Drop the model file** (author, 2026-11-25; Professional): the Professional
  New Project screen takes the ALS project three ways - choose its folder (a clone of its
  repository), **drag and drop** the model file onto a drop zone (`app_model.yaml`, `models.py` or
  `admin.yaml`, or the whole project folder), or Choose... the file in an open panel (the fallback
  that always works). The Studio keeps a copy of the dropped file in the project (`<project>/ALS
  Model/`), so the model is there next time without the original. FB: a view registered for
  `NSPasteboardTypeFileURL` drags, `_viewDraggingEntered` / `_viewPerformDragOperation` (FB Examples,
  TableView Drag Drop).
- The two editions mirror each other (author): Lite points at the **SQLite file** and reads the
  model from the database itself (`SQLite Model.incl`); Professional points at the **ALS project** and
  reads the model ALS generated. Professional cannot read the server's database instead: the app speaks
  to ALS in ALS's names - resources (Category, stored in CategoryTableNameTest) and relationships
  (WorksForDepartment) - which only ALS's model has.

- The model file: `database/models.py` - in the same place for any database (checked: `ApiLogicServer
  create` on Northwind and on the CRM's contacts.sqlite, ALS 17.05.44; neither has `app_model.yaml`).
  **Parsed as text, never run** (author, 2026-11-25: no Python interpreter inside FutureBasic). The
  lines read: `class X(Base)`, `__tablename__`, `_s_collection_name`, `Column(...)` (type, primary key,
  `ForeignKey('table.col')`, `nullable=False`), `Mapped["X"]` / `Mapped[List["X"]]` relationships with
  `foreign_keys` and `back_populates`, `ForeignKeyConstraint` (composite keys); `Table(...)` views
  skipped. A to-many's key columns are its child's to-one that points back: by name *and* class
  (Customer, Employee and Location each have an `OrderList`). The model is keyed by resource, as
  `admin.yaml` keys it. No display column in models.py: `admin.yaml`'s `user_key` when there.
  `app_model.yaml` / `admin.yaml` (older projects) keep their reader. `/metadata` has no relationships.
- Relationship names are never guessed (Employee has two to Department).
- Inner-join rows on the JSON:API side, so both sides return the same rows.

## Verify

- `tools/models_py_reference.py <ALS project> <ALS venv python>`: models.py read as text against
  SQLAlchemy's own mappers on the same file - every class, table, attribute, primary key and
  relationship (name, direction, resource, key columns). Passes on Northwind (17 classes: role names,
  self and composite relationships) and the CRM (3). In `run_tests.sh` when `ALS_PROJECTS` and
  `ALS_PYTHON` are set. The FB port follows the reference line for line (fblint clean); it runs on a Mac.

- [x] `jsonapi_reference.py`: 19 checks against ALS 17.05 Northwind (same rows both ways; writes read back)
- [ ] The FB code on a Mac: lint passes; first use comes with App Data Professional
