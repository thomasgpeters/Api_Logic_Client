# Page Designer Design: pages built from entities, linked by their relationships

Author, 2026-11-27: "we want to be able to create a page and drop an entity on that page that will ask us: do we want a
list or a scalar ... if there is another object already on the page then use the relationship to link the two, so that
it's similar to an invoice app for example: multiple object types on one page."

Today App Builder generates one page per entity: its List above its Form. The page designer lets the developer
compose pages from several entities, the way a real application is laid out: an Order with its customer and its lines
on one page, an Employee with the orders they took.

**Professional edition only** (author, 2026-11-27). The Lite edition keeps one page per entity (List with detail);
it ignores a project's `Pages.json`. In the Studio the Pages view is behind `LicenceGate`, as API Logic Server
projects are.

Status: phase 1 built (`tools/pages_reference.py`: the `Pages.json` format, the links, a page resolved). Phase 2
started (author, 2026-11-28: "let's start implementing", the page designer chosen): its model is ported to FB
(`src/AppBuilder/Pages Model.incl`), and the Pages view is built (`Page Designer.incl`, Project > Pages, command-3),
not yet on a Mac. The author accepted the proposals below (2026-11-27): the names Detail, List, List with detail; the
toolbar on the part with the focus; the same entity twice on a page later; the Web Toolkit to share `Pages.json` later.

## Words

