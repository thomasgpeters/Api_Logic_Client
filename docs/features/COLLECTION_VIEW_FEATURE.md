# Collection View for FutureBasic (feature)

Status: built 2026-11-30, not yet on a Mac (TEST_SCENARIOS H-09). MIT, for the FutureBasic list.

## Why

The Welcome page's tiles showed it (author, 2026-11-30: "stuff is not bound to the tiles"; "the tiles are built from a
xib, and then loaded into the app using nibview"; "we need to learn how Apple does that with repeating views"; "let me
share the CollectionView with registered xib views for the FB list"). A XIB loaded once per tile with `nibview` brings
the same tags into the window each time. Apple repeats views with a collection view (a grid) or a view-based table
(rows): the item designed once, a copy per record, each copy reaching its parts through its item.

## How it works (`src/CollectionViewExample/Collection View.incl`)

- **`CVTiles`** (Objective-C): the data source and delegate. `numberOfItemsInSection` is the records' count;
  `itemForRepresentedObjectAtIndexPath` asks `makeItemWithIdentifier:forIndexPath:` for a copy of the registered XIB and
  sets its `representedObject` to the record; `sizeForItemAtIndexPath` shares the width among the columns;
  `didSelectItemsAtIndexPaths` and a double-click gesture call the FB functions given (`@fn`, called through a C cast as
  LogicBank's rules are).
- **`CVTilesLayout`**: a flow layout laid out again on every width change (`shouldInvalidateLayoutForBoundsChange`).
- **`CVTileItem`**: the item class the XIB names; `setSelected:` draws the ring in the accent colour.
- Each grid is found by the view it lives in (a dictionary keyed by the view), so a window can have several.
- **FB:** `CVTilesMake( viewTag, nibName, tileHeight, columns )`, `CVTilesSetItems( viewTag, records )`,
  `CVTilesSetActions( viewTag, @fn Picked, @fn Opened )`, `CVTilesSetColumns`, `CVTilesSelected`, `CVTilesSelect`.
- **The records** (`Sample Records.json`, read by `Sample Records.incl`): a JSON array of objects. JSON holds text, so a
  picture is `"image"` (a PNG or JPEG in base64; author, 2026-11-30: "JSON can hold images as base64 encoded values") or
  `"symbol"` (an SF Symbol's name); the loader turns either into the `icon` the tile binds to.
- **The tile** (`TileItem.xib`): an `NSCollectionViewItem` (`CVTileItem`) whose view is a custom box; each field bound
  to `representedObject.<key>` (icon, name, detail, created, author). The records are dictionaries with those keys.

## Decisions

- Bindings, not tags, inside the tile: a field is a binding and a key, with no FB code per field.
- The registered-nib data source (current API), not the content array with an item prototype (the older one).
- FB's `Tlbx CollectionView.incl` (2019) is left as is: it has no data source to call into.

## Next

- Verify on a Mac (H-09); then the site's page and item 4 of the FB list post.
- App Builder's Welcome page on it (`ProjectTileView.xib` becomes a collection view item), then the generated apps'
  `Record Tiles.incl`.
