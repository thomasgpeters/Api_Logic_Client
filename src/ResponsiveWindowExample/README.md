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
button you clicked and its tag. Open `Window.xib` in Xcode to see the hierarchy and the masks (below: *See it in Xcode*; to build one yourself: *Set it up in Interface Builder*).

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

## Set it up in Interface Builder

Where each setting is, step by step, to build a window like this one yourself. Xcode's right-hand panel holds the
inspectors; the icons along its top choose one (View > Inspectors lists them, with their keys). Four matter here:
**Identity** (a view's name), **Attributes** (what it shows, its tag), **Size** (its frame and how it grows) and the
**File** inspector (the XIB as a whole).

1. **Autoresizing, not constraints, for each view.** Select a view; in the **Size inspector** set **Layout** to
   **Autoresizing Mask**. Only then is the *Autoresizing* box below it used at run time. (A XIB that has *Use Auto
   Layout* ticked - File inspector, *Interface Builder Document* - still takes autoresizing masks view by view this
   way; in the file it is the pair `fixedFrame="YES"` and `translatesAutoresizingMaskIntoConstraints="NO"`. Without
   *Autoresizing Mask* the view keeps the size it was drawn at.)
   *Screenshot 1: the Size inspector of the White Tile - Layout: Autoresizing Mask, all four struts and both arrows on.*
2. **The mask.** In the same inspector's **Autoresizing** box, click the struts and arrows on or off (solid red: on).
   The struts outside the inner square are the margins: a solid strut keeps that margin fixed, a dashed one lets it
   stretch. The two arrows inside are the width and the height: solid lets the view grow. The **Example** animation
   beside it plays the result. The table under *The rules* below gives the setting for each kind of view.
   *Screenshot 2: the City field - left, top and right struts on, the width arrow on.*
   *Screenshot 3: the Postcode field - top and right struts on, the left strut and the width arrow off.*
   *Screenshot 4: the Save button - right and bottom struts on, nothing else.*
3. **Group, don't stack.** Select the views of one section (the Address heading and its fields), then **Editor >
   Embed In > Custom View**. They move into a new plain view, and keep their places. For the tile: **Editor > Embed
   In > Box**.
4. **The tile.** Select the box; in the **Attributes inspector**, *Box*: **Box Type** Custom, **Title Position** None,
   **Border Width** 0, **Corner Radius** 10, **Fill Color** *Control Background Color* (System) - white in light mode,
   dark grey in dark mode, with no code.
   *Screenshot 5: the box's Attributes inspector.*
5. **Names in the outline.** Select a view in the **Document Outline** (Editor > Show Document Outline) and click its
   name once more, or press Return, and type the name - or set **Label** in the **Identity inspector**, *Document*
   section. Names are for people only: the code never sees them.
   *Screenshot 6: the Document Outline with the groups open.*
6. **Tags for the code.** In the **Attributes inspector**, the **Tag** field (in the *Control* or *View* section):
   Street 10, City 11, State 12, Postcode 13, Country 14, Phone 15, Email 16, Save 20. FB finds each view by it.
7. **A heading is a label.** Drag a *Label* from the Library (View > Show Library, or the **+** button at the top of
   the window); in the Attributes inspector it is not editable and not selectable. Set its **Font** to *System Bold*.
8. **The popup's items.** Select the State popup, open it in the outline (*State Popup* > *Menu*), and add or rename
   its *Menu Item*s; or set them in code, as the Studio does for lists that change.
9. **The Return key.** Select Save; in the Attributes inspector, **Key Equivalent**: click the field and press Return.
10. **The window's smallest size.** Select the window; in the **Size inspector** tick **Minimum Content Size** and
    enter 560 x 450, so the layout is never squeezed past what it was drawn for.
    *Screenshot 7: the window's Size inspector.*
11. **Try it without running.** Drag the window's bottom-right corner on the canvas: Interface Builder moves the views
    by their masks, as the app will.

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
