# App Builder for FutureBasic: User Guide

*Turn your data model into a native Mac app, with business rules, written in FutureBasic.*

![Architecture: a SQLite database or an API Logic Server project goes through the generator into the project workspace and out as a FutureBasic project; FutureBasic builds the Mac app, which enforces the business rules on every save](design/architecture.svg)

## Contents

1. [What it does](#1-what-it-does)
2. [What you need](#2-what-you-need)
3. [Getting started](#3-getting-started)
4. [Creating a project](#4-creating-a-project)
5. [Where your files live](#5-where-your-files-live)
6. [Entity definitions](#6-entity-definitions)
7. [Project settings](#7-project-settings)
8. [Generating the app](#8-generating-the-app)
9. [Screens: FutureBasic's nib keywords](#9-screens-futurebasics-nib-keywords)
10. [Business rules](#10-business-rules)
11. [Importing and exporting ALS rules](#11-importing-and-exporting-als-rules-declare_logicpy)
12. [Making the generated app your own](#12-making-the-generated-app-your-own) (12.1 after delivery)
13. [Opening projects again](#13-opening-projects-again)
14. [Checking your work](#14-checking-your-work)
15. [Troubleshooting](#15-troubleshooting)
16. [Menus, toolbar and keyboard shortcuts](#16-menus-toolbar-and-keyboard-shortcuts)
17. [The SQL Generator](#17-the-sql-generator)
18. [What is not built yet](#18-what-is-not-built-yet)

---

## 1. What it does

App Builder for FutureBasic reads a **data model** (the tables, columns, keys and relationships of
a SQLite database, or the model of an [API Logic Server](https://apilogicserver.github.io/Docs/)
project) and writes a complete **FutureBasic project** for it:

- a **Form** and a **List** screen part (XIB) for every entity, in macOS system colours, so light
  and dark mode work with no extra code;
- **binding code** that moves a record into a Form and back, and records into a List;
- a **data runtime** that reads and writes the project's SQLite database;
- **LogicBank for FutureBasic**, a rules engine that enforces your **business rules** (totals,
  formulas, checks, copies, what happens on delete) on every save, in one transaction;
- the **project** itself: groups, a short main program, and starting files for your own code.

You keep working on the app in FutureBasic. Everything the generator writes is plain, readable
FB, and your own code lives in files that regeneration never touches.

## 2. What you need

| | |
|---|---|
| A Mac | with FutureBasic's requirements (macOS 15 or later) |
| [FutureBasic](https://www.brilorsoftware.com/fb/) 7 | to build App Builder and the apps it makes |
| Xcode's command-line tools | FutureBasic compiles with them; they also provide `python3`, which the rules tools use |
| A data model | a SQLite database file (`.sqlite`, `.db`, `.sqlite3`), or an API Logic Server project |
| A licence | none for **Lite**: it is free, with no licence or registration. **Professional** needs one. |

**Lite needs no licence.** Everything the Lite edition does works from the first launch.

**Help → Upgrade to Professional…** opens the Licence page. It says you are on the Lite edition, lists what
Professional adds (API Logic Server projects, three-tier apps for many users, the rules exchange with Python, the page
designer), and has **Upgrade to Professional…**. When you have a Professional licence, copy it and come back: the page
offers **Use the Licence on the Clipboard**, one click (or **Enter Licence…** and paste it). Professional's commands then
appear in the menus; until then they are not shown at all. With a Professional licence the item is called
**Your Licence…**: who it is for, the edition, the licence number, issued and valid until, what it includes - never the
key itself - and **Renew…**. The licence is kept in your Keychain and checked on your Mac, with no network needed.

## 3. Getting started

1. Open `src/AppBuilder/Studio for FB.fbeproj` in the FutureBasic editor and build it. It builds
   *Studio for FB*, which calls itself App Builder for FutureBasic.
2. The window opens on the **Welcome** page: the Imagery logo and the product's name at the top,
   and below them a card with your **Recent Projects** (double-click one to open it),
   **Open Project…** and **Create Project**.

The window resizes freely, down to 1000 × 620. Once a project is open, its entity list runs down the left and the
page beside it changes as you work; until then, the Welcome page uses the whole window.

## 4. Creating a project

There is one command: *Project → New Project…* (⌘N), or **Create Project** on the Welcome page. The model's
source decides the edition, and App Builder follows it from then on:

- **a SQLite database** makes a **Lite** project. A SQLite project has no Page Designer.
- **an API Logic Server project** (the **From an API Logic Server Project…** button, shown with a Professional
  licence) makes a **Professional** project: a client for the server, with Pages and Import / Export Rules.

Without a Professional licence there is one edition and *Generate* says just **Generate App**. With one, it names
the edition the open project makes: **Generate Lite App** or **Generate Professional App**. Nothing else to switch.

**Create Project** opens the **New Project** page.

1. Click **Choose…** and pick your SQLite database. The page shows what it found, for example
   *"14 tables, 2 views: Category, Customer, Employee, …"*.
2. The **Project Name** fills in from the file name. Change it if you like.
3. Click **Create** (or press Return).

The database is **copied into the project** (its `Database/` folder, with the `-wal` and `-shm`
files when present), and the project works from that copy from now on. Your original is never
changed. The entity list fills in; click an entity to see its definitions.

If a project with that name already exists, App Builder asks whether to **open it** instead.

### From an API Logic Server project (Professional)

**From an API Logic Server Project…** on the New Project page (shown with a Professional licence) starts from the model API Logic Server generated (its resources, attributes, keys and
relationships) instead of a database. Name the project, then point App Builder at the ALS project with one
of the three tabs in the card:

| Tab | What you do |
|---|---|
| **Folder or File** | **Choose…**, or drop on the drop area the ALS project's folder (its `database/` or `ui/` folder works too) or its model file (`database/models.py`, `ui/app/app_model.yaml` or `ui/admin/admin.yaml`) |
| **Git** | choose **GitHub** or **Another Git server**, type or paste the repository's address, then **Read** (or Return). GitHub: a **public repository** (`https://github.com/owner/repo`, or `…/tree/<branch>/<subfolder>`), read over HTTPS. Another Git server (GitLab, Bitbucket, your company's own): `https://…/repo.git` or `git@server:owner/repo.git`, cloned with `git` (Xcode's command line tools); a private repository uses your own git set-up (an SSH key or a credential helper) - App Builder never asks for a password |
| **Running Server** | **Connect to a Running Server…**: the server form (below) |

The line under the tabs says what the chosen tab asks for, and only that tab's controls show. The page opens on
Folder or File, with a drop area (a download icon over *Drop folder or file*); what was read is summarised under it.

The page shows what the model holds and where it came from, and fills in the Project Name. Enter
the **API Server** the generated app will talk to (`http://localhost:5656` by default) and click
**Create**. App Builder keeps a copy of the model in the project (`ALS Model/`), so the project
opens again without the original. It reads the model; it never runs it.

The summary also says whether the ALS project has **security** on (its `SECURITY_ENABLED`, in `config/config.py`,
`config/default.env` or `.env`): *Security on: the app will sign in…* or *Security off*. The generated app follows it
(8.2).

**A running server instead?** The **Running Server** tab's **Connect to a Running Server…** opens the server form
(base URL, user name, password). **Create** signs in with that name and password, reads the server's model
(`/metadata`: the attributes and their types; `/ui/admin/admin.yaml`, the admin app's settings: the relationships and
the columns that name a record), and only then makes the project. A copy of both is kept in the project's
`ALS Model` folder, so it opens again without the server. Neither names the primary keys: the Studio takes a column
named `Id`, else the columns a relationship points at. If the server cannot be reached or refuses the sign-in, it
says so and makes nothing. The password is not saved. A server with security off needs only its address. *Model → Open API Logic Server Metadata…* (⌘J) reads a saved
`/metadata?include=attributes` response (on its own, without the relationships).

## 5. Where your files live

Everything lives in your Application Support folder. *Help → Show Workspace in Finder* opens it
(`~/Library` is hidden in Finder). To keep your projects somewhere else, choose another folder in
*App Builder → Settings…* (⌘,), **Workspace**: **Choose…** picks the folder, **Default** goes back to the one
below, **Show in Finder** opens it. New projects are made in the chosen folder, with the runtime and templates;
projects made before stay where they are and still open from Recent Projects.

```
~/Library/Application Support/App Builder for FutureBasic/
├── Recent Projects.json           the Welcome page's list
└── workspace/
    └── <name> Project/            one folder per project: back it up, and you have it all
        ├── Project.json           name, model source, base URL, user name, About text, branding
        ├── Design.json            your adjustments to the entity definitions
        ├── Rules.json             the project's business rules (rules bridge, Rules page)
        ├── Branding/logo.png      the app icon picture, when you add one
        ├── Database/<db>.sqlite   the project's own copy of the database
        ├── FBapp Lite/            the generated FutureBasic project, Lite edition
        ├── FBapp Professional/    ... Professional edition (each edition its own folder)
        ├── WebApp Lite/           the web app (Generate Web App), and WebApp Professional/
        └── Tests Lite/            the app's tests (Generate App), and Tests Professional/
```

**One folder per edition.** With the Professional licence a project can be built as either edition (its edition is
chosen in the project), and each edition is written to its own folders - `FBapp Lite/` and `FBapp Professional/`,
`WebApp Lite/` and `WebApp Professional/`, `Tests Lite/` and `Tests Professional/` - so building one never overwrites
the other. A project generated before 2026-12-11 has one `FBapp/` (and `WebApp/`, `Tests/`): the next generation
moves it to the folder of the edition that built it. Below, `FBapp/` stands for the folder of the project's edition.

Passwords and tokens are never written to these files; they go in your Keychain.

## 6. Entity definitions

Click an entity in the list. Its **attribute table** shows, for every column:

| Column | Meaning | You can change it |
|---|---|---|
| Name | the column in the database | |
| **Title** | the field label on the Form and the column heading in the List | ✓ |
| Data Type | the database type | |
| **FB Type** | the FutureBasic type the generator recommends | ✓ |
| Size | text length or numeric size | |
| Key | primary key and how it is made (identity, autoincrement, assigned) | |
| Required / Default | from the database | |
| **Form Control** | Text field, Text area, Integer field, Decimal field, Date picker, Time picker, Date and time picker, Checkbox, **Radio buttons**, **Dropdown**, **Auto-complete**, **Read-only text**, **Hidden** | ✓ |
| **Values** | a value list for Radio buttons or a Dropdown (`Retail, Wholesale, Online`, or code = label pairs `R = Retail, W = Wholesale`); for a foreign key, what its Dropdown shows (`→ person.givenName`) | ✓ |
| **Form Width** / **List Width** | in points | ✓ |
| Adjusted | ✓ when you changed something | |

Edit a cell and press Return: the change is saved to `Design.json` straight away and kept every
time you regenerate. Clear a cell to go back to the recommendation.

Under the entity's summary is a row of three popups:

- **Control**: select an attribute in the table, then choose its control. The first item,
  *Recommended: …*, goes back to the generator's choice for the column's type (DATE a date picker,
  DATETIME and TIMESTAMP a date and time picker, TIME a time picker; a text column whose name
  ends in *Date*, such as Northwind's OrderDate and ShippedDate, a date picker too). You can also
  type a control's name in the Form Control cell. In the app, a date picker over an empty date
  shows today dimmed; Save keeps the date empty unless you pick one.
- **Form layout**: how many columns of fields the Form has. *Automatic* gives 1 column up to 10
  fields, 2 up to 24, then 3; or choose 1, 2 or 3. Generate XIBs to see it.
- **Icon**: the SF Symbol on the entity's button in the app's navigation bar, with a preview
  beside the popup. *Icon: recommended* goes back to the generator's choice from the entity's name.

What each control does:

- **Dropdown**: a foreign key gets one by default. It lists the rows of the table it refers to,
  shows a readable column (its *name*, *title* or *description*, a column whose name contains
  "name", else its first text column) and stores the key. Type a value list in **Values** to offer
  those values instead; any attribute can have one, a type or status field for example. The list
  is written into the generated code. `Retail, Wholesale, Online` stores what it shows;
  `R = Retail, W = Wholesale, O = Online` stores the code (`R`) and shows the label (`Retail`).
  The first item is empty: no value. Beside a foreign key's Dropdown, an **info button** (ⓘ)
  shows the chosen record's details in a popover, for example an Order's Customer. It is dimmed
  until a record is chosen.
- **Auto-complete** (for a foreign key, or any attribute with a **Values** list): a text field that finds the related record, or the local value, as you type. The matches open in
  a list under the field (or above it, near the bottom of the window); choosing one shows its name and stores its key.
  When you choose it, a settings row appears under the Control popup: **Show** (the related record's field the user
  sees and types), **After 1, 2 or 3 letters**, **Up to 5, 8, 12 or 20 results**. With a Values list the matches come
  from it (labels shown, codes stored), and **Allow other values** keeps what the user types when it is not in the
  list, and offers it from then on, after a restart too. Generate to apply.
- **Radio buttons**: one per value of the **Values** list, up to 8 (with more, or with no list,
  the attribute gets a Dropdown). Code = label pairs work the same way: the label is the button's
  title, the code is stored. Side by side when they fit, else one under the other.
- **Checkbox**: for yes / no columns (BOOLEAN, BIT), stored as 1 or 0.
- **Read-only text** shows a value without letting the user change it. A key the database makes
  for you (an `INTEGER PRIMARY KEY`, with or without `AUTOINCREMENT`) is read-only by default; a
  key you type yourself, such as a customer code, stays a text field.
- **Hidden** leaves the attribute off the Form and the List. It stays in the database, and a save
  leaves its value as it was.

**Derived attributes are read-only.** An attribute a rule computes (a formula, sum, count or copy) is shown as
Read-only text on the Form, as a column you cannot type in on an editable grid and in the row editor, and it is never
sent on a Save: the rules compute it. App Builder finds them in the project's rules (the Rules page, `Rules.json`) and,
for an API Logic Server project, in its logic (`logic/declare_logic.py` and `logic/logic_discovery/`, read as text and
kept as `<project>/ALS Model/logic.py`). A project made from a GitHub or Git address before this was added: open the
ALS project again to read its logic; a local folder is read on its own the next time the project opens. Hidden stays
hidden.

**The order of the attributes** is the order of the Form's fields, the List's columns and a tile's lines (the tile's
title is the first attribute shown). Drag a row in the attribute table to move it, or right-click it: **Move Up**,
**Move Down**, **Move to Top**, **Move to Bottom**, **Reset to the Model's Order**. The order is saved in `Design.json`
and used on the next Generate.

Dates are stored as `1996-07-04`, times as `14:30:00`, and dates with times as
`1996-07-04 14:30:00`: the forms SQLite's date and time functions read.

- **Format** (the popup at the right of the row): how a value is shown - **Date**, **Time**, **Date and time**,
  **Currency**, **Percentage**, **Number** or **Text**. App Builder recommends one from the column's type and name
  (*Format: Currency* for a REAL `UnitPrice` or `Freight`, *Format: Percentage* for `Discount`, *Format: Date* for a DATE
  column); choose another to override it. The app shows the value in the Mac's own style (`$1,234.50`, `15%`,
  `Dec 10, 2026`) in forms, lists, tiles and the web app; a Currency or Percentage field also takes `$12.50` or `15%` typed.
  The database keeps the plain value (`12.5`, `0.15`, `2026-12-10`). Generate to apply.

## 7. Project settings

*Project → Project Settings…* (⌘;) holds what goes into the generated app beyond the model:

- **About text**, up to 250 characters (a counter shows how many are left). It appears in the
  app's **About** box, under its name, icon and version.
- **App icon**: paste (⌘V) or drag a picture into the well. It is kept as
  `<project>/Branding/logo.png` and deployed as `FBapp/AppLogo.png`; the app shows it in its
  header, its Dock icon and its About box. Select it and press Delete to remove it. **Without a
  picture, the symbol:** an SF Symbol for the header instead, with a preview beside it.
  In Finder (and in the Dock before it starts) the app has the Imagery ib icon, `FBapp/AppIcon.icns`: put your own
  `.icns` in its place to change it; App Builder never overwrites it.
- **Tag-line**: a short description under the app's name, up to 80 characters.
- **Copyright**: at the left of the footer (nothing there when it is empty: the app's name is already in its header). Its company also heads the window's title:
  *Imagery Business Systems, LLC | Northwind* (just the app's name when the copyright names no company).
- **Sign-in logo** (Professional projects): the logo at the top of the app's sign-in window. Paste or drag your own
  logo into the well; it is kept as `<project>/Branding/signin_logo.png`. Left empty, the sign-in window shows the
  Imagery logo (the colour one in light mode, the white one in dark mode). The window also shows the copyright above,
  in small type (Imagery's when the copyright is empty).

**Done** saves everything in `Project.json`. The project's heading in App Builder shows the same
icon, the picture or else the symbol.

### 7.1 The model diagram

*Model → Show Model Diagram* (⇧⌘D) opens the project's **entity-relationship diagram** in your
browser (`<project>/Model ERD.html`): every entity, its attributes and keys, and every relationship
(crow's foot = many, dashed = optional). The **business rules** are drawn where they act: ƒ formula,
Σ sum, # count, ⇣ copy and ! parent required on the attributes; ✓ constraint and ⚡ events in the
header; ⊘ delete action on the relationship.

Drag an entity by its header, and use its triangle to open and close it. Click an entity to see
its relationships, rules and attributes in the side panel. Scroll to zoom, drag the background to
move, *Find* an entity or attribute, switch the theme, and **Export SVG** to keep a copy.
Details: `features/MODEL_DIAGRAM_FEATURE.md`.

## 8. Generating the app

Generating needs a licence (the free Lite one is enough, see §2).

**The runtime and templates.** On first launch, and whenever they are missing, App Builder copies
`src/Runtime` and `src/Templates` from the repository it was built in into
`~/Library/Application Support/App Builder for FutureBasic/workspace/Runtime` and `…/Templates`.
It finds the repository from where its own app sits, and asks you to choose your Api_Logic_Client
folder only when it cannot. While it runs from that repository, *Generate App* copies them fresh
every time, so an app always gets the runtime App Builder was built with.
*Generate → Update Runtime and Templates…* does the same on demand.

| Command | Key | Writes into `FBapp/` |
|---|---|---|
| Generate XIBs | ⇧⌘X | every entity's `<Entity>Form.xib` and `<Entity>List.xib`, and `Model Tags.incl` |
| Generate XIB for Selected Entity | ⌘E | the selected entity's two parts |
| Generate Binding Code | ⌘B | `<Entity> Binding.incl` for every entity |
| Generate App | ⌘G | all of the above, plus the project, the main program, `Model.json`, `Credits.rtf`, the runtime and the starting files |

*Generate App* shows its progress in a sheet: each step listed and ticked as it is done, a bar that moves with
them, and at the end **Generated** and a **Done** button that closes the sheet (at the sheet's right margin, a long
message wrapped beside it). Done stays dimmed until it has
finished. If a step fails it is marked in red and the sheet says the app was not generated.

Then open **`FBapp/<name>.fbeproj`** in FutureBasic and build it. The project is laid out in groups:

| Group | Holds | Regenerated? |
|---|---|---|
| Runtime | the data runtime, the SQL Generator, LogicBank for FutureBasic, the app shell, records as tiles | yes, copied fresh |
| Model · Bindings · Resources | `Model Tags.incl`, `<Entity> Binding.incl`, `Model.json`, the XIBs, `Credits.rtf` | yes |
| Rules | `Studio Rules.incl` (generated) and **`Rules.incl` (yours)** | `Rules.incl`: never |
| Pages | `App Pages.incl`: a page per entity (its List and Form), or in a Professional app the pages you designed, and each page's navigation button | yes |
| Controller · View | **`EventHandlers.incl`, `Theme.incl`, `Menus.incl`, `Windows.incl` (yours)** | never |
| Main | `<name>.main`: settings, handlers, start-up | yes |

`README.md` in `FBapp/` is a developer's tour of the generated project, file by file, and every
generated file starts with a comment saying what it does and whether it is regenerated.

**Where to customize.** In FutureBasic, search the project for **`CUSTOMIZE:`**: every place meant for your own code
is marked, in the files that are yours - what a control or a menu does (`EventHandlers.incl`), the colours
(`Theme.incl`), your rules (`Rules.incl`), your own pages, menus and globals. The README's *Where to customize* table
lists them, and `App Pages.incl` says where each thing it holds is changed instead (most in the Studio). The files
that are yours are written only when missing: an app generated before 2026-11-28 gets the markers when you delete a
file and generate again. The web app does the same (Generate Web App): its `EventHandlers.incl`, `Rules.incl` (Lite)
and `Web App.glbl` are yours, marked `CUSTOMIZE:`, and its `README.md` lists them (`docs/WEB_APP_GUIDE.md`, section 4).

**The app's tests.** *Generate App* also writes **`<project>/Tests Lite/`** (or `Tests Professional/`), the project's test folder beside `FBapp Lite/` and `WebApp Lite/`: `Test Plan.html` (and `.md`), the test plan - the
app, each page, each business rule, step by step, with what you should see and Pass / Fail; print it or save it as a
PDF. **`<name> Tests.fbeproj`**: build and run it in FutureBasic and it tests the app's data for you - every entity's
list read, a record added to each table, read back, changed and deleted, each sum and count rule's total checked -
PASS / FAIL in its window and in `Results.txt`. A Lite app's tests work on a copy of its database; a Professional
app's on its API Logic Server (use a test server: they add and delete records). `run_tests.sh` runs it from Terminal,
and `testharness.json` makes the folder a suite of the Imagery Testing Harness. The folder's `README.md` says more.

### 8.0 The web app

*Generate → Generate Web App* (⇧⌘G; *Generate Lite Web App* or *Generate Professional Web App*) writes the same
project as a web app into **`<project>/WebApp Lite/`** (or `WebApp Professional/`), beside the desktop app's folder,
with the Web Toolkit for FutureBasic. Everything the web app needs is built into it - its pages, `web.js`, `web.css`,
the model - and it answers the browser itself, so nothing else has to be installed to try it:

1. Open `WebApp Lite/<name>.fbeproj` in FutureBasic and build it (⌘B).
2. Double-click **`Start.command`** in the folder. It starts the app (a Professional app's API Logic Server first,
   when it does not answer and its project is on this Mac - its log goes to `ALS Server.log`) and opens your browser
   on **`http://127.0.0.1:8090/`**. The app's own window says what it serves.
3. Double-click **`Stop.command`** when you are done: it quits the app and stops what Start started (a server you
   started yourself is left running).

On a server, nginx stands in front of the app for HTTPS and a public address: the folder's `nginx.conf` passes the
requests to the app on `127.0.0.1:9010` and serves the site on `http://127.0.0.1:8088/` (the toolkit's README says
how). Start and Stop are written again on every generation.

- **Lite:** a page per table, as the desktop app - search, the List, the Form of the row chosen, New, Save, Delete
  (click Delete twice). The data is the project's SQLite database; the business rules run in the web app.
- **Professional:** the pages you designed - their sections in cards with their headers and footers, your labels and
  paragraphs, each section showing the records of the one it follows. The data and the rules are the API Logic
  Server's; when its security is on, each visitor signs in first. A section ticked *Editable* that lists another's
  rows (an order's lines) is edited in its grid: type over a cell (a product by its name), **Add Row**, **Delete Row**;
  **Save** then saves the whole page - the order and its lines - in one transaction, through the server's rules.
- **Both:** every list shows its rows a page at a time - "Rows 1-50 of 830", First / Previous / Next / Last and the
  **Max rows** field (empty or 0: every row on one page).

Regenerated every time: `Pages.incl`, `Web Pages.json`, `Model.json`, the project file and the runtime. Yours, written
only when missing: `Web App.glbl`, `Web App.main`, `nginx.conf` and, in Lite, `Rules.incl`. `Server Window.incl`, the
app's own window, holds nothing of yours and is written again too.
What the web app does not have yet: `docs/features/WEB_APP_FEATURE.md` → *Not yet*. Step by step, with pictures:
the web app's own guide, [`WEB_APP_GUIDE.md`](WEB_APP_GUIDE.md), and for testers [`WEB_APP_UAT.md`](WEB_APP_UAT.md).

### 8.1 The app's look

Every generated app has the same frame (`App Shell.incl`):

- a **toolbar** at the top: **Search** first (a magnifying glass, labelled for the page: *Search
  Customers*, *Search Products*), a separator, then **New**, **Save**, **Delete** and **Refresh**, and at the far right the **theme menu**. They
  follow what you are doing: **Save** comes on only when you have changed something in the Form,
  **Delete** only when a record is shown (not while you fill in a new one). Like any Mac toolbar you can
  rearrange it (right-click it, *Customize Toolbar…*), and the app remembers how you left it;
- a **page action bar** at the top of every page, above its cards, whatever the page holds: on the left
  the page's icon and title (after a left arrow, **Back**, on a page you opened from another's record: Professional);
  **New**, **Delete**, **Refresh**, **Cancel Changes** and **Save** on the right. Save and Cancel Changes come
  on when the page has a change not saved, and the bar then says *Changes not saved*. **Save** saves every change on
  the page together (on a designed page, the editable parts' changes in one transaction); **Cancel Changes** puts
  the page back as it was saved, the Form and the grids with it. What just happened (*Saved.*, why a save was
  refused) shows in the bar too;
- the **search dialog** (click Search): **Search by** a field, or *Any Field*, then the value, in the
  control that suits the field: a **calendar** for a date (the records of that day); a **dropdown of
  the field's values** when it has only a few, such as a type or a status (worked out from the records);
  a **text box** for anything else (the records holding every word you type, any case, any accent).
  The List narrows at once, the navigator counts only those records, and the line under the window's
  title says how many match. *Show All* brings every record back; a new page starts a new search;
- a **dark blue navigation bar** on the left (darker in dark mode), with a button and an icon per
  entity; with many entities (twenty tables, say) the buttons scroll;
- a slim **header** with the app icon, the app's name and the tag-line, and on the right **Log In** where
  the app signs in to a server (connect it to your sign-in in `EventHandlers.incl`, `DoLogin`); the **theme
  menu** (System / Light / Dark) is at the right of the toolbar;
- **full screen:** the green button (or *View → Enter Full Screen*) gives the app its own space; the
  cards, the List and the Form's fields, the navigator and the toolbar all stretch with the window;
- a **footer** with the copyright on the left and the **record navigator** in the middle: four icons, First,
  Previous, Next and Last (circled arrows in the accent colour), round *Customer 3 of 91*. A page
  opens on its first record, selected in the List with the focus there, so the arrow keys move through the
  records too. First and Previous are dimmed on the first record, Next and Last on the last. What just
  happened (*Saved.*, why a save was refused, *5 of 91 match*) shows under the window's title. New, Save,
  Delete and Refresh are in the toolbar, and in the *Records* menu (⌘N, ⌘S, ⌘R);
- a **divider** between the List card and the Form card: drag it (the cursor shows the up-and-down arrows)
  to give the List or the Form more height. Each page keeps its own, and the app remembers it the next time
  it opens;
- the **page**: the entity's List in a card at the top and its Form in a card below, both the
  full width of the window.

Choose a row and its record fills the Form. **Save** writes the Form through the business rules:
a refused save changes nothing and shows the rule's message. **New** empties the Form, and Save
then adds the record. **Delete** asks first; the rules decide what happens to related records.

**Grid or tiles.** A switch at the right of the List card's title shows the records as a grid or
as **tiles**: rounded panels, three or four across depending on the window's width, each with the
record's name as a subheading and up to four other fields in smaller text. Click a tile to see its
record in the Form, as you would a row. The record you are on has a ring round its tile, and the
footer's navigator moves the ring from tile to tile, scrolling to keep it in view. The page remembers
your choice while the app runs.

**Settings.** The app's own *Settings…* (⌘,, in the application menu) shows where its data is: the
**Database folder** and the SQLite file's name. **Choose…** moves the database to another folder (a copy:
the file it leaves stays as it is; when a file of that name is already there, you choose to use it or replace
it), **Default** goes back to the app's own database, and **Show in Finder** opens the folder with the file
selected. The page on screen shows the records from the database in use at once, and the app remembers the
folder (`App Settings.incl`, replaced on every Generate App).

A **Professional** app has no database of its own: its *Settings…* shows the **API Logic Server** it works
through, for example `http://localhost:5656`. Type another address and click **Use** (it must start with
`http://` or `https://`); **Default** goes back to the server the app was generated for. Every user of the app
works through that server, which keeps the data; the page on screen asks the new server for its records at once
(user default `Server URL`).

Change the colours in `Theme.incl` (yours). Add pages of your own in `Windows.incl`, after
`AppPagesBuild`; the file shows how.

### 8.2 Editions

The app is generated in the open project's edition, and *Generate* says which.

- **Lite** (*Generate Lite App*), free and open source: the app opens the project's SQLite database itself and runs
  the business rules inside the app. When it runs, it opens the database (`Data: opened …` in the NSLog window) and
  activates its rules (`Logic: rules active for N entities`).
- **Professional** (*Generate Professional App*, a Professional project and licence): a three-tier app. It works
  through the API Logic Server named on the New Project page from an API Logic Server (**API Server**, for example
  `http://localhost:5656`): every list, save and delete goes to the server, and the server runs the business rules
  and keeps the data, so many people can use the app at once. A record someone else saved since you read it is
  refused ("row altered by another user"): Refresh, then make your change again. The app has everything a Lite app
  has - the pages, Forms, Lists, tiles, search, lookups - and its *Settings…* names the server (8.1). Its rules
  belong on the server: write them in the Rules page and *Model → Export Rules to declare_logic.py*. A project
  with no API Server address is not generated; App Builder says what to fill in.

  **Signing in.** When the ALS project has security on, the app opens with its **Sign In** window: your logo (or
  Imagery's, Project Settings), *Sign in to <server>*, the user name (remembered) and the password, and the copyright
  at the bottom. Sign In (Return) signs in with the server's own login and the app keeps the token it receives for
  every request; nothing goes to the server before that ("Sign in first"). Tick **Remember the password (in the
  Keychain)** to have it filled in next time: it is kept encrypted in the macOS Keychain, nowhere else; untick it to
  forget it. The Keychain only fills in the field: every sign-in is still checked by the server against your user
  record there, and only the server gives the app its token. When the token expires the app says *Your session has expired. Sign in again* - click **Log In**. A
  wrong password, a server that cannot be reached and a server with no sign-in turned on each get their own message.
  On the server, passwords are kept as hashes (pbkdf2:sha256 in `app_user.password_hash`, the login the Imagery apps
  share); the app sends the password over the connection and never stores it in its settings.

A Lite app needs a SQLite database: a project read from an API Logic Server makes a Professional app, or create the
project from the server's SQLite database (*New Project…*, a SQLite database), which gives the same model.

## 9. Screens: FutureBasic's nib keywords

Every screen part the generator writes is a **XIB**, Interface Builder's file, which you can open
and change in Xcode. FutureBasic compiles the XIBs listed in the project into nibs when it builds,
and your FB code puts them on screen with its **nib keywords**:

| Keyword | What it loads | FutureBasic reference |
|---|---|---|
| `nibwindow tag, nibName [, identifier]` | a window | [nibwindow](https://www.brilorsoftware.com/fb/documentation/FBHelp/pgs/nibwindow.html) |
| `nibview tag, nibName [, identifier [, origin [, superviewTag]]]` | a view (a Form or List part) into the window, or into another view | [nibview](https://www.brilorsoftware.com/fb/documentation/FBHelp/pgs/nibview.html) |
| `nibtoolbar tag, nibName` | a toolbar | [nibtoolbar](https://www.brilorsoftware.com/fb/documentation/FBHelp/pgs/nibtoolbar.html) |
| `nibmenu nibName` | a menu | [nibmenu](https://www.brilorsoftware.com/fb/documentation/FBHelp/pgs/nibmenu.html) |
| `nibpopover tag, nibName` | a popover | [nibpopover](https://www.brilorsoftware.com/fb/documentation/FBHelp/pgs/nibpopover.html) |

The same pages are in FutureBasic's own help, and in the FutureBasic_Documentation repository
under `FBHelp/Resources/English.lproj/pgs/`.

**In the generated app.** `Windows.incl` (yours, written once) builds the window and its pages:

```
void local fn BuildWindows( title as CFStringRef )
fn ApplyTheme                                           // Theme.incl: the colours
fn ShellBuildWindow( title, APP_TAGLINE, APP_COPYRIGHT ) // App Shell.incl: navigation, header, footer
fn AppPagesBuild                                        // App Pages.incl: a page per entity
fn ShellShowPage( 0 )                                   // start on the first page
end fn
```

`AppPagesBuild` (in `App Pages.incl`) loads each entity's parts into the shell's content view:

```
nibview _customerView, @"CustomerForm", , ( 0, 0 ), _shellContent
nibview _customerList, @"CustomerList", , ( 0, listY ), _shellContent
```

**In App Builder itself**, the same keywords load one part per XIB:

```
nibwindow _window, @"MainWindow"                    // Windows.incl: BuildWindow
nibview _welcomeView, @"WelcomeView",, ( x, y )      // BuildSubViews: each page
nibview _newProjectView, @"NewProjectView",, ( x, y )
nibtoolbar _mainToolbar, @"Toolbar"
```

**What to know when you use them:**

- **The tag you pass becomes the view's tag.** The controls inside keep the tags the XIB gives
  them. The generated ones are named in `Model Tags.incl` (`_customerView`, `_customerCompanyName`,
  …), so your code reads and fills them with `ControlStringValue`, `ControlSetObjectValue` and the
  `<Entity> Binding.incl` functions. A tag must not be used by another control in the window.
- **`nibName` is the XIB's name without `.xib`** (`@"CustomerForm"`), and the XIB must be listed
  as a resource in the project. The generator lists every part it writes.
- **`superviewTag`** puts the view inside another one (a tab, a pane, a box) instead of the
  window's content view. This is how the generated pages sit in the shell's content area.
- **`identifier`** picks one view out of a XIB that holds several; without it, the first is loaded.
- **`origin`** is in the superview's coordinates, measured from the **bottom left**.
- **Load once, then show and hide** (`ViewSetHidden`): every load makes new copies of the views.
  Change a view right after its `nib…` call (size it, fill it, hide it), as the generator does.
- **Changing a part's layout:** open its XIB in Xcode. A regenerated part is rewritten, so for
  anything the generator decides, change the entity definitions (§6), and keep hand-made screens
  in XIBs of your own.

More about XIBs (what is inside one, frames and resizing, checking one with `ibtool`) is in
`reference/XIB Reference.md`.

## 10. Business rules

Business rules keep the data right whoever changes it: an order's total is the sum of its lines,
a customer's balance may not exceed the credit limit, a line takes its price from the product.
You **declare** them once, and **LogicBank for FutureBasic** enforces them on every save.

### 10.1 Where rules live

- **`Rules.incl`** in the generated project is yours: write rules in FB in its `DeclareRules`
  function. It is created once and never overwritten.
- **`Studio Rules.incl`** is generated from the project's `Rules.json` every time you
  *Generate App* (the rules approved on the Rules page, §10.5, and those imported from ALS, §11). Don't edit it;
  it is rewritten. Without a `Rules.json` it holds an empty `DeclareStudioRules`.
- The app's main program calls both, then `LogicActivate`.

### 10.2 Saving through the rules

In your own code, save records through the engine instead of writing them directly:

```
if ( fn LogicInsert( @"OrderDetail", aRecord ) == NO ) then alert 1, NSAlertStyleWarning, fn LogicMessage, @"", @[@"OK"], NO
fn LogicUpdate( @"Order", aRecord, NULL )        // NULL: the record's own key
fn LogicUpsert( @"OrderDetail", aRecord )         // update when the key exists, else insert
fn LogicDelete( @"Customer", @{ @"Id":@"ALFKI" } )
```

A record is a mutable dictionary of column → value. Each save is **one transaction**: if any rule
refuses it, nothing changes (neither the row nor the totals it would have updated), and
`LogicMessage` says why.

### 10.3 The rules you can declare

A rule function takes the row being saved (`logicRow`) and reads it with `LogicDouble`,
`LogicString`, `LogicValue`, `LogicIsEmpty`, `LogicOldValue` and `LogicChanged`, and its parent with
`LogicParentDouble`, `LogicParentString` and `LogicParentValue`.

**Formula**: an attribute computed from the row and its parents.

```
// OrderDetail.Amount = Quantity * UnitPrice
local fn OrderDetailAmount( logicRow as LogicRowRef ) as CFTypeRef
end fn = fn NumberWithDouble( fn LogicDouble( logicRow, @"Quantity" ) * fn LogicDouble( logicRow, @"UnitPrice" ) )

fn LogicFormula( @"OrderDetail", @"Amount", @fn OrderDetailAmount, @[ @"Quantity", @"UnitPrice" ] )
```

The list names what the formula reads. Formulas run in dependency order, and on an update a
formula whose inputs did not change is skipped. A parent's attribute is named
`@"Order.ShippedDate"`; when it changes on the parent, the children recompute.

**Constraint**: a condition that must hold, with a message (`{Attr}` shows the row's value).

```
local fn CustomerCreditCheck( logicRow as LogicRowRef ) as BOOL
end fn = ( fn LogicDouble( logicRow, @"Balance" ) <= fn LogicDouble( logicRow, @"CreditLimit" ) )

fn LogicConstraint( @"Customer", @fn CustomerCreditCheck, @"Balance {Balance} exceeds credit limit {CreditLimit}" )
```

**Sum and count**: a parent's total over a child list (the model's `<Child>List` names), with an
optional condition on the child.

```
local fn OrderIsUnshipped( logicRow as LogicRowRef ) as BOOL
end fn = fn LogicIsEmpty( logicRow, @"ShippedDate" )

fn LogicSum( @"Order", @"AmountTotal", @"OrderDetailList", @"Amount", NULL )
fn LogicSum( @"Customer", @"Balance", @"OrderList", @"AmountTotal", @fn OrderIsUnshipped )
fn LogicCount( @"Customer", @"UnpaidOrderCount", @"OrderList", @fn OrderIsUnshipped )
```

Totals are **adjusted**, never recounted: adding a line adds its amount, changing it adds the
difference, and moving an order to another customer takes it off one and adds it to the other.
The parent is then saved through its own rules, so adding a line updates the order's total and the
customer's balance, and checks the credit limit, in one save. Totals belong to the rules: a new row
starts them at 0, and a save from your code cannot overwrite them.

**Copy**: a parent's value, taken on insert (and when the row moves to another parent), not kept in
step afterwards.

```
fn LogicCopy( @"OrderDetail", @"UnitPrice", @"Product", @"UnitPrice" )
```

**Parent check**: a filled-in foreign key must find its parent.

```
fn LogicParentCheck( @"OrderDetail", @"Product", @"Product {ProductId} does not exist" )
```

**Delete action**: what deleting a parent does to its children. `prevent` refuses while there are
children, `cascade` deletes them too (through their rules), and `nullify` empties their foreign key.

```
fn LogicDeleteAction( @"Customer", @"OrderList", @"prevent", @"Customer {Id} still has orders" )
fn LogicDeleteAction( @"Order", @"OrderDetailList", @"cascade", NULL )
```

**Events**: your code at a set moment.

```
void local fn OrderShipped( logicRow as LogicRowRef )
// send a mail, write a log line, ...
end fn

fn LogicRowEvent( @"Order", @fn OrderAudit )        // during the save; must not change the row
fn LogicCommitEvent( @"Order", @fn OrderShipped )   // after the save has committed, once per row
```

A row event that changes the row fails the save, because the change would bypass the rules (use a
formula or a copy instead). Commit events never run for a save that was rolled back.

### 10.4 What happens on a save

```
insert   copy → parent check → formulas → adjust parents → constraints → row events → write
update   the same (formulas whose inputs did not change are skipped) → write → children follow
delete   delete actions → adjust parents → row events → write
commit   commit events, once per row
```

At start-up, `LogicActivate` checks every rule against the model (names, child lists, parent roles,
formulas that depend on each other in a circle) and refuses to start the rules if something is
wrong, with an alert and the details in NSLog. With `isLoggingOn`, the NSLog window shows each
rule as it fires, indented by how far the save has chained.

### 10.5 Rules as sentences: the Rules page

Write a rule the way you would say it, in your model's own names, and App Builder's AI translates it into
LogicBank for FutureBasic rules. You read them and approve them; nothing the AI proposes is used until you do.

1. **Project > Customize > Business Rules** (⌘4) with a project open.
2. The first time, **AI Key…**: paste your Anthropic API key (console.anthropic.com, API Keys). It is kept in
   your Keychain and shown again only by its last four characters. Leave the field empty to remove it.
3. Type a sentence, for example *A Customer's Balance is the sum of its Orders' AmountTotal where ShippedDate is
   empty.* After two letters of a word, the model's entity, attribute and relationship names are offered.
4. **Translate** (or Return). The AI thinks first, so allow up to a minute or two. Then one of three things
   happens:
   - **A question.** The sentence could mean two things (which child list, which code). Answer it, and the
     translation goes on.
   - **Rules to approve.** App Builder first checks them against the model: every entity, attribute, parent role
     and child list must exist, and a rule may only read and compute. When the check finds something, the AI is
     told and asked again, twice at most. Then you see each rule's title, the rule in plain terms and its
     FutureBasic. **Approve** saves them to the project's `Rules.json`; **Discard** drops them.
   - **Not translated.** The sentence names something the model doesn't have, or asks for something no rule
     can do (send an email). The page says why, and what would work instead.
5. The page lists the project's rules: on or off, the entity, the kind, the sentence. Select one to see it in
   full. **Switch Off** keeps a rule but leaves it out of the app; **Remove Rule** deletes it.
6. **Generate App** writes the rules that are switched on into `FBapp/Studio Rules.incl`, checked against the
   model as it is then. A rule that no longer fits (a column renamed, say) is written switched off, with the
   reason, so the app still builds, and you are told which.

What is sent to Anthropic: the sentence, the model's names and types (tables, columns, keys, relationships) and
the rules already approved. Your data and the database file are never sent. The prompt is a file you can read
and change: `Templates/AI/Rules Prompt.md` in App Builder's workspace (Application Support).

The rules may call four helpers that every `Studio Rules.incl` carries: `StudioDays( first, last )` (the days
between two ISO dates, both counted), `StudioOnOrAfter( a, b )`, `StudioRound( x, places )` and
`StudioRoundUp( x, step )`. The samples (`samples/Telecom`, `Customs`, `FlightPlanner`) each have a
`Rule Sentences.md`: every rule of the sample as a sentence to try, with the rule expected.

## 11. Importing and exporting ALS rules (`declare_logic.py`)

> **For now:** App Builder contains no Python, so these two commands say "coming" until they are
> rewritten in FutureBasic, and *Generate App* writes an empty `Studio Rules.incl`. Put the app's
> rules in `Rules.incl`. The Terminal commands below work today, from this repository's folder.

An ALS project's rules (LogicBank, in Python) can come in, and go back out (Professional):

- *Model → Import Rules from declare_logic.py…* (⌥⌘I): choose the ALS project's
  `logic/declare_logic.py`. The rules go into the project's `Rules.json`, and a message says how
  many came in and how many were switched off (see below). *Generate App* then writes them into
  `Studio Rules.incl`.
- *Model → Export Rules to declare_logic.py…* (⌥⌘E): writes the project's rules as LogicBank rules.

The reference for both is `tools/rules_bridge.py`, which you can run from Terminal in this
repository's folder:

```bash
python3 tools/rules_bridge.py import path/to/logic/declare_logic.py --model "<project>/Database/<db>.sqlite" --rules "<project>/Rules.json"
```

```bash
python3 tools/rules_bridge.py generate --rules "<project>/Rules.json" --model "<project>/Database/<db>.sqlite" --out "<project>/FBapp/Studio Rules.incl"
```

```bash
python3 tools/rules_bridge.py export --rules "<project>/Rules.json" --model "<project>/Database/<db>.sqlite" --out declare_logic.py
```

- **Import** translates each rule's `lambda row: …` into FB: `row.Quantity * row.UnitPrice`,
  `row.ShippedDate is None`, `row.Order.ShippedDate`, comparisons, and `and` / `or` / `not`. Child
  lists and parent roles are found from the model.
- A rule it **cannot translate safely** (a Python function, a conditional expression, an event)
  arrives **switched off**, with its Python kept beside it in `Rules.json` for you to rewrite in FB.
  Nothing is lost and nothing is guessed; the import lists which rules these are.
- If you edited `Rules.json` by hand, **check** it first:
  `python3 tools/rules_bridge.py check --rules … --model …`.
- **Export** writes an unchanged imported rule exactly as it came, and translates edited ones from FB.
- `--help` shows every option.

## 12. Making the generated app your own

- **Yours, never overwritten:** `EventHandlers.incl` (what happens on clicks and menus),
  `Menus.incl`, `Windows.incl` (the window and its pages), `Theme.incl` (the colours), `Rules.incl`,
  and the project's build settings. Delete one to get a fresh copy at the next *Generate App*.
- **Regenerated:** `App Pages.incl`, `README.md`, the XIBs, bindings, `Model.json`, `Model Tags.incl`,
  `Studio Rules.incl`, the runtime and the main program. To change these, change the model, your
  adjustments or the rules instead.
- `Model Tags.incl` names every view and control tag, for your own code.
- **Buttons** are Mac-style pills (on macOS 26 the system's own capsule; on macOS 15 the same shape
  drawn in system colours): Save in the accent colour, Delete in red. For classic push buttons, set
  `gThemePillButtons = NO` in `Theme.incl`.

### 12.1 After delivery: updating an app you have given out

Once an app is in other people's hands you keep working on it, and there are two ways forward. Use both;
which one depends on what is changing.

**Go back to App Builder when the change comes from the model.** A new table or column, a removed
column, another control for a field, a rule written as a sentence, the About text or the branding: change
it in App Builder (or in the database, then open the project again so App Builder reads it) and run *Generate App*. App Builder rewrites
only its own files (the *Regenerated* list above), so your `EventHandlers.incl`, `Menus.incl`,
`Windows.incl`, `Theme.incl` and `Rules.incl` come through unchanged, and the runtime is refreshed with
any fixes made to it since. This is the way forward for as long as the app's shape is the model's.

**Work as a FutureBasic developer for everything else.** What a button does, a menu, a window of your
own, a report, a rule the sentences cannot say: open `FBapp/<name>.fbeproj` in FutureBasic and write
it in the files that are yours (search for `CUSTOMIZE:`). The project is a normal FB project: the
runtime is copied into it, so it builds on any Mac with FutureBasic, without App Builder.

**Two things to know before regenerating a delivered app:**

- **A generated file you edited is overwritten.** If you changed a XIB, a binding, `App Pages.incl` or
  the runtime by hand, regenerating puts it back. Move the change into a file that is yours, or into the
  model, first. Keep `FBapp/` under git (it is in the workspace, *App Builder → Settings…* shows where):
  after *Generate App*, `git diff` shows exactly what App Builder changed, and a lost edit is one
  `git checkout` away.
- **Your users' databases are not changed by a new version.** A delivered app copies its database to
  the user's Application Support folder on the first run and keeps using that copy (or the file in the
  folder chosen in its Settings). A new version that expects a new column will not find it there. Until
  App Builder does this for you (backlog), add the column yourself at start-up, in your own code: run
  `ALTER TABLE <table> ADD COLUMN <column> <type>` before the first page opens (a column that already
  exists only gives an error you can ignore). Removing or renaming a column needs a copy of the table;
  test it on a copy of a real user's database.

**Taking the app over for good.** If the app has grown away from the model, you can stop using App
Builder for it: copy `FBapp/` out of the workspace into your own source folder and carry on in
FutureBasic. This is one way: App Builder does not read your changes back, so a later *Generate App*
into that folder would overwrite its generated files. The runtime then stays at the version you copied;
newer runtimes are in App Builder's `workspace/Runtime` folder if you want to bring one over by hand.

## 13. Opening projects again

- **Welcome page:** double-click a project in Recent Projects. *Project → Recent Projects* (⌘1)
  brings you back to the list, and *Clear Recent Projects* empties it.
- **List or tiles:** the switch beside the search field shows the projects as a list or as tiles, three
  across. Each tile has an icon for what the app runs on (a desktop for a desktop app, a server for an
  enterprise app on API Logic Server, a phone for a mobile app) with the app's name beside it, its short
  description (the tag-line from Project Settings, else the start of the About text), and at the bottom a
  calendar with the day it was made and a person with its author. Click the pencil beside the description
  to edit it right on the tile; Return saves it as the project's tag-line. Click a tile to pick it;
  click its name, or double-click the tile, to open it. Right-click a tile for the same menu as the list's rows: Open,
  Show in Finder, Remove from Recent Projects, Delete Project…. *App Builder → Settings…* (⌘,)
  sets the **Default project view**, the one the page opens with: Tiles, until you choose List, and the
  **Workspace** (section 5).
- **Search:** type in *Search projects* to show only the projects whose name, model or folder contain
  the text; clear it to see them all. App Builder remembers your last 200 projects.
- **Open Project…** (⌘O): choose a project's `Project.json` in the workspace.
- If the project's database has moved, you are asked to find it, and the new place is remembered.
- **Right-click a project** in Recent Projects for *Open*, *Show in Finder*, *Remove from Recent
  Projects* (the project stays in the workspace) and *Delete Project…*. Right-click an entity in the
  Objects list for *Generate XIB* and *Show Model Diagram*.
- **The Project menu follows what is on screen:** on the Welcome page it acts on the project selected
  in Recent Projects, elsewhere on the open one, and names it (*Delete “Northwind”…*, *Show “Northwind”
  in Finder*, *Close “Northwind”*). A tick marks the page showing, Recent Projects or Entity Definitions.
- **Delete Project…** (*Project* menu): the open project, or on the Welcome page the one selected in
  Recent Projects, goes to the **Trash** after you confirm, with its database copy, settings, rules
  and generated app. The database you started from is not touched. To restore the project, drag its
  folder back out of the Trash.

## 14. Checking your work

- **Without a Mac** (this repository): `tools/run_tests.sh` runs every check: the FB coding rules,
  the rules engine's scenarios, the proof that every rule is needed, and the rules bridge.
- **On a Mac:** `python3 tools/make_logic_test.py <db.sqlite> ~/Desktop/LogicTest`, then build and
  run `~/Desktop/LogicTest/Logic Test.fbeproj`: the same scenarios, in FutureBasic.
- **XIBs:** `xcrun ibtool --errors --warnings --notices --output-format human-readable-text File.xib`.
- **A generated app:** `<project>/Tests/` - its test plan and its test app (§8).
- **Every feature, by hand:** `TEST_SCENARIOS.pdf` walks you through each one, step by step, with
  what you should see and a box to tick.

`TESTING.md` describes every test.

## 15. Troubleshooting

| What you see | What to do |
|---|---|
| FutureBasic quits (crashes) when you build | A file listed in the project is missing beside it. FB's own headers (`NSLog.incl`, `Tlbx ….incl`) must be `include`d from a source file, not listed in the project (`tools/fblint.py` checks this). Also check *Build Settings*: the SDK must be one your Xcode has (see `src/CleanApp`). |
| Translator or compiler errors after pulling | The FB editor rewrites files when it opens them: `git stash`, pull again, build. If the errors name lines that look already fixed, your copy is behind. |
| `Data: the database is missing` | The project's `Database/` copy is gone: open the project and find the database when asked. |
| `The business rules are not active` | `LogicActivate` refused the rules; the alert and NSLog name the rule and attribute. |
| A save is refused | `fn LogicMessage` has the reason: a constraint's message, a parent check, a delete that is prevented. |
| `A row event changed …` | An event tried to change the row: use a formula or a copy rule instead. |
| `python3: command not found` | Install Xcode's command-line tools (`xcode-select --install`). |
| `statement is NULL` in NSLog | A query does not match the database's tables; the log line shows the SQL. |

When something is unclear, paste the Build Log or the NSLog lines into a session.

## 16. Menus, toolbar and keyboard shortcuts

Every command in App Builder, menu by menu: what it does, its key, and when it can be used. A command is enabled
only when what it works on is there: with no project open, only the commands that open or create one are.
Professional's commands are hidden until a Professional licence is entered, and hidden again while a Lite project is
open (a project made from a SQLite database is always Lite: section 4).

### 16.1 App Builder (the application menu)

| Command | Key | What it does |
|---|---|---|
| About App Builder for FutureBasic | | The version and the copyright. |
| Settings… | ⌘, | **Workspace**: the folder that holds your projects (Choose…, Default, Show in Finder). **Default project view**: the Welcome page as a List or as Tiles. |
| Hide App Builder · Quit App Builder | ⌘H · ⌘Q | As in every Mac app. |

### 16.2 Project

| Command | Key | What it does | Needs |
|---|---|---|---|
| New Project… | ⌘N | Opens the **New Project** page. Choose a SQLite database, name the project, Create: a Lite project (section 4). With a Professional licence the page also has **From an API Logic Server Project…**: a Professional project from an ALS project's folder, model file, Git repository or running server. | |
| Open Project… | ⌘O | Opens a project's `Project.json`. If its database or model file has moved, App Builder asks where it is now (section 13). | |
| Recent Projects | ⌘1 | The Welcome page: your projects as a list or tiles, with the search. Double-click (or click a tile's name) to open one. A tick shows while it is the page in view. | |
| Entity Definitions | ⌘2 | The open project's entities on the left and the selected entity's attributes, with the control, size and title each will get (section 6). | a project |
| Customize → Pages | ⌘3 | The **Page Designer**: pages made of entities, a List or a Detail each, linked by the model's relationships (Professional). | a Professional project |
| Customize → Business Rules | ⌘4 | The **Rules page**: a rule written as a sentence, translated into LogicBank for FutureBasic, approved, kept with the project (section 10.5). | a project; an Anthropic API key to translate |
| Clear Recent Projects | | Empties the Recent Projects list. The projects themselves stay in the workspace. | a project in the list |
| Close Project | ⇧⌘W | Saves the project's settings and closes it; back to the Welcome page. Nothing is deleted. The item names the project. | a project |
| Project Settings… | ⌘; | The open project's **About** text and **branding** (logo, sign-in logo, tag-line, copyright) for the generated app (section 7). | a project |
| Show Project in Finder | ⌥⌘R | The project's folder in the Finder: on the Welcome page, the project selected there; elsewhere, the open one. The item names it. | a project, or one selected |
| Delete Project… | | Asks first, then moves the project's folder (the database copy, settings, rules and generated app) to the **Trash**, where you can still get it back, and takes it out of Recent Projects. On the Welcome page it acts on the project selected there; elsewhere, on the open one. The item names it. | a project, or one selected |

### 16.3 Edit

FutureBasic's standard Edit menu: **Undo** ⌘Z, **Cut** ⌘X, **Copy** ⌘C, **Paste** ⌘V, **Select All** ⌘A, for the
text fields, the cells you edit in the attribute table, and the logo wells in Project Settings.

### 16.4 Model

| Command | Key | What it does | Needs |
|---|---|---|---|
| Show Model Diagram | ⇧⌘D | Writes `<project>/Model ERD.html` and opens it in your browser: every entity, its attributes and relationships, and the rules on them (section 7.1). | a project |
| Import Rules from declare_logic.py… | ⌥⌘I | Reads an API Logic Server's rules into the project. Being rewritten in FutureBasic: for now it says so. | a Professional project |
| Export Rules to declare_logic.py… | ⌥⌘E | Writes the project's rules as an API Logic Server's `declare_logic.py` (section 11). Being rewritten in FutureBasic: for now it says so. | a Professional project |

A model is opened by **New Project…** or **Open Project…**; there is no separate command to open a database.

### 16.5 Generate

| Command | Key | What it does | Needs |
|---|---|---|---|
| Generate App | ⌘G | Writes the complete FutureBasic app for the open project: the screens (XIBs), the bindings, the pages, the data layer, the rules, the runtime and its tests. A sheet shows each step ticked off (section 8). Without a Professional licence it is just *Generate App*; with one it names the edition the project makes: **Generate Lite App** (SQLite, the rules in the app) or **Generate Professional App** (through the API Logic Server). Lite and Professional builds go to different folders (`FBapp Lite/`, `FBapp Professional/`). | a project, a licence (the Lite licence is free) |
| Generate Web App | ⇧⌘G | The same project as a web app in `<project>/WebApp Lite/` (or `WebApp Professional/`), with **Start.command** and **Stop.command** to run it on your Mac (section 8.0). Named by edition like Generate App. | a project, a licence |
| Show Generated App in Finder | ⌥⌘G | The generated app's folder in the Finder: open its `.fbeproj` in FutureBasic to build it. | a project |

The developer's commands (Generate XIBs ⇧⌘X, Generate XIB for the selected entity ⌘E, Generate Binding Code ⌘B,
Update Runtime and Templates… ⌥⌘U) are hidden in a release; Generate App does all of them.

### 16.6 Window

**Minimize** ⌘M, **Zoom**, **Close** ⌘W: the usual window commands. App Builder has one window, so closing it
quits App Builder.

### 16.7 Help

| Command | Key | What it does |
|---|---|---|
| App Builder Help | ⌘? | Opens this guide. |
| Show Workspace in Finder | ⇧⌘K | The workspace folder (App Builder > Settings… says where it is): every project, the runtime and the templates. |
| Upgrade to Professional… / Your Licence… | | The **Licence** page: who the licence is for, its edition and dates, what it includes; **Get the Free Lite Edition**, **Enter Licence…** (a licence copied to the clipboard is taken in one click), **Upgrade**, **Renew**. The item is *Your Licence…* once a Professional licence is in. |

### 16.8 Right-click menus

| Where | Commands |
|---|---|
| A project on the Welcome page (list or tile) | **Open**; **Show in Finder**; **Remove from Recent Projects** (out of the list only, the project stays); **Delete Project…** (to the Trash, as in 16.2) |
| An entity in the Objects list | **Show Model Diagram** |
| An attribute in the table | **Move Up**, **Move Down**, **Move to Top**, **Move to Bottom**, **Reset to the Model's Order**. The order is the order of the fields on the Form and the columns in the List; you can also drag a row (section 6). |
| A page in the Pages list | **Page Details…** (also a double-click), **Delete Page…** |
| The Pages canvas | **Add Page…**, **Add Navigation to New Page…**, **Add Entity…**, **Add Text…**; on an entity: **Change Entity…**, **Remove Entity**; on a text: **Edit Text…**, **Remove Text**; **Page Details…**, **Remove Page…**; **Show All Pages** (after a page was focused), **Start from the Model's Pages** (one page per table, each a List with its Form, as the Lite edition shows them; it asks before replacing your pages) |

### 16.9 Toolbar and crumb trail

**Toolbar:** *Projects* (⌘1: the Welcome page), *Entities* (⌘2: the open project's entity definitions), *Diagram*
(Show Model Diagram), *Generate* (Generate App) and *Settings* (Project Settings). All but Projects need a project;
each one's tooltip gives its key.

**Crumb trail:** along the top of the window, it shows where you are, for example *Projects › Northwind › Customer*
(or *› Settings*, *› New Project*). Click *Projects* to go back to the Welcome page, or the project's name to go
back to its entity definitions.

### 16.10 Keys at a glance

| Key | Command | Key | Command |
|---|---|---|---|
| ⌘N | New Project… | ⌘G | Generate App |
| ⌘O | Open Project… | ⇧⌘G | Generate Web App |
| ⌘1 | Recent Projects | ⌥⌘G | Show Generated App in Finder |
| ⌘2 | Entity Definitions | ⇧⌘D | Show Model Diagram |
| ⌘3 | Pages (Professional) | ⌥⌘I · ⌥⌘E | Import · Export Rules (Professional) |
| ⌘4 | Business Rules | ⌘, | Settings… |
| ⌘; | Project Settings… | ⌘? | App Builder Help |
| ⇧⌘W | Close Project | ⇧⌘K | Show Workspace in Finder |
| ⌥⌘R | Show Project in Finder | ⌘M · ⌘W | Minimize · Close the window |

## 17. The SQL Generator

Every read and write in a generated app goes through the **SQL Generator** (`DataObject.glbl`,
`DataObject_Super.incl` and `DataObject.incl` in the runtime). You describe a statement with Cocoa
dictionaries and arrays; it writes parameterized SQL and lists the values for its `?` placeholders.
Your own code in a generated app can use it the same way.

![The SQL Generator's object model](design/SQL%20Generator%20Object%20Model.svg)

A query is a dictionary (`InitQueryDictionary`) of arrays: `selecttables`, `selectcols`,
`associations` (joins) and `filter`. Each `Add...ToQuery` call adds one small dictionary to one of
them. INSERT (one row, or an array of rows), UPDATE and DELETE each have a dictionary of their own.
`GenerateSelectSQL`, `GenerateInsertIntoSQL`, `GenerateInsertRowsSQL`, `GenerateUpdateSQL` and
`GenerateDeleteFromSQL` write the SQL, and `QueryParameterValues` gives the values in order. An
UPDATE or DELETE without a filter gets no SQL at all.

The module is also shared on its own, MIT-licensed: `src/SQLGeneratorExample/` holds an example
project (eighteen examples on a small CRM database, with a user guide in its Help window) and a
one-file demo, `SQL Generator - Smallest Program.fb`. Its `README.md` has the whole API.

## 18. What is not built yet

- **Editing a rule on the Rules page.** Today a rule is approved, switched off or removed; to change one, write
  the sentence again. The rule's expressions are FutureBasic for now; a neutral expression language, from which
  both FutureBasic and ALS's Python are written, comes next (`design/AI Assistant Design.md`).
- **Suggest Rules and Suggest Controls**: the AI proposing rules and Form controls for a model.
- **Apps from API Logic Server projects** (Professional): App Builder opens, designs and generates
  screens for them; the data side that talks to the server, and sign-in, come next.
- **Pages of several parts** (Professional, Project → Customize → Pages): *Generate App* already writes each part's screens,
  `<Page> - <Entity> Form.xib` and `... List.xib`, with their tags in `Model Tags.incl` (`_orderEntryOrdersView`).
  **The generated app shows only your pages** in its navigation bar, in the Pages list's order: the entities you put on
  no page have no item of their own, though the app still has the whole model. Each page stacks its parts in cards, top
  to bottom (a Detail its own height, the Lists sharing the rest); its first entity drives the page (the navigator, the
  search, New, Save and Delete), and the parts that follow it show its children, its parent or the same record, filled
  again as you move from record to record; a row chosen in a following part's List fills the parts that follow that
  one. The page's own entity placed again as a Detail (an Invoice header and an invoice footer, different
  attributes in each) is the same record in another layout: it moves with the first, is edited with it, and Save
  writes the record once with the fields of every layout. Under every List: the rows shown, **Max rows** (how many a page; empty: all) and First / Previous / Next /
  Last to turn the pages; long text wraps in its cell and the row grows to fit it. A note (Notes, Comments, Memo: long text) shows as a small note symbol in its column; click it to read the note in a popover beside it, then Done (change it in the Form or by double-clicking the row). A foreign key in a List or grid shows its parent's name (an order line's product by its name, not its
  number) - a person with their title or role beside it (an order's employee: *Fuller - Vice President, Sales*), in a
  List, a Dropdown, an auto-complete and the web app alike; in an edited grid, or a row opened on its own, type the name (or the start of it) to change it. **Delete** on a page asks first, with Delete and Cancel: when the page shows rows that belong to the record
  (an order's lines), they are deleted with it, in one transaction ("Delete this record and its 3 related rows?"); a
  parent shown on the page (the order's customer) is not. Going from one page to another with the same first entity
  (a Customer with its Orders, then the Customer with its Service Requests) keeps the record: the second page opens
  on the same Customer, without reading the customers again. **A page opened from another** (Product, opened from an
  Invoice's Order Details by ProductID) is reached from that page: the part it is opened from gets an **Open Product**
  button at its card's top right, and each of its rows a small arrow button right after the Product column; click a
  row's arrow (or choose a row and click Open Product), and the Product page shows that row's product, with a
  **Back** button ("‹ Invoice") at the left of the toolbar row that returns to the invoice as you left it: the same
  order and the same line chosen, shown from what was already read (no new request to the server). Such a
  page is not in the navigation bar unless Page Details has **Also in the app's navigation bar** ticked (a start page
  always is). Not yet: a link through a join table, the link on a row's right-click, links in the web app, Save on a
  part other than the first.
  A Professional project with no pages yet gets a page per entity, as a Lite app does. Pages with a problem in the
  designer are left out, and you are told.
  The Pages view lists the pages on the left; the rest is a canvas (in light mode a very light grey, the cards white with a soft grey border) where each page is a card, the same pages
  (the entity list steps aside while it shows). Click a page, in the list or on the canvas: it is picked in both and
  the canvas shows only that page and the pages it navigates with; **Show All** brings every page back.
  **Add Page...** (the button puts the card at the first free place: from the top left, down the first column, then
  the next column; a right-click on the canvas puts it where you clicked) asks for the
  page's title, its primary entity, how it shows (Detail, List, Tiles, List with detail, Map), whether a Detail has the
  record navigator, which attributes it shows (the key is always shown), and **Opened from**: the page it is opened
  from, or none for a start page (in the generated app, a start page gets the search, the filter and the navigator;
  a page opened from another is reached by an Open <Page> button on that page, and is in the navigation bar too only
  when **Also in the app's navigation bar** is ticked).
  **Add Entity...** adds the next entity to the page picked, its **Association** with a part above it proposed
  from the model's relationships (a relationship is the model's; an association is the page's, and the generated app
  fills the part from it). The sheet reads top to bottom in four sections, each depending on the ones above it:
  **Entity** (the page's title, the entity, its Association or Opened from), **Display** (Shown as, Navigation,
  Editable), **Card** (Header, Footer, Tags) and **Attributes**. Choose another entity or association and what is under
  it follows: a part of an order's lines is proposed as a List, its customer as a Detail - until you choose Shown as
  yourself. Right-click a card for **Add Navigation to New Page...** (a page opened from this one), Change
  Entity..., Remove Entity, **Page Details...** (title, Opened from, what the page holds) and Remove Page...;
  right-click a page in the list for Page Details... and Delete Page.... Double-click a page in the list or a card's
  head for its details, an entity's row to change it. The canvas has a grid of very light dots. Drag a card where you like: it lines up on the dots when you let go, and every card stays where you put it -
  the places are saved in the project, so the canvas opens the same way next time. Drag from the
  small circle at the foot of a card onto another page to open that page from it - only along a relationship in the
  model. Connectors show which page opens which, with the relationship's name and cardinality. In the generated
  Professional app (coming), the navigation bar lists these pages only, not every entity.
  **Map** (Professional, in testing): an entity with a Latitude and a Longitude column (or Lat / Lng, or names ending
  in Latitude / Longitude) can be shown as a Map - its records as pins on Apple's map. Shown as says so: "Map (suggested:
  Latitude, Longitude)", and a new part or page of that entity that lists records starts as a Map until you choose
  Shown as yourself; for an entity without them the item reads "Map (needs a Latitude and a Longitude)" and OK refuses
  it. A Map is read-only. In the app, a pin's bubble shows the record's name and one detail; clicking a pin chooses
  its record, as clicking its row would; the record chosen has its pin selected. **A List and a Map below it**: add
  the same entity again after a List (or Tiles), shown as Map, following it as *the same record*: the Map shows every
  record the List shows, its selected pin follows the row or tile chosen, and a pin clicked chooses that row. A Map
  that follows a part of another entity (an order's customer) shows the records that association gives.
  `samples/Northwind/NW_with_geolocation.sqlite` is Northwind with locations for Customer, Supplier and Shipper
  (`tools/geo_locations.py` adds them to another copy).
  **Headers, footers and text** (in testing): a part's details have **Header** (its card's title in the app; empty:
  "Orders Details" / "Orders List") and **Footer** (a caption at the card's foot). **Add Text…** adds a **Label** (one
  line, bold, in the title's colour) or a **Paragraph** (wrapped to the page's width; Option-Return for a new line)
  to the page picked, at a **Position**: the top of the page or after a part. The blocks are listed on the page's card
  among its parts; double-click one to change it, right-click for Edit Text… and Remove Text. A text block is not a
  section: it shows no record and takes no part of the page's Save.
  **Editable or read-only** (in testing): every part of a page has the box *Editable: its changes are saved with the
  page (one transaction)* in its details. The page's first part is editable unless you untick it; the others are
  read-only unless you tick it; Tiles are always read-only. In the generated app a read-only part is shown, not
  edited. An editable Detail is edited in its Form; an editable List that follows (an order's lines) is edited in its
  grid: type over a cell, **+** adds a row for the record above it (it takes that record's key), **-** deletes the row
  chosen, and a double-click opens a row in a window of its own, saved on its own. **Save** saves every change on the
  page together, with the business rules: all of it, or - when a rule refuses - none of it. A Professional app needs
  App Builder's extension in the API Logic Server project for that one transaction
  (`src/Professional/als-extensions/install.sh`); without it, the changes are sent one at a time.
- **More Form controls**: toggle switch, combo box, calendar and colour pickers, formatted date and
  time displays (`BACKLOG.md` → Modern look).
- **Renaming** the project file and the repository to the product's name.

See `ROADMAP.md` for the plan and `BACKLOG.md` for every open item.

---

© 2026 Imagery Business Systems, LLC.
