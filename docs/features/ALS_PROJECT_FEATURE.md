# Open ALS Project: a project from the model API Logic Server generated

The author (2026-11-25): the model is API Logic Server's, never FutureBasic's. The Lite edition
points at the SQLite file; the Professional edition points at the **ALS project** and reads the model
ALS generated there. The model file sits in the same place for any database: `database/models.py`.

## What the developer sees

*Project > Create > New Professional Project…* (⇧⌘N), or **New Professional Project…** on the New Lite
Project page, opens the **API Logic Server Project** page. Its card has a tab for each way of pointing at the ALS
project (author, 2026-12-05: "too confusing, can you create tabs for each of the ways ... put the tab group into the
create project card"); the Project Name above the tabs and the summary and API Server below them belong to every tab:

| Tab | |
|---|---|
| **Folder or File** | **Choose…** (one panel takes either), or drop the ALS project's folder (a clone of its repository; its `database/` or `ui/` folder works too) or its model file (`database/models.py`, `ui/app/app_model.yaml`, `ui/admin/admin.yaml`) on the one drop area (author, 2026-12-05: "We only need one drop area for both folder and files") |
| **Git** | a radio group, **GitHub** or **Another Git server** (author, 2026-12-05: "put the GitHub as Git, and allow generic git repositories as well. maybe use radio group"), the address, then **Read** (or Return); with GitHub a local path typed there works too |
| **Running Server** | **Connect to a Running Server…**: the older route, the server's `/metadata` (no relationships) |

The page shows what the model holds - *"17 resources, 56 relationships: Category, Customer, …"* -
and where it came from, suggests the project's name (the folder's or the repository's), and asks
for the **API Server** the generated app talks to (`http://localhost:5656` by default). **Create**
keeps a copy of the model in the project and opens it: the entity list, definitions, design, XIBs
and bindings work exactly as for a SQLite project.

GitHub addresses (a **public** repository; no sign-in, no GitHub API):

    https://github.com/<owner>/<repo>                       main, else master; the project at the top
    https://github.com/<owner>/<repo>/tree/<branch>/<sub>   a branch, and the project in a subfolder
    https://github.com/<owner>/<repo>/blob/<branch>/database/models.py
    https://raw.githubusercontent.com/<owner>/<repo>/<branch>/<path>

The files are read over plain HTTPS from `raw.githubusercontent.com`.

Another Git server (GitLab, Bitbucket, Azure DevOps, a company's own) - any address `git clone` takes:

    https://gitlab.com/<owner>/<repo>.git
    git@<server>:<owner>/<repo>.git

`ALSProjectReadGit` runs `/usr/bin/git clone --depth 1` (Xcode's command line tools) into
`~/Library/Application Support/App Builder for FutureBasic/Git Clones/<repo>/`, afresh each time, then reads it as a
folder; `alsSource` keeps the address. git is told to ask nothing (`GIT_TERMINAL_PROMPT=0`, ssh in batch mode): a
private repository needs the developer's own git set-up (an SSH key, a credential helper), and git's own message is
shown when the clone fails. The clone runs while the page waits (a few seconds for a small repository).

## Where

| | |
|---|---|
| `src/AppBuilder/ALSProjectView.xib` | the page, nested: the page card holds the heading, Project Name, the tabs and API Server; the white card under the tabs holds the tab's line, Choose…, the Git tab's radios (GitHub, Another Git server), its field and Read, Connect to a Running Server…, the drop zone (well, icon, drop label) and the summary; Cancel and Create below the page card |
| `src/AppBuilder/Open ALS Project.incl` | the page's actions; the page is nested in `ALSProjectView.xib` (page card > the tabs, a segmented control, and the white card > the tab's controls; the drop zone a `ViewSC`, `identifier="415"`, holding the well, icon and label), and `ALSProjectSetUp` only colours the white card and the well (`StudioBoxAround`) and registers the drop; `OpenALSShowTab` shows one tab's controls |
| `src/AppBuilder/ALS Project.incl` | finding the model (folder, file, GitHub, another Git server: `ALSProjectReadGit`), keeping the copy, `ALSProjectStudioModel` |
| `src/AppBuilder/ALS Model.incl` | parsing it (`ALSModelFromModelsPy`, `ALSModelFromYAML`, `ALSModelFromText`); moved here from `src/Professional/` - the Studio reads it |
| `src/AppBuilder/Project Actions.incl` | `LoadALSModel` (the project's copy -> the Studio model); `LoadModelFile` opens `.py` / `.yaml` with it |
| `tools/als_project_reference.py` | the reference, function for function, and its test |

## Decisions

- **Order of the model files**: `database/models.py` (every project; the only one from ALS 17.04 on),
  else `ui/app/app_model.yaml` (17.3 and earlier), else `ui/admin/admin.yaml`. `admin.yaml`, when it
  is there, adds the column that names a record (`user_key`) for lookups. models.py first: on the
  public `ApiLogicServer/demo` repository its 26 relationships include all 11 of `admin.yaml`'s.
- **Told apart by contents**, not names (`Base):` means SQLAlchemy classes): a dropped or downloaded
  file works whatever it is called. Older projects write `class X(SAFRSBaseX, Base):`; both read.
- **A copy in the project**: `<project>/ALS Model/models.py` (or `app_model.yaml` / `admin.yaml`), and
  `admin.yaml` beside it. The project's `source` is the copy, so it opens again without the original
  or the network. `Project.json` keeps `alsSource` (where it came from) and `edition: professional`.
- **Tabs as a segmented control over controls hidden in code** (`OpenALSShowTab`), all nested in the XIB's white card.
  The reason given then - that FB cannot reach controls in an `NSTabView` tab that is not showing - was an assumption,
  and wrong: FB's *Tabless TabView* example fills a hidden tab's table by its tag. The tab group is to be rebuilt in
  the nib as a tabless `NSTabView` under the segmented control (backlog UI-2; LESSONS 6b).
- **The drop zone is a subclassed view made in code** (author: FB's translator writes the subclass;
  only its own classes exist): `subclass view` laid over the XIB's box, `ViewRegisterForDraggedFileTypes`,
  the drop as `_viewPerformDragOperation` with `DialogEventArray` (FB Examples, DragDrop View).
- **The Studio model** (`ALSProjectStudioModel`) has SQLite Model.incl's shape: `pk` in key order,
  `keyKind` identity for one INTEGER key (the server assigns it; the Form shows it, never asks),
  else assigned; relationships with the parent's keys; a `lookup` on every single-column key to a
  parent (a composite key such as Order -> Location has none). Resource names, not table names
  (Category is stored in `CategoryTableNameTest`; the table is kept as `table`).
- GitHub is read while the developer waits (one small file, a few requests at most); a private
  repository (a Keychain token) and *Refresh Model* are backlog.
- **Security** (P6, 2026-12-05): whether the ALS project signs users in. Read from `SECURITY_ENABLED` in
  `config/config.py`, `config/default.env` and `.env`, in that order, the last one set winning (ALS 17
  keeps `SECURITY_ENABLED = false` in `default.env`; `config.py` reads the environment); any value but
  false / no / 0 is on. The `security/` folder is no evidence: every project has one. From GitHub,
  `config.py` and `default.env` are fetched as well (a missing file is no error). The summary says
  *Security on: the app will sign in...* or *Security off*; `Project.json` keeps `alsSecurity`, and the
  generated app signs in when it is on (`features/PROFESSIONAL_DATA_FEATURE.md` -> Signing in).
- **Generate App**: an ALS project is a Professional app (three-tier): Generate Professional App, with a
  Professional licence (`Edition.incl`).

## Verify

- Here: `tools/als_project_reference.py --test <ALS projects> [--github]` - GitHub addresses; each
  project's folder, `database/` folder and `models.py` find the same model; admin.yaml kept; the
  suggested name; the Studio model (keys in order, relationships' key columns exist, parentKeys,
  lookups whose display column exists; Northwind: Employee's two lookups to Department, none for
  Order -> Location, Customer shown by `CompanyName`, keyKind, Category's table). With `--github`:
  `ApiLogicServer/basic_demo` and `ApiLogicServer/demo` read over raw.githubusercontent.com; a
  repository without a model refused; ten security cases (config.py / default.env / .env, quotes,
  comments, the last one set wins) and each project's setting. 25 checks on the Northwind project. In `run_tests.sh` (projects: `ALS_PROJECTS`;
  network: `ALS_GITHUB=1`).
- On a Mac: ⇧⌘N; drop an ALS project folder (`ApiLogicServer create --project_name=nw --db_url=nw-`)
  on the drop zone -> *17 resources …*; Create -> the entity list; Employee's definitions show
  WorksForDepartmentId and OnLoanDepartmentId as Dropdowns. Also paste
  `https://github.com/ApiLogicServer/basic_demo` and Read. Close and reopen the project from Recent
  Projects: it opens from `<project>/ALS Model/models.py`.
