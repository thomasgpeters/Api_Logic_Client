# SQL Generator (module and example project)

The author's query builder (`DataObject.glbl`, `DataObject_Super.incl`, `DataObject.incl`): a
statement is described in dictionaries and arrays, the generator writes parameterized SQL and
lists the values for its placeholders. It is the data runtime's SQL in every generated app, the
SQL of Test_Xib_View, and since 2026-11-25 a module shared on its own (MIT).

## Where

| | |
|---|---|
| `src/Runtime/DataObject*.{glbl,incl}` | the copy generated apps get |
| `src/SQLGeneratorExample/` | the example project (FB project from `src/CleanApp`) with the module, `SQL Generator SQLite.incl` (a runner), eighteen examples on a CRM database, the Help window, About box, `SQL Generator - Smallest Program.fb` (the module in the fewest lines, a single-file program), `README.md`, `LICENSE` (MIT), `ANNOUNCEMENT.md` (draft for the FB list) |
| Test_Xib_View `DataObject*` | the author's app |
| `docs/design/SQL Generator Object Model.svg` | the object model, drawn by `tools/make_sql_generator_svg.py` |

The three copies stay identical: `tools/run_tests.sh` checks it.

## The model

`InitQueryDictionary` -> `selecttables`, `selectcols`, `associations`, `filter` (arrays of
dictionaries; `metadata`, `results` unused). INSERT: `insertintotable` + `columnvalues`. Rows:
`insertintotable` + `rows` (array of column -> value) + `columnnames` (the rows' keys, sorted, or
`SetInsertColumns`). UPDATE: `updatetable` + `columnvalues` + `filter`. DELETE:
`deletefromtable` + `filter`. `QueryParameterValues`: column values, then rows, then filters
(IS NULL / IS NOT NULL take none).

## Decisions and fixes (2026-11-25)

- `associations` was created as a dictionary but used as an array: the first join would have
  crashed (`-[__NSDictionaryM addObject:]`). Nothing used joins yet; fixed in every copy.
- New: `InitInsertRowsDictionary`, `AddRowsToInsert`, `SetInsertColumns`, `GenerateInsertRowsSQL`
  (author: an INSERT from an array of dictionaries, the opposite of a SELECT's result).
- Leftovers removed for the public release (`_noNaxCharacters`, `_taskCol`, `_priorityCol`, a
  commented-out block); MIT headers; comments name the module, not one project.
- Known limits, documented: no schema statements. (ORDER BY came with `AddOrderToQuery`; IN takes a
  list since 2026-12-05.)

## Lists and JSON (2026-12-05)

The author: "a comma separated list of table names in one method that method will enumerate and add the
table names to the dictionary", the same for columns, associations, filters and order; "a JSON as an input";
and the method names plural, not overloads (FB has none): `AddColumnToQuery` -> `AddColumnsToQuery`.

- `AddTablesToQuery`, `AddColumnsToQuery`, `AddAssociationsToQuery`, `AddFiltersToQuery( statement, list,
  values )`, `AddOrdersToQuery`, `AddColumnsToInsert` / `AddColumnsToUpdate( statement, list, values )`,
  `QueryFromJSON( json )`, `QueryFromDictionary( dict )`, at the end of `DataObject_Super.incl` (no build
  order changes). Each reads its text into tokens (`SQLListTokens`: words, `'text'` with `''` inside,
  `"names"` / `` `names` `` / `[names]` kept in their word, operators, commas, parentheses), splits it into
  items at commas outside parentheses, and calls the one-at-a-time builder per item: the dictionaries,
  SQL and values are the same.
- **The type field is no obstacle.** Nothing in SQL generation or binding reads a filter's or a column's
  `type`: SQLite binds by the value's class. The lists take it from the value (`SQLValueType`: NSNull ->
  `_nullType`, a float NSNumber -> `_realType`, another NSNumber -> `_integerType`, NSData -> `_blobType`,
  else `_textType`; an IN list, its first value's).
- Every value is bound: `?` takes the next from the values array; `'text'`, numbers and NULL written in the
  list are bound too, never pasted. `= NULL` is IS NULL; a comma between filters is AND; with one table, a
  column without its alias takes the table's (a SELECT always writes the alias).
- Defaults: a table's alias is its name, a column's its name after the dot (`GenerateSelectSQL` always
  writes AS).
- **IN fixed**: `IN ( ? )` took one value. Now a filter whose value is an array writes one `?` per value
  (`FilterInSQL` in `DataObject.incl`) and `QueryParameterValues` gives each; an empty array is one NULL.
  The JSON:API side already took arrays for in / notin; `tools/jsonapi_reference.py` follows.
- `QueryNull` moved from `DataObject.incl` to `DataObject_Super.incl` (the lists need it first).
- Reference and tests: `tools/sql_lists_reference.py --test` (each list against the one-at-a-time build, JSON,
  IN and NOT IN, INSERT / UPDATE, and examples 11 and 12 on the CRM data, run on SQLite).
- **Values as strings** (author: "everything's all strings"): the values may be an array or one comma-separated
  string (`SQLListValues`; `'quoted'` keeps commas and stays text; an empty value is NULL). A string strictly a
  number becomes one (`SQLListIsNumber`: no leading zero before a digit, at most 18 digits, so zip codes, dates and
  phone numbers stay text). Dates, times and timestamps are text in SQLite's format (`YYYY-MM-DD`, `HH:MM:SS`,
  `YYYY-MM-DD HH:MM:SS`), and an NSDate becomes that text in UTC (`SQLDateText`, also in `QueryParameterValues`),
  as `CURRENT_TIMESTAMP` is. Decision: UTC, so stored times compare with SQLite's own; show them in local time.
