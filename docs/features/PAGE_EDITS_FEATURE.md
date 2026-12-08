# Page edits: rows edited in a grid, one Save, one transaction (PD-5)

The author's design (2026-12-07): "designer should select a checkbox when adding the entity, read-only or editable ...
If the user edits rows in the grid, then when user saves, the rows are then also saved in the transaction ... and we can
also enable a double-click action to open a dialog with the in-focus row and edit and save that single row"; the Save
"needs to iterate the dictionary and save. It should be an upsert"; and "remember, we need this to be generic. Order &
OrderDetail are just an example page."

The author's correction (2026-12-07): "seems like this functionality will be enabled for a page, not for an entity on a
page. Entities on a page will be set to read-only, or editable (in which case they will participate in the transaction
for that page."

## What it does

Every part of a designed page (Professional) is **editable** or **read-only**: the Page editor's checkbox *Editable: its
changes are saved with the page (one transaction)* (Pages.json: `"editable"`). The driver (part 0) is editable unless
the designer says otherwise; the parts after it are read-only unless the designer says otherwise; Tiles are always
read-only (`tools/pages_reference.py`, `part_editable`; `Page Parts.incl`, `PagePartEditable`).

How an editable part is edited (`part_edit_mode`, `PagePartEditMode`):

| Part | Edited in | In the generated app |
|---|---|---|
| the driver (Detail, or List with detail) | its Form | as before: New, Save, Delete |
| a Detail that follows (an order's customer) | its Form | the change is saved with the page, an upsert of the record shown |
| a List, or List with detail, that follows (an order's lines) | its grid | cells typed over; **+** adds a row (its foreign key from the record it follows: OrderDetail.OrderId = the Order's Id), **-** deletes the row chosen; a row double-clicked opens in a window of its own (Row Editor.incl) and is saved on its own |
| a read-only part | nothing | its Form is shown, not edited (`BindingFormSetEditable`); its grid's cells are not editable. A read-only driver has no New, Save or Delete |

The keys, and the foreign key a grid follows by, stay read-only in the grid (`XibPartReadOnlyColumns`), and so do the
attributes a rule computes (`Derived Attributes.incl`).

## The same entity twice: one record, one operation (author, 2026-12-08)

"if the designer places two or more entities on a page that are the same entity, the system should bunch the API
operations together ... they should be considered one entity, but separate UI layouts. This is so we can create an
Invoice header, and an invoice footer, placing different attributes into each ... The second and third layouts are
extensions of the first."

- **On a drop**, the driver's entity dropped again as a Detail follows the driver by *same* (the same record), as a
  Detail under a List already did (`proposed_links` / `PagesProposedLinks`; `drop` / `PagesDrop` offer it to a Detail
  only: a List of one record is not offered). Before, nothing was proposed and the second layout showed every record
  (the first one: a mismatch).
- **An extension of the driver** (`part_extends_driver`, `PagePartExtendsDriver`): a Detail of the driver's entity that
  follows the driver by *same*, directly or through another extension. It need not show the key; it is edited when the
  driver is, whatever its own box says (`AppDesignedSpecs`); its association carries `"extends":"1"`.
- **Reading:** nothing of its own - each entity's records are asked for once per page (`AppPartsRequest`), and the
  extension shows the driver's record.
- **Saving:** `AppPartsChangedForms` gives an extension's changed Form the driver's key and `driver` YES (a new record:
  no key); `AppPageSave` then writes the header whenever an extension changed; `PageEditsOperations` merges it into
  the header's operation (`PageEditsMergeForm`) - one upsert with every layout's fields, the S_CheckSum once. Two
  Forms of the same record elsewhere (entity and key) are merged the same way. Before, the footer was a second update
  of the same record: two calls, the second refused by its stale S_CheckSum, and on a new record the footer's fields
  were lost.
- **Sections apart** (author, 2026-12-08: "when a form has two or more sections of the same entity ... they do not
  need to be consecutive on the page"): a Detail dropped where a Detail of the same entity is already on the page -
  anywhere, not only just above - is proposed as another section of that record (*same*, first in the offer), whatever
  lies between: an Invoice header, its lines, its customer, then its footer; an order's customer above the lines and
  the customer's address below them. A section of the driver is its extension; a section of another part shows that
  part's record, and its Form is saved in that record's one operation (merged by entity and key).
- Reference and tests: `tools/pages_reference.py` (`save_operations`; `drop`: sections apart), `tools/check_app_pages.py` (an Order footer).

### Delete cascades to the related rows (author, 2026-12-08)

"In the screen, there is a Delete button. it should cascade delete the related rows as well" - "delete with a warning,
and Delete or Cancel button."

- `AppPageDelete` (generated) gathers the deletes with `AppPartsCascadeDeletes` (App Associations.incl): for each part
  that follows the driver as **children** (an order's lines), its rows for the record, and their own children in turn,
  then the record itself - the deepest first. A part that follows as a parent (an order's customer) or as the same
  record (an Invoice footer) is not deleted. The rows are the page's own (`gAppPageRecords`), picked as Page Links.incl
  picks them, so they are every child row, not only the ones scrolled into view.
- A warning first, **Delete** or **Cancel**: "Delete this record and its 3 related rows?" ("The related rows shown on
  this page are deleted with it, in one transaction. This cannot be undone."). With no child part, the warning is
  "Delete this record?" and the record goes alone, as before (`AppDataRemove`).
- The deletes go as one list through `AppDataSaveAll`: one SQLite transaction in Lite, the save-all endpoint in
  Professional - a rule that refuses leaves everything as it was ("The record was not deleted."). Done: "Deleted.", the
  Form starts over and the list shows the record now in its place.
- Reference: `tools/pages_reference.py` `cascade_deletes`; test: `tools/check_app_pages.py`.

### Between pages with the same top entity (author, 2026-12-08)

"this concept should also extend to a page navigation from one page to another where the top entity on each are the
same. E.g., this would solve for a page that shows Customer with orders, and the other Page shows same Customer with
Service Requests."

- `AppPageShown` (generated): when the page shown has the same driver entity as the page left
  (`gAppPageLastEntity`) and a record was showing there, the record's key is kept and the records already read are
  shown (`AppPageChooseRow( cached, NULL )`): the same Customer, no list request for it. Its parts (Service Requests)
  are asked for as usual. Otherwise the page reads its records and starts on the first, as before.
- Not kept: a record not saved yet (no key), the search (a new page starts without one), a page in between with
  another entity (the last page's entity is what counts). Refresh reads the records again.
- Test: `tools/check_app_pages.py`.

The page's **Save** sends every change as one list of operations: the driver's Form (when it is editable and has a
change or is new), then the other editable Forms with a change, then every changed, new or deleted row. Each is an
**upsert** (a key: update that record, or insert it with that key when it is not there; no key: insert) or a **delete**:

```json
[ {"entity":"Order","op":"upsert","key":{"Id":10248},"attributes":{"ShipName":"..."},"checksum":"..."},
  {"entity":"OrderDetail","op":"upsert","key":null,"attributes":{"OrderId":{"ref":0,"attribute":"Id"},"ProductId":11,"Quantity":3}},
  {"entity":"OrderDetail","op":"delete","key":{"Id":77}} ]
```

When only the driver's Form changed, Save sends that one record as before (`AppDataSave`).

The list names no page: each operation names its entity, so the same code saves any page of any model. `{"ref": n}` is
the key of the record operation n inserts: a new order and its new lines save together.

| | Where the list runs | Transaction |
|---|---|---|
| Lite | in the app: LogicBank for FutureBasic, inside one `DataBegin` / `DataEnd` (they nest) | one SQLite transaction: a rule that refuses rolls back the header and every row |
| Professional | `POST /api/imagery/save-all`, an endpoint installed once in the ALS project | one SQLAlchemy session, one commit: LogicBank's rules (and commit constraints) on the whole batch |
| Professional, endpoint not installed | the app sends one JSON:API request after another, stopping at the first refusal | none: it says which were saved |

## The Professional endpoint

`src/Professional/als-extensions/api_discovery/imagery_save_all.py`, copied into the ALS project's `api/api_discovery/`
by `src/Professional/als-extensions/install.sh`. ALS loads every file there at start (`auto_discovery.py` calls
`add_service`), so the project's own files are not edited; one install serves every page and every entity.

What ALS's own source (17.5.55) showed, and the endpoint relies on:
- **Grants**: checked in LogicBank's row events (`Grant.process_updates`, from `all_classes_stamping.py`), so every row
  written through the session is checked as for a JSON:API request. The endpoint verifies the sign-in token itself
  (`verify_jwt_in_request`) when security is on: discovered services are not wrapped by ALS's `jwt_required`.
- **Optimistic locking**: an update's `checksum` is set as the row's `S_CheckSum`; ALS's `opt_lock_patch` compares it with
  the row on disk ("row altered by another user").
- **One flush for the batch**: the operations are built with autoflush off, a ref to a new record is set through the
  model's many-to-one relationship (SQLAlchemy fills in the key at the flush), then one flush - LogicBank sees the batch
  as a whole. A first version flushed per operation: LogicBank then judged an order before its lines existed.
- **Commit constraints** (`Rule.commit_constraint`: "an order made Ready has lines") run at the commit, after the whole
  batch: the endpoint commits inside its error handling, so their refusal reaches the app as a message.

A rule's refusal at the flush carries no row (LogicBank's `ConstraintException` has only the message): the answer has
`"operation": null` and the rule's message. A refusal found while the batch is built names its operation.

Found in the live test, asked about (Discord, Tyler and Val):
- a Ready order deleted together with its lines in one Save is refused by the commit constraint "Empty Order": the
  constraint is checked on the order being deleted too. Made not Ready first, it deletes.
- in ALS 17.5.55's Northwind sample, `Order` and `OrderDetail` come without `S_CheckSum` (`Customer` has it).

## ALS's own B2B sample

ALS's Northwind sample has the same idea for one message: `POST /api/ServicesEndPoint/OrderB2B` (`api/customize_api.py`,
mapped by `integration/row_dict_maps/OrderB2B.py` with ALS's `RowDictMapper`) takes a partner's order with its Items,
makes SQLAlchemy rows of them, `session.add`s them, and the commit runs the LogicBank rules in one transaction (the
author, 2026-12-07: "there may be a demo in ApiLogicServer called B2B endpoint"). The endpoint here is built the same way;
what a page's Save needs beyond it:

| | OrderB2B | `imagery/save-all` |
|---|---|---|
| shapes | one, declared in its mapper (an Order and its Items) | any: each operation names its entity, one endpoint for every page of any model |
| operations | insert only (`dict_to_row` makes new rows) | upsert (update or insert) and delete, an update checked with S_CheckSum |
| related records | parents found by name (ProductName -> ProductId) | the keys the app has; a new header's key by `ref` |

## In the generated app

`App Generator.incl` writes it into `App Associations.incl` and `App Pages.incl` from each part's editable and edit mode:
`gAppPartEdits` (an edited grid's rows, `Page Edits.incl`), `gAppPartCurrent` (the record each part shows: a new row's
foreign key), `gAppPartClean` (an editable Form as shown); `AppPartCellEdited` (`_tableViewCellTextDidEndEditing`: FB
has put the text in the table's data), `AppPartRowsClicked` (the + and - segmented control, `_<part>ListRows`),
`AppPartRowOpened` (`_tableViewDoubleAction`), `AppPartsChangedForms`, `AppPartsEditsList`, `AppPartsPending`; Save
(`AppPageSave`) and its answer (`AppDataDone`, `_appDataSaveAll`: "The changes were not saved." keeps the edits;
"Saved." shows the page again). The XIB of a grid edited has its cells editable but the keys, and the + / - under it.

Limitations, for now:
- choosing another driver record (or Refresh) shows that record's rows: changes in a grid not saved are left behind;
- a row opened by double-click is not opened while the page has changes not saved (it would save on its own, apart
  from them); a double-click on an editable cell may start editing the cell - double-click a read-only column (the key);
- a row is added only to a part that lists children (a parent or "all" part has no record to take a key from);
- a grid sorted by a column click no longer matches the rows' order in the edits (the columns are not sortable today).

## Verification

- `tools/pages_reference.py --test`: Pages.json's `editable` (the check), a part's edits, the operations a Save sends
  (the header first; changed and new rows as upserts, a new row carrying the key or a ref; deleted rows as deletes).
- `tools/check_save_all.py`: the endpoint's core on LogicBank's own rules, no server (13 checks): a Ready order with new
  lines in one Save; change, delete and add lines in one Save; past the credit limit nothing saved; an upsert inserting
  with its key; refusals (unknown entity, a later ref, a deleted record, a value of the wrong type).
- `tools/check_save_all.py --live http://localhost:5656`: in a real ALS server (Northwind `nw+`, security on, the
  endpoint installed by `install.sh`): ALS found it; no token, 401; an order and its lines, the rules in the commit
  (UnitPrice copied, AmountTotal, Balance); past the credit limit nothing saved; a stale S_CheckSum refused; the data
  left as found (12 checks). Run on 2026-12-07 against ApiLogicServer 17.5.55.
- `tools/check_app_pages.py`: the App Pages.incl and App Associations.incl generated for a page with an editable driver,
  an editable Detail and a grid edited, and a read-only page, linted with both editions' runtime (Page Edits.incl, Row
  Editor.incl); seven PD-5 checks (the + and - belong to their part, an editable Form read for the Save, Forms editable
  or not, a read-only driver without New / Save / Delete, Save's one transaction, the grid's events).
- `tools/run_tests.sh` runs both (the first with `SAVE_ALL_PYTHON` set to a Python with logicbank; the second when a
  server with the endpoint is on localhost:5656).

## Status

Built: the endpoint, its install script, the reference and its tests; the Page editor's checkbox for every part, its
check and the canvas line; the runtime (Page Edits.incl, Row Editor.incl, `BindingFormSetEditable`, Lite's one
transaction, the request to the endpoint and its fallback); the generated app (above). Not yet run on a Mac: the
author's build of a page with an edited grid is the test (`docs/TEST_SCENARIOS.md`, PD-5).
