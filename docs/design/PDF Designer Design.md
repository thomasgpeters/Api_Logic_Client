# PDF Designer Design: printed documents from templates, rendered by Imagery ECM

Status: design, route decided (author, 2026-11-29); nothing built yet. **App Builder is not a client of Imagery ECM
today** (author, 2026-12-03): every ECM connection below (the client, rendering, import and export) is planned. See
BACKLOG, *PDF Designer*.

## The decisions (author, 2026-11-29)

1. **"A PDF designer with templates"**, from the C++ version in Imagery ECM, kept as a module, included in the
   **Professional** edition and also sold on its own as a subscription (the price is internal until published,
   `Licensing Design.md` -> Pricing; not on the site).
2. **The engine is not shareable:** "I could just sell them Imagery ECM, and we just need a client side in the
   FutureBASIC apps that get generated." The template engine stays in ECM, compiled, on a server. FB apps never carry it.
3. **ECM without Wt:** "eliminate the Wt libraries from Imagery ECM ... ECM has a simple server side ... you have to have
   the client." ECM becomes a headless service (store, version, render); browsing, preview and design are the clients'.
4. **The designer moves to the clients:** "transfer the PDF designer from Imagery ECM Professional to Imagery MyDocuments
   Professional, as well as migrate the application to FutureBASIC and have it as a module that's integrated into the
   generated apps for the Professional edition."
5. **Every template carries its data format:** "the template that a developer designs, and a data format to fill the
   data in" (below).
6. **The templates are identical in App Builder, Imagery MyDocuments and Imagery ECM** (author, 2026-12-03). Not three
   formats kept in step, one template - kept in two kinds of store (author, the same day: "AppBuilder stores PDF
   templates in local workspace, and can be selected. When selected they are copied to the application support folder
   for the selected generated app, unlike templates in ECM which are stored in ECM database schema"):
   - **One format:** ECM's template specification (`docs/TEMPLATE_SPEC.md` in Imagery ECM) is the only contract. An
     addition (`data`, `columns`, `max_pages` and `{{#more:}}`, `source`) goes into ECM's specification first, then both
     designers; neither client keeps an extension of its own.
   - **Two stores, the same file:**
     - **App Builder:** a library of document templates in the local workspace
       (`workspace/Document Templates/<name>.pdftemplate.json`, its sample data beside it as `<name>.data.json`). A
       project selects the ones it uses (listed in `Project.json`); a selected template is copied into the generated
       app's Application Support folder (`~/Library/Application Support/<app>/Document Templates/`), where the app reads
       it. Proposed, so an app installed on another Mac has them too: Generate App also puts them in the app's
       resources, and the app copies any that are missing into its Application Support folder on first launch (as the
       Studio installs its runtime into the workspace).
     - **ECM** (and MyDocuments, its client): the templates and their versions in ECM's database schema (`templates`,
       `template_versions`), with drafts and publishing.
     - **Between them:** the same JSON. A template exported from ECM goes into App Builder's library as a file, and a
       file from the library is imported into ECM as a new template.
   - **One gallery:** the starting templates (Standard Invoice, Work Order, Statement ...) are the same set, shipped in
     App Builder's library and in ECM.
   - **One check:** a template is valid when ECM's parser says so (`TemplateSpec::parse`). App Builder's check (FB) and
     MyDocuments' (C++) follow it, held to the same fixtures: ECM's `templates/*.template.json` and their sample data,
     plus a set of templates that must be refused.
   - **One name:** in App Builder these are *document templates* (or PDF templates). App Builder's `src/Templates`, the
     generated app's starting files, are a different thing and keep their name.

## The shape

```
   Imagery MyDocuments Professional (Wt, browser)        an App Builder Professional app (FB, Mac)
      template designer, document browser                   PDF Designer module, ECM browser, Print
                    \                                              /
                     \  JSON:API (templates, versions, assets)    /
                      \  POST /render, /content, /preview        /
                       v                                         v
                         Imagery ECM: headless, no Wt
                         the banded engine, AcroForm filling, storage, versions, previews
                                  |
                         ApiLogicServer -> PostgreSQL
```

- **One template format**, ECM's (`docs/TEMPLATE_SPEC.md` in Imagery ECM, `spec_version` 1). Both designers read and
  write it; ECM renders it. A template designed in MyDocuments prints from an FB app, and the other way round.
- **One engine**, ECM's. No port, so nothing drifts. What a designer shows on its canvas is drawn by the client; what
  Preview shows is ECM's own PDF, so preview is what prints.
