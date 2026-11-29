# PDF Designer Design: printed documents from templates, in FutureBasic

Status: design, the route not yet chosen (see *The decision first*) (author, 2026-11-29: "a new module ... a PDF designer with templates. We have a C++ version of this
module ... in Imagery ECM, and we need to migrate it into FutureBASIC and keep it as a module"). Nothing is built yet;
see BACKLOG, *PDF Designer*.

## The decision first: where the engine runs (author's to make)

Author, 2026-11-29: "This engine should not be shareable ... is it worth it, because I could just sell them Imagery
ECM, and we just need a client side in the FutureBASIC apps that get generated."

| | **A. ECM renders; FB apps are clients** (recommended) | **B. The engine ported to FB** (the rest of this document) |
|---|---|---|
| The engine | stays in ECM, compiled, on a server: not shareable | FB source inside every app that prints: whoever has the app's source has the engine |
| Work | an FB client: `ECM Client.incl` (`POST /render` with the template's code and the data, a bearer token from the Keychain, the PDF back; preview, save, print, share) - a few hundred lines | about 1,300 lines of C++ ported, then kept in step with ECM forever (two engines drift) |
| What it sells | Imagery ECM (storage, versions, templates, render queue, Acrobat forms, search) - a bigger sale | a module |
| Needs | ECM reachable: the developer's own, or one Imagery hosts | nothing: prints offline, on any Mac |
| Fits | Professional (already three-tier: ALS, a server) | Lite (standalone, SQLite, no server) |
| Other ECM clients | Smitty, Fleet, Franchise gain the same templates and the designer (if it is built in ECM) | nothing |

**Recommendation: A.** The engine is the thing worth protecting and it already exists, tested, in one place. What FB
apps need is a client, and App Builder can generate it: the Print button, the data filled from the model by the
template's data format (below, kept in both options), the call to ECM. The designer is then built once for every ECM
client: in ECM itself (its TODO already planned a band editor), or as a Mac app that saves into ECM.

**A, taken further: ECM without Wt (author, 2026-11-29):** "eliminate the Wt libraries from Imagery ECM and make all of
the clients, including Imagery MyDocuments and App Builder for FB Professional, have the UI ... ECM has a simple server
side; there's no browsing documents, you have to have the client. Is that feasible?" Yes; ECM is already split that way:

- **What uses Wt today:** the console (13 pages, about 3,800 lines, and its shell) and the HTTP layer: the 7 endpoints
  (`/render`, `/content`, `/documents`, `/files`, `/preview`, `/access-tokens`, `/mcp`, about 2,200 lines) are
  `Wt::WResource`s on Wt's built-in server. They touch Wt lightly (11 to 18 `Wt::` uses each: the request and the
  response).
- **What does not:** the engines are Wt-free libraries already (`ecm_render`, `ecm_preview`, `ecm_access`, `ecm_mcp`,
  `ecm_model`, `ecm_util`, the AcroForm filler), with their tests.
- **The change:** the endpoints move onto a small embedded HTTP server (for instance cpp-httplib, MIT, one header)
  behind a thin request / response adapter; the console is removed; the contract (`docs/ECM_SERVICE_CONTRACT.md`)
  does not change, so Smitty, Fleet and Franchise notice nothing.
- **Administration without a console:** the tables (clients and tokens, templates, settings, the render queue) through
  ApiLogicServer's own admin app, which every ALS project serves, plus a command-line tool for what must not be in a
  browser (a client's token, shown once). Browsing, preview and template design are the clients' work.
- **Who the clients are:** App Builder for FB Professional's generated apps (an ECM browser, preview, print, and the
  PDF Designer saving templates into ECM), Imagery MyDocuments (which is Wt itself, so Wt leaves ECM, not the suite).
- **What it buys:** a smaller server with one job, and, since only files that include Wt are GPL-2.0-only (the
  suite's licence rule), an ECM with no Wt can be licensed commercially: the engine stays unshareable. (Wt also sells a
  commercial licence; dropping it is simpler.)
- **Where the work is:** Imagery ECM's repository, planned in its `tasks/TODO.md` first, as its CLAUDE.md asks.

**What A leaves open:** a Lite app with no server cannot print through ECM. Two ways: a hosted ECM workspace per
subscriber (ECM already has workspaces and per-client tokens; the subscription then buys rendering, not a module), or
B later, for Lite only. **Not started until the author chooses.**

## What it is (option B)

A FutureBasic module that turns a **template** and a record's **data** into a PDF: invoices, statements, work orders,
packing slips, purchase orders, labels, letters, lists. It has two parts:

| Part | What | Where it runs |
|---|---|---|
| **PDF Reports** (the runtime) | reads a template, fills it from a dictionary, writes the PDF; page breaks, repeated headings, totals, page numbers, barcodes | in the developer's app (or an app App Builder generates) |
| **PDF Designer** (the tool) | lays templates out on a page with the mouse: bands, text, fields, lines, boxes, images, barcodes; previews them with sample data; a gallery of starting templates | a Mac app of its own, and a page of App Builder (Professional) |

**Offer (author, 2026-11-29):** included with App Builder Professional, and sold on its own as a module subscription.
The price is internal until the author publishes it (`Licensing Design.md` -> Pricing); it is not on the site.

## Where it comes from: Imagery ECM's banded engine

Imagery ECM (C++, `thomasgpeters/Imagery-ECM`) already renders PDFs from templates. Its core is MIT, our own, and
small (about 1,300 lines); its PDF writer, PDFGen, is public domain. So the port takes no one else's code.

| ECM (C++) | Lines | Does | FB module file |
|---|---:|---|---|
| `render/TemplateSpec.h/.cpp` | 456 | the template JSON: page, margins, fonts, bands, elements; parse and validate | `PDF Template.incl` |
| `render/DataContext.h/.cpp` | 444 | `{{path}}`, row scopes, built-ins (`#page`, `#pages`, `#rownum`, `#sum:` ...), filters (`currency`, `date:`, `number:`, `default:`, `truncate:`, `yesno:`, `upper` ...), truthiness | `PDF Expressions.incl` |
| `render/PdfRenderer.h/.cpp` | 634 | the band walk: page header and footer on every page, detail rows with breaks, the detail heading repeated, two passes so `{{#pages}}` is known on page 1 | `PDF Renderer.incl` |
| (new) | | the data format a template needs; the developer's fill (`PDFDataNew`, `PDFDataSet`, rows), the check | `PDF Data.incl` |
| `pdfgen.c` (barcodes) | ~800 of 4,200 | Code 128, Code 39, EAN-13, EAN-8, UPC-A, UPC-E | `PDF Barcodes.incl` |
| `pdfgen.c` (the rest) | | writing PDF bytes, base-14 font metrics | not ported: macOS draws the PDF |
| `templates/*.template.json` | | Standard Invoice, Work Order | the gallery's first two |
| `docs/TEMPLATE_SPEC.md` | | the format's contract | the module's user guide, Templates chapter |

**One format, both ways.** The FB module reads and writes ECM's template format, `spec_version` 1, unchanged. A
template designed on the Mac renders in ECM on a server, and an ECM template renders in an FB app. What FB adds
(below) is additive, as ECM's contract requires; ECM ignores what it does not know, and each addition is proposed
to ECM too.

## How it is built on the Mac

- **Drawing:** a PDF graphics context (`CGPDFContextCreateWithURL`, `CGPDFContextBeginPage` / `EndPage` / `Close`,
  declared at the top of `PDF Renderer.incl`, since FB's headers have none), wrapped as a flipped AppKit context
  (`GraphicsContextWithCGContext( ctx, YES )`). Then FB's own calls draw: `AttributedStringDrawInRect` (text, aligned
  and wrapped), `BezierPathFillRect` / `BezierPathStrokeRect` / `BezierPathStrokeLine`, `ImageDrawInRect`. Flipped means
  y grows downward, as ECM's templates are written: no coordinate arithmetic for the template author, little for us.
- **Text:** the base-14 names map to the Mac's fonts of the same families (Helvetica, Times, Courier), so a document
  looks the same from ECM and from FB. Wrapping and measuring: `AttributedStringBoundingRectWithSize`.
- **Fonts beyond base-14 (addition):** any font installed on the Mac, by name, embedded in the PDF by macOS. ECM falls
  back to Helvetica for a name it lacks.
- **Barcodes:** Code 128 through Core Image (`CICode128BarcodeGenerator`); the others ported from PDFGen's tables, drawn
  as bars. **QR codes (addition):** `CIQRCodeGenerator`, `"symbology": "qr"`.
- **Data:** the payload is a dictionary, as `NSJSONSerialization` reads ECM's JSON, or as the app builds it from its
  records (the order, its customer, its items as an array). Numbers arrive as NSNumber, nulls as NSNull (CLAUDE.md,
  Data rules).
- **Filters:** `currency` and `number:` through a number formatter (the Mac's locale unless the filter names a symbol);
  `date:` takes ECM's `strftime` patterns (`%m/%d/%Y`, `%B %-d, %Y`) and turns them into a date formatter's, in FB.
- **Preview:** the PDF in a `PDFView` (FB's PDFKit toolbox), never written to the app bundle.
- **C is kept to the four PDF context calls.** Everything else is FB, with `CUSTOMIZE:` comments where a developer
  adapts it (fonts, a new filter).

### The runtime's interface

```
// a template from a file, the data as a dictionary, the PDF to a file
fn PDFTemplateLoad( url ) as CFDictionaryRef             // nil and gPDFProblem when the template is invalid
fn PDFRender( template, data, outURL ) as BOOL           // NO and gPDFProblem when it cannot
fn PDFRenderData( template, data ) as CFDataRef          // the PDF in memory: preview, mail, store in ECM
fn PDFDataNew( template ) as CFMutableDictionaryRef      // the fill for a template's data format (below)
fn PDFDataCheck( template, data ) as CFArrayRef          // what the data lacks, or gives the wrong type
```

The template stays a dictionary (no FB records), so a template edited in the Designer is the same object the runtime
draws.

## The Designer

One window, ECM's template model made visible:

- **The page,** at its size and margins, the bands stacked on it (page header, report header, detail heading, detail,
  report footer, page footer), each with its name in the left gutter and a handle to drag its height.
- **The palette:** Text, Field, Line, Box, Image, Barcode. Drag one onto a band. A Field is a text element whose text
  is `{{path}}`.
- **The data panel:** the sample data as a tree (a JSON file the user picks, or, in App Builder, the entity and its
  relationships). Drag `customer.name` onto the page: a Field. Drag `items` onto a detail band: the band's source.
- **Selecting and moving:** click, shift-click, a rubber band; arrows nudge one point, shift-arrows ten; a grid to snap
  to (off, 1, 4, 8 pt); align left / right / tops; same width.
- **The inspector:** the selection's properties (position, size, font, size, colour, alignment, wrap, the text or
  binding with its filters from a popup, visible if / hidden if).
- **Preview:** renders with the sample data beside the design, or in place (a Design / Preview switch).
- **The check:** ECM's parse rules (a detail heading naming no detail band, a wrap with no width, an element past the
  band's height) listed under the page; a click selects the element.
- **Files:** `<name>.pdftemplate.json` (ECM's format, with its data format inside), and beside it the sample data,
  `<name>.data.json`. Open, Save, Duplicate. Undo and redo.

The canvas is written in FB: a view subclass answering FB's view events (`_viewDrawRect`, `_viewMouseDown`,
`_viewMouseDragged`, as FB's own `Graphics/CG/DotView.fb` example does), drawing the bands and elements with the same
drawing code as the runtime, so what is designed is what prints. Palette, inspector and data panel are FB controls.

### The data format: what a template needs to print

Author, 2026-11-29: "a template should be able to print with data: the template that a developer designs, and a data
format to fill the data in." So a template is never printed blind. **Every template carries its data format**: the
fields it prints, each with a path, a type and a sample value.

```json
"data": {
  "invoice.number":   { "type": "text",   "sample": "INV-1042" },
  "invoice.date":     { "type": "date",   "sample": "2026-11-29" },
  "customer.name":    { "type": "text",   "sample": "Harbour Marine Ltd" },
  "items":            { "type": "list",   "sample_rows": 12 },
  "items.description":{ "type": "text",   "sample": "Bilge pump, 12V" },
  "items.quantity":   { "type": "number", "sample": 2 },
  "items.amount":     { "type": "money",  "sample": 189.00 }
}
```

- **The Designer writes it.** Dropping a field from the data panel, or typing `{{customer.phone}}` into a text, adds
  the path to the template's data format; removing the last use asks whether to keep it. The Data tab of the inspector
  lists them, with their types and samples to edit. A template designed from a sample JSON file takes its format from
  that file; in App Builder, from the model (the entity's attributes and their types).
- **Preview uses the samples,** so a template previews before any real data exists (lists repeat `sample_rows` times,
  enough to see a page break).
- **The developer fills it in FB,** by the same paths, with no JSON to write:

  ```
  CFMutableDictionaryRef data = fn PDFDataNew( template )        // an empty fill for this template
  PDFDataSet( data, @"invoice.number", invoiceNumber )
  PDFDataSet( data, @"customer.name", customerName )
  row = fn PDFDataAddRow( data, @"items" )                         // one per item
  PDFDataSet( row, @"description", itemDescription )
  PDFDataSet( row, @"amount", @(itemAmount) )
  fn PDFRender( template, data, outURL )
  ```

  Or as a dictionary built any other way, or a JSON file (ECM's payload: the same shape).
- **Export the fill code:** the Designer's File > Export Data Code... writes `<Template> Data.incl`, an FB function
  with one `PDFDataSet` line per field and a loop per list, each with a `CUSTOMIZE:` comment saying where its value
  comes from. App Builder generates the same function filled in from the model.
- **The check before printing:** `fn PDFDataCheck( template, data )` lists the fields the data lacks or gives the wrong
  type (a date that is not a date, text where a number belongs). `PDFRender` prints anyway (a missing field prints
  blank, as in ECM: a missing logo must not stop an invoice), and the check is for the developer while testing; the
  Designer runs it on Preview with a data file.
- **ECM:** `data` is an additional key; ECM ignores it, and a payload that fits the format fits ECM.

### The template gallery

New Template... opens the gallery: a tile per template, its thumbnail rendered from its sample data.

| Template | From | Shows |
|---|---|---|
| Standard Invoice | ECM | bill to / ship to, items, totals, terms |
| Work Order | ECM | tasks, parts, signatures |
| Statement | new | a customer's open invoices with ageing (current, 30, 60, 90) |
| Packing Slip | new | items without prices, a barcode per line |
| Purchase Order | new | vendor, lines, approval |
| Quote / Estimate | new | lines, validity, acceptance signature |
| Address Labels | new | 3 x 10 on letter (Avery 5160 layout): a detail band in columns (addition: `"columns": 3`) |
| Letter | new | letterhead, a merged body (`wrap`), signature |
| List Report | new | any entity's rows in columns, grouped totals, page x of y |
| Certificate | new | landscape, a border, a name in a large script font |

Each template ships with its sample data (`<name>.data.json`). The gallery is a folder the user can add to.

## In App Builder (Professional)

- **Project > Reports:** the Designer as a page of the Studio, the data panel showing the project's model: an entity,
  its parent records (lookups) and its child lists. "Order" offers `order.*`, `customer.*` (its parent) and `items`
  (its Order Details).
- **Generate:** for each report, `<Entity> Report.incl` in the app: fetch the record and what the template uses,
  build the dictionary, `PDFRender`. In the app: a Print button on the entity's Form (Print, Save as PDF, Share).
- The runtime files are copied into the app with the rest of the runtime (`AppRuntimeFiles`) when the project has a
  report.
- **Rules apply first:** the record is printed as LogicBank for FutureBasic left it (its totals computed by rules, not
  by the template). The template's `#sum:` is for display totals only.

## Licensing and the offer

- **Licence bit 10, PDF Designer** (`Licensing Design.md`, Feature bits). Included in the top edition; bought on its own
  as a module subscription: a licence for the product `pdf_designer_fb`, from the Imagery License Server, verified as
  App Builder's is (`Licence.incl`, offline).
- **What the licence gates:** the Designer (the app, and App Builder's Reports page) and the gallery's updates. The
  runtime does not check a licence: apps that print never ask (the rule for generated apps, `Licensing Design.md`).
- **The runtime's licence (author to decide):** not MIT like the free modules. Proposed: a commercial licence that
  lets a subscriber ship the runtime inside their compiled apps, royalty-free, for good; the source stays theirs to
  change but not to publish. A lapsed subscription keeps every app working and every template printing; only
  designing stops.
- **The repository:** in this repository for now, under `src/PDFDesigner/` (as `src/Professional/`); a private
  repository when it is sold.

## Order of work

1. **The runtime and its reference.** `PDF Template.incl`, `PDF Expressions.incl`, `PDF Data.incl` (the data format:
   new, check, set, rows), `PDF Renderer.incl`, `PDF Barcodes.incl`, in FB. Before them, `tools/pdf_reports_reference.py`: the expression rules and the band walk in
   Python, checked against ECM's own golden cases (`tests/golden/*.data.json`) and against ECM's command-line
   renderer, which builds here without Wt (`ecm_render_cli`): the same template and data must give the same pages,
   the same rows per page, the same text in the same places (ECM's trace).
2. **A sample app** (`src/PDFDesignerExample/`): Customer / Order / Item in memory, the invoice printed, a Help window.
   The first test on a Mac.
3. **The Designer**: canvas, palette, inspector, data panel, preview, check, files; then undo and the grid.
4. **The gallery**: the ten templates with their data, thumbnails.
5. **App Builder**: Project > Reports, the model as the data panel, generation, the Print button.
6. **Later, from PDFKit:** overlay templates (an existing PDF as the background, fields on top; ECM's `overlay` kind,
   which ECM does not render yet) and filling Acrobat forms (ECM's `acroform` kind, done there with PoDoFo).

## Questions for the author

1. ~~"Enterprise edition"~~ Answered (author, 2026-11-29): included in the **Professional** edition.
2. **The runtime's licence** (above): commercial, shipped inside apps royalty-free?
3. **Name:** "PDF Designer for FutureBasic" (working name), the runtime "PDF Reports".
