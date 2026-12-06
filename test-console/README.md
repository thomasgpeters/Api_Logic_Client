# Imagery Test Console

A terminal test harness for any of your projects. It is written in C++17 with ncurses. It imports each project's test cases and shows them on one screen, grouped into test suites. You run the cases you select, all of them, or the ones that failed, and each case's status updates as it runs.

```
 Imagery Test Console   sample    6 pass   3 fail   0 running   0 untested                          theme: dark
  All 9   Unit 3   Lint 1   Database 1   Other 4                                             test suites  < >
+- Projects ---------++- Test cases: 9 (0 selected) ---------------------------------------------------------+
|   Api_Logic_Client || [ ]    PASS      0.0s  Lint       declared  declared: lint the sample   testconsole.json |
| > sample         ! || [ ]  TIMEOUT     1.1s  Other      declared  declared: slow              testconsole.json |
|   student-onboard. || [ ]    FAIL      0.1s  Unit       unittest  Sample.test_fails           sample_test.py   |
+--------------------++------------------------------------------------------------------------------------+
+- Output: Sample.test_fails    FAIL    exit 1  2026-12-06 14:02:11 -------------------------------------------+
| AssertionError: 4 != 5 : fails on purpose                                                                  |
+------------------------------------------------------------------------------------------------------------+
 [ Test Selected ] [ Test All ] [ Test Failed ] [ Stop ] [ Import ] [ Add Project ] [ Category ] [ Settings ] [ Quit ]
```

## Statuses

Each status is a badge:

- **PASS**: white on green.
- **FAIL**, **ERROR** and **TIMEOUT**: white on red.
- **untested**: white on black.
- **RUN**: black on yellow, with a spinner, while the case runs.

The title bar counts the cases in each status. The Output pane follows the case under the cursor and streams its output live while it runs.

## Build

You need a C++17 compiler, CMake 3.16 or later and ncurses.

- **macOS:** the Xcode command-line tools and `brew install cmake`. ncurses comes with macOS.
- **Linux:** `apt install build-essential cmake libncurses-dev`.

nlohmann/json 3.11.3 (MIT) is in `third_party/`, so the build downloads nothing.

```bash
cmake -S . -B build && cmake --build build -j
```

```bash
ctest --test-dir build --output-on-failure
```

```bash
build/testconsole
```

## Projects and where things are kept

**Add Project** (or the `p` key) asks for a project's folder and imports its test cases. The console keeps everything in its own folder, never in the project:

```
~/TestConsole/                (or $TESTCONSOLE_HOME)
  suites/<project>.json       the imported test cases, one file per project
  runs/<project>.json         the last result of each case (status, time, exit code, output)
  settings.json               the Settings dialog, the project and suite shown, the selection
```

**Import** (`i`) reads the project again. Cases keep their ids across imports, so their results and selection stay.

## What is imported

| Importer | Finds | Runs |
|---|---|---|
| declared | `testconsole.json` (or `.testconsole.json`) at the project's top | the command given |
| Python | `test_*.py` and `*_test.py`, read as text and never imported: `TestCase` classes, pytest functions and `Test*` classes | `python3 -m unittest module.Class.test`, `python3 -m pytest path::test` |
| CMake | `ctest -N` in `build/`, `build-*` and `cmake-build-*` (build the project first) | `ctest -R ^name$` |
| scripts | `run_tests.sh`, `test*.sh`, `*_test.sh`, `verify_*.sh`, `check_*.sh` | `bash path` |
| make | `test:`, `tests:` and `check:` targets in a top-level Makefile | `make test` |
| npm | `test`, `test:*` and `e2e*` scripts in `package.json` | `npm run test` |

The importers never look inside `.git`, `node_modules`, `build*`, `venv`, `third_party`, `vendor` or `fixtures` folders.

A project can declare its own cases, and they are the only way to split one large test script into separate cases:

```json
{
  "cases": [
    {"name": "Lint the FB sources", "command": ["python3", "tools/fblint.py", "src"], "category": "Lint"},
    {"name": "Logic scenarios", "command": "python3 tools/logic_reference.py --test x.sqlite",
     "category": "Database", "timeout": 900, "cwd": "."}
  ],
  "only": false
}
```

