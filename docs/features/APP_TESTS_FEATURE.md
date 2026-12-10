# App Tests - the generated app's tests, in <project>/Tests/

Author, 2026-12-10: "Application is smoke tested, we'll need to see about generating test cases for the generated app,
making that available in the folder so a user can test the app functions." Asked which kinds: all three - a test plan
for testing by hand, automated tests in FB, and a suite for the Imagery Testing Harness.

## What the user sees

*Generate App* has a tenth step, **Tests: the test plan and the test app**. It writes `<project>/Tests/`, the project's test folder beside `FBapp/` and `WebApp/` (author, 2026-12-10: "They belong in the applications test folder not in the FB app test folder"); the test app copies what it needs from `FBapp/` (`Model.json`, Lite's `Studio Rules.incl` and `Rules.incl`):

| File | What it is | Regenerated? |
|---|---|---|
| `Test Plan.md`, `Test Plan.html` | the test plan: **The app** (opens, each page, light and dark, About, Settings, Professional: sign in), a section per page (the list, paging, Grid and Tiles, search, details, new, required fields, change, each lookup, computed fields, delete; a designed page's parts and edited rows), **Business rules** (a case per enabled rule in Rules.json, by its kind), **Automated tests**. Each case: #, Test, Steps, Expected, ☐ Pass ☐ Fail. The HTML follows light and dark and prints (or saves as a PDF). | yes |
| `<App> Tests.fbeproj`, `<App> Tests.main` | the automated tests: build and run in FutureBasic | yes |
| `Model.json`, `Rules.json` | the app's, copied (the test app's resources) | yes |
| `testharness.json` | the Imagery Testing Harness suite `<App> Tests`: every entity, then one case per entity (`--only <Entity>`) | yes |
| `run_tests.sh` | runs the built test app from Terminal (`--quit --results Results.txt`), prints the results, fails unless "0 failed" | only when missing |
| `App Tests Globals.glbl`, `README.md` | the test app's globals (`isLoggingOn`), the folder's guide | only when missing |

**The automated tests.** A window lists each step as it runs, and `Results.txt` beside the app keeps it:

1. every entity's list is read;
2. for each table with a key (views and keyless tables: SKIP): the totals its sum and count rules keep on the parent
   are read; a record is made (text "Test <stamp>" cut to the field's length, numbers 1, dates from the stamp, the
   first parent of each role, a key the table does not have yet unless the key is generated) and saved;
3. it is read back and each value sent compared; the parents' totals have moved by the record's share (1 for a count,
   the summed attribute for a sum);
4. one field is changed (text, else a whole number, else a number; never a key, a foreign key or a computed field),
   saved and read back;
5. the record is deleted, read again (gone), and the totals are back where they were.

A record a rule refuses is SKIP with the rule's message: the rule did its job, and the plan has its case. The run ends
with `Done: N passed, N failed, N skipped`.

- **Lite:** the tests work on `Test Database.sqlite`, a copy of the app's database made afresh each run, with the app's
  rules (Studio Rules.incl, Rules.incl) through LogicBank for FutureBasic, as the app saves.
- **Professional:** the tests work on the API Logic Server the app was generated for (its rules run there). When the
  server signs in, the test app shows the app's sign-in window; `run_tests.sh` (no window) takes `APP_TEST_USER` and
  `APP_TEST_PASSWORD`.

## How it works

- **One runtime file does the testing:** `src/Runtime/App Tests.incl` reads `Model.json` and `Rules.json` from its
  bundle and drives the app's own data interface (`AppDataList`, `AppDataSave`, `AppDataRemove`, the handler set with
  `AppDataSetHandler`) - the same calls the app's pages make, so Lite and Professional are tested through the same
  code path as the app. Steps are a small state machine: each answer schedules the next request on a timer, so Lite's
  synchronous answers and Professional's asynchronous ones run the same way. `App Tests Lite.incl` /
  `App Tests Professional.incl` connect to the data (`AppTestsConnect`).
- **The generator writes little FB:** `src/AppBuilder/App Tests Generator.incl` (`TestsGenGenerate`, called by
  `GenerateProjectParts` after the rules) writes the project's `data.fbproj` (the edition's data runtime from
  `EditionDataRuntimeFiles`, Professional's sign-in, `App Tests.incl`, Lite's rules, the connect file, the resources,
  the main) and a five-line main program; the plan, Markdown and HTML, from the model, the pages (the pages designed in
  a Professional project, else one per entity, as `AppPageSpecs`) and Rules.json.
- **Command line:** `--quit` (quit when done), `--only <Entity>`, `--results <path>`.

## Decisions

- The test logic is model-driven at run time, not generated per entity: one implementation, lintable here, and a
  model change needs only Generate App.
- Lite never touches the app's database; Professional needs a test server (the plan and README say so).
- Sum and count rules with a `where` are left to the plan (the automated record may not meet the condition);
  constraints, formulas, copies and delete actions are in the plan, a case each.

## Verification

- `tools/app_tests_reference.py --test <Northwind db.sqlite>`: the reference run on a copy of Northwind through the
  reference rules engine - 122 passed, 0 failed, 2 skipped (EmployeeTerritory has no field to change; a view); a sum
  rule left out of the engine is caught; every table is left as it was found. `--plan` prints the plan.
- `tools/check_app_tests.py`: the test project assembled from the generator's own lists, Lite and Professional, lints
  clean with the runtime; the plan's case titles and phrases are the reference's.
- Both in `tools/run_tests.sh` ("generated tests") and `testharness.json`.
- On a Mac (the author): Generate App, open `<project>/Tests/<App> Tests.fbeproj`, build, run; `sh run_tests.sh`.

## Not yet

- The pages themselves are not driven (clicks, fields): the plan covers them by hand.
- Constraint and formula rules are not exercised automatically.
