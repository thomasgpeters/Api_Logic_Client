# Entity Definitions (designer view)

Shows the model and the generator's recommendations before anything is
generated, and lets the designer adjust them.

**Where:** the attribute table in `src/AppBuilder/ProjectDetailView.xib` (tag 2100);
rules and adjustments in `src/AppBuilder/Type Mapping.incl`; display, editing and
persistence in `Project Actions.incl` (`DisplayObjectAttributeList`,
`DesignCellEdited`, `DesignSave`, `DesignLoad`).

## The view

Selecting an entity shows a summary — `Customer — key Id (assigned) — OrderList ↓`
(↑ toone, ↓ tomany) — and one row per attribute:

| Column | Editable | Source |
|---|---|---|
| Name | | model |
| **Title** | ✓ | field label *and* column heading; default splits CamelCase (`CompanyName` → "Company Name", `customer_id` → "Customer ID") |
| Data Type | | declared SQL type |
| FB Type | ✓ | `CFStringRef`, `NSInteger`, `double`, `CFDateRef`, `BOOL`, `CFDataRef` |
| Size | | `40 chars`, `10,2`, `64-bit`, `variable` |
| Key | | `PK`, `FK → Customer`, `PK, FK → Order` |
| Required, Default | | NOT NULL, column default |
| Form Control | ✓ | Text field, Text area, Integer field, Decimal field, Date picker, Time picker, Date and time picker, Checkbox, Read-only text, Hidden — typed, or chosen in the Control popup |
| Form Width, List Width | ✓ | points |
| Adjusted | | which values the designer changed |

## Adjustments

An edit is stored in the attribute's `design` dictionary (`title`, `fbType`,
`formControl`, `formWidth`, `listWidth`); clearing a cell returns to the
recommendation. All adjustments are saved to `~/Library/Application Support/App Builder for FutureBasic/workspace/<project>/Design.json`:

```json
{ "Customer": { "CompanyName": { "title": "Company", "listWidth": "180" } } }
```

and re-applied whenever the model is opened. Every generator reads attributes only
through `TypeMapAttribute…` functions, so what the designer sees is what gets generated.

## Values column

`Values` (editable, design key `values`): a comma-separated value list for Radio buttons or a
Dropdown (`TypeMapAttributeValues`). For a foreign key without a list it shows what the Dropdown
offers, `→ person.givenName` (`TypeMapValuesText`); typing a list replaces the lookup, clearing
the cell restores it. Radio buttons without a list (or with more than 8 values) become a
Dropdown; a Dropdown with neither a list nor a lookup becomes the type's own control
(`TypeMapAttributeKind`).

## Control popup

Beside the Form layout popup (`_controlPopup`, created in `Windows.incl`). Selecting an attribute
(`_tableViewSelectionDidChange` on the attribute table) rebuilds its items
(`DisplayAttributeControl`): *Recommended: <control>* (`TypeMapRecommendedKind`), then every
control in `TypeMapControlKinds` order. Choosing one stores its name as `formControl`
(`DesignControlChosen` → `DesignSetAttributeValue`, shared with cell editing); *Recommended*
clears it. The table keeps the attribute selected after the refresh.

## Form layout

The popup at the top right of the entity view (`_formColumnsPopup`, created in `Windows.incl`):
*Form: automatic*, *1 column*, *2 columns*, *3 columns*. The choice is the entity's own design
(`DesignFormColumnsChosen`), saved in `Design.json` under `"@entity"`:

```json
{ "Customer": { "@entity": { "formColumns": "3" }, "Fax": { "formControl": "Hidden" } } }
```

## Attribute order

The attributes' order is the Form's fields, the List's columns and a tile's lines (a tile's title: the first attribute
neither Hidden nor a key, when the order was changed). Drag a row of the attribute table, or right-click: Move Up, Move
Down, Move to Top, Move to Bottom, Reset to the Model's Order (`Menus.incl` `_mAttributeContext`). Kept in `Design.json`
as the entity's `order` (left out when it is the model's own); `DesignLoad` arranges the attributes by it
(`Project Actions.incl`: `DesignArrangeAttributes`, `DesignSetOrder`, `DesignMoveAttribute`, `DesignOrderFromTable` -
read back after a drop, on the drag's end and on a selection change, since which event follows a drop is not certain).
A name the order lacks (a new column) goes after the others; a name the model no longer has is ignored.

## Derived attributes

An attribute a rule computes is Read-only (`Derived Attributes.incl`, `docs/design/Derived Attributes Design.md`).

## Notes

- Table column identifiers equal the row-dictionary keys — FB's table data source
  matches by identifier (the previous columns had automatic identifiers).
- Editing uses `_tableViewCellTextDidEndEditing` with `TableViewEventRow`,
  `TableViewEventColumnIdentifier`, `TableViewEventCellString`.
