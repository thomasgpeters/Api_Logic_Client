# List Paging - a List a page at a time, with Max rows; long text wraps

Author, 2026-12-08: "larger text in a column that is displayed in a grid or list, should not truncate the text, but
should be displayed in the grid with a text area, expanding the height of each row. We should be able to page longer
lists of data within a list, and give a paging feature." Then: "enable paging, exposes a field called max rows".

## What the user sees

- **Under every List** (a page's list, a part's grid), at the right of its foot: the rows shown ("Rows 1-50 of 830";
  "12 rows" when they fit on one page), **Max rows** (a field; 50 the first time) and the pager: First, Previous,
  Next, Last (the ones that do not apply are dimmed). An edited grid keeps its + and - at the left.
- **Max rows**: type a number, Return (or leave the field): the List shows that many rows a page (at most 1000).
  Empty or 0: every row on one page. Anything else: the value before it. Kept for each List (user defaults `Max Rows
  <table tag>`).
- **The record navigator** (First / Previous / Next / Last at the foot of the page) and the search work on every
  record: going to a record on another page turns the List to that page.
- **Long text wraps**: a text column's cell wraps its text and the row grows to fit it, instead of cutting it off
  with "..."; numbers, dates, times and check boxes stay on one line.

## How it works

- `src/Runtime/List Paging.incl`: a List's state (its rows, the page, Max rows, the row chosen) by table tag;
  `ListPagingSetRows` (called by every `<Entity>RecordsToListAt`), `ListPagingRecordRow` (a row on the page -> the
  record's index), `ListPagingTableRow` (the other way, turning the page), `ListPagingDoDialog` (the pager and the
  field), `ListPagingSelecting` (the pager selecting a row itself, not a user's choice).
- `XIB Generator.incl`: every List XIB has a 24-point foot with the pager (tags list + 4 the pager, + 5 the rows shown,
  + 6 "Max rows", + 7 its field: `_<owner>ListPager`, `_<owner>ListRowsShown`, `_<owner>ListMaxRows` in Model Tags.incl);
  the table uses automatic row heights; a text column's text field wraps and is pinned to its cell on every side.
- `Binding Generator.incl`: `RecordsToListAt` gives its rows to `ListPagingSetRows`.
- `App Generator.incl`: every place a table row becomes a record (the driver's row chosen, a part's row chosen, a cell
  typed, a row added, deleted or double-clicked, the navigator) maps it through List Paging; the pager's events are
  handled first in `AppPagesHandleDialog`.

## Decisions

- Paging pages the records the page already has (the search narrows them too): no request per page. The Lite data is a
  local database; the Professional one already reads a list in pages of 100 (`APP_DEFAULT_PAGE_LIMIT`).
- Wrapping is NSTableView's own (automatic row heights, a cell pinned by constraints): FB's toolbox has the call and
  the XIB format has the attribute; answering `_tableViewHeightOfRow` by hand has no example in FB's documentation.
- The tiles show every record (they are a different view of the same records); the ring follows the record.

## Verification

- `tools/pages_reference.py --test`: `list_page`, `page_of_row`, `max_rows_value`.
- `tools/check_app_pages.py`: the pager handled first; rows mapped in the driver and in the parts; fblint.
- On a Mac: `docs/TEST_SCENARIOS.md` S-40 (paging) and S-41 (wrapping).
