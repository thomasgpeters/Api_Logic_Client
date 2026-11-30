# Collection View for FutureBasic

Tiles the way Apple repeats views: a grid of tiles in an `NSCollectionView`, the tile designed **once** in a XIB, a copy
made for each record. Free (MIT), from Imagery Business Systems, LLC.

## Why

A view that repeats - a tile per project, a card per customer - should not be loaded once per copy with `nibview`. Every
copy brings the same tags into the window, and FB finds controls by tag, so the copies clash. We learned that building
App Builder's Welcome page.

Apple's answer is the collection view:

- you register the tile's XIB once;
- the collection view asks its **data source** for a copy per record (made new, or reused while scrolling), lays the
  copies out in a grid, and keeps the selection;
- each copy **fills itself**: in the XIB every field is bound to its record (`representedObject.name`), so there is no
  tag inside a tile and no code per field.

FB's `Tlbx CollectionView.incl` wraps the collection view (`CollectionViewRegisterNibForItem`,
`CollectionViewMakeItem`, the flow and grid layouts) but not its data source, and there is no example for it. This module
is that missing piece: a small Objective-C data source, called from FB.

## Using it

Add `Collection View.incl` to your project (after your globals, before the code that calls it) and your tile's XIB to its
resources. Then, in FB:

```
fn CVTilesMake( _myView, @"TileItem", 116, 3 )             // the grid inside one of your views: the tile's XIB,
                                                           // the tiles' height, three across
fn CVTilesSetItems( _myView, records )                     // an array of dictionaries: one tile each
fn CVTilesSetActions( _myView, @fn TilePicked, @fn TileOpened )   // a click and a double-click

void local fn TilePicked( tileIndex as long )              // define these before the call above
  // records' item tileIndex was clicked
end fn
```

The records can come from anywhere that gives dictionaries. In the example they are a JSON file: an array of objects,
read with `NSJSONSerialization`. JSON holds text, so a picture travels as base64 (`"image": "iVBORw0KGgo..."`, decoded
with `DataWithBase64EncodedString`), or as the name of an SF Symbol (`"symbol": "airplane"`).

Also: `fn CVTilesSetColumns( _myView, 4 )`, `fn CVTilesSelected( _myView )` (-1 when none),
`fn CVTilesSelect( _myView, 2 )`. The tiles' width follows the window: the columns stay.

### The tile's XIB

One `NSCollectionViewItem`, class `CVTileItem` (it draws the ring when the tile is picked), whose `view` is the tile.
Each field is bound to the record:

```xml
<textField ...>
    <connections>
        <binding destination="ti-item" name="value" keyPath="representedObject.name" id="ti-b-name"/>
    </connections>
</textField>
```

In Interface Builder: select the field, Bindings inspector, Value: Bind to *Collection View Item*, Model Key Path
`representedObject.name`. A new field is a new binding and a new key in your records - no FB code changes.

`TileItem.xib` is the example: an icon, the name, two lines of detail, a date and an author.

## The example

`CollectionViewExample.fbeproj`: thirteen made-up projects as tiles, read from `Sample Records.json`. Click one (the status line says which), double-click
one (opened), switch between two, three and four across, make the window wider and narrower. Light and dark mode follow
the system's colours.

| File | What |
|---|---|
| `Collection View.incl` | the module: the data source, the layout, the tile's ring (Objective-C), and the FB functions |
| `TileItem.xib` | the tile: an `NSCollectionViewItem` with its fields bound to `representedObject` |
| `Sample Records.json` | the records: an array of objects (`name`, `detail`, `created`, `author`, and `image` - a PNG in base64 - or `symbol`, an SF Symbol) |
| `Sample Records.incl` | reads the JSON (`NSJSONSerialization`) and gives each record its picture, the `icon` the tile binds to |
| `Tile Actions.incl` | what a click and a double-click do |
| `Windows.incl`, `Menus.incl`, `EventHandlers.incl` | the window, the menus, the events |
| `About Imagery.incl` | the About Imagery Business Systems window, as in our other free modules |

Built with FutureBasic 7 on macOS 15; the collection view needs macOS 10.11 or later.

## On the FutureBasic list

> **Repeating views in FB, the way Apple does them**
>
> If you have ever loaded the same XIB once per card with `nibview` and then found your tags clashing: Apple's answer is
> `NSCollectionView`. You design one tile in a XIB, bind its fields to `representedObject`, and the collection view makes
> a copy for each record, lays them out and keeps the selection. FB's toolbox wraps the collection view but not its data
> source, so here is a small module that adds it: four FB calls (`CVTilesMake`, `CVTilesSetItems`, `CVTilesSetActions`,
> `CVTilesSetColumns`) and an example: thirteen tiles read from a JSON file, pictures included as base64. MIT, free: [link]. Questions and improvements welcome.

MIT License. Copyright (c) 2026 Imagery Business Systems, LLC. See `LICENSE`.