- **Page**: a navigation-bar item of the generated app. It has a title, an icon and its parts, top to bottom.
- **Part**: one entity on a page, shown one of four ways:
  - **Detail** (the author's "scalar"): one record in a Form, with the navigator or without;
  - **List**: many records in a grid (with the tiles switch, as now);
  - **Tiles**: the same records as cards (2026-12-05);
  - **List with detail**: a List and, below it, the Form of the row chosen (today's page, as one part).
- **Association**: a named, directed link between two parts of a page, or from a part to another page, riding on a
  relationship of the model, with its cardinality (below). A part's *follows* and a page's *links* are associations.
- **Driver**: the part whose current record the others follow. The record navigator moves the driver.

## The designer (Studio for FB)

*The first design (2026-11-27); the Studio now follows "The canvas of pages" (2026-12-06), below.*

A new view, **Pages**, beside Entity Definitions (toolbar and Project menu):

```
┌ Pages ─────────┐ ┌ Entities ──┐ ┌ Order Entry ─────────────────────────────────────────┐
│ Customers      │ │ Category   │ │ ┌ Order ─ Detail ─ driver ───────────────────────┐  │
│ Order Entry  ◀ │ │ Customer   │ │ │ the navigator moves it                         │  │
│ Products       │ │ Employee   │ │ └────────────────────────────────────────────────┘  │
│                │ │ Order      │ │ ┌ Customer ─ Detail ─ the Order's Customer ───────┐  │
│ [+] [-]        │ │ OrderDetail│ │ └────────────────────────────────────────────────┘  │
└────────────────┘ │ Product    │ │ ┌ OrderDetail ─ List ─ the Order's lines ─────────┐  │
                   └────────────┘ │ └────────────────────────────────────────────────┘  │
                                  └──────────────────────────────────────────────────────┘
```

- **Pages** list: add, remove, rename, reorder (drag); each page's icon (the SF Symbol picker the entities use).
- **Entities** palette: the model's entities; drag one onto the page.
- **The page**: its parts, top to bottom, drag to reorder; each part a card with its entity, its display
  (Detail / List / List with detail) and its link, all changeable after the drop.
- **On drop**, a small sheet asks the display: *List*, *Detail* or *List with detail*; and, when the page already has
  parts, the link it proposes (below), which the developer can change or set to *Not linked*.
- Saved in the project as `Pages.json`; the model diagram is unaffected.
- With no `Pages.json`, App Builder proposes today's pages: one per entity, List with detail. *Start from the
  model's pages* fills the designer with them, to edit.

## Adding a page and its entities (author, 2026-12-05)

"The user clicks add page and then the first dialogue that comes up is select primary entity ... the user should be
presented with the list of properties or the attributes for the entity to add to the page ... they also specify the
type of view ... is it navigable ... they can click add entity to page."

One sheet, **Add Entity to Page**, does every addition:

```
┌ Add an Entity to "Order Entry" ─────────────────────────────────────────┐
│ Page title   [ Order Entry            ]        (New Page only)          │
│ Entity       [ Orders               ▾ ]        (the primary entity first)│
│ Shown as     [ Detail ▾ ]  Detail · List · Tiles · List with detail      │
│ [x] Navigation: first, previous, next, last    (Detail only)            │
│ Association  [ Customers to Orders (1 : n) ▾ ]  (not on the first part)  │
│ Attributes   [x] OrderID   (key: always on the page, read-only)          │
│              [x] CustomerID                                              │
│              [ ] ShipVia          ...            [All] [None]            │
│                                         [Cancel]  [Add Entity to Page]   │
└──────────────────────────────────────────────────────────────────────────┘
```

- **New Page** opens it with a page title and the entity to choose: the **primary entity**, which becomes the page's
  first part (the driver). Cancel, and no page is made. The title starts as the entity's name.
- **Add Entity…** (a button over the page's parts, and on the page's right-click menu), a drop from the palette or a
  double-click in it open it for the next part: the entity (already chosen on a drop), how it shows, its attributes,
  and the part it **follows**, defaulted to the relationship the model proposes (`PagesProposedLinks`); *Not linked*
  is offered too.
- **Shown as:** *Detail* (one record, the author's "scalar"), *List* (a grid of records), *Tiles* (the records as
  cards, Record Tiles.incl: the author's "grid"), *List with detail* (a List and the Form of its row).
- **Navigation** (Detail only): the record navigator - first, previous, next, last - over the records the part has
  (the driver: the entity's; a follower: those of the part it follows). On by default for the first part, off after.
- **Attributes:** every attribute of the entity, in the model's order, checked unless the designer hid it in Entity
  Definitions; the key's are checked and cannot be unchecked (shown read-only when the database makes them). Only
  the checked ones get controls in the part's XIB and columns in its List; an unchecked one keeps its tag's place.
- **Double-click a part** to open the same sheet on it (its entity fixed) and change any of it.
- The generated app (Professional, with pages) lists **the pages** in its navigation bar, not the entities as the Lite
  edition does (phase 4). The app still carries the **whole model** (every entity in `Model.json`, every binding, the
  data layer), because a page's parts, its links and the rules reach entities that are not on any page; but the
  user sees and opens **only the pages**: an entity with no page has no navigation-bar item and no screen of its own
  (author, 2026-12-06: "although Professional generated apps have the entire model, the users only see the pages in
  their left hand navigation, not like the lite edition"). The pages' order in the bar is the Pages list's; a page
  opened from another (not a start page) is in the bar too only when the designer marks it so (`"inNavigation": true`,
  Page Details' *Also in the app's navigation bar*; decided 2026-12-10: start pages only by default). The page is
  reached by an **Open <Page>** button on the card of the part it is opened from (the row chosen gives the record),
  and a **Back** button returns, on the record left (built 2026-12-10, `app_links` / `open_link` / `trail_back` in
  `tools/pages_reference.py`). A Professional project with no pages yet keeps the Lite navigation (one item per
  entity), so a new project still runs before it is designed.

In `Pages.json` a part gains `"attributes"` (the checked names, in the model's order; absent: all, as before) and
`"navigator"` (true or false; Detail only); `"display"` gains `"tiles"`. The check reports an attribute the entity
does not have and a key left out.

## The canvas of pages (author, 2026-12-06)

The author, on the first build of the canvas: "the page designer is not right. let's get it right." Nine points,
which replace the palette, the parts table and the This Page / All Pages switch described below:

1. In the Pages view, the list on the left is **the pages**.
2. The rest of the work area is **the canvas**, and the cards on it are the pages. The page picked in the list is
   picked (outlined) on the canvas, and the other way round: they are the same pages in `Pages.json`.
3. **Right-click** (control-click) on the canvas gives a menu with **Add Page...**.
4. Adding a page adds it to the canvas and to the list.
5. A page needs a **primary entity**: the sheet comes up and the developer chooses it.
6. In the same sheet: how it shows (Detail / List / Tiles / List with detail), its attributes, and **Opened from**
   (the link from another page).
7. In the generated app, a **start page** (opened from no other page) gives its driver the search, the filter and the
   navigator; a page **opened from** another is reached by the page transition from that page, its driver on the
   record it was opened for. (Phase 4; the rule is `page_role` in `tools/pages_reference.py`.)
8. The next entity added to a page asks how it is related, defaulted to the model's relationship (the part's
   Follows); the next pages of the flow are linked through the model's relationships too (Add Next Page...).
9. **The canvas is where pages are built**: every page and relationship setting is reached from it.

```
┌ Pages ───────────┐ ┌──────────────────────────────────────────────────────────────────────────────┐
│ Customer Orders ◀│ │ ┏━ Customer Orders ━━━━━━━━━━━━┓  Open Order  1 : n  ┌─ Order ───────────────────┐ │
│ Order            │ │ ┃ Start page: search, filter,  ┃ ─ ─ ─ ─ ─ ─ ─ ─ ─ ▶ │ Opened from Customer Orders│ │
│                  │ │ ┃ • Customers · Detail with    ┃                     │ • Orders · Detail · drives │ │
│                  │ │ ┃   navigation · drives the page┃                     │ • Order Details · List ·   │ │
│                  │ │ ┃ • Orders · List · associated ┃                     │   association: Orders 1 : n│ │
│                  │ │ ┃   Customers  1 : n           ┃                     └────────────○──────────────┘ │
│                  │ │ ┗━━━━━━━━━━━━━━○━━━━━━━━━━━━━━━┛                                                  │
└──────────────────┘ └──────────────────────────────────────────────────────────────────────────────┘
```

- **A page's card:** its title; how it is opened (*Start page: search, filter, navigation*, or *Opened from ...*); a
  row per part - its entity, how it shows, *drives the page* (the first part, the primary entity) or what it follows
  and the cardinality. The part picked is filled with the accent colour.
- **Connectors** are the links between pages: from the page that opens to the page opened, the association's name and
  cardinality on the badge, the shortest of VCP's anchors (`smart_anchors`).
- **Right-click** (the page and part under the mouse picked first): *Add Page...* (on an empty place: the card lands
  there), *Add Next Page...* (a page opened from this one: the model's relationships from its parts offered),
  *Add Entity to Page...*, *Change Part...*, *Remove Part* (not the primary entity: remove the page), *Page
  Settings...* (title, Opened from), *Remove Page*, *Start from the Model's Pages*.
- **Double-click** a part's row: Change Part...; a card's title: Page Settings...; an empty place: Add Page....
- **Drag** a card to move it (its `x`, `y` saved on the page); **drag from the circle** at a card's foot onto another
  page to open that page from this one: Page Settings comes up with the relationships the model has between the two
  (`page_associations`); none: the Pages view says so and nothing changes.
- **One way into a page:** a page is opened from at most one page (`set_opened_from` removes the other links to it),
  so the generated app knows the record a page shows. A page opened from none is a start page.
- In `Pages.json` nothing new: the links are the source page's `links` (`page` the page opened), the places a page's
  `x`, `y`. Reference: `page_card_height`, `page_place`, `part_row_rect`, `part_row_hit`, `page_handle`,
  `opened_from`, `page_role`, `next_page_offer`, `set_opened_from` in `tools/pages_reference.py`, with tests (the
  Customers -> Orders -> Lines flow).
- Built (2026-12-06, not yet on a Mac), then **redone in FutureBasic with XIBs** the same day, after the first Mac
  test showed a page in the list and no card on the canvas (author: "no pages are being added to the canvas";
  "why Objective-C? can't do it with FB and cocoa toolboxes?"; "We need a xib for the Page editor"). See below.

### The Pages view in FutureBasic (2026-12-06)

```
┌ Pages ───────────────────────────────────────────────── [ Add Page… ] [ Add Entity… ] [ Show All ] ┐
│ ┌ Pages ───────┐ ┌ the canvas: white ────────────────────────────────────────────────────────────┐ │
│ │ Customers    │ │  ┌───────────────────── Customers ┐            ┌──────────────────── Orders ┐  │ │
│ │ Orders     ◀ │ │  │ Start page: search, filter, …  │  ────────▶ │ Opened from Customers      │  │ │
│ │ Lines        │ │  │ • Customers · Detail with …    │   1 : n    │ • Orders · Detail · drives │  │ │
│ └──────────────┘ │  └───────────────○────────────────┘            └─────────────○──────────────┘  │ │
│ Saved in Pages.json. Nothing to correct.                                                           │ │
└────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

- **One state, one event.** `Page Designer State.incl` holds the pages (`Pages.json`, mutable), the page and part
  picked, the page focused and the line at the foot. Every change goes through its fns, which save, assign tags,
  check, and post `PAGES_DID_CHANGE`. The Pages list (with the buttons and the line) and the canvas each observe it and
  show the state again; neither keeps pages of its own, so they cannot disagree (author: "tie the Page list, buttons
  and canvas together with dynamic events"). The empty canvas of the first build came from two copies of the state,
  one in Objective-C and one read by FB.
- **PagesView.xib** (loaded once, `Windows.incl`): the card, the title, the buttons at the top right (Add Page…, Add
  Entity…, Show All), the Pages list (one column, *not editable*: author, "turn off editable list items"), the canvas
  (a `ViewSC`, identifier 7701, in a scroll view), the line at the foot. While it shows, the entity list hides and the
  canvas takes its place (author: "the canvas needs to be bigger").
- **The canvas is white** (black in dark mode, `StudioContentNSColor`); **a card** is white with a thin border and
  round corners, the page's name at its **top right**, how it is opened at the left, **the entities in bold** (author,
  2026-12-06). Navigations are solid accent connectors; the one being drawn is dashed.
- **Cards stay where they are put** (author, 2026-12-06: "move the tiles on the canvas, and arrange them, so they stay
  in place for the next time that canvas is open for that project"): a card follows the mouse (only the canvas draws
  while it moves; the list and the file wait for the mouse to go up), is dropped on the canvas's grid (very light dots, 20 points apart; author: "very lite dots in a grid"), and its `x`, `y`
  are saved with its page in `Pages.json`. A page with no place yet gets its place written the first time the
  canvas shows it, so adding or removing a page moves no other card. Past the visible edge the canvas scrolls.
- **A new card goes top left, then down and right** (author, 2026-12-06: "when adding a page, start adding tiles to the
  top left and then down and right"): the first free place in the left column, from the top, a grid step clear of
  every card; when the column is full (the card would pass the visible canvas), the next column to the right. A page
  added by a right-click or a double-click on the canvas goes where it was asked for, on the grid. Reference:
  `free_place`, `place_unplaced`.
- **A click on a page** (in the list or on the canvas) picks it and **shows only that page and its navigations** (the
  pages it opens and is opened from); **Show All** (the button, the line under the cards, the right-click menu) shows
  every page again.
- **Double-click** a page in the list, or a card's head: **Page Details…**. **Right-click** in the list: Page Details…,
  Delete Page…. On the canvas: Add Page…, **Add Navigation to New Page…**, Add Entity…, Change Entity…, Remove Entity,
  Page Details…, Remove Page…, Show All Pages, Start from the Model's Pages.
- **PageEditor.xib**, the Page editor, a sheet (`Page Editor.incl`), for four uses: Add Page… (title, primary entity,
  opened from, shown as and navigation, tags, attributes), Add Entity… and Change Entity… (entity, shown as, follows,
  tags, attributes), Page Details… (title, opened from, what the page holds). The rows that do not apply are hidden
  and the others move up. The attributes are checkboxes made in code inside the list (7850 on).
  **In dependency order, in sections** (author, 2026-12-08: "logical separation of the controls from top to bottom;
  dependencies should be considered"): **Entity** (the page's title, the entity, then where its record comes from - the
  Association with a part above it, offered from the entity's relationships, or Opened from), **Display** (Shown as,
  proposed from the association: children or through a join a List, a parent or the same record a Detail, until the
  user picks it; Navigation for a Detail; Editable, not for Tiles), **Card** (Header - its placeholder follows the
  entity and the display -, Footer, Tags), **Attributes** (All / None, the list). Each heading has a line under it
  (7800-7803, made in code); a choice updates what is under it, never what is above.
- Dropped with the Objective-C: reordering the pages by dragging them in the list (the order of the app's navigation
  bar); a backlog item if it is wanted again.
- **The generated app's navigation bar lists only the pages** (author, 2026-12-06), phase 4; see above.

## The work area as a canvas (author, 2026-12-05, after VCP's Stack Builder)

*Superseded in the Studio by "The canvas of pages" above (2026-12-06): no palette, no This Page / All Pages; a
page's parts are rows on its card. Kept for VCP's rules, which the canvas still follows.*

"This work area should contain a very similar look to Visual Control Plane's designer ... a drag and drop environment
with tiles or cards that can be moved around in the workspace; the connections between each card ... represent the
relationship." And: "the sections within a page are related through the model and the pages are related through the
model."

**What VCP does** (read-only, `src/ui/CanvasBase.*`, `StackBuilderView.cpp`, Wt): a pill tray of resources over a
canvas; each node a card at its own `x, y` (saved with the stack), dragged with the mouse and saved on release; a
connection is `{ source, target, label }`, drawn as a dashed SVG line with an arrowhead and a badge at its midpoint;
each card has 8 anchors (top and bottom at 25 / 50 / 75 %, left and right at the middle) and the connector takes the
shortest of the 64 pairs, so it follows the cards wherever they are dragged; right-click a card for its menu,
double-click to configure it.

**The same in the Studio** (in FB, `Page Designer Canvas.incl`, built 2026-12-05): the Studio's window keeps its navigation bar on the left
(the pages) and its toolbar at the top (New Page..., Add Entity..., Show Page Flow Diagram); the work area is a canvas,
at two levels:

```
 Page: Customer Orders                                    Page flow (all pages)
┌──────────────────────┐                                 ┌──────────────────┐  Customer's orders  ┌──────────────┐
│ Customers · Detail   │                                 │ Customer Orders  │ ─ ─ ─ 1 : n ─ ─ ─ ▶ │ Order        │
│ driver, navigation   │                                 │ Customers  Orders│   Open Order        │ Order  Items │
└──────────┬───────────┘                                 └──────────────────┘                     │ Summary      │
           ┊ Customers to Orders  1 : n                                                           └──────────────┘
┌──────────▼───────────┐
│ Orders · List        │──── Open Order ▶ (to the page Order)
└──────────────────────┘
```

- **A page's canvas** (a page chosen in the navigation bar): each part a card - entity, how it shows, navigation, the
  number of attributes. The connector between two cards is the part's **association** (`follows`): its name and
  cardinality on the badge, the arrow toward the part that receives the record. The model proposes it (the sheet's
  Follows); nothing is related by hand that the model does not relate.
- **The page flow canvas** (the top of the navigation bar, *All Pages*): each page a card listing its parts; the
  connectors are the **links between pages** (drill-in), from the part they start at, labelled with the association's
  name - the Page Flow diagram, live and editable.
- **Cards move freely**; their place is saved (`"x"`, `"y"` on a part; on a page for the flow canvas) and the
  connectors follow (VCP's anchors: the shortest of the 64 pairs). On a page, the order of the parts in the generated
  app is to be the cards' order from top to bottom (then left to right), so dragging a card above another reorders the
  page (not yet: the parts keep the order they were added in, since a part follows one above it and moving it means
  renumbering what follows it).
- **Adding:** drag an entity from the palette onto the canvas (the card lands where it is dropped), or New Page... /
  Add Entity... - the sheet in each case (above).
- **Relating:** drag from a card's edge onto another card: on a page, the sheet offers the associations the model has
  between the two entities (the part's Follows); on the flow canvas, the links between the two pages. Not related in
  the model: the sheet says so and nothing is drawn.
- **Right-click a card:** Change Part... / Open Page, Remove; on a connector: Change Association..., Remove.
  **Double-click a card:** the sheet on a part; the page's canvas on a page card.
- **Written in FutureBasic with FB's Cocoa toolbox, no Objective-C** (author, 2026-12-05: "we need to use FutureBASIC
  and the toolbox calls to Cocoa before writing any Objective-C or C"). Every call below is in FB's headers
  (`Toolboxes/Headers/CocoaUI`, FB 7.1.6): the canvas is a subclassed view (`ViewSC`) in a scroll view,
  `ViewSetFlipped`; it draws in `_viewDrawRect` - connectors with `BezierPathInit`, `BezierPathMoveToPoint`,
  `BezierPathLineToPoint`, `BezierPathSetLineDash`, `BezierPathStroke`, arrowheads with `BezierPathStrokeFillPolygon`,
  badges with `BezierPathStrokeFillRoundedRect` - in the system colours, so light and dark mode follow. Cards are
  subviews (a box with labels); `_viewMouseDown` / `_viewMouseDragged` / `_viewMouseUp` move them
  (`ViewSetFrameOrigin`, `ViewSetNeedsDisplay` for the connectors) and start a connector from a card's edge;
  `_viewMenuForEvent` gives the right-click menus; `ViewRegisterForDraggedTypes` with `_viewDraggingEntered` /
  `_viewPerformDragOperation` takes the palette's drop. Objective-C only for what the toolbox lacks, and then said so.
  The connector rule, `smartAnchors`, goes into `tools/pages_reference.py` first and is tested there.

**The author's example**, on Northwind:

1. Page *Customer Orders*: Customers (Detail, the driver, with navigation) and Orders (List), connected by *Customers to
   Orders* (1 : n): the list shows the current customer's orders.
2. A link from the Orders card to the page *Order*, named *Open Order*: in the generated app the Orders List has an
   **Open Order** button in its title row, and a double-click on a row does the same (one link: the double-click
   follows it; several: the button is a menu, the double-click takes the first).
3. Page *Order*: Orders (Detail, the driver, opened on the chosen order), Order Details (List, follows Orders: 1 : n),
   and a **Summary**: a third part on Orders itself, Detail, no navigation, *the same record* (1 : 1), showing only the
   order's totals. A total kept by the business rules (`Order.AmountTotal = sum( OrderDetail.Amount )`, LogicBank
   for FutureBasic) is an attribute like any other, stored or derived (`Derived Attributes Design.md`); the Summary
   needs no new kind of part. Shown read-only when a rule writes it.

All of this is in `Pages.json` already (parts, `follows`, `links`, the same-record association) except the cards'
places. Phase 2c builds the canvas; phase 4 the Open Order button and the double-click.

**Filters (later; `BACKLOG.md`):** a part's records narrowed beyond its relationship (Customers -> their *open* orders,
the signed-in user's), on a part or on an association; shown on the connector's badge.

## Links, from the relationships

`SQLite Model.incl` (and the ALS model) already gives each entity its relationships: `toone` on the child (its
foreign key: `fks`) and `tomany` on the parent (`parentKeys`). When entity B is dropped on a page holding A:

| The model says | The link proposed | At run time |
|---|---|---|
| B has a foreign key to A (B is A's child: OrderDetail -> Order) | B **follows** A: B's records are A's children | B shows the rows whose `fks` equal the current A's `parentKeys`; a new B gets them filled in |
| A has a foreign key to B (B is A's parent: Order -> Customer) | B **follows** A: B is A's parent | B (Detail) shows the parent of the current A |
| Several relationships (Order -> Employee twice: taken by, approved by) | the first, with a choice | the sheet lists them by name (`toone` / `tomany` names) |
| None directly, but through a part already linked | linked to that part instead | |
| A join table between them (EmployeeTerritories: Employees and Territories; Order Details: Orders and Products) | after every direct one: B **through** the join table | B shows the rows joined to the current A |
| None | *Not linked* | B has its own navigator-free list or detail |

The first part dropped is the page's **driver**: its record comes from the navigator (and the search). A part that
follows another changes when that part's current record changes, down the chain: Order -> its Customer, its lines;
a line chosen -> its Product.

The author's "parameter to set the current record in focus": a Detail part's record comes from one of
- the navigator (the driver),
- the part it follows (a parent, or the row chosen in a List of the same entity),
- *(later)* a fixed filter (a status, the signed-in user), or a value passed from another page (drill-in).

## Associations: named, directed, with a cardinality

Author, 2026-11-27: "a proper association object within the system that understands the relationship and the direction
of the relationship, so one to many, many to many, one-to-one", with a name.

| Cardinality | From the current record of the source, the target shows | Comes from |
|---|---|---|
| one to many (1 : n) | its children (a customer's orders) | the target holds the foreign key |
| many to one (n : 1) | its parent (an order's customer) | the source holds the foreign key |
| one to one (1 : 1) | the same record; or the child whose foreign key is its whole primary key | the same entity, or such a key |
| many to many (n : n) | the rows joined to it (an employee's territories; the orders that include a product) | a join table: two foreign keys that are, together, its primary key |

Every association has a **name**, proposed and the developer's to change: *Customers to Orders*, *Orders to Shippers
(ShipVia)* when the foreign key plays a role, *Employees to Territories (through EmployeeTerritories)*, *Orders, the
same record*. Its **direction** is from the part or page it starts at to the one that receives the record. In
`Pages.json` an association is `{ name, how, cardinality, relationship, fks, parentKeys, through }`, plus `part` (on a
part: the part it follows) or `fromPart` and `page` (on a page: the link to another page).

## Links between pages (drill-in)

Author, 2026-11-27: "we need to be able to drag and drop a relationship or an association between pages; first thing
that'll happen is it'll show you the relationship between the two pages based on relationships of the entities on
those pages."

- **In the designer:** drag a page in the Pages list onto another. A sheet lists the relationships between the two
  pages (`page_associations`): from each part of the first page to the second page's driver (the part that receives
  the record), the proposed one first, each in words - *"Customers -> Orders: the customer's orders"*, *"Order
  Entry (its order) -> Customers: the order's customer"*, *"Order Entry (its Customers part) -> Customers: the same
  customer"*. Choose one, name it (the proposed name, the developer's to change), and it is saved as one of the
  first page's `links`, an association with its cardinality. Nothing in common: the sheet says so and nothing is
  saved. A page can have several links; they are listed, and removed, on the page in the designer.
- **In the generated app:** the part a link starts from has a *Go to* button in its card's title row (several links:
  a menu), labelled with the association's name. It opens the other page for the part's current record: its driver shows
  that record's children (Customers -> Orders: VINET's orders, the navigator over them, "Order 1 of 1"), its parent
  (Orders -> Customers: the order's customer), or the same record. The crumb trail at the top shows where you came
  from (*Customers / VINET / Orders*) and goes back; the header's Back button too. The other page opened from its
  navigation-bar button shows all its records, as before.
- In `Pages.json`: `links: [ { name, page, fromPart, how, cardinality, relationship, fks, parentKeys, through } ]` on the
  page they start from (the format in `tools/pages_reference.py`).

Tested (`tools/pages_reference.py`): Customers -> Orders (VINET: 10248), Orders -> Customers (10249: Toms
Spezialitäten), Order Entry -> Customers (from the order, and the same record from its Customers part), Order Entry
-> Products (the line chosen, and its Products part), Products -> Order Entry and Categories -> Orders (nothing in
common), Categories -> Products; the check reports a link to a missing page, to its own page, or along a
relationship that does not exist.

## The page flow diagram

Author, 2026-11-27: "the developer should be able to select Show Page Flow Diagram and they should see the
application's logical flow between the pages": page names, relationships, associations.

- **Model > Show Page Flow Diagram** (beside Show Model Diagram; Professional): writes `<project>/Page Flow.svg` from
  `Pages.json` and opens it, as the model diagram opens.
- **What it shows:** each page a card (its title, then its parts: entity, display, and what each follows with its
  cardinality: *Customers Detail · n : 1 from Orders*); an arrow for each link between pages, from the part it starts
  at to the page it opens, labelled with the association's name and cardinality. Pages in columns by how far they
  are from the first page along the links; a link back to an earlier page runs in its own lane under the cards. Light
  and dark mode follow the viewer.
- The example (Northwind: Customers, Orders, the invoice page, Products): `Page Flow Example.svg`, drawn by
  `python3 tools/pages_reference.py --flow-example`; any project's by `--flow <project>/Pages.json`. The reference
  is `page_flow_svg`; the Studio's is its FB port (an SVG is text: FB writes it as the ERD generator writes its page).

## Save as PDF Template (with the PDF Designer)

A page is most of a printed document: Save as PDF Template... turns it into a PDF shell (branding, the driver's fields,
the parent's block, the child rows as columns, totals, page numbers; single or multi-page) that the PDF Designer then
lays out. See `PDF Designer Design.md` -> *From the Page Designer*.

## The invoice, as an example

Page *Order Entry*: Order (Detail, driver) / Customer (Detail, follows Order as its parent, read-only) / OrderDetail
(List, follows Order as its children) / Product (Detail, follows the OrderDetail row chosen, read-only). The
navigator walks the orders; each order brings its customer and its lines; choosing a line shows its product. New on
OrderDetail adds a line to the current order (its OrderId filled in); the rules recompute the order's total.

## Tags: assigned, and the developer's to change (author, 2026-11-28)

"In the Page Designer, we need to let the system auto assign the tag numbers to the widgets, but it should allow the
developer to change it." Each part has a `tagBase` in `Pages.json`: a block of 100 tags of its own, so the same entity
can be on several pages.

| | Tags |
|---|---|
| the part's Form | `tagBase` |
| its fields | `tagBase + 1 ...`, in the model's attribute order (as an entity's own Form) |
| its List, the List's scroll view and table | `tagBase + 20000`, `+ 20001`, `+ 20002` |
| a field's lookup info button, its radio buttons | `40000 + tag`, `100000 + tag * 10 + n` (as today) |

Bases are 10000 to 19900, in hundreds: clear of the entities' own tags (Forms below 10000, Lists from 20000, lookup
info from 40000), and the radio buttons' tags stay under the cards' (a part + 500000). Room for 100 parts. The
designer gives every part without a base the lowest free one after each change (`assign_tags` / `PagesAssignTags`);
the part's row shows it, and *Tags from* takes another (empty: assigned again). The check reports a base out of range,
not in hundreds, or another part's. Reference and tests: `tools/pages_reference.py`.

Names in `Model Tags.incl`: a part's view and List are `_<part>View`, `_<part>List`, `_<part>ListTable` (the generated
code uses these); its fields are `_<part>_<Attribute>`, the underscore keeping the part apart from the attribute
(`_productSuppliers_SupplierID`). Run together, a part's name and an attribute could spell an entity's own constant: the
Product page's Supplier part and its Id gave `_productSupplierId`, the Product entity's (author, 2026-12-11: "Constant
can't be redefined"). The generator also writes any name it meets twice (FB names ignore case) as a comment, so a
clash never stops a build (`XibTagsUnique`).

## The screens as XIBs: small, generated, updated - and the developer's to change (author, 2026-11-28)

"We should have UI in xibs, auto generated and updated and the developer makes changes. XIBs should be smaller
components such as the individual layouts in multi-entity pages designed by the developer."

- **One XIB per part**, not per page: `<Page> - <Entity> Form.xib` and `<Page> - <Entity> List.xib` (a Detail has its
  Form, a List its List, a List with detail both), each with the part's tags. A page is put together at run time from
  its parts (App Pages.incl), so a part can be opened, changed and understood on its own in Interface Builder (Xcode).
- **Generated and updated:** Generate App writes them from the model and the designer's choices, and writes them
  again when the model changes (a new attribute, a removed one, another control).
- **The developer's changes are kept** (proposed; to confirm): before writing a XIB again, the generator reads the
  one in the project. If it is as the generator last wrote it (a fingerprint kept beside it), it is simply replaced.
  If the developer changed it, the two are merged by tag - the tags are stable (above):
  - a generated control the developer moved, resized or restyled keeps the developer's frame and attributes;
  - an attribute new in the model gets its control, placed below the others;
  - a control whose attribute left the model is removed (its tag is no longer the model's);
  - what the developer added (a label, a box, a button with a tag outside the part's fields) is kept as it is.
  The merge is the generator's (FB, as everything the Studio does), with a Python reference and tests first, as the
  other generators have.
- The entity's own XIBs (today's pages, no `Pages.json`) are treated the same way.

## What the generated app needs

1. **The same entity on several pages.** A XIB part's controls have fixed tags, and tags must be unique in a window,
   so a part is generated per page: `<Page>_<Entity>Form.xib` with its own tag base, and the binding takes the base
   (`<Entity>RecordToForm( aRecord, tagBase )`) instead of fixed tag constants. This is the largest change: the XIB
   generator, the binding generator, Model Tags (one block per part) and App Pages.
2. **Parts stacked on a page**, each in its card, the heights shared (a Detail its natural height, Lists the rest).
3. **Linking at run time** (`App Pages.incl`, generated from `Pages.json`): when a part's current record changes, the
   parts that follow it are filled: children with `AppDataList` filtered by the foreign key (the data runtime's
   `DataChildren`), a parent with `DataParent`. In the Professional edition the same through ALS (`filter[...]`).
4. **The toolbar acts on the part with the focus** *(confirm)*: New, Save, Delete on the part last clicked;
   the navigator always on the driver.
5. **Save on a page of several parts** *(confirm)*: Save saves the part with the focus; a change left in another
   part is kept and its Save comes on when it gets the focus.

## Phases

1. **Done:** `Pages.json` and the link rules, with a Python reference (`tools/pages_reference.py`, the format in its
   header) tested on a Northwind fixture (`tools/fixtures/northwind.sql`: the classic schema and foreign keys, a few
   rows) and the three samples: the invoice page built from drops and resolved for an order; every relationship
   offered both ways; associations with their names and cardinalities, many to many through join tables; links
   between pages; the page flow diagram.
2. The designer in Studio for FB. **2a, built (2026-11-28):** `Pages Model.incl`, the FB port of the reference -
   `PagesDefault`, `PagesProposedLinks`, `PagesAssociations`, `PagesDrop`, `PagesCheck`, `PagesLoad` / `PagesSave`
   (`<project>/Pages.json`), the same names, JSON and order of proposals; not yet built on a Mac. **2b, built
   (2026-11-28, not yet on a Mac):** `Page Designer.incl`, the Pages view - a page of the Studio's window (Project >
   Pages, command-3; Professional, `LicenceGate` on `_licenceFeatureProfessionalRuntime`): the pages (New, Remove,
   rename, drag to reorder), the entities (drag one onto the parts, or double-click it), the page's parts; the sheet on
   a drop (Detail / List / List with detail, and the part it follows, the proposed link chosen); the selected part's
   display and link changed in place, Remove Part keeping the others' links (and the page's links) right; Start from
   the Model's Pages; every change saved and checked, the problems shown. **2c, next:** a page dragged onto another
   (its links), page icons, parts reordered by drag, Show Page Flow Diagram. Remaining of 2 (Cocoa drag and drop: the palette as a drag source, the page as a drop target;
   the sheet on drop; a page dragged onto another, the sheet of their associations; Show Page Flow Diagram). **The
   canvas, built (2026-12-05, not yet on a Mac):** `Page Designer Canvas.incl`, in FB with FB's toolbox (a subclassed
   view; "The work area as a canvas"): This Page and All Pages, cards moved and their places saved, connectors from the
   model, a connector drawn from a card's circle to relate two parts, drop, double-click and right-click; the
   geometry from `tools/pages_reference.py` (`canvas_place`, `page_place`, `smart_anchors`, `canvas_hit`, `relate`).
   Not yet: a link between pages drawn on All Pages (still the sheet of 2c), the parts' order following the cards. The
   associations, the links between pages and the diagram are in phase 1's reference already. **The canvas of pages, built (2026-12-06, not yet on a
   Mac):** the author's nine points - the Pages list on the left, the pages as cards on the canvas, Add Page... /
   Add Next Page... / Page Settings... (Opened from) from its right-click menu, a link between pages drawn from a
   card's circle; This Page / All Pages and the palette removed.
3. Parts with a tag base (XIB and binding generators); today's pages regenerated the same way, so nothing changes
   for a project without `Pages.json`. **Built (2026-12-05, not yet on a Mac):** `Page Parts.incl` names each part
   (`PagePartName`: "OrderEntryOrders", the entity's second part on a page "...2"; `PagePartNib`: "Order Entry -
   Orders Form" / "... List"); Generate App, for a Professional project whose pages pass the check, writes every
   part's XIBs (`XibGeneratePart`) and its constants in `Model Tags.incl` (`_orderEntryOrdersView`, its fields, its
   List 20000 above), and lists the XIBs in the project; the bindings got `...At` functions that take the Form's tag
   (`<Entity>RecordToFormAt( aRecord, formTag )`, `FormToRecordAt`, `FormSetUpAt`, `FillLookupAt`) or the table's
   (`RecordsToListAt( records, tableTag )`), the old names one-line calls of them with the entity's own tags. The
   check reports two parts with the same name. Reference: `part_name`, `part_nibs`, `part_constants` in
   `tools/pages_reference.py`; the generated bindings' shape linted by `tools/check_app_pages.py`. Not yet: the parts
   on a page (phase 4), and a part's XIBs left behind when a page is renamed or a part removed (delete them by hand
   for now).
4. The generated app: pages of parts, linking, the focus; the links between pages (Go to, the crumb trail, Back).
   **Started (2026-12-06, not yet on a Mac):** for a Professional project whose pages pass the check, `App Pages.incl`
   is generated from the pages (`AppPageSpecs` in `App Generator.incl`): the navigation bar lists only the pages, in
   the Pages list's order (every page for now: an opened page has no Go to yet to reach it); each page's parts in
   cards, top to bottom, a Detail its own height and the Lists sharing the rest; the first part drives the page (the
   navigator, the search, New / Save / Delete, as an entity's page); every part that follows another is filled from
   that part's record - its entity listed through App Data once per page shown, its records picked in memory by
   `PageLinkRecords` (`src/Runtime/Page Links.incl`: children, parent, same; a part not linked shows every record), then
   the parts that follow it, down the chain; a row chosen in a following part's List fills the parts that follow it. A
   page that is one List with detail keeps the divider and the tiles. Reference: `page_link_records` in
   `tools/pages_reference.py` (the same records as the database gives, for orders 10248 and 10249); the generated file
   linted for both kinds of page by `tools/check_app_pages.py`. Not yet: Go to / Back, a link through a join table, the
   toolbar on the part with the focus (Save saves the driver), a following part's own navigator.
   A start page's driver gets the search, the filter and the navigator; an opened page is reached by the page
   transition from the page that opens it (point 7 of "The canvas of pages").
5. The invoice example on Northwind (Order Entry) as a test scenario; then the samples (Customs: an entry with its
   lines and its fees).

6. **Headers, footers and text blocks (built 2026-12-08, not yet on a Mac):** a part's header and footer, a page's
   labels and paragraphs, set on the Page editor's sheet (`features/PAGE_TEXTS_FEATURE.md`). **Next, the page mockup**
   (author, 2026-12-08: "a mockup of a page with handles on the sections and other elements in the designer, with
   ability to affect changes in that page designer mockup. E.g., Fonts, text attributes, positioning"): the page drawn
   as the generated app shows it; a section or a block picked shows handles; fonts, size, bold / italic, alignment and
   colour set there and kept as the `look`, `headerLook` and `footerLook` the generator already writes; a block dragged
   to another position (its `at`).

## Decided (author, 2026-12-05, starting phase 3)

1. Requirements: this document as written.
2. The generated app first (phases 3 and 4), the designer's remaining work (2c) alongside.
3. Running pages wait for the ALS data layer: the pages are written against the app's data interface (`App Data
   *.incl`), and a page of several parts is not run on the Lite edition's SQLite.
4. Generate App overwrites a part's XIBs (no merge with the developer's changes for now; "The screens as XIBs" keeps
   the merge as the later step). Save saves the part with the focus; a change in another part waits for its turn.

## Decided (author, 2026-11-27)

1. Display names: Detail, List, List with detail.
2. New, Save and Delete act on the part with the focus; the navigator on the driver.
3. The same entity twice on a page (an employee and their manager): later.
4. The Web Toolkit shares `Pages.json`: later.
5. Professional edition only.
6. Associations are first-class: named, directed, one to many / many to one / one to one / many to many.
7. Show Page Flow Diagram: an SVG of the pages and the associations between them.
