# Page edits: rows edited in a grid, one Save, one transaction (PD-5)

The author's design (2026-12-07): "designer should select a checkbox when adding the entity, read-only or editable ...
If the user edits rows in the grid, then when user saves, the rows are then also saved in the transaction ... and we can
also enable a double-click action to open a dialog with the in-focus row and edit and save that single row"; the Save
"needs to iterate the dictionary and save. It should be an upsert"; and "remember, we need this to be generic. Order &
OrderDetail are just an example page."

## What it does

A part of a designed page (Professional) that is a List following an earlier part (an Order's OrderDetail lines) can be
marked **Rows can be edited** in the Page editor (Pages.json: `"editable": true`). In the generated app its grid's
cells can be typed over, rows added (a new row takes its foreign key from the record it follows: OrderDetail.OrderId =
the Order's Id) and deleted, and a row double-clicked opens it in a dialog that saves that one row.

The page's **Save** sends the header (the driver's Form, when it has a change or is new) and every changed, new or
deleted row as one list of operations, each an **upsert** (a key: update that record, or insert it with that key when it
is not there; no key: insert) or a **delete**:

```json
[ {"entity":"Order","op":"upsert","key":{"Id":10248},"attributes":{"ShipName":"..."},"checksum":"..."},
  {"entity":"OrderDetail","op":"upsert","key":null,"attributes":{"OrderId":{"ref":0,"attribute":"Id"},"ProductId":11,"Quantity":3}},
  {"entity":"OrderDetail","op":"delete","key":{"Id":77}} ]
```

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
- `tools/run_tests.sh` runs both (the first with `SAVE_ALL_PYTHON` set to a Python with logicbank; the second when a
  server with the endpoint is on localhost:5656).

## Status

Built: the endpoint, its install script, the reference, the tests. In progress: the Page editor's checkbox, the editable
grid, add / delete / double-click in the generated app, Lite's one-transaction Save, the app's request to the endpoint
and its fallback.