- **Drafts never reach callers (templates stored in ECM):** a designer saves a new template version (JSON:API, `template_versions`), previews it
  by pinning that version on `/render`, and publishes it (`templates.published_version`). ECM already works this way:
  "renders never silently follow a draft" (ECM's service contract, section 3).

## What exists in ECM today, and where each part goes

| Part | Today | Goes to |
|---|---|---|
| The banded engine (`render/`: spec, expressions and filters, the band walk; PDFGen; barcodes) | Wt-free library, tested | stays in ECM |
| AcroForm import and fill (PoDoFo) | Wt-free library | stays in ECM |
| The 7 endpoints (`/render`, `/content`, `/documents`, `/files`, `/preview`, `/access-tokens`, `/mcp`) | `Wt::WResource`s on Wt's server, about 2,200 lines, lightly coupled (11 to 18 `Wt::` uses each) | stay in ECM, on a small embedded HTTP server (for instance cpp-httplib, MIT, one header) behind a request / response adapter; the contract unchanged |
| The console (13 pages, about 3,800 lines: documents, templates and the JSON template editor, render queue, clients, settings) | Wt | removed. Templates and documents: the clients. Clients, tokens, settings, the render queue: ALS's own admin app and a command-line tool (a token is shown once, never in a browser) |
| A visual designer | none (ECM's TODO planned pdfme for overlays and a band editor) | new, in both clients |

**What dropping Wt buys:** a server with one job, and a licence choice. Only files that include Wt are GPL-2.0-only
(the suite's licence rule), so an ECM with no Wt can be licensed commercially: the engine stays unshareable.
MyDocuments links Wt, so its Professional edition is GPL-2.0-only like the rest of it: its source is offered to whoever
receives it. The value sold is the service it uses (ECM) and the support, not secrecy. (`NOTICE` in each repository.)

## The FB module: PDF Designer for FutureBasic (Professional)

Three parts, all FB, in the generated app:

| File | What |
|---|---|
| `ECM Client.incl` | the connection: ECM's address and a service token (the Keychain), `ECMRender( code, data, version )` -> the PDF's data, `ECMTemplates`, `ECMTemplateSave` (a new version), `ECMTemplatePublish`, `ECMDocuments`, `ECMContent`, `ECMPreview` (thumbnails); answers through a completion fn, as `App Data` does |
| `PDF Data.incl` | the data format: `PDFDataNew( template )`, `PDFDataSet( data, path, value )`, `PDFDataAddRow( data, list )`, `PDFDataCheck( template, data )` |
| `PDF Designer.incl` | the designer window (below), saving into ECM |

Plus the Print button on a Form: Print, Save as PDF, Share, File in ECM (`archive: true`). Generated apps never check a
licence (`Licensing Design.md`): the licence gates App Builder's Reports page and generating the module into an app.

### The designer (in the FB app and in App Builder)

One window, ECM's template model made visible:

- **The page,** at its size and margins, the bands stacked on it (page header, report header, detail heading, detail,
  report footer, page footer), each with its name in the left gutter and a handle to drag its height.
- **The palette:** Text, Field, Line, Box, Image, Barcode. Drag one onto a band. A Field is a text element whose text
  is `{{path}}`.
- **The data panel:** the template's data format as a tree (in App Builder, the entity, its parents and its child
  lists from the model). Drag `customer.name` onto the page: a Field. Drag `items` onto a detail band: its source.
- **Selecting and moving:** click, shift-click, a rubber band; arrows nudge one point, shift-arrows ten; a grid to snap
  to (off, 1, 4, 8 pt); align left / right / tops; same width. Undo and redo.
- **The inspector:** position, size, font, size, colour, alignment, wrap, the text or binding with its filters from a
  popup (`currency`, `date:`, `number:`, `default:`, `truncate:`, `yesno:`, `upper`), visible if / hidden if.
- **Preview:** ECM renders the draft with the samples (or a data file), shown in a `PDFView`.
- **The check:** ECM's parse rules (a detail heading naming no detail band, a wrap with no width, an element past its
  band) listed under the page; a click selects the element. ECM refuses an invalid version on save, so the check only
  saves a round trip.
- **Save** writes the template into App Builder's library (`workspace/Document Templates/`); **Use in This App** selects
  it for the open project (copied into the generated app's Application Support folder at the next Generate App).
  Import from ECM / Export to ECM move a template between the library and an ECM. (MyDocuments' designer, on templates
  stored in ECM: Save makes a new version, Publish makes it the one callers get.)

The canvas is FB: a view subclass answering FB's view events (`_viewDrawRect`, `_viewMouseDown`, `_viewMouseDragged`,
as FB's own `Graphics/CG/DotView.fb` example does), drawing text, boxes, lines and images with FB's AppKit calls
(`AttributedStringDrawInRect`, `BezierPathFillRect`, `BezierPathStrokeLine`, `ImageDrawInRect`). Barcodes are drawn
as placeholders on the canvas; Preview shows ECM's real ones.

## The data format: what a template needs to print

A template is never printed blind. **Every template carries its data format**: the fields it prints, each with a path,
a type and a sample value.

```json
"data": {
  "invoice.number":    { "type": "text",   "sample": "INV-1042" },
  "invoice.date":      { "type": "date",   "sample": "2026-11-29" },
  "customer.name":     { "type": "text",   "sample": "Harbour Marine Ltd" },
  "items":             { "type": "list",   "sample_rows": 12 },
  "items.description": { "type": "text",   "sample": "Bilge pump, 12V" },
  "items.quantity":    { "type": "number", "sample": 2 },
  "items.amount":      { "type": "money",  "sample": 189.00 }
}
```

- **The designer writes it.** Dropping a field, or typing `{{customer.phone}}` into a text, adds the path; removing
  the last use asks whether to keep it. The inspector's Data tab lists the fields with their types and samples. In App
  Builder the format comes from the model (attributes and their types; parents and child lists).
- **Preview uses the samples,** so a template previews before any real data exists (a list repeats `sample_rows`
  times, enough to see a page break).
- **The developer fills it in FB,** by the same paths, with no JSON to write:

  ```
  CFMutableDictionaryRef data = fn PDFDataNew( template )        // an empty fill for this template
  PDFDataSet( data, @"invoice.number", invoiceNumber )
  PDFDataSet( data, @"customer.name", customerName )
  row = fn PDFDataAddRow( data, @"items" )                         // one per item
  PDFDataSet( row, @"description", itemDescription )
  PDFDataSet( row, @"amount", @(itemAmount) )
  ECMRender( @"acme.invoice", data, 0, @fn InvoicePrinted )        // 0: the published version
  ```

- **Export the fill code:** File > Export Data Code... writes `<Template> Data.incl`, an FB function with one
  `PDFDataSet` line per field and a loop per list, each with a `CUSTOMIZE:` comment saying where its value comes from.
  App Builder generates it filled in from the model (`<Entity> Report.incl`).
- **The check:** `PDFDataCheck( template, data )` lists the fields the data lacks or gives the wrong type. ECM prints
  anyway (a missing field prints blank: a missing logo must not stop an invoice); the check is for testing.
- **In ECM:** `data` is a new, additive key in the template spec (ECM ignores keys it does not know today); ECM can use
  it later to check a caller's payload and to preview with samples. Proposed to ECM's spec in its repository.
- **MyDocuments' designer** reads and writes the same key, so the format is the same in both clients.

## From the Page Designer: Save as PDF Template (Professional)

Author, 2026-11-29: "Page designer in the Professional edition is a key piece to selling a usable tool ... but we need
a PDF designer as well ... in page designer, can we have an option to save as PDF template, and then allow the user to
have a shell that they can manipulate: branding it, the layout of the PDF, a single page or a multiple page document,
page numbers."

**The split:** the Page Designer decides *what* a document holds (the driver record, the parents it shows, the child
rows and their relationships); the PDF Designer decides *how it looks* (branding, layout, pages). A page is already
most of a printed document, so a page becomes a template's starting shell in one command.

### What a page becomes

The Page Designer's own example, *Order Entry* (`Page Designer Design.md`): Order (Detail, driver) / Customer (Detail,
the Order's parent) / OrderDetail (List, the Order's lines) / Product (Detail, follows the line chosen).

| Part of the page | In the PDF shell |
|---|---|
| the branding (Project Settings: logo, company, tag-line, copyright; the theme's accent colour) | `page_header`: the logo at the left, the company and tag-line beside it, the document's title (the page's name, "ORDER") and its number at the right, a rule in the accent colour |
| the driver, Detail (Order) | `report_header`, right block: the Order's fields as label / value pairs, two columns, in the Form's order (hidden fields left out) |
| a parent, Detail (Customer) | `report_header`, left block, titled with the part's name ("Customer"): its fields stacked, as an address is |
| a child list, List (OrderDetail) | `detail_header` (the List's columns, in its order and proportions of the page's width; numbers and money right-aligned) and `detail` over the child list (`source`: the relationship's list), a thin rule under each row |
| a Detail following a child row (Product) | no block (a printed list has no "chosen row"): its display field becomes a column of the lines ("Product"), from the row's parent |
| the child list's number and money columns | `report_footer`: a total per column ticked in the sheet (`{{#sum:items.amount}}`), right-aligned under its column |
| (always) | `page_footer`: the copyright at the left, the page number at the right |

A page whose driver is a **List** (Customers) becomes a **list report**: one document for all the records shown (the
search applied), the List's columns in a `detail` band over them, the heading repeated on every page. A **List with
detail** driver asks which: the list, or one document per record.

### The sheet: Save as PDF Template...

Pages view, a page selected, File (or the page's right-click menu) > **Save as PDF Template...**:

- **Name** (the page's name), **paper** (Letter, A4, Legal) and **orientation**.
- **One document per** *Order* (the driver's record), or **the list of** *Orders*.
- **Length:** *Multi-page* (the rows flow onto as many pages as they need, the column heading repeated on each) or
  *Single page* (what fits one page; when rows are left over, the last line says "and 12 more").
- **Page numbers:** none, "Page 1", or "Page 1 of 3"; at the foot's right, centre or left. (ECM's `{{#page}}` and
  `{{#pages}}`: ECM lays the document out twice so the total is known on page 1.)
- **Branding:** the project's logo, company and colour, on or off.
- **Totals:** a tick beside each number or money column of the child list.

**Create** writes the template (with its data format, below) and opens it in the PDF Designer. From there the shell
is the user's: move and resize anything, change fonts and the accent colour, replace the logo, add text and lines,
change the paper or the length, switch the page numbers. Preview renders it with real data.

### The shell keeps its page

- **Data format and samples from the project:** the fields' paths and types come from the page's entities; the samples
  from the project's database (the first driver record that has child rows), so the first preview looks like a real
  document, not placeholders.
- **The template remembers its page** (`"source": { "page": "Order Entry" }`, an additive key). When the page changes,
  the PDF Designer offers **Update from Page**: new fields wait in a tray of fields to place, fields the page dropped are
  listed by the check; the user's layout is never redone.
- **In the generated app:** a page with a template has a **Print** button in its toolbar: the driver's current record
  (or the list as searched), filled by the generated `<Page> Report.incl` and rendered by ECM; Print, Save as PDF, Share,
  File in ECM.

### What ECM needs for it (additive to the spec, proposed in ECM's repository)

| Need | Spec addition |
|---|---|
| Single page | `"page": { "max_pages": 1 }`; rows past the page are dropped, and `{{#more:items}}` (the rows left out) prints "and 12 more" |
| Remember the page | `"source": { "page": "...", "project": "..." }`, ignored by the renderer |
| The data format | `"data"` (above) |
| Three levels (Customer -> Orders -> Lines in one document) | groups: a detail band inside a detail band. Not in ECM yet; until then the shell prints two levels (the driver and one child list) and says so in the sheet |

### Order of work (with the module's)

1. `tools/pdf_from_page_reference.py`: `Pages.json` + the model + the sheet's choices -> the template, written first and
   checked by rendering it with ECM's own command-line renderer (`ecm_render_cli`, which builds without Wt), Northwind's
   Order Entry as the test.
2. The FB port in App Builder (`PDF From Page.incl`), the sheet in the Pages view, then the PDF Designer opens it.
3. Update from Page; the Print button in generated pages.

## The template gallery

New Template... offers starting templates, each with its data format and samples - the same set in App Builder's
library (installed into the workspace with the runtime and templates) and in ECM (a workspace of templates Imagery
publishes):

| Template | From | Shows |
|---|---|---|
| Standard Invoice | ECM | bill to / ship to, items, totals, terms |
| Work Order | ECM | tasks, parts, signatures |
| Statement | new | a customer's open invoices with ageing (current, 30, 60, 90) |
| Packing Slip | new | items without prices, a barcode per line |
| Purchase Order | new | vendor, lines, approval |
| Quote / Estimate | new | lines, validity, acceptance signature |
| Address Labels | new | 3 x 10 on letter (Avery 5160 layout): needs a detail band in columns, a spec addition (`"columns": 3`) in ECM |
| Letter | new | letterhead, a merged body (`wrap`), signature |
| List Report | new | any entity's rows in columns, page x of y |
| Certificate | new | landscape, a border, a name in a large type |

## In App Builder (Professional)

- **Project > Reports:** the designer as a page of the Studio, with the project's model as the data panel ("Order"
  offers `order.*`, `customer.*` its parent, and `items` its Order Details) and the project's ECM connection.
- **Generate:** the project's selected document templates are copied from the workspace's library into the generated
  app's Application Support folder (`Document Templates/`, and its resources, decision 6); `ECM Client.incl` and
  `PDF Data.incl` join the app's runtime (`AppRuntimeFiles`) when the project has a report; `<Entity> Report.incl` per report (fetch the record and what the template uses, fill the data, `ECMRender`);
  the Print button on the entity's Form. With "designer in the app" ticked, `PDF Designer.incl` too, so the app's own
  users can adjust their templates.
- **Rules apply first:** the record prints as the rules left it (its totals computed by LogicBank or ALS, not by the
  template); a template's `#sum:` is for display totals.
- **ECM in Professional:** the project's settings gain the ECM address beside the ALS one; the token is entered once and
  kept in the Keychain (never in `Project.json`).

## Licensing and the offer

**Why it sells (author, 2026-11-29):** "another incentive to upgrade from the Lite edition of App Builder for FB to the
Professional edition, because they get the PDF builder for FutureBASIC at no additional cost. Also available by itself
... per year, so people can embed it in their own applications, with documentation on how to use it." So the module
has two audiences:

- **App Builder Professional users:** included; App Builder generates the reports, the fill code and the Print button.
- **FB developers with their own apps (the module alone, a yearly subscription):** they add `ECM Client.incl`,
  `PDF Data.incl` and `PDF Designer.incl` to their project by hand. They need what the free modules have: a **user
  guide** (install, connect to ECM, design a template, fill it, print; every call with an example), a **sample app**
  (the invoice, step 2 of the order of work), a Help window and a README. The guide is written with the module, not
  after it.
- The site says Professional includes it; the module's own price stays off the site until the author publishes it.

- **Licence bit 10, PDF Designer** (`Licensing Design.md`, Feature bits): in Professional; sold on its own as a
  subscription (a licence for the product `pdf_designer_fb` on the Imagery License Server). It gates App Builder's
  Reports page and generating the module.
- **ECM** is licensed as ECM (its own modules on the License Server, `ImageryEcmModules.h`; the designer bit there
  moves to MyDocuments Professional). An app that prints needs an ECM: the customer's own, or one Imagery hosts.
- **Lite has no server,** so Lite apps do not print through ECM. If Lite needs printing later: a hosted ECM workspace
  per subscriber, or the engine in FB for Lite only (the port was sized: about 1,300 lines of C++ plus barcodes; FB can
  draw a PDF with four `CGPDFContext` calls declared by hand, as `Licence.incl` declares Security's). Not planned.

## Order of work

| # | Where | What |
|---|---|---|
| 1 | Imagery ECM | Plan (its `tasks/TODO.md`), then: the endpoints onto the embedded server; the console removed; the admin CLI; ALS's admin app documented; `data` and `columns` in the spec; the ten templates |
| 2 | Api_Logic_Client | `ECM Client.incl` and `PDF Data.incl`, with `tools/ecm_client_reference.py` (the calls against a running ECM, as `als_contract.py` tests ALS); a sample app printing the invoice; the module's user guide for developers embedding it |
| 3 | Api_Logic_Client | `PDF Designer.incl`: canvas, palette, inspector, data panel, preview, check, save and publish |
| 4 | Api_Logic_Client | App Builder: Project > Reports, the ECM connection, generation, the Print button; licence bit 10 |
| 5 | Imagery MyDocuments | Professional: the template designer and document browser in Wt, on the same ECM calls |
| 6 | later | overlay templates (ECM's `overlay` kind, 501 today) and Acrobat form binding in both designers |

Steps 1 and 5 are other repositories' work: each is planned there first, as their CLAUDE.md files ask.

## Questions for the author

1. **Name:** "PDF Designer for FutureBasic" (working name).
2. **MyDocuments Professional** is new (MyDocuments is free today): an edition sold with ECM, or the designer added to
   the free MyDocuments for ECM customers?
3. **Hosting:** will Imagery host ECM for subscribers who have no server?
4. **Rendering a template the app keeps** (from decision 6: an FB app's templates are files in its Application Support
   folder, while ECM's `/render` today renders only templates stored in ECM, by their code). Proposed: `/render`
   accepts the template itself in the request (an additive `spec` beside `template`, ECM's service contract), so the
   engine stays on the server and the app's files stay the app's. The other way: the app imports its templates into its
   ECM on first use, and renders them by code.
5. **Lite apps:** they have local templates but no ECM; do they print (and how), or is printing Professional only?
