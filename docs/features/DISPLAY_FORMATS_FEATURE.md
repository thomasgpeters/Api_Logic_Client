# Display formats: dates, times, money and percentages

Author, 2026-12-10: "figure out when a value is Date, Time, Date-Time, Currency, Percentage and make sure the data is
displayed correctly in the generated apps, in both the forms, tiles & lists".

## What it does

Every attribute has a **format**: `text`, `number`, `currency`, `percent`, `date`, `time` or `datetime`. The generated
app shows the value in the user's own style (the Mac's locale): `$1,234.50`, `15%`, `Jul 4, 1996`, `2:30 PM`,
`Jul 4, 1996, 2:30 PM`. The database keeps the plain value (`1234.5`, `0.15`, `1996-07-04`).

## Where the format comes from

1. **Recommended** by App Builder from the column's declared type and name (`TypeMapRecommendedFormat`,
   `Type Mapping.incl`; reference `tools/display_formats_reference.py`):
   - a key or a foreign key, a boolean: text
   - DATETIME / TIMESTAMP: datetime; DATE: date; TIME: time
   - MONEY / CURRENCY: currency
   - a decimal type (REAL, FLOAT, DOUBLE, DECIMAL, NUMERIC):
     - percent when the name holds `percent` / `pct` or ends in `discount` / `rate`;
     - currency when it names money (price, cost, amount, total, freight, balance, salary, fee, charge, payment,
       subtotal, limit, dues);
     - number otherwise
   - INTEGER: number
   - anything else: text
2. **Chosen** by the designer: the **Format** popup in the attribute's row (Entity definitions), saved in `Design.json`
   as `"format"`. The first item, *Format: <recommended>*, clears the choice.

Northwind (the ALS copy): `Order.Freight`, `Order.AmountTotal`, `OrderDetail.UnitPrice`, `OrderDetail.Amount` are
currency; `OrderDetail.Discount` is percent; `Order.RequiredDate` is date. `OrderDate` and `ShippedDate` are VARCHAR
there, so they are text until the designer chooses Date.

The format is written into the app's `Model.json` (`"format"`, only when it is not text).

## Where it is shown

| Place | How |
|---|---|
| Form, editable Currency / Percentage field | the XIB's own `NSNumberFormatter` (`numberStyle="currency"` / `"percent"`, lenient): AppKit shows `$12.50` and takes `$12.50`, `12.5` or `15%` typed; the binding stays `BindingShowNumber` / `BindingTakeDecimal` (`XibFormatted`, `XIB Generator.incl`) |
| Form, read-only field | `BindingShowFormatted` (`Binding Support.incl`) |
| List cell | `DisplayText( fn BindingValue( aRecord, @"x" ), @"fmt" )` (`Binding Generator.incl`) |
| Tiles | `RecordTilesShow`'s sixth argument, the details' formats (`Record Tiles.incl`, `App Generator.incl`) |
| Editable grid cell typed back | `DisplayValue` (`Page Edits.incl`): `$12.50` -> 12.5, `15%` -> 0.15 |
| Web app table | `row[~name]` = the shown text, the raw value kept for editing and selection (`Web App Pages.incl`) |

The runtime: `src/Runtime/Display Formats.incl` (after `Data Model.incl` in both editions' lists, and in the web app's):
`DisplayText( value, format )`, `DisplayValue( text, format )`, `DisplayFieldFormat( entity, column )`,
`DisplayFieldText`. Stored dates are read in the forms `yyyy-MM-dd HH:mm:ss`, `yyyy-MM-dd HH:mm`, `yyyy-MM-dd`,
`HH:mm:ss`, `HH:mm` (a `T` is read as a space); a value it cannot read is shown as stored.

## Decisions

- Editable money and percentage fields use AppKit's formatter in the XIB, not string binding: the field keeps a number,
  the rules see a number.
- A percentage is stored as a fraction (0.15). Typed back: with a `%`, or 1 and over, it is divided by 100.
- Styles are the user's (medium dates, short times). Short / long / relative styles: backlog.
- An editable date field whose column is text (a VARCHAR overridden to Date) keeps the stored text when edited; only
  the read-only places format it.

## Verification

- `tools/display_formats_reference.py --test` (in `run_tests.sh`, `testharness.json` "Display formats").
- `tools/check_app_pages.py`, `tools/check_web_app.py`, `fblint` on `src`.
- On a Mac: `docs/TEST_SCENARIOS.md` G-32.
