# Responsive Window - an FB window, laid out in a XIB, that follows its size

A small FutureBasic example of **responsive window design**: one window, laid out in a XIB, that keeps its layout as
the user resizes it. A white tile titled *Customer* holds an address and contact information; a Save button sits under
it at the bottom right. Make the window wider, narrower, taller or shorter:

- the tile fills the window and keeps its margins;
- the fields widen and narrow with it;
- State and Postcode keep their size, pinned to the right of the City row, while City scales;
- Save stays at the bottom right.

There is no frame arithmetic in the code - not one `CGRectMake`. Cocoa does the layout, from what the XIB says.
Free (MIT), from Imagery Business Systems, LLC.

Contents:

1. [The files](#the-files)
2. [Run it](#run-it)
3. [The settings at a glance](#the-settings-at-a-glance) - what to set in the XIB for a responsive window
4. [Why a XIB](#why-a-xib)
5. [How it works](#how-it-works) - the code, the XIB, how FB connects them
6. [The hierarchy](#the-hierarchy) - and where to see it in Xcode
7. [The autoresizing mask](#the-autoresizing-mask) - what each setting means
8. [The rules](#the-rules) - the mask for each kind of view
9. [What Cocoa does when the window grows](#what-cocoa-does-when-the-window-grows) - worked through with numbers
10. [Set it up in Interface Builder](#set-it-up-in-interface-builder) - where each setting is, step by step
11. [Lessons that cost us time](#lessons-that-cost-us-time)
12. [If it does not resize](#if-it-does-not-resize)
13. [Tags](#tags)
14. [Licence](#licence)

## The files

| File | What it is |
|---|---|
| `Responsive Window.fb` | the program, about 50 lines: it loads the window and answers the button |
| `Window.xib` | the window: every view in it, nested, each with its autoresizing mask, its tag and its name |
| `README.md` | this page |

## Run it

1. Put the three files in one folder.
2. Open `Responsive Window.fb` in FutureBasic and run it. It is a single-file build, with no project: FB finds
   `Window.xib` beside it, as in FB's own *Tabless TabView* example.
3. Resize the window, from any edge or corner. It will not go smaller than 560 x 450 points: that is the smallest size
   the layout was drawn for.
4. Click Save, or press Return. A dialog says "You clicked Save" and "Button tag 20". It does nothing else: the
   example is about the layout, not about a working form.
5. Switch macOS between light and dark mode (System Settings > Appearance). The tile, the labels and the fields follow,
   with no code.

## The settings at a glance

The responsive behaviour comes from Cocoa's **autoresizing mask**: no Auto Layout constraints, no code. Each view gets
its mask in Xcode's **Size inspector** (the ruler icon; View > Inspectors > Size), in the **Autoresizing** box, with
**Layout** set to **Autoresizing Mask**.

**Reading the Autoresizing box.** The inner square is the view inside the view that holds it.

- The two **arrows inside the square** are its width and height: on (solid red), the view stretches that way.
- The four **struts outside the square** are its margins to its container: on (solid red), that margin stays fixed;
  off, the margin stretches, so the view floats.

| In the XIB file | In Interface Builder |
|---|---|
| `widthSizable` | horizontal arrow on |
| `heightSizable` | vertical arrow on |
| `flexibleMinX` | left strut off - the view floats right |
| `flexibleMaxX` | right strut off - the view stays left |
| `flexibleMinY` | bottom strut off - the view stays at the top |
| `flexibleMaxY` | top strut off - the view stays at the bottom |

**Every view in this window:**

| View | Arrows | Struts on | Mask in the XIB | Behaviour |
|---|---|---|---|---|
| Content View | both | all four | `widthSizable heightSizable` | fills the window |
| White Tile (box) and its view | both | all four | `widthSizable heightSizable` | grows wide and tall |
| "Customer", "Address", "Contact Information" | none | left, top | `flexibleMaxX flexibleMinY` | stay at the top left |
| Address Group, Contact Information Group | horizontal | left, right, top | `widthSizable flexibleMinY` | widen, stay at the top |
| Street:, City:, Country:, Phone:, Email: | none | left, top | `flexibleMaxX flexibleMinY` | stay beside their fields |
| Street, City, Country, Phone, Email fields | horizontal | left, right, top | `widthSizable flexibleMinY` | widen with the window |
| State:, State popup, Postcode:, Postcode field | none | right, top | `flexibleMinX flexibleMinY` | keep their width, pinned right |
| Save | none | right, bottom | `flexibleMinX flexibleMaxY` | the bottom right corner |

The City row is the trick worth copying: City stretches, while State and Postcode keep their width and ride the right
edge, so all the extra width goes to City.

**Three more settings:**

1. **Nesting**, in the Document Outline (the column left of the canvas). A view resizes against the view that holds
   it, not against the window: each control inside its group, each group inside the tile's view, the tile inside the
   Content View. A control left loose in the Content View follows the window's edges, not its group's.
2. **The window.** Attributes inspector: **Resize** ticked. Size inspector: **Minimum Content Size** (560 x 450 here),
   so the layout is never squeezed until fields overlap.
3. **The margins you draw are the margins you keep.** The mask grows and shrinks margins from the frames in the XIB,
   so draw the window at about the size it opens at, with margins you would accept at the minimum.

**Two rules that save time:**

- **A button never gets the horizontal arrow.** It floats (left strut off) and keeps its size.
- **Views that must stay together share one container.** With several flexible margins, Cocoa splits the change in
  proportion to their sizes, so loose neighbours drift apart. A group keeps them together.

The sections below explain each setting, work through a resize with numbers, and show where each setting is in
Interface Builder, step by step.

## Why a XIB

Most FB code builds its windows by hand: `window`, then `textlabel`, `textfield` and `button`, each with a
`CGRectMake`; and when the window is resized, the arithmetic again for every control - or a window that cannot be
resized at all. A XIB does that work for you:

- **Cocoa places everything when the window changes size.** Each view carries an autoresizing mask: which of its
  margins may stretch, and whether it may grow. You set it once, in the XIB; there is nothing to recompute in code.
- **The layout is visible.** You see the window in Xcode as the user will, and move a field with the mouse instead of
  editing numbers.
- **The code shrinks to what the app does.** `nibwindow _window, @"Window"` loads the window; the controls keep the
  tags you gave them in the XIB; `on dialog` gets their clicks as before.
- **Light and dark mode for free.** The XIB uses the system's named colours (*Control Background Color*, *Label
  Color*), which change with the appearance.

## How it works

### The code

`Responsive Window.fb` has four parts:

```
_window = 1
begin enum 10                      // the tags set in Window.xib
_streetField  _cityField  _statePopup  _postcodeField  _countryField  _phoneField  _emailField
end enum
_saveButton = 20

void local fn ButtonClicked( tag as long )        // the button says which one it is
CFStringRef title = fn ButtonTitle( tag )
alert 1, NSAlertStyleInformational, fn StringWithFormat( @"You clicked %@", title ), fn StringWithFormat( @"Button tag %ld. It does nothing else.", tag ), @[@"OK"], NO
end fn

void local fn DoDialog( ev as long, tag as long, wnd as long )
if ( ev == _btnClick && wnd == _window && tag == _saveButton ) then fn ButtonClicked( tag )
end fn

void local fn DoAppEvent( ev as long )                // quit when the window closes
if ( ev == _appShouldTerminateAfterLastWindowClosed ) then AppEventSetBool( YES )
end fn

nibwindow _window, @"Window"                         // the whole window, from Window.xib
on dialog fn DoDialog
on appevent fn DoAppEvent
HandleEvents
```

1. **The tags.** Each control has a number in the XIB (its *Tag*). The constants give those numbers names, so the code
   reads `_saveButton`, not `20`. FB finds a control by its tag, just as it does for one made with `button` or
   `textfield`.
2. **`nibwindow _window, @"Window"`** loads `Window.xib` and shows the window, as window number 1 (`_window`). Every
   view in the XIB comes with it, already placed, already masked.
3. **`on dialog`** gets the click: FB sends `_btnClick` with the control's tag and the window's number.
4. **`HandleEvents`** runs the app. From then on, resizing is Cocoa's business: the code never hears about it.

There is no resize handler. That is the point of the example.

### The XIB

`Window.xib` is an XML file that Xcode's Interface Builder edits. It holds:

- the **window**: its title, its size (640 x 450), its smallest size (560 x 450), and the fact that it can be resized;
- the **views**, nested: each view's *frame* (its place and size inside the view that holds it), its **autoresizing
  mask**, its tag, and its name (the *Label* Xcode shows in the outline);
- the **cells**: the text, fonts and named colours of each control; the State popup's items (the US states, DC, and
  the Canadian provinces and territories, two letters each); Save's Return key.

Cocoa counts y from the **bottom** of the view that holds it: in the XIB, a view at y = 410 is near the top of a
450-point window.

### Who does the layout

When the window changes size, Cocoa resizes its content view. Each view then adjusts every view inside it by those
views' masks, then those adjust theirs, down the tree. A view only ever follows the view that holds it - which is why
the nesting matters as much as the masks.

## The hierarchy

```
Window (content view)
|-- "Customer"                                 the tile's title: above it, outside it, a little larger; top left
|-- White Tile (a box)                         fills the window between its title and the button
|   |-- Address Group (a plain view)           keeps to the top, scales with the width
|   |   |-- "Address"                          a read-only label: the group's heading
|   |   |-- Street:    [field              ]   the label stays left, the field scales
|   |   |-- City:      [field    ] State: [NY] Postcode: [     ]
|   |   |                                      City scales; State and Postcode keep their size, pinned right
|   |   `-- Country:   [field              ]
|   `-- Contact Information Group (a plain view)   the same, under the Address
|       |-- "Contact Information"              a read-only label
|       |-- Phone:     [field              ]
|       `-- Email:     [field              ]
`-- Save Button                                outside the tile: keeps to the bottom, floats right
```

- **The tile** is a box: *Custom* type, no title, no border, corner radius 10, filled with *Control Background
  Color* - white in light mode, dark grey in dark mode.
- **The groups** are plain views (*Custom View*): they draw nothing. They hold a heading and its fields together, so a
  whole section moves as one.
- **The tile's title**, *Customer*, is a label in the window, above the tile - not inside it. It is bold, 17 points:
  a little larger than the headings (bold, 13).
- **Save** belongs to the window, not to the tile. It sits on its own, pinned to the bottom right.

**See it in Xcode.** Open `Window.xib` in Xcode (double-click it, or File > Open). The hierarchy is in the
**Document Outline**, the column at the left of the canvas. If it is hidden, choose **Editor > Show Document
Outline**, or click the small sidebar button at the bottom-left corner of the canvas. Open the disclosure triangles:
*Responsive Window* > *Content View* > *White Tile* > *Address Group* > *Street Field*, and the rest. Every view that
is not a plain label has a name; a label shows its text. Select a view in the outline and its place in the canvas is
selected too.

## The autoresizing mask

Every view has six switches. Four are its margins to the view that holds it, two are its own size:

| In the XIB | In Xcode's Size inspector | On means |
|---|---|---|
| `flexibleMinX` | the left strut, **off** | the left margin stretches: the view moves right as its container grows |
| `flexibleMaxX` | the right strut, **off** | the right margin stretches: the view keeps to the left |
| `flexibleMinY` | the bottom strut, **off** | the bottom margin stretches: the view keeps to the **top** |
| `flexibleMaxY` | the top strut, **off** | the top margin stretches: the view keeps to the **bottom** |
| `widthSizable` | the horizontal arrow, **on** | the view's width grows and shrinks |
| `heightSizable` | the vertical arrow, **on** | the view's height grows and shrinks |

Xcode draws it the other way round from the XML. In the Size inspector's *Autoresizing* box, a **solid** strut is a
margin that stays **fixed**; a dashed strut is one that stretches. A solid arrow is a size that grows. So "keep to the
top and scale with the width" is, in Xcode: left, top and right struts solid, bottom strut dashed, horizontal arrow
solid.

Of the three in each direction - left margin, width, right margin - at most two should be flexible, usually one.
Whatever is flexible takes up the change; whatever is fixed stays put.

## The rules

| What | Mask (in the XIB) | In Xcode: solid | So that |
|---|---|---|---|
| A form field | widthSizable + flexibleMinY | left, top, right struts; horizontal arrow | it **scales** with the window, at the top |
| A field of a fixed size (State, Postcode) | flexibleMinX + flexibleMinY | top, right struts | it keeps its size and **slides right**, pinned to the row's right edge, with its label; the field before it (City) scales |
| A label beside a field | flexibleMaxX + flexibleMinY | left, top struts | it **stays left**, beside its field |
| A heading (read-only label) | flexibleMaxX + flexibleMinY | left, top struts | it stays at the top left of its group |
| A group of fields | widthSizable + flexibleMinY | left, top, right struts; horizontal arrow | the whole section scales, at the top |
| The white tile | widthSizable + heightSizable | all four struts; both arrows | it **scales both ways and keeps its margins**: 20 points to the window's sides, room above for its title, room below for the button |
| The tile's title | flexibleMaxX + flexibleMinY | left, top struts | it stays at the top left, above the tile |
| The window's buttons | flexibleMinX + flexibleMaxY | right, bottom struts | they **float right**, at the **bottom** |

The City row shows the two kinds of field side by side. City is widthSizable: its right edge follows the row. State,
its label, Postcode and its label are flexibleMinX: their left margin takes the change, so they slide right as one and
keep their sizes. A two-letter popup and a postcode never need more room, and City always gets what is left.

## What Cocoa does when the window grows

Take the window from 640 x 450 to 1100 x 800 - wider by 460, taller by 350.

1. **The tile** (all margins fixed, both sizes flexible) takes the whole change: 600 x 340 becomes 1060 x 690. Its
   margins stay 20 left, 20 right, 62 below (room for Save), 48 above (room for *Customer*).
2. **The Address group** (widthSizable + flexibleMinY) gets the tile's change: wider by 460, and its bottom margin
   takes the 350, so it stays 16 points from the tile's top.
3. **Street** (widthSizable) grows from 478 to 938 points wide. Its label (flexibleMaxX) stays where it was.
4. **The City row**: City grows from 180 to 640. State, Postcode and their labels each move right by 460 and keep
   their sizes. Postcode's right edge stays at the group's right edge.
5. **The Contact Information group** does the same as the Address group: it keeps 24 points under it, since both
   keep to the top by the same rule.
6. **Save** (flexibleMinX + flexibleMaxY) moves right by 460 and stays 16 points from the bottom: its top margin takes
   the 350.
7. **The tile's title** (flexibleMaxX + flexibleMinY) stays at the top left.

Back down to 560 x 450 (the smallest size), everything takes the change the other way: City is 100 points wide, the
others in proportion, and nothing overlaps. We checked all three sizes with a simulation of Cocoa's rules.

## Set it up in Interface Builder

Where each setting is, step by step, to build a window like this one yourself. Xcode's right-hand panel holds the
**inspectors**; the icons along its top choose one (View > Inspectors lists them, with their keyboard shortcuts). Four
matter here:

| Inspector | Icon | What it holds here |
|---|---|---|
| **File** | a page | the XIB as a whole (*Use Auto Layout*) |
| **Identity** | an ID card | a view's name in the outline (*Document* > *Label*) |
| **Attributes** | a slider | what a view shows: title, font, colours, tag, key equivalent, popup items |
| **Size** | a ruler | a view's frame, *Layout*, and the *Autoresizing* box |

1. **Autoresizing, not constraints, for each view.** Select a view; in the **Size inspector** set **Layout** to
   **Autoresizing Mask**. Only then is the *Autoresizing* box below it used at run time. A XIB with *Use Auto Layout*
   ticked (File inspector, *Interface Builder Document*) still takes autoresizing masks view by view this way. In the
   file it is the pair `fixedFrame="YES"` and `translatesAutoresizingMaskIntoConstraints="NO"`. Without *Autoresizing
   Mask* the view keeps the size it was drawn at.
   *Screenshot 1: the Size inspector of the White Tile - Layout: Autoresizing Mask, all four struts and both arrows on.*
2. **The mask.** In the same inspector's **Autoresizing** box, click the struts and arrows on or off (solid red: on).
   The struts outside the inner square are the margins; the arrows inside it are the width and the height. The
   **Example** animation beside it plays the result. The table in *The rules* gives the setting for each kind of view.
   *Screenshot 2: the City field - left, top and right struts on, the width arrow on.*
   *Screenshot 3: the Postcode field - top and right struts on, the left strut and the width arrow off.*
   *Screenshot 4: the Save button - right and bottom struts on, nothing else.*
3. **Group, don't stack.** Select the views of one section (the Address heading and its fields), then **Editor >
   Embed In > Custom View**. They move into a new plain view and keep their places. For the tile: **Editor > Embed
   In > Box**. Then set the new view's own mask (step 2).
4. **The tile.** Select the box; in the **Attributes inspector**, *Box* section: **Box Type** *Custom*, **Title
   Position** *None*, **Border Width** 0, **Corner Radius** 10, **Fill Color** *Control Background Color* (in the
   *System* list).
   *Screenshot 5: the box's Attributes inspector.*
5. **Names in the outline.** Select a view in the **Document Outline**, click its name once more (or press Return),
   and type the name; or set **Label** in the **Identity inspector**, *Document* section. Names are for people only:
   the code never sees them.
   *Screenshot 6: the Document Outline with the groups open.*
6. **Tags for the code.** In the **Attributes inspector**, the **Tag** field (in the *Control* or *View* section):
   Street 10, City 11, State 12, Postcode 13, Country 14, Phone 15, Email 16, Save 20. FB finds each view by it.
7. **A heading is a label.** Drag a *Label* from the Library (View > Show Library, or the **+** button at the top of
   the Xcode window). In the Attributes inspector it is neither editable nor selectable; set its **Font** to
   *System Bold*.
8. **The popup's items.** Select the State popup, open it in the outline (*State Popup* > *Menu*), and add or rename
   its *Menu Item*s. Lists that change with data are better filled in code.
9. **The Return key.** Select Save; in the Attributes inspector, **Key Equivalent**: click the field and press Return.
10. **The window's smallest size.** Select the window; in the **Size inspector** tick **Minimum Content Size** and
    enter 560 x 450, so the layout is never squeezed past what it was drawn for.
    *Screenshot 7: the window's Size inspector.*
11. **Try it without running.** Drag the window's bottom-right corner on the canvas: Interface Builder moves the views
    by their masks, as the app will.

Labels can differ a little between Xcode versions; the inspectors and their order do not.

## Lessons that cost us time

1. **Nest, don't overlap.** Put a view inside the group it belongs to, not on top of it in the window. A view follows
   only its own container; one that merely sits over a group does not move with it.
2. **Keep together what must stay together.** Cocoa shares a container's growth among a view's flexible margins in
   proportion to their sizes - not half and half. Views placed near each other with flexible margins drift apart as
   the window grows. Put them in one group and let the group move.
3. **Never make the width and both side margins flexible at once**: the view grows and drifts, and nothing lines up.
4. **The window's own buttons stay outside the tile**, pinned to the bottom right; the tile's title stays outside it
   too, above it.
5. **Set a minimum window size** so the layout is never squeezed past what it was drawn for.
6. **Set Layout to Autoresizing Mask on every view** (Interface Builder, step 1). A view without it ignores its mask,
   and so does everything inside it: the window grows and the tile does not.
7. **Let the code do only what a XIB cannot**: fill lists from data, answer clicks.
8. **Tabs, when you need them, go in the XIB too**: a segmented control over a tabless `NSTabView`, one item per tab;
   switching is one line, `TabViewSelectItemAtIndex( tabViewTag, fn SegmentedControlSelectedSegment( tabsTag ) )`.
   Give the tab view a number in its *Identifier* field: FB uses it as the tag (FB's *Tabless TabView* example).
9. **Views you make in code after the window is loaded get no help from the XIB.** Their frames are taken as the
   window is now; give each a mask yourself, or better, put it in the XIB.

## If it does not resize

| What you see | Look at |
|---|---|
| The window cannot be resized at all | the window's Attributes inspector: *Resize* ticked (`resizable="YES"` in the style mask) |
| The window grows but the tile does not | the tile's Size inspector: *Layout* is *Autoresizing Mask*, both arrows on |
| The tile grows but the fields do not | each group's mask: the horizontal arrow on; each field's: the horizontal arrow on |
| A field grows past the tile's edge | it is not inside the group: drag it into the group in the outline |
| State and Postcode drift apart | their masks are not the same: all four flexibleMinX, none widthSizable |
| Save moves up, not right | its mask: right and bottom struts solid, top and left dashed |
| `nibwindow` shows nothing | `Window.xib` is not beside the `.fb`, or its name differs (`@"Window"`, no extension) |

## Tags

| Tag | View |
|---|---|
| 10 | Street |
| 11 | City |
| 12 | State (a popup: two letters) |
| 13 | Postcode |
| 14 | Country |
| 15 | Phone |
| 16 | Email |
| 20 | Save (Return) |

## Licence

MIT. Copyright (c) 2026 Imagery Business Systems, LLC. Use it, change it, share it.
