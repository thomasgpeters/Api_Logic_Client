# Tests

Written by App Builder for FutureBasic with the app (Generate App). Three ways to test the app:

| File | What it is |
|---|---|
| `Test Plan.md`, `Test Plan.html` | the test plan: the app, each page and each business rule, step by step, with the expected result and Pass / Fail. Open the HTML in a browser to print it or save it as a PDF. |
| `<App> Tests.fbeproj` | the automated tests: open it in FutureBasic, build and run. Each entity's list is read; a record is added to each table, read back, changed and deleted; each sum and count rule moves its total by the record's share and back. PASS / FAIL / SKIP in the window and in `Results.txt`. |
| `run_tests.sh` | the same tests from Terminal (`sh run_tests.sh`, or `sh run_tests.sh --only Customer`), once the test app is built. |
| `testharness.json` | the Imagery Testing Harness suite: load this folder in the harness and run every entity's tests, or one. |

**Lite** apps: the tests work on a copy of the app's database (`Test Database.sqlite`, made afresh each run); the
app's own database is never changed. **Professional** apps: the tests work on the API Logic Server the app was
generated for (its *Settings…* can name another) and add and delete a record in each table - use a test server.
When the server signs in, set `APP_TEST_USER` and `APP_TEST_PASSWORD` for `run_tests.sh`; run from FutureBasic, the
test app shows the app's own sign-in window.

A record a business rule refuses is reported SKIP with the rule's message: the rule did its job, and the test plan
has a case for it. A sum or count rule with a condition is in the test plan, not the automated tests.

Generated every time: the plan, the project, the main program, `Model.json` and `Rules.json` (copies of the app's),
`testharness.json`. Copied only when missing (yours to change): `App Tests Globals.glbl`, `run_tests.sh`, this README.
The runtime files are the app's own, copied in.
