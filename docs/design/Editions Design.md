# Editions Design

App Builder makes a business app in one of two editions. Both come from the same App Builder: the licence decides
which one a project can use (`Licence.incl`, `LicenceAllows`). How licences work, and what they cost, is in
[Licensing Design](Licensing%20Design.md).

| | Lite | Professional |
|---|---|---|
| Licence | free, no licence needed (author, 2026-11-28) | paid |
| Tiers | two: the app and its SQLite database | three: the app, an API Logic Server, the database |
| Data | `App Data Lite.incl`: the app opens the database itself (`Data Records.incl`) | `App Data Professional.incl`: JSON:API calls to the server (`ALS Client.incl`) |
| Business rules | in the app: LogicBank for FutureBasic, `Studio Rules.incl` and `Rules.incl` | on the server: LogicBank in ALS, `declare_logic.py` exported by App Builder |
| Sign-in | none (the database is on this Mac) | the server's sign-in when its security is on: `App Sign In.incl`, at start and on Log In |
| Status | built | built 2026-12-05, to be tested on a Mac (`features/PROFESSIONAL_DATA_FEATURE.md`) |

API Logic Server is open source and the same for everyone. What Professional sells is App Builder's three-tier
generation and its client runtime, not the server.

**The Lite edition is the seed for the marketplace** (author, 2026-12-05): building an application that integrates with
API Logic Server is a Professional feature, not in Lite. Lite is free and complete for a two-tier app; it brings
developers in, and Professional (ALS, pages, the AI rules) is what they upgrade to. Marketing material for that path
comes later (`BACKLOG.md`).

## Requirements (author, 2026-12-05)

Recorded as the author gave them; the backlog holds them as items, in priority order (`BACKLOG.md`, Professional
edition). P-numbers are used in both places.