A command is a list of arguments, or a string split into words the way a shell would split it (with no shell features). A case runs in its `cwd`, relative to the project's top. Its timeout is in seconds (600 by default; 3600 for scripts). With `"only": true`, the project's list is exactly what it declares.

## Test suites

Every case belongs to one of these test suites: **Unit, UI, Lint, Database, Integration, End-to-end, Build, Other**. The tabs under the title show each suite and its count; Left / Right, `<` / `>` or a click switches between them. **Test All** runs the cases shown, so with Lint picked it runs the Lint suite.

A case's suite comes from the first of these that applies:

1. The `category` the project declares for it in `testconsole.json`.
2. The suite you set on the screen with **Category** (`g`). It applies to the selected cases, or to the case under the cursor. It is kept when the project is imported again.
3. A guess from the words in the case's file, name and command (`src/categories.cpp`). For example, `lint` or `style` makes it Lint, `e2e` or `playwright` End-to-end, `xib`, `screen` or `layout` UI, and `sql`, `schema` or `ledger` Database. Otherwise a unittest, pytest or ctest case is Unit, and anything else is Other.

## Keys and mouse

| Key | Does |
|---|---|
| Up / Down, PgUp / PgDn, Home / End | move the cursor |
| Space | select or deselect the case (`a` selects all shown, `n` none) |
| Enter | run the case under the cursor |
| `s` / `t` / `f` | Test Selected / Test All (the suite shown) / Test Failed |
| `x` | Stop: ends the case running (and everything it started) and the rest of the queue |
| Left / Right, `<` / `>` | the previous / next test suite |
| `g` | Category: the test suite of the selected cases, or of the case under the cursor |
| `i` / `p` / `D` | Import again / Add Project / remove the project from the console (its folder stays) |
| `/` | filter by name, file or kind |
| `[` / `]` | scroll the output |
| `,` or F2 | Settings |
| Tab | move between the projects, the cases and the buttons (Enter presses a button) |
| `q` | quit |

With the mouse, a click selects a project, a suite tab, a case or a button. A click on `[ ]` selects the case, a double-click runs it, and the wheel scrolls the list or the output.

## Settings

The Settings dialog opens over the screen. Its cursor moves with Up / Down, and Left / Right changes the setting under it:

- **Theme:** dark, light, colorful or base. Base uses no colours, for any terminal. The theme applies as you change it.
- **Status:** coloured badges or coloured text.
- **Output pane:** medium, large or small.
- **Kind column** and **File column:** shown or hidden.
- **After a run:** stay, or go to the first failure.

OK keeps the choices; Cancel or Esc puts them back.

## The command line

```bash
testconsole import <folder> [--name N]
```

```bash
testconsole list [project]
```

```bash
testconsole run <project> [--failed | --match TEXT | --category Lint] [-v]
```

```bash
testconsole remove <project>
```

`run` prints each case's status as it finishes. It exits with 1 when any case fails, so it can run in a script or in CI.

## Code

| Path | Holds |
|---|---|
| `include/testconsole/model.h`, `src/model.cpp` | the test case, the result, the suite, JSON |
| `include/testconsole/categories.h`, `src/categories.cpp` | the test suites and the rules that guess them |
| `include/testconsole/discover.h`, `src/discover/` | the importers: one file each (`declared`, `python`, `ctest`, `scripts`) |
| `include/testconsole/runner.h`, `src/runner.cpp` | running a case (fork / exec, its own process group, timeout, stop); the queue on a thread |
| `include/testconsole/store.h`, `src/store.cpp` | `suites/`, `runs/`, `settings.json` |
| `include/testconsole/cli.h`, `src/cli.cpp` | the command line |
| `src/tui/` | the screen: `app` (the layout, keys, mouse), `dialogs` (Settings, Category, prompts), `theme` (colours by role) |
| `tests/test_console.cpp` | the console's own tests, including the screen driven in a pseudo-terminal |

Only `src/tui/` uses curses. The core library (`testconsole_core`) builds and is tested without it.

To support another kind of test, write an `Importer` (`discover.h`) and add it in `importProject` (`src/discover/discover.cpp`).

## Licence

MIT (`LICENSE`). Copyright 2026 Imagery Business Systems, LLC. `third_party/nlohmann/json.hpp` is MIT, Copyright 2013-2023 Niels Lohmann.
