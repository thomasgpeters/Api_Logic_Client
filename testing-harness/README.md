# Imagery Testing Harness

One screen for testing every application: each application is a **testing suite** (the App Builder Testing Suite, the Imagery LogicBank Studio Testing Suite, or Studio Testing Suite for short, the Service Center Testing Suite, ...). The harness imports each application's test cases, groups them into categories, and runs the ones you pick. Each case's status changes as it runs, and a progress bar, a spinner and a FIGlet banner show how the run is going.

The harness is a compiled C++17 program with an ncurses screen. The tests it runs can be written in anything: Python (unittest, pytest), shell scripts, ctest, make or npm.

```
 Imagery Testing Harness   App Builder for FutureBasic Testing Suite   16 pass   1 fail   1 running   1 untested
     _               ___      _ _    _          App Builder for FutureBasic Testing Suite
    /_\  _ __ _ __  | _ )_  _(_) |__| |___ _ _  ~/Api_Logic_Client
   / _ \| '_ \ '_ \ | _ \ || | | / _` / -_) '_| [#####################.......] 18 of 19  89%  2:41 /
  /_/ \_\ .__/ .__/ |___/\_,_|_|_\__,_\___|_|   RUN [=   ] Testing Harness: its own tests  12.4s
        |_|  |_|
  All 19   Unit 5   UI 2   Lint 3   Database 4   Integration 3   End-to-end 2                    categories < >
+- Testing Suites ----++- Test cases: 19 (0 selected) ------------------------------------------------------+
| > App Builder     / || [ ]    PASS      9.7s  Lint        declared  fblint: the FB sources                 |
|   CRM               || [ ]    FAIL      3.3s  Lint        declared  Generated pages lint with the runtime  |
|   Studio          ! || [ ]  RUN [=   ] 12.4s  Unit        declared  > Testing Harness: its own tests       |
+---------------------++-------------------------------------------------------------------------------------+
 [ Test Selected ] [ Test All ] [ Test Failed ] [ Stop ] [ Add Suite ] [ Load Suites ] [ Reload ] [ Category ] ...
  PASS  Rules: the bridge and rules as sentences  31.0s   (17 of 19)
```

## Feedback while tests run

- **Badges:**
  - PASS is white on green.
  - FAIL, ERROR and TIMEOUT are white on red.
  - untested is white on black.
  - RUN is black on yellow, with an ASCII spinner beside it.
- **The case running** is marked with `>` and its name in yellow. The Output pane streams its output live.
- **Progress:** a bar with the case count, the percentage, the time so far and a spinner. It shows beside the banner, or in the title bar when the banner is off. The suite running has a spinner in the Testing Suites list.
- **Each result** is announced in the status line as it comes: PASS on green, FAIL on red, with its time and how many are done.
- **The end of a run** shows in the banner for five seconds: **ALL PASSED** in green, **3 FAILED** in red, or **STOPPED**. The status line also gives the counts and the time.

## Build

You need a C++17 compiler, CMake 3.16 or later and ncurses.

- **macOS:** the Xcode command-line tools and `brew install cmake`. ncurses comes with macOS.
- **Linux:** `apt install build-essential cmake libncurses-dev`.

Everything else is in `third_party/`, so the build downloads nothing:

- nlohmann/json 3.11.3 (MIT);
- five FIGlet fonts (BSD), built into the program.

```bash
cmake -S . -B build && cmake --build build -j
```

```bash
ctest --test-dir build --output-on-failure
```

```bash
build/testharness
```

## Testing suites: loading them

**One at a time: Add Suite** (`p`).
1. It asks for the application's folder.
2. It proposes the suite's short name, then its full name, and you can change either.
3. It imports the test cases.

**Many at once: Load Suites** (`L`).
1. It asks for the folder that holds your applications, such as your projects folder.
2. It looks at each folder in it. A folder that has `.git`, a `testharness.json` or test cases is an application.
3. A list shows each application with its number of cases. Applications not loaded yet and that have tests are ticked. Applications already loaded say **loaded**, and those without tests say **no tests**.
4. Space ticks and unticks, `a` ticks all, `n` none. Enter loads the ticked ones.

A suite keeps its name when it is loaded again. Its categories set on the screen and its results are kept too.

**Reload** (`i`) reads the current suite's application again; `I` reloads every suite. **Rename** (`r`) changes a suite's short and full names. `D` removes a suite from the harness; the application is not touched.

### Names

A suite has a short name (the list, the banner: **Studio**) and a full name (**Imagery LogicBank Studio Testing Suite**). An application names its suite in its `testharness.json`:

```json
{ "suite": "Imagery LogicBank Studio", "short": "Studio" }
```

Without it, the harness makes the names from the folder:

- `imagery-crm` becomes **Imagery CRM Testing Suite**, short name **CRM** (the short name leaves out "Imagery ").
- `Api_Logic_Client` becomes **API Logic Client**.

Rename (`r`) changes either name.

### Where things are kept

Nothing is written into the applications:

```
~/ImageryTesting/              (or $TESTHARNESS_HOME)
  suites/<suite>.json          a suite: its names, its application's folder, its imported test cases
  runs/<suite>.json            the last result of each case (status, time, exit code, output)
  settings.json                the Settings dialog, the suite and category shown, the selection