- **P1 - A project is Lite or Professional, decided by its model's source.** The Project menu has one *New Project...*
  (author, 2026-12-11: "is it really necessary have two menu items under create? ... we should just have a single create
  project"). Its page starts from a SQLite database - a Lite project ("SQLlite database is naturally a lite edition
  project and does not have Page Designer feature") - or, with a Professional licence, from an API Logic Server project
  (*From an API Logic Server Project...*): a Professional project. The source is kept as the project's `edition` in
  `Project.json`; the Studio then shows that edition's menus, screens and views - a Professional project its
  Professional ones, a Lite project the Lite ones - and moving between projects of the two editions is seamless.
  Without a Professional licence there is one edition and the Generate items say just *Generate App*. Commands follow too: *Generate* knows the open project's edition
  and says so - **Generate Lite App** or **Generate Professional App** (author: "the generate app menu item should be
  smart enough to know if the project is a light edition or professional edition project"). The rule for every
  Professional command: shown with the licence, and only while no project or a Professional project is open.
  (Built 2026-12-05: `StudioUpdateCommands` in `Menus.incl`; the Pages view refuses a Lite project.)
- **P2 - Professional adds, it does not take away.** A Professional app has everything a Lite app has (the shell,
  pages, Forms, Lists, tiles, search, lookups, Settings...). Only the Professional features are switched on, and only
  when there is a valid Professional licence key.
- **P3 - App Builder does not make API Logic Server projects.** That is ALS's own work. App Builder points at an existing
  ALS project, reads its model (`ALS Model.incl`, `ALS Project.incl`) and generates a client app for it.
- **P4 - A Professional app does everything through the API.** List, get, insert, update and delete go to ALS's JSON:API
  (`/api/<Resource>`), not to a database: a multi-user, three-tier app with ALS in the middle, brokering the
  connections and talking to the database. The data layer is considerably different from Lite's
  (`App Data Professional.incl` on `ALS Client.incl`), behind the same app data interface, so the screens are the same.
  (Built 2026-12-05 with P2 and P3: `features/PROFESSIONAL_DATA_FEATURE.md` -> The generated app's data layer.)
- **P5 - The app's Settings has the server's base URL** (the ALS host serving the API middleware), beside or in place of
  the database folder Lite shows. (Built 2026-12-05: `App Settings Server.incl` - API Logic Server, Use, Default; the
  main program's `AppDataServerUse`; the user default `Server URL`; `AppDataServerURL` for every request.)
- **P6 - Security follows the ALS project.** An ALS project may have security on (authentication) or off. App Builder
  finds out which when it reads the project (its `config/config.py` / `.env` `SECURITY_ENABLED`, `security/`) and keeps
  it in `Project.json`. When it is on, the generated app signs in with ALS's built-in login (`POST /api/auth/login`,
  user name and password), receives a token (JWT) and sends it on every call (`Authorization: Bearer`); a 401 means sign
  in again. Other login providers come later. The pattern is Imagery LogicBank Studio's `ApiClient` (C++): login keeps
  the token, every request carries it, 401 says "your session has expired, sign in again", and a server with no login
  turned on is told apart from a wrong password. (Built 2026-12-05: `ALS Project.incl` reads `SECURITY_ENABLED` into
  `Project.json` `alsSecurity`; `App Sign In.incl` is the sign-in window, branded with the project's sign-in logo -
  Imagery's unless the developer chose their own in Project Settings - and a small copyright; a password the user asks
  to remember is kept in the macOS Keychain, encrypted. On the server the password is a werkzeug pbkdf2:sha256 hash in
  `app_user.password_hash`, as in every Imagery app with ALS's SQL login (Imagery LogicBank Studio's
  `auth_provider.py`); the app sends the password over HTTPS and never hashes it. The Keychain only fills in the field:
  the user authenticates against ALS, never against the Keychain, because the token comes from ALS.)

## One app, two data layers

What a user sees is the same in both editions: the shell, the pages, the XIBs, the bindings, the model diagram. Only
the data layer differs, behind one interface (the application layer of `App Shell Design.md`: the infrastructure is
replaced, the screens stay):

```
App Pages.incl  --  AppDataList / AppDataSave / AppDataRemove / AppDataLogin / AppDataKeyValues
                         |                                   answers in AppDataDone( op, entity, result, message )
          +--------------+---------------+
  App Data Lite.incl              App Data Professional.incl
  Data Records + Logic Engine      ALS Client (URLSession, asynchronous)
  SQLite on this Mac               API Logic Server -> database
```

The interface answers through a handler rather than a return value because a server's replies come back later. Lite
answers at once, through the same handler, so the pages never need to ask which edition they are in.

## The edition hook (`src/AppBuilder/Edition.incl`)

| Function | What it answers |
|---|---|
| `EditionProfessionalAvailable` | whether the licence includes the Professional runtime |
| `EditionOfProject( projectDict )` | `Project.json`'s `"edition"`; Lite unless Professional is available |
| `EditionDescription( edition )` | the edition in a few words, for the README and the main program |
| `EditionDataRuntimeFiles( edition )` | the data runtime, the rules engine, the edition's `App Data` file |
| `EditionMainStart( edition, host, user )` | the start-up: open the data, declare the rules, activate them |
| `EditionRulesInApp( edition )` | whether the rules run in the app |
| `EditionRefusal( edition, hasDatabase )` | why an app cannot be made, e.g. a Lite app from a model read from API Logic Server |

`ALS Client.incl`, `ALS Binding.incl` and `ALS App.incl` in `src/Runtime/` are no longer copied into generated apps:
they are the start of the Professional runtime.

## Rules: where the line is (author, 2026-11-26)

The split is not by kind of rule. It is by **where the rules run and who shares them**:

- **Lite** covers defining, testing and running rules for one person, on one Mac, against one SQLite database.
- **Professional** covers rules that many people share through a server: enforced there, exchanged with API Logic
  Server, connected to other systems, secured and governed.

LogicBank for FutureBasic is an open module, so holding rule kinds back from Lite would only weaken the free product.

| Feature | Edition | Why |
|---|---|---|
| The engine, every rule kind (formula, constraint, sum, count, copy, parent check, delete actions, events) | Lite | the open module; without it a Lite app has no behaviour |
| The Rules page, `Rules.json`, the rules check, `Rules.incl` generated | Lite | writing rules is the point of App Builder |
| Rules as sentences in the model's names, with suggestions while typing | Lite | how users write rules (`AI Assistant Design.md`) |
| Explain and the logic log | Lite | needed to trust the rules |
| Rules on the model diagram | Lite | documentation for the one user |
| Scenarios, `--prove`, test data that can be purged | Lite | testing is part of writing rules |
| In-app actions on rule results (e.g. *Release all releasable*) | Lite | local, started by the user |
| AI Assistant: Translate, Suggest Rules, Suggest Controls, with the user's own key | Lite | a bare schema becomes a working app; the user pays the AI provider |
| Import and export of `declare_logic.py` | Professional | only meaningful with an ALS project |
| Enforcement on the server (ALS is the authority) | Professional | three tiers |
| The FB and ALS rules proven equal (the same scenarios against both) | Professional | only when both exist |
| Multi-user correctness: concurrent saves, one transaction across clients | Professional | needs a server |
| Integration events: web services, mail, messaging (e.g. Flight Service filing) | Professional | they run on the server, with its secrets |
| Scheduled and background rules | Professional | something must run when no app is open |
| Authorization: row-level security, grants by role | Professional | ALS security; meaningless for one user |
| Rule governance: versions, sign-off, an audit trail, roles | Professional | a team's concern |
| AI through ALS's `genai-logic`, with shared prompts and settings for a team | Professional | AI on the server, for an organisation |

**A Professional client also runs the rules locally, as a preview.** The app shows "this would be refused" as you type,
while the server makes the final decision.

**Professional rules can be written in Imagery LogicBank Studio** (author, 2026-12-05: "It's possible for a business to
purchase both App Builder for FutureBASIC and Imagery LogicBank Studio, and in that way LogicBank Studio will be used to
create business rules for the model"). LogicBank for FutureBasic, built into the generated app, is the Lite edition's
only: a Professional app is connected to API Logic Server, and its business rules live in the ALS layer, not in the
app. A business with both products writes and governs those rules in LogicBank Studio, against the same ALS project
App Builder reads; App Builder's own Rules page and Export Rules remain for a business without it.

**Upgrading carries the rules over.** The same sentences work in both editions: moving a project from Lite to
Professional exports its rules to `declare_logic.py` unchanged.

What is next for Professional is in the [roadmap](../ROADMAP.md) (phase 4).
