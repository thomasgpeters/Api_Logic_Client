# Responsive Window - an FB window, laid out in a XIB, that follows its size

A small FutureBasic example: one window - a white tile titled Customer, with an address, contact information, and a
Save button under it - laid out in a XIB. Make the window wider, narrower, taller, shorter: the tile fills the
window, the fields widen and narrow with it, State and Postcode keep their size at the right of the City row, and the
button stays at the bottom right. There is no frame arithmetic in the code - not one `CGRectMake`. Free (MIT), from Imagery Business
Systems, LLC.

Three files:

| File | What it is |
|---|---|
| `Responsive Window.fb` | the program: about 50 lines; it loads the window and answers the button |
| `Window.xib` | the window: every view in it, nested, each with its autoresizing mask |
| `README.md` | this page |

## Run it

Open `Responsive Window.fb` in FutureBasic and run it (a single-file build, no project: FB finds `Window.xib` beside
it, as in its own *Tabless TabView* example). Resize the window. Click Save (or press Return): a dialog says which
button you clicked and its tag. Open `Window.xib` in Xcode to see the hierarchy and the masks (below: *See it in Xcode*).

## Why a XIB

Most FB code builds its windows by hand: `window`, then `textlabel`, `textfield` and `button` with a `CGRectMake` for
each, and the arithmetic again when the window is resized - or a window that never resizes. A XIB does that work:

- **Cocoa places everything when the window changes size.** Each view has an autoresizing mask: which of its margins
  may stretch, and whether it may grow. Set it once in the XIB; there is nothing to recompute.
- **The layout is visible.** You see the window in Xcode as the user will, and move a field with the mouse, not by
  editing numbers.
- **The code shrinks to what the app does.** `nibwindow _window, @"Window"` loads it; your controls keep the tags you
  gave them in the XIB, and `on dialog` gets their clicks as before.
- **Light and dark mode for free**: the XIB uses the system's colours, the tile's included.

## The hierarchy

**See it in Xcode.** Open `Window.xib` in Xcode (double-click it, or File > Open). The hierarchy is in the **Document
Outline**, the column at the left of the canvas: if it is hidden, choose **Editor > Show Document Outline**, or click
the small sidebar button at the bottom-left corner of the canvas. Open the disclosure triangles: *Responsive Window* >
*Content View* > *White Tile* > *Address Group* > *Street Field* and the rest - every view is named. Select one in the
outline, then open the **Size inspector** (View > Inspectors > Size, or the ruler icon in the right-hand panel): its
*Autoresizing* box shows the mask - the struts on the outside are the margins, the arrows inside the sizes; a solid
red line is on (a fixed margin, a size that grows), a dashed one off. The small animation beside it shows how the view moves as the window grows.


Views are nested, each inside the one that holds it. When the window grows, a group grows, and the fields in it follow
by their own masks:

```
Window (content view)
|-- "Customer"                                 the tile's title: above it, outside it, a little larger; top left
|-- White tile (a box)                         fills the window between its title and the button
|   |-- Address (a plain group view)           keeps to the top, scales with the width
|   |   |-- "Address"                          a read-only label: the group's heading
|   |   |-- Street:    [field              ]   the label stays left, the field scales
|   |   |-- City:      [field    ] State: [NY] Postcode: [     ]
|   |   |                                      City scales; State and Postcode keep their size, pinned right
|   |   `-- Country:   [field              ]
|   `-- Contact Information (a group view)     the same, under the Address
|       |-- "Contact Information"              a read-only label
|       |-- Phone:     [field              ]
|       `-- Email:     [field              ]
`-- Save (button)                              outside the tile: keeps to the bottom, floats right
```

The tile is a box (custom style, `controlBackgroundColor`: white in light mode, dark grey in dark mode, no code). The
groups are plain views - nothing drawn - that hold their heading and fields together, so a whole section moves as one.
The tile's title sits above the tile, outside it. The button is **not** in the tile: it belongs to the window, so it
sits on its own, pinned to the bottom right.

## The rules (best practices)

In a mask, *flexibleMinX* is a stretchable left margin, *flexibleMaxX* a stretchable right margin, *flexibleMinY* a
stretchable bottom margin (Cocoa counts y from the bottom), *flexibleMaxY* a stretchable top margin; *widthSizable*
and *heightSizable* let the view itself grow. In Xcode's Size inspector a solid strut is a fixed margin, a solid arrow
inside the box a size that grows.

| What | Mask | So that |
|---|---|---|
| Form fields | widthSizable + flexibleMinY | they **scale** with the window, at the top |
| A field of a fixed size (State, Postcode) | flexibleMinX + flexibleMinY | it keeps its size and **slides right**, pinned to the row's right edge, with its label; the field before it (City) scales |
| A label beside a field | flexibleMaxX + flexibleMinY | it **stays left**, beside its field |
| A heading (read-only label) | flexibleMaxX + flexibleMinY | it stays at the top left of its group |
| A group of fields | widthSizable + flexibleMinY | the whole section scales, at the top |
| The white tile | widthSizable + heightSizable | it **scales both ways and keeps its margins**: 20 pt to the window's sides, room above for its title, room below for the button - all four margins fixed |
| The tile's title | flexibleMaxX + flexibleMinY | it stays at the top left, above the tile |
| The window's buttons | flexibleMinX + flexibleMaxY | they **float right**, at the **bottom** |

And a few that took us longer to learn:

1. **Nest, don't overlap.** Put a view inside the group it belongs to, not on top of it in the window. A view follows
   only its own container.
2. **Keep together what must stay together.** Cocoa shares a container's growth among a view's stretchable margins in
   proportion to their sizes - not half and half - so views placed near each other with flexible margins drift apart.
   Put them in one group and let the group move.
3. **Never make the width and both side margins flexible** at once: the view grows and drifts, and nothing lines up.
4. **The window's own buttons stay outside the tile**, pinned to the bottom right; the tile's title stays outside it too, above it.
5. **Set a minimum window size** (the window's *Minimum Size* in the XIB) so the layout is never squeezed past what it
   was designed for.
6. **Let the code do only what a XIB cannot**: fill lists from data, answer clicks.
7. **Tabs, when you need them, go in the XIB too**: a segmented control over a tabless `NSTabView`, one item per tab;
   switching is one line, `TabViewSelectItemAtIndex( tabViewTag, fn SegmentedControlSelectedSegment( tabsTag ) )`.
   Give the tab view a number in its *Identifier* field: FB uses it as the tag (FB's *Tabless TabView* example).

## Tags

| Tag | View |
|---|---|
| 10-14 | Street, City, State (a popup: two letters), Postcode, Country |
| 15, 16 | Phone, Email |
| 20 | Save (Return) |

## Licence

MIT. Copyright (c) 2026 Imagery Business Systems, LLC. Use it, change it, share it.
