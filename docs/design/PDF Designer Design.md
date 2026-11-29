# PDF Designer Design: printed documents from templates, rendered by Imagery ECM

Status: design, route decided (author, 2026-11-29); nothing built yet. See BACKLOG, *PDF Designer*.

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
- **Drafts never reach callers:** a designer saves a new template version (JSON:API, `template_versions`), previews it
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
- **Save** makes a new version in ECM; **Publish** makes it the one callers get. Open / Save a file too
  (`<name>.pdftemplate.json`), for templates kept in git.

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

## The template gallery

New Template... offers starting templates, each with its data format and samples, kept in ECM (a workspace of
templates Imagery publishes) and copied into the user's workspace:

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
- **Generate:** `ECM Client.incl` and `PDF Data.incl` join the app's runtime (`AppRuntimeFiles`) when the project has a
  report; `<Entity> Report.incl` per report (fetch the record and what the template uses, fill the data, `ECMRender`);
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