- **Text in a list is quoted** (author, 2026-12-05: "the lists have to be quoted values"): in a comma-separated
  string, and for a value written in a filter or column list, text goes in single quotes, numbers and NULL bare,
  as in SQL. A word without quotes (`Personal`, `04101`, `2026-12-05`, `TRUE`) is refused rather than guessed at:
  `SQLListWord` returns NULL, `SQLListRefuse` marks the statement (`listerror`, the first refusal kept, the NSLog
  gated), every `Generate...SQL` then returns NULL, and `StatementListError( statement )` gives the reason. In an
  array each string is its own value, so it needs no quotes (`@[ @"Elif", @"15" ]`). Example 17 shows a refusal.
- **Images** (author: "base 64 ... so that the data can be stored in the database as an image"): `'base64:...'` or a
  data URI becomes NSData, a BLOB (`SQLStringValue` -> `SQLBase64Decode`); `SQLBase64Encode`, `SQLImagePNGData`.
  ALS (JSON:API) has no BLOB: base64 text would go there as text - not done.
- **Quotes** (author: "the quote will break the sequel"): bound values cannot, from JSON or another table; tested
  with `O'Brien`, `say "hi"` and an injection attempt. `SQLQuoteText` quotes text written into a list.
- **Results as a list** (author: "the first line having the column names and all the subsequent lines having the
  values ... quoted"; "if the method name is get results then the new method name should be get results as list"):
  there was no "get results" - the runner fills an array of dictionaries - so `ResultsToCSV( query, rows )` (the author: "results to CSV ... more accurate") is
  new, on `RowsToCSV( rows, columnNames )` and `QueryColumnNames( query )`, in `DataObject.incl`. RFC 4180: every
  value in double quotes, `"` doubled, CRLF; NULL empty; NSData as base64; NSDate as SQLite text. Example 14.
- **The demo exercises every new function** (author: "the sample application ... also exercises these new methods
  ... the demo itself annotated"): examples 15 (JSON with quotes, `SQLQuoteText`, `QueryFromDictionary`), 16 (an
  NSDate, a date range, ORDER BY a timestamp), 17 (`SQLListValues`: what each string becomes; an UPDATE from
  strings), 18 (the app's logo through `SQLImagePNGData`, `SQLBase64Encode`, `'base64:...'`, back with
  `ImageWithData`, checked with `SQLBase64Decode`). A `note` table (written TEXT, body, picture BLOB; created IF NOT
  EXISTS so an older database gets it), its sample rows through `AddColumnsToInsert`. `CRM Examples.incl` opens with
  the caller / module boundary and a map of example -> module functions; each example has a `// Module:` line;
  `Example Code.txt` says the same. The demo shows a BLOB as `<BLOB, n bytes>` and the picture itself (`OutImage`).
  The demo's lookup `ExamplePersonID` uses the lists too. Examples 15 to 17 are checked by
  `tools/sql_lists_reference.py` on the same data.
- Examples 11 (example 2 as lists, IN and ?), 12 (a query from JSON, NOT IN, IS NULL), 13 (INSERT and UPDATE
  with lists), 14 (the results as a list). Examples 11 to 18 have no Command-key (1 to 0 are taken).

## The example app

A window (Run All, Clear, Reset Database, ?) and one scrolling rich-text output with every example run at launch (author, 2026-11-25: no example popup): the FB
(purple), the SQL with a `sqlite>` prompt (blue), the values (teal), results as a SQL command line
prints them (Menlo, `+---+` borders, numbers right-aligned, "n rows in set", "Query OK, 1 row
affected"); also to NSLog (Examples > Log to NSLog: `isLoggingOn`, NO by default). Help opens `User Guide.txt` in its own window (author, 2026-11-25): a heading and opening
paragraph, the object model diagram (`SQL Generator Diagram.png`, made from the SVG by
`tools/svg_to_png.js`, light colours, 2x; `![name]` in the markup), how it fits together, then
every function one by one, the runner's too. **Open in Preview** writes it as a paginated PDF
(a print job saved to a file, in the light appearance) and opens it in Preview; **Export…** saves
PDF or Rich Text with the diagram (RTFD); **View Diagram** shows the diagram full size in its own
window (zoom, full screen). Also in the Help menu.
window, styled from simple markup by `Rich Text.incl` with system colours (light and dark). The
About box is `Credits.rtf`. The database: `~/Library/Application Support/SQL Generator Example/crm.sqlite`,
five made-up people, made through the INSERT builder.

## Verify on a Mac

- [ ] The example project builds (FB 7.0.38) and runs; Run All shows all eighteen examples
- [ ] Joins (examples 2, 4) work - the first real use of `AddAssociationToQuery`
- [ ] Example 10 inserts three rows in one statement; example 1 then lists them
- [ ] Example 11 shows the same SQL shape as example 2 (with `IN ( ?, ? )`) and lists Fischer, Raman, Santos (Phone, then Email); example 12 (JSON) lists Raman, Santos, Becker (and Noah after example 10); example 13 adds Elif Demir and then gives her 64.5 and the middle name Su
- [ ] Using it in your own app (Help and README): copy the four files, drag them into the project window above your own files, Build Settings > Compiler options; the single-file way with `#build`. Try it once in a fresh FB project
- [ ] `SQL Generator - Smallest Program.fb` runs: three rows added, Ada Lovelace and Grace Hopper listed
- [ ] Help window: headings, bold, coloured code blocks, the diagram, in light and dark mode; Open in Preview (black on white even in dark mode); Export as PDF and as Rich Text (opens in TextEdit with the diagram); View Diagram (zoom, full screen)
- [ ] About box shows the tag-line and what the module does
