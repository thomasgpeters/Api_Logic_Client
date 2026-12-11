# List Lookups - a foreign key shown by its parent's name

Author, 2026-12-08: "related Foreign key references should some-how display a value from the related record. E.g., the
product key in the OrderDetail table, should provide a lookup to allow users to change the related product in an
intelligent way."

## What the user sees

- **In a Form** this was already so: a foreign key is a lookup Dropdown or an auto-complete (`AUTO_COMPLETE_FEATURE.md`),
  with an info button that shows the chosen parent's details.
- **In a List or grid** a foreign key now shows its parent's display column: Order Detail's ProductId 11 shows as
  "Queso Cabrales", an order's CustomerId as the company's name. Until the parent's rows arrive (they are asked for
  before the page's records) the cell shows the key.
- **In an edited grid** (PD-5) the user types a name over the cell. The key is found the way the user means it: the name
  exactly (any case), the key itself, else the one name that starts with the text, else the one that contains it
  ("hokkien" -> Singaporean Hokkien Fried Mee). The cell then shows the parent's name, and Save sends the key.
  None, or more than one: nothing changes, and the status line says why ("No Products matches "zzz"." / ""a" matches
  Chai, Queso Cabrales, ...: type more of the name."). An empty cell clears the key.
- **A person's title beside the name** (author, 2026-12-11: "Employee should have title or role that says who that
  person is"): when the parent is a person (a first or last name: FirstName, LastName, GivenName, Surname, FamilyName,
  any case, "_" or not) with a role (Title, then JobTitle, Role, Position) that is not the display column itself and
  has a value, the name shows it: "Fuller - Vice President, Sales" - a List's cell, a Dropdown's items, the
  auto-complete's list (its records carry the name as shown under "~name"), the info popover's title, the web app's
  select and table. Typed back as shown, or the name alone, or a part of either, finds the record. One function:
  `Display Formats.incl` `DisplayLookupName` (reference `pages_reference.py lookup_name`; `check_app_pages.py` checks
  every place uses it).
- **In the Row Editor** (a grid's row double-clicked) the field shows the parent's name and takes a name the same way;
  a name that finds no single parent is answered with an alert, and the window stays open.

## How it works

- `src/Runtime/List Lookups.incl`: the lookup rows per parent entity (`ListLookupsSetRows`), the foreign-key columns per
  entity (`ListLookupsRegister`), `ListLookupText` (the cell's text) and `ListLookupFind` (a typed name -> `{key}`,
  `{cleared}` or `{message}`).
- `Binding Generator.incl`: `<Entity>RecordsToListAt` registers its foreign keys that have a lookup with a display column,
  and fills those cells with `ListLookupText`.
- `App Generator.incl`: `AppPageRequestLookups` asks for the lookups of every part with a Form **or a List**, each parent
  entity once a page (`asked`); `AppPageFillLookup` keeps the rows (`ListLookupsSetRows`); `AppPartCellEdited` resolves
  the typed name with `ListLookupFind` before `PageEditsSetCell`, and shows the edits again (the name, not the text typed).
- `Row Editor.incl`: the field's text is `ListLookupText`; Save resolves each foreign key with `ListLookupFind`.

## Decisions

- The rows are the ones a Form's Dropdowns already use (`AppDataLookup`): no new request type, no extra read per row.
- Matching follows Auto Complete (case-insensitive on the display column), so a name means the same in a Form and a grid.
- A starts-with match wins over a contains match ("s" -> Singaporean..., though "Queso Cabrales" contains an s).

## Verification

- `tools/pages_reference.py --test`: `lookup_text` and `lookup_find` on Northwind's Products.
- `tools/check_app_pages.py`: the lookups asked once each and kept; the cell edit resolves the name; fblint on the
  generated apps with the runtime.
- On a Mac: `docs/TEST_SCENARIOS.md` S-39.