```

## What is imported

| Importer | Finds | Runs |
|---|---|---|
| declared | `testharness.json` (or `.testharness.json`) at the application's top | the command given |
| Python | `test_*.py` and `*_test.py`, read as text and never imported: `TestCase` classes, pytest functions and `Test*` classes | `python3 -m unittest module.Class.test`, `python3 -m pytest path::test` |
| CMake | `ctest -N` in `build/`, `build-*` and `cmake-build-*` (build the application first) | `ctest -R ^name$` |
| scripts | `run_tests.sh`, `test*.sh`, `*_test.sh`, `verify_*.sh`, `check_*.sh` | `bash path` |
| make | `test:`, `tests:` and `check:` targets in a top-level Makefile | `make test` |
| npm | `test`, `test:*` and `e2e*` scripts in `package.json` | `npm run test` |

The importers never look inside `.git`, `node_modules`, `build*`, `venv`, `third_party`, `vendor` or `fixtures` folders.

An application can declare its own cases, its names, and whether the other importers run:

```json
{
  "suite": "App Builder for FutureBasic",
  "short": "App Builder",
  "cases": [
    {"name": "fblint: the FB sources", "command": ["sh", "tools/run_tests.sh", "--only", "fblint:"], "category": "Lint"},
    {"name": "Logic scenarios", "command": "python3 tools/logic_reference.py --test x.sqlite",
     "category": "Database", "timeout": 900, "cwd": "."}
  ],
  "only": true
}
```

A command can be a list of arguments. It can also be a string, which is split into words the way a shell would split it, with no other shell features. A case runs in its `cwd`, relative to the application's top. Its timeout is in seconds: 600 by default, 3600 for scripts. With `"only": true`, the suite is exactly what the file declares. Api_Logic_Client's own `testharness.json` splits its one large test script into 19 cases this way.

## Categories

Every case is in one category: **Unit, UI, Lint, Database, Integration, End-to-end, Build** or **Other**. The tabs under the banner show each category and its count; Left / Right, `<` / `>` or a click switches between them. **Test All** runs the cases shown, so with Lint picked it runs the Lint cases.

A case's category comes from the first of these that applies:

1. The `category` the application declares for it in `testharness.json`.
2. The category you set on the screen with **Category** (`g`). It applies to the selected cases, or to the case under the cursor, and it is kept when the suite is reloaded.
3. A guess from the words in the case's file, name and command (`src/categories.cpp`):
   - `lint` or `style` makes it Lint;
   - `e2e` or `playwright` makes it End-to-end;
   - `xib`, `screen` or `layout` makes it UI;
   - `sql`, `schema` or `ledger` makes it Database;
   - otherwise a unittest, pytest or ctest case is Unit, and anything else is Other.

## Keys and mouse

| Key | Does |
|---|---|
| Up / Down, PgUp / PgDn, Home / End | move the cursor |
| Space | select or deselect the case (`a` selects all shown, `n` none) |
| Enter | run the case under the cursor |
| `s` / `t` / `f` | Test Selected / Test All (the category shown) / Test Failed |
| `x` | Stop: ends the case running (and everything it started) and the rest of the queue |
| Left / Right, `<` / `>` | the previous / next category |
| `p` / `L` | Add Suite / Load Suites |
| `i` / `I` | Reload this suite / every suite |
| `r` / `D` | Rename the suite / remove it from the harness (the application stays) |
| `g` | Category: of the selected cases, or of the case under the cursor |
| `/` | filter by name, file or kind |
| `[` / `]` | scroll the output |
| `,` or F2 | Settings |
| Tab | move between the suites, the cases and the buttons (Enter presses a button) |
| `q` | quit |

With the mouse, a click selects a suite, a category tab, a case or a button. A click on `[ ]` selects the case, a double-click runs it, and the wheel scrolls the list or the output.

## Settings

The Settings dialog opens over the screen. Up / Down moves its cursor, and Left / Right changes the setting under it:

- **Theme:** dark, light, colorful or base. In colorful, the banner's rows are a rainbow. Base uses no colours, for any terminal. The theme applies as you change it.
- **Status:** coloured badges or coloured text.
- **Output pane:** medium, large or small.
- **Kind column** and **File column:** shown or hidden.
- **After a run:** stay, or go to the first failure.
- **Banner font:**
  - small, the default;
  - smslant, standard, slant or big, which are built in;
  - any font of an installed figlet (`brew install figlet`; `/usr/share/figlet`, `/opt/homebrew/share/figlet/fonts`, `$FIGLET_FONTDIR`);
  - off.

  The banner shows when the window is at least 30 lines tall. A name too wide for the chosen font is drawn in small.
- **Spinner:** line `|/-\`, bounce `[=   ]`, dots `...` or pulse `.oOo`.
- **End of a run:** the banner (ALL PASSED / N FAILED) or the status line only.

OK keeps the choices; Cancel or Esc puts them back. The window must be at least 80 x 16.

## The command line

```bash
testharness import <folder> [--name N] [--title T]
```

```bash
testharness scan <folder>
```

```bash
testharness import-all <folder>
```

```bash
testharness reimport [suite]
```

```bash
testharness list [suite]
```

```bash
testharness run <suite> [--failed | --match TEXT | --category Lint] [-v]
```

```bash
testharness remove <suite>
```

```bash
testharness banner "<text>" [--font slant]
```

- `scan` lists the applications in a folder with their cases. `import-all` loads every one that has tests.
- `run` prints each case's status as it finishes, then **ALL PASSED** or **N FAILED**: a coloured banner on a terminal, plain text in a pipe. It exits with 1 when any case fails, so it can run in a script or in CI.

## Code

| Path | Holds |
|---|---|
| `include/testharness/model.h`, `src/model.cpp` | the test case, the result, the suite (its names), JSON |
| `include/testharness/categories.h`, `src/categories.cpp` | the categories and the rules that guess them |
| `include/testharness/discover.h`, `src/discover/` | the importers (`declared`, `python`, `ctest`, `scripts`), the suite's names, scanning a folder for applications |
| `include/testharness/runner.h`, `src/runner.cpp` | running a case (fork / exec, its own process group, timeout, stop); the queue on a thread |
| `include/testharness/store.h`, `src/store.cpp` | `suites/`, `runs/`, `settings.json`; rename |
| `include/testharness/figlet.h`, `src/figlet.cpp` | FIGlet fonts read and text laid out as figlet does (fitting and smushing); `cmake/embed_fonts.cmake` builds the fonts in |
| `include/testharness/cli.h`, `src/cli.cpp` | the command line |
| `src/tui/` | the screen: `app` (the layout, the banner, the progress, keys, mouse), `dialogs` (Settings, Category, Load Suites, prompts), `theme` (colours by role) |
| `tests/test_harness.cpp` | the harness's own tests: banners checked against the figlet program's output, and the screen driven in a pseudo-terminal |

Only `src/tui/` uses curses. The core library (`testharness_core`) builds and is tested without it.

To support another kind of test, write an `Importer` (`discover.h`) and add it in `importProject` (`src/discover/discover.cpp`).

## Licence

MIT (`LICENSE`), Copyright 2026 Imagery Business Systems, LLC. Third-party files:

- `third_party/nlohmann/json.hpp`: MIT, Copyright 2013-2023 Niels Lohmann.
- `third_party/figlet/`: the FIGlet fonts, BSD-3-Clause, Copyright Glenn Chappell, Ian Chai, John Cowan, Christiaan Keet and Claudio Matsuoka (`third_party/figlet/LICENSE`).
