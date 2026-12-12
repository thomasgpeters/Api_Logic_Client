# XIB Parts (Form and List)

Two embeddable parts per entity, each a self-contained custom view.

**Where:** `src/AppBuilder/XIB Generator.incl` (`XibViewDocument`, `XibListDocument`);
layout rules in `Type Mapping.incl`.

| Part | File | Contents | Tags |
|---|---|---|---|
| Form (scalar) | `<Entity>Form.xib` | Title + control per attribute, one or two columns (two above 10 fields) | view = index·100, fields = index·100 + n |
| List | `<Entity>List.xib` | scroll view + view-based table, one column per attribute | view = 20000 + index·10, scroll +1, table +2 |

`index` is the entity's position in name order, so tags are stable across
regenerations. Constants for every tag go to `Model Tags.incl`
(`_customerCompanyName`, `_customerListTable`); names keep CamelCase.

## Page parts (Professional, the page designer - built 2026-12-05, not yet on a Mac)

A page in `Pages.json` is made of parts; every part gets XIBs of its own, so the same entity can be on several pages
(`docs/design/Page Designer Design.md`, phase 3).

| | Name | Tags |
|---|---|---|
| the part (`Page Parts.incl`, `PagePartName`) | page title + entity in PascalCase: `OrderEntryOrders`; the entity's second part on the page `OrderEntryOrders2` | its `tagBase` (10000 to 19900, in hundreds; the designer assigns it) |
| its Form (Detail, List with detail) | `Order Entry - Orders Form.xib` | `_orderEntryOrdersView` = tagBase, each field tagBase + its place in the model + 1 |
| its List (List, List with detail) | `Order Entry - Orders List.xib` | `_orderEntryOrdersList` = tagBase + 20000, `ListScroll` +1, `ListTable` +2 |

- Written by Generate App (`XibGeneratePart`, after the entities' own XIBs) for a Professional project whose pages pass
  the designer's check (`ProjectPagesIntoDictionary` in `Project Actions.incl`; with a problem left the app is
  generated without them and the user is told); listed in the project's Resources (`XibPartNibs`). Generate XIB for one
  entity writes its parts too.
- The binding is the entity's: `<Entity>RecordToFormAt( aRecord, formTag )`, `FormToRecordAt( formTag )`,
  `FormSetUpAt( formTag )`, `FillLookupAt( entity, records, formTag )`, `RecordsToListAt( records, tableTag )`. A
  field's tag is `formTag + _<entity><Field> - _<entity>View`, so it keeps its place after any Form's tag. The old
  names call them with the entity's own tags; nothing changes for a project without pages.
- **Attributes** (2026-12-05): a part's `attributes` in `Pages.json` are the ones it shows (absent: all). The others
  are written as hidden controls (`PagePartAttributes` gives them `formControl` "Hidden"), so every field keeps its tag;
  the key always shows. **Tiles** uses the part's List XIB (the records as cards over it, `Record Tiles.incl`).
  `navigator` (Detail only) asks for the record navigator in phase 4.
- Overwritten on every Generate App, like the entities' (the merge with the developer's changes is a later step). A
  part's XIBs are not deleted when its page is renamed or the part removed.

## Decisions

- **Form layout:** 1, 2 or 3 columns (`TypeMapFormColumns`): the designer's choice (entity
  `design.formColumns`, saved under `"@entity"` in `Design.json`), else 1 up to 10 shown fields,
  2 up to 24, then 3. Rows are split evenly (ceil(fields / columns) per column); the label width is
  the longest title (at most 150), the column width the widest field (fields capped at 200 in a
  three-column Form). Tags follow the model's attribute order, so hiding a field renumbers nothing.
- **Hidden** attributes are on neither the Form nor the List and have no tag; they stay in
  `Model.json` (`"hidden": true`, tag 0) because the data runtime reads every column. Their
  binding is not generated, so a save leaves them unchanged (`DataUpdate` sets only the columns
  it is given).
- **Read-only text:** a selectable, non-editable field without a bezel. The default for a key
  the database generates (`SQLite Model.incl` marks it `"generated"`: keyKind identity or
  autoincrement); `<Entity>FormToRecord` does not read it back (the key travels in `gAppPageKeys`).
- **Dates and times:** DATE → date picker (year, month, day); DATETIME / TIMESTAMP → date and time
  picker (also hours and minutes); TIME → time picker (hours, minutes, seconds). One
  `XibDatePickerElement` writes all three, with the matching `datePickerElements`. Bindings
  (`Binding Support.incl`) store `yyyy-MM-dd`, `HH:mm:ss`, `yyyy-MM-dd HH:mm:ss` through an
  en_US_POSIX formatter; a stored ISO `T` separator and a date-only value are read too.
  A text column whose name ends in `Date` (`OrderDate`, `ship_date`; not `LastUpdate`) is recommended a
  date picker and the `date` format too (`TypeMapTextHoldsDate`): ALS's Northwind keeps OrderDate and
  ShippedDate as VARCHAR. A date picker cannot be empty: an empty value is shown as today, dimmed, and
  `BindingTake…` leaves it out of the record (NULL) unless the user changed it (`BindingDateLeftEmpty`) -
  otherwise Save wrote today over an unshipped order's ShippedDate (author, 2026-12-12).
- **Choices:** a Dropdown is an empty `popUpButton`, filled when the app runs: a value list in
  `<Entity>FormSetUp` (`BindingFillChoices`), a lookup table's rows in `<Entity>FillLookup`
  (`BindingFillLookup`, after `AppDataLookup` answers `_appDataLookup`). Item 0 is empty (NULL);
  each item's value is kept per tag (`gBindingChoiceKeys`) and the value a record wants is kept
  too (`gBindingChoiceWanted`), so rows that arrive after the record (a server) still select it.
- **Value lists with codes** (2026-11-25): an entry `R = Retail` stores `R` and shows `Retail`
  (`TypeMapValueParts`); a Dropdown's list then goes in with `BindingSetChoices( tag, titles, codes )`,
  Radio buttons take the labels as titles and the codes in `BindingShowRadio` / `BindingTakeRadio`.
  Radio buttons sit in a `customView` with the field's tag; button n has tag
  100000 + field tag × 10 + n (`BindingRadioTag`); `BindingRadioClicked` turns the others off.
  Model.json carries a choice's `values` or `lookup` ({ entity, key, display }), which
  `SQLite Model.incl` sets on a single-column foreign key.
- **Type → control:** VARCHAR/CHAR → text field (width from length, capped);
  TEXT → one-line field, 280 wide (SQLite declares every string TEXT; the designer can choose Text
  area); CLOB / MEDIUMTEXT / LONGTEXT → text area; integer types → right-aligned field with integer formatter;
  FLOAT/DECIMAL/DOUBLE → 2-decimal formatter; DATE/TIMESTAMP → date picker;
  BOOL/BIT → checkbox. Long VARCHARs are *not* text areas (Northwind declares
  nearly everything `VARCHAR(8000)`).
- **List XML follows FB's own example** (`FB Examples/Strings and Text/LinguisticTagger`):
  column `identifier` = attribute name = row-dictionary key; each column's prototype
  `tableCellView` has the same identifier and a text field wired to its
  `textField` outlet.
- **Colors** are system catalog colors, so light and dark mode work unchanged.
- Generated XIB ids are `gen-NNNN`, unique per document.

## Verified

Form and List documents rendered from the FB templates for Customer, Order,
OrderDetail and Location: well-formed XML, unique ids, all references resolve,
cell identifiers = column identifiers.
