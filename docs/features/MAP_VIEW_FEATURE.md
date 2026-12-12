# Map view: a page's Map part (Professional)

Author (2026-12-11): "I want a mapview for the generated apps, we'll need geo-location data in the Customer, Shipper &
Supplier tables"; then "the MapView should be a first-class section and the App Builder should suggest Map-View when it
finds geolocation data in that entity. Professional edition only"; "a good test for this MapView will be a list and a map
below. Map has all the points, but highlights the selected item in the list - list or tiles linked with Map"; "that also
should work in reverse; selecting an item on the map should also highlite the same item in the list, and scroll to it".
Design and later steps: `docs/design/Map View Design.md`; backlog: Modern look → Map view.

## What a user sees

**In the Studio (page designer, Professional).** *Shown as* has a fifth kind, **Map**, beside Detail, List, Tiles and
List with detail. An entity has a location when it has a latitude and a longitude column, found by name: Latitude, Lat or
a name ending in Latitude; Longitude, Long, Lng, Lon or a name ending in Longitude (`PagesLocationKeys`). Then:

- the Map item says so: "Map (suggested: Latitude, Longitude)"; without a location: "Map (needs a Latitude and a
  Longitude)";
- a new page, or a new part that lists records (children, through, its first part), of an entity with a location starts
  as a Map, until the user picks Shown as; a parent or the same record stays a Detail;
- OK refuses a Map without a location ("Map needs a Latitude and a Longitude in Customer."), and the page check says the
  same; a Map is read-only (the Editable box is dimmed; the check refuses it made editable);
- the canvas names it "Map", in teal.

**In the generated app.** A Map part is a List card whose List is covered by Apple's map: a pin for each record with a
location, every pin in view. A pin's bubble: the record's name (the tiles' title) and one detail (the first other field
shown, in its display format). Records with no location (empty, NULL, or 0, 0 - a column never filled) have no pin; at
most 2000 pins.

- **A pin clicked chooses its record**, as a click on its row would: the driver's through the navigator (the Form, the
  List's row selected and scrolled into view on its page, the tile ringed and scrolled to), a following part's through its
  row (the parts after it follow).
- **The record chosen selects its pin** - a row, a tile, the navigator's buttons, New (none) - and the map moves to it when
  it is out of view.
- **A List (or Tiles) and a Map below it.** Add the same entity again after the driver, shown as Map, following it as
  *the same record*: the Map shows **every** record the driver shows, not only the one chosen; its selected pin follows the
  row or tile chosen, and a pin clicked chooses that row (`PagePartMirrorsDriver`). Any other Map shows the records its
  association gives (an order's customer: one pin).

**On the web** (author, 2026-12-11: "web app, add the map with Leaflet and OpenStreetMap"): the same Map part, drawn by
Leaflet (BSD-2-Clause, in the web app's Resources) with OpenStreetMap's tiles, the map alone as on the desktop (its List
hidden under it, still choosing; author, 2026-12-11: a Map and a Supplier Detail "linked 1 to 1"): a pin for every
record, its label the first field shown and the next one; a pin clicked chooses its record (the parts that follow are
read); a List the designer adds to a map's page scrolls in its own box, the map staying on screen; the row chosen is its pin drawn larger in the theme's chosen colour (`--fb-map-pin-chosen`).
A Map following a List of the same entity shows the record chosen there, not every record (backlog). The Web Toolkit's
`WebMap` (`features/WEB_TOOLKIT_FEATURE.md`), `Web App Pages.incl` `WebAppMapPoints` / `WebAppMapClicked`.

## Where

- `src/AppBuilder/Page Parts.incl` - `PagesLocationKeys` (here, not in Pages Model.incl: the generator builds before it),
  `PagesSuggestedDisplay`, `PagePartMirrorsDriver`; a Map's card is a List's (`PagePartNib`); never editable.
- `src/AppBuilder/Pages Model.incl` - the check: Map without a location; Map made editable.
- `src/AppBuilder/Page Editor.incl` - the fifth Shown as item (`PageEditorFillShown` titles it per entity),
  `PageEditorProposeMap`, the refusal on OK; `Page Designer Canvas.incl` - its name and colour.
- `src/AppBuilder/App Generator.incl` - `AppMapCall` (the `RecordMapMake` line: location keys, title, detail and its
  format), a part's `map` and `mirror`, `AppSpecMirrorTable`, `AppSpecsHaveMap` (no map code when no page has a Map).
  It writes: the map made after the page's cards (`AppPagesBuild`); `RecordMapRecords` after the driver's or a part's
  records (a mirror: the driver's records); `AppPageMapSelect` (the navigator, a row, New); `AppPageMapIsDriver`; the
  `_mapViewDidSelectAnnotationView` handler; `RecordMapSelect` in `AppPartTableClicked`. A Map driver has no Grid / Tiles
  switch. `Record Map.incl` is copied into Professional apps only (MapKit is not linked into Lite apps).
- `src/Runtime/Record Map.incl` - the map, keyed by its part's table tag: `RecordMapMake` (an `mkmapview` added to the
  List's view, filling it and growing with it, so it shows and hides with its card; its delegate installed),
  `RecordMapRecords`, `RecordMapSelect` (selects the pin, pans to it when out of view), `RecordMapClicked`,
  `RecordMapTable`. Every call is a no-op for a table without a map. Standard pins (MapKit's own). MapKit is linked by
  `include "Tlbx MapKit.incl"` (its `include library "MapKit"`); nothing in Build Settings.
- `src/AppBuilder/Web Generator.incl`, `tools/web_app_reference.py` - a Map is a List on the web.
- Test data: `tools/geo_locations.py` writes `samples/Northwind/locations.sql` (ALS names: Customer, Supplier, Shipper)
  and `locations_classic.sql` (Customers, Suppliers, Shippers): two REAL columns, each row placed at its city's centre
  (spread a little within a city), the three shippers invented in Portland, Oregon (marked so).
  `samples/Northwind/NW_with_geolocation.sqlite` is the ALS Northwind with it applied.

## Decisions

- A **section** (a part kind), not a third segment on the Grid / Tiles switch (the author's redirection: "first-class
  section"). The first try, a switch on every List with location columns, was reverted before it was committed.
- **Professional only**: Lite has a page per entity and no page designer; its apps do not link MapKit.
- The map stands **over the part's List**: the table keeps taking the records, so paging, links and the association
  code work unchanged, and the map needs no tags in the XIB (its tags: `_recordMapTagBase` + n, from 980000 (FB tags run 1 through 1000000), clear of
  the tiles' and the cards').
- A Map following the driver by *same* mirrors the driver instead of showing one record: a map of one pin is rarely
  wanted, and the author's test is exactly that page.
- Standard pins until `src/MacTests/MapKit Points Test.fb` has been run on a Mac (custom icons need
  `_mapViewViewForAnnotation`, which no FB example uses).

## Verification

- `tools/pages_reference.py --test`: location keys, the suggestion, the check, a Map dropped under a List follows it by
  same and shows all the driver's records (`part_mirrors_driver`, `map_shown`), Tiles and a Map the same way, a Map of
  another entity its association's records.
- `tools/check_app_pages.py`: three designed pages with Maps (an associated Map, a Map driver, a List with a Map below)
  generated and linted with the Professional runtime; the map made after the cards, the records, the pin follows the
  row, a pin chooses the row; no map code in Lite or entity pages.
- `tools/geo_locations.py --test <db>` (in `run_tests.sh`): the SQL files up to date, every city placed, applied twice on
  a copy.
- Mac: test scenario S-49 (`docs/TEST_SCENARIOS.md`), after the MapKit Points Test.
