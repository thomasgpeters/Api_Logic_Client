# Development Log

What was done and what was learned, newest first. Commits are on
`claude/dazzling-darwin-awec2o` (Api_Logic_Client unless marked *TXV* = Test_Xib_View).
For the plan see `ROADMAP.md`; for open items `BACKLOG.md`.

---

## 2026-12-12 - LinkedIn campaign: three posts for people new to building apps

- The author: "start a campaign on LinkedIn ... a series of 3 interesting posts" for a new audience, not the FB list.
  `docs/posts/LinkedIn Campaign - Start With Your Data.md`: (1) Don't start with an empty page - AI writes snippets,
  App Builder writes the whole app from your data; (2) Cocoa without the climb - FutureBasic as a way into Apple's
  frameworks, learning by changing a working app; (3) your spreadsheet is already the design - CSV to SQLite to a
  Mac app and a web app. Each with one of the line-drawing videos.
- Checked against what ships: App Builder reads SQLite, not spreadsheets (post 3 names the one `sqlite3` step; a
  spreadsheet import is backlogged); Professional is "coming soon"; rules as sentences left out until tried on a Mac.

## 2026-12-12 - Fix: the Lite desktop app crashed at launch (tiles' tags over FB's limit)

- The author's crash report: EXC_BAD_ACCESS at 0x10c8e0 in `ViewAddSubview`, called from `RecordTilesBuild`. 0x10c8e0 is
  1100000, the first page's tiles tag. FB's tags run 1 through 1000000; over it the number is taken for an object - the
  same fault as the maps at 1400000.
- The tiles move to 800000 + page x 2000 (pages 0 to 59; a page past them keeps its grid); the part navigators of a
  Detail of a set (Professional) from 50000000 to 920000 + page x 400 + part x 4, in the runtime (`App Shell.incl`) and the
  generator (`App Generator.incl`). The row links (2000000) stay: their tag is set and read in Cocoa only.
- New `tools/check_tag_limits.py` (in `run_tests.sh`): a tag constant over the limit fails unless it is one of the
  Cocoa-only ones, the ranges are listed and must not overlap, and the generator's navigator tags must match the runtime's.
- To test on a Mac: regenerate and rebuild the Lite and the Professional desktop apps; both launch, and Grid / Tiles
  switches on a List.

## 2026-12-12 - Notes in Lists: a small symbol, the text beside it

- The author: "i want that field not to display the actual text, but put an ICON (Symbol) for a note and have it popup an
  overlay near the icon that contains the note text and a done button"; "each new generated app should support notes";
  "a small Symbol, not a button with the word". A Text area attribute's List column now shows a note symbol (nothing
  where there is no note); a click shows the note beside it with Done. Web: Web Render.incl `WebNoteCellHTML` (an
  inline SVG), web.js's overlay (follows its symbol as the List scrolls or FB redraws the table; an edited grid's note is
  a text box whose Done sends `edited`), web.css `.fb-note` - every toolkit copy; Web App Pages.incl marks the columns.
  Desktop: XIB Generator's note column (a borderless button, tag 990000), App Shell.incl `ShellNoteColumn` /
  `ShellNoteCell` (the system's `note.text`, on the row links' cell callback), `List Notes.incl` (the NSPopover; the
  button clicked found in Cocoa: FB's DoDialog has no sender and every note button shares the tag).
- Which columns: Type Mapping.incl `TypeMapTextIsNote` recommends Text area for long text named Notes, Note, Comments,
  Memo, Remarks (or ending in one). The length alone tells nothing - the ALS Northwind declares almost every string
  VARCHAR(8000) (the author: "VARCHAR (8000) so that long text. but I dont believe that's right") - so it only rules
  out short columns (under 200). Reference `display_formats_reference.py text_is_note`; browser test in
  `web_toolkit_reference.py`. Test scenario G-33; `features/LIST_NOTES_FEATURE.md`.
- Found on the way: the overlay first closed as soon as it opened - choosing the row scrolls the List, and a scroll
  closed it; it now follows its symbol and closes only when the symbol leaves the view.

## 2026-12-12 - The Northwind DMG with the Lite desktop and web apps

- The author: "add a new DMG to the site for the downloadable Northwind lite web and lite desktop - apps are built".
  `tools/make_example_dmg.sh` finds the project's `WebApp Lite` and its build as last generated (Web Pages.json and
  Model.json as the folder's, built after its sources), and makes dist/Northwind-Lite-Apps-<date>.dmg: Northwind.app,
  Northwind Web.app, both sources (the web source without .app.started, logs, pids), the database in each app and
  source, both signed; the Read Me says how to open the web app (its menu bar Open; no .command in the DMG, which
  macOS would block once downloaded) and whether the two apps share the data (the same CFBundleName, read with plutil).
  `WEB_APP=no` makes the desktop DMG as before. Tried here with stand-ins for codesign, hdiutil, plutil, ditto and
  rsync. `tools/make_site.py` takes `-Lite-Apps-` DMGs too (preferred on the same day) and then describes both apps
  (EXAMPLE_PAGES `lead_web`, `shows_web`, `blurb_web`). Test scenario G-32.

## 2026-12-12 - A web List shows about eight rows and scrolls in its own box

- The author: "lite edition Entities should be constrained to a grid that is large enough for 5 to 8 records, any more
  that that the section should have a scrollbar. this way the details does not get pushed down below the viewing space
  in the window" (the web app; confirmed). web.css: every `.fb-table` is `calc(2.45em + 8.5 * 2.7em)` high at most
  (404px measured in Chromium: a 43px row, a 39px header), its header sticky; 60vh on a phone; beside a map it keeps the
  height the map leaves. web.js `listInView` works for every List that scrolls. Every copy (Runtime, WebToolkit,
  Template, Example). The desktop already keeps the List in its own card with the splitter above the Form.

## 2026-12-12 - A desktop Map no longer crashes the app at launch

- The author's crash report (Professional desktop app, MyNW): EXC_BAD_ACCESS in `-[NSView addSubview:]` from
  `ViewAddSubview` in `RecordMapMake`, at address 0x155cc0 - 1400000, the first map's tag. FB's tags run 1 through
  1000000 (FBHelp, nibview); over it FB used the number as a view. `_recordMapTagBase` is now 980000 (clear of the Row
  Editor's 960001-960400), and `RecordMapMake` checks `MKMapViewExists` before using the map. LESSONS 34; the other
  ranges over the limit are in the backlog. The first run of a desktop Map on a Mac.

## 2026-12-12 - Dates held as text get the date picker; an empty date stays empty on Save

- The author: "in the Invoice screen, there are three (3) dates on Order: OrderDate, RequiredDate & ShippedDate but not
  all have the Date Widget". ALS's Northwind (`NW_with_geolocation.sqlite`) declares OrderDate and ShippedDate
  `VARCHAR(8000)`, RequiredDate `date`; the values are ISO dates, 23 of 830 ShippedDates empty.
- `Type Mapping.incl` `TypeMapTextHoldsDate`: a text column named `Date`, `…Date`, `…_date` or `… date` is recommended
  a date picker and the `date` format (not `LastUpdate`, `Mandate`); the designer's Control choice still wins.
  Reference and cases: `tools/display_formats_reference.py` `text_holds_date`.
- `Binding Support.incl`: a date, time or date-and-time picker over an empty value shows today dimmed (alpha 0.45) and
  remembers it (`BindingDateShown`); `BindingTake…` leaves the attribute out (NULL) unless the user changed it
  (`BindingDateLeftEmpty`). Before, Save wrote today into an unshipped order's ShippedDate, which the rules count.
  The web app already kept an empty date empty (`WebStoredValue`). LESSONS 33.

## 2026-12-11 - A Map stands alone on the web; Lists scroll in their own box beside a map; Model Tags names that clashed

- The author, on the Supplier page (a Map and a Supplier Detail): "the scroll should be on the list embedded into the
  page, not the whole page"; "two sections on the same page, linked 1 to 1, but the bottom is not a single page and
  should be because that's what I set. However that does not mean the designer wouldn't choose a list."
- Web App Pages.incl: a Map part is the map alone, as the desktop's (Record Map.incl puts the map in its List's place):
  its table and pager are built but hidden, still choosing the record, so a Detail following it shows the one record.
- web.css / web.js (every copy): a List after a map, or in another card of a map's page, scrolls in its own box, its
  header sticky; drawn again it keeps its place and shows the row chosen (`listInView`); the focus put back after a
  redraw no longer scrolls the page (`preventScroll`). Browser-tested in `web_toolkit_reference.py`.
- The author, building the same app as a Professional desktop app: "Constant can't be redefined in line 410 of Model
  Tags.incl: productSupplierId". The Product page's Supplier part ("ProductSupplier") and its field Id ran together
  into the Product entity's constant for SupplierId. A part's field constants are now `_<part>_<Field>`
  (`XibOwnerConstantName`; the generated code uses only the part's View / List / ListTable names), and
  `XibTagsUnique` writes a name met twice as a comment. `pages_reference.py` part_constants follows; LESSONS 32.

## 2026-12-11 - Web app (Professional): a Map part's map - Leaflet and OpenStreetMap

- The author: a Supplier page "shown as Map" (the Page Designer suggested it, Supplier has Latitude / Longitude) "but the
  generated app shows the Supplier as a List"; then "web app, add the map with Leaflet and OpenStreetMap".
- Web Toolkit: `WebMap`, `WebSetMapPoints`, `WebSetMapSelected` (Web Widgets.incl), the `map` kind (Web Render.incl),
  `fbweb/leaflet.js` / `leaflet.css` served by the app and `WebUseMapTiles` (Web Events.incl), every copy.
- web.js loads Leaflet only when a page has a map, draws a circle pin per point (theme colours), sends `selected` when a
  pin is clicked, updates the pins in place on a change, and waits for a hidden page's map to have a size.
- Web App Pages.incl: a Map part (display "map", a location in the entity) is a map over its List: a pin per row of all
  the List's rows, a pin clicked chooses the row (page, Form, followers), a row chosen marks its pin.
- Generate Web App keeps "map" (it was turned into a List) and copies Leaflet 1.9.4 (BSD-2-Clause) into Professional apps.
- Tested here: `web_app_reference.py` (the pins), `check_web_app.py` (copies, wiring), `web_toolkit_reference.py` (the map
  in headless Chromium: Leaflet loaded, pins, a click, tiles with a referer and the credit). Not yet on a Mac (W-14).
- Open: a Map following a List of the same entity shows only the record chosen on the web (the desktop shows all).

## 2026-12-11 - Desktop (Lite and Professional): the page action bar as the web app's title row

- The author: "match these recent features in the WebApp to features in the Desktop (Professional)", then "we're going
  to need some features imported into the generated Lite apps as well, but let's see what makes sense and pick what
  will work." `App Shell.incl` is both editions', so: Back a left arrow (`chevron.backward`, *Back to Invoice* its tool
  tip) first in the page action bar, the page's icon and title after it (`ShellSetPageTitle`, the page's symbol kept by
  `ShellAddPage`); New and Delete join Refresh, Cancel Changes and Save on the right. The desktop already had one set of
  page actions and a Save that saves the page together (`AppDataSaveAll`). Lite gets the icon and title (no links: no
  Back). Not carried over: running in the background (a server's need, not a desktop app's); the web's buttons in a
  card's title row (the desktop's bar is the page's, above every card). Checked by `check_app_pages.py`.

## 2026-12-11 - Web: Back (an arrow) in the page's title row; New / Save / Delete in the card's

- The author: "the same thing for the New, Save and Delete buttons. These should be above the section but floating
  right. this will also save space. but only the first entity needs the button, and the scenario I have is two
  editable entities on single forms, and there can only be one record in the resultset. the association dictates
  that." `WebAppBuildForm`: the one set (the page's first edited Form, `WebAppButtonPart`) goes in its card's title row,
  `cardactions` - on the right, as an edited grid's Add Row / Delete Row. Save saves both Forms (`WebAppPageSave`).
- The author: "rather than the word 'Back' can we use an icon Left facing arrow?" Back shows U+2190 (built with
  `StringWithFormat( @"%C", 0x2190 )`, no non-ASCII in the source); its tool tip and screen-reader name "Back" through the
  toolkit's new `WebSetToolTip` (`Web Widgets.incl`; `Web Render.incl` writes `title` and `aria-label`; every copy).

- The author: "I would like to see the back button on navigated paged moved to the same level as the section title but
  floating to left. if the back button is visible, then it should be first and the ICON and Title come after, not
  above to save space on the page". `WebAppBuildPage` builds the title row itself: Back (hidden until a link opens the
  page), the icon, the heading. `web.css` (every copy): the icon is styled by its class (`[class*="fb-icon-"]`), no
  longer as the row's first child, so it keeps its look behind Back. Seen in Chromium with the real web.css.

## 2026-12-11 - The web app runs in the background; one set of New / Save / Delete on a page

- The author: "A generated WebApp should be able to run in the background without the need to keep the window
  opened." `Server Window.incl` (every copy): an accessory app from launch (`AppSetActivationPolicy`, no Dock icon, no
  menus), its control window made hidden (`window -_serverWindow`; the author: "negative tag numbers causes a window
  reference to be hidden"); Show Control Window makes it a regular app while the window is open; closing it only
  hides it (`_windowShouldClose`: NO, `WindowOrderOut`) and puts the app back - the author's Mac, closing the window:
  "Error. Can't find any windows." (FB disposed the closed window, and the 2-second timer then set its labels); a failed start and a reopen from the Finder show the window. Start.command and the README say so.
- The author (a Product page with its Supplier, both Forms): "it gives two (2) sets of buttons ... we only need, and
  only want one set of buttons". `Web App Pages.incl`: only the page's first edited Form gets New / Save / Delete
  (`WebAppButtonPart`); with more than one Form, Save is the page's Save, every changed Form in one transaction
  (`WebAppPageSavesAsOne` -> `WebAppPageSave`). Reference `button_part`, `saves_as_one` in `web_app_reference.py`.

## 2026-12-11 - The Page editor's attribute list scrolls to every attribute

- The author (OrderDetail on Invoice): "It can not scroll down to see all items" - the list showed Discount, Amount,
  Shipped Date and empty space. Cause: the list (a flipped view in a scroll view, its checkboxes made in code) was
  resized for each entity but kept its scroll position, so after a long entity a short one stayed scrolled past its
  first attributes, and with the list fitting there was no scroller to bring them back; its height was also worked out
  before the sheet's layout set the scroll view's size. `PageEditorSizeAttrList` (Page Editor.incl) sizes the list from
  the scroll view as it is, scrolls it to the top (`ScrollViewScrollToPoint`, `ScrollViewReflectScrolledClipView`), and
  runs when the list is filled and again after the layout.

## 2026-12-11 - Northwind with the keys ALS's copy leaves out

- The author dropped Supplier on the Product page and the link list held only "Not linked". Cause: API Logic Server's
  Northwind declares no foreign key for `Product.SupplierId` (nor `Territory.RegionId`), so its model has no such
  relationship; App Builder proposes only what the model declares (the reference proposes "Products to Suppliers" on a
  Northwind that declares it). `samples/Northwind/add_missing_keys.py` writes `NW_with_keys.sqlite`: both keys added,
  integrity_check ok, no row breaking a key. `genai-logic create` on it gives `Product.Supplier` / `Supplier.ProductList`
  and `Territory.Region`, and `tools/models_py_reference.py` reads both relationships.

## 2026-12-11 - The Professional page: the brochure's screenshots, the PDF up top, licences soon

- The author: "add the new images to the Professional edition webpage, and allow people to grab the PDF. License for
  Professional available soon." `tools/make_site.py` shows the five screenshots from `docs/brochure/images` (`PRO_GALLERY`:
  the Page Designer, the Mac app, Generate Web App, the web app, Lite) under One design, three apps; the PDF's button is
  beside the edition buttons at the top as well as under the pictures; a note says Professional licences will be available
  soon, and the disabled button reads "Professional licence: available soon" on every App Builder page.
  `tools/check_site.py` checks the pictures, the PDF before the first heading and the note.

## 2026-12-11 - The site's home page: App Builder first, the two-page PDF beside the test guide

- The author: "we need to move App Builder up in the front page above the Free modules". The home page now shows
  App Builder for FutureBasic (App Builder, the example apps, the samples, the PDFs) before the free modules and the
  small examples.
- One Design, Three Apps is on the home page too, a card beside the Test scenario guide (it was only on the
  Professional page). `tools/check_site.py` checks both.

## 2026-12-11 - The site's example zips: no FB build output
- The author built the site on the Mac and merged it (imagery-fb-site 428acba): the example zips held FB's
  `build_temp_*` (its translated runtime) and the built `.app` (Responsive Window 13 KB -> 6 MB). `make_site.py`
  leaves out `.gitignore`'s build output; `check_site.py` checks it (LESSONS 16b). The site rebuilt here, zips back
  to their sizes. `check_site.py` also expects the Lite DMG the build chooses (a release DMG in `dist/` wins).

## 2026-12-11 - Professional's terms: every feature, three tiers, paid yearly
- The author: "Professional includes all Professional features, subscription (monthly) paid annual. three tiers."
- `Licence.incl` names bits 9 (the web app from your pages) and 10 (PDF Designer, coming); `_licenceFeatureCount` 11;
  the Licence page lists both. Professional is `0x07FF` (`licence_reference.py`, `Licensing Design.md`,
  `LICENSING_FEATURE.md`), so a feature that ships later is already in the licences sold before it.
- Pricing: one subscription, three tiers (Starter, Team, Unlimited, by seats), priced by the month, billed yearly
  (`Licensing Design.md`, Pricing). The License Server mirrors the bits and the term (its L40).

## 2026-12-11 - One Design, Three Apps: a two-page PDF on the Professional web app
- The author: "let's put together 2 page PDF available for dowload to highlight Professional WebApp features - show that
  these screens are share between multiple targets (Professional Desktop, WebApp and Lite)".
- `tools/make_pro_brochure.py` writes `docs/brochure/App Builder Professional - One Design, Three Apps.pdf` (Letter, two
  pages, printed by Chromium from HTML): page 1, one project -> Professional Mac, Professional web, Lite (a flow, the
  Page Designer, a table of what every target shares); page 2, the same Invoice page on the Mac and in the browser, the
  web app's features, Lite as the free start. Every claim carries its status (In testing, Available); Professional is
  not on sale. The screenshots are the author's, in `docs/brochure/images/` (save a newer one over it and run again).
- `tools/make_site.py` copies it to the site's downloads and the Professional page offers it (One design, three apps);
  `check_site.py` checks both.

## 2026-12-11 - The web app's menu bar item
- The author, with a screenshot of Imagery LogicBank Studio's menu bar item: "there is a menu added for Imagery Logic
  Bank Studio that shows how I want The WebApp to behave, and it should be added to the menu, with the favicon and
  enable the same types of menu options to start and stop the WebApp, and about window, as well as control window".
- `Server Window.incl` (template, every copy): an `NSStatusItem` (FB's StatusBar / StatusItem toolbox, as FB's
  StatusBarItem example) with `MenuBarIcon.png` and menu 1001: the state line, Open, Stop / Start, Show Control Window,
  Start at Login, About (the standard About panel), Quit (`terminate:`); the control window gains Stop / Start. The
  menu and window are refreshed with the counts every 2 seconds. Its new tags live in the file itself, not in
  `Web App.glbl`: that file is the developer's (copied once), so an older project builds with the new window.
- Web Toolkit (every copy): `FastCGIServerStop` / `HTTPServerStop` cancel the listening sources (their cancel handlers
  close the sockets; Start again is idempotent), `WebStopListening` and `WebListenAgain` in Web Events.incl.
- Start at Login: `SMAppService.mainAppService` in a few lines of Objective-C in the file (FB's ServiceManagement
  header is dated 2026-11-23, newer than many FB installs - the same choice as Licence.incl's Security calls).
- `tools/make_app_icon.py` writes `MenuBarIcon.png` (the ib mark alone, 44 x 44) into the three templates; the
  generator copies it once and lists it as a resource; README.md's tables name it. `check_web_app.py`: three checks;
  `run_tests.sh` keeps the icon identical in the template and the example. Not compiled here: the Mac build is the test.

## 2026-12-11 - The web app's footer: black, the copyright centred
- The author: "can you make the footer black in light mode and center the copyright text." `web.css` (every copy): a
  `--fb-footer-bg` token, black in the light themes and the navigation's #071024 in dark; the footer's texts centred
  (`justify-content: center`, wrapping centred on a phone; Imagery's no longer pushed right). `check_web_app.py`
  checks the token and the centring; WEB_APP_GUIDE, WEB_APP_UAT W-03, WEB_APP_FEATURE follow.

## 2026-12-11 - Milestone posts; the navigation column reaches the footer
- The author: "the screen from top to bottom looks very professional and We have reached a milestone ... can you
  combine these two into a single image (merge at the break between parts) so I can post to the FB list, and to
  LinkedIn. Draft both pieces for me please."
- `docs/posts/Web App Invoice Page.png`: the two screenshots merged where they overlap (606 px, found by comparing the
  rows); `docs/posts/Web App Professional - Milestone.md`: the FB list post and the LinkedIn post.
- Seen in the second screenshot: at the foot of a long page the blue column stopped short of the footer (the page's
  bottom padding sat outside the shell). The room under the fixed footer is now the shell's own padding (`web.css`,
  every copy); the merged image leaves that strip out.

## 2026-12-11 - The web app's cards: actions in the title row, icons, no redundant Open button
- The author: "webapp Invoice Details, has buttons: at bottom, these should be above the grid, and float right.  Title: Invoice Details needs an ICON (recommended), and title : Invoice need an icon as well (recommended).  We do not also need the Open Product button as a separate button, because it's redundant."
- `Web App Pages.incl`: a card's title row (`cardtitle`): `WebAppTitled` (icon + heading) on the left, an edited grid's
  Add Row / Delete Row (`cardactions`) on the right, before the table. The page's title is titled the same way.
  `WebAppIcon`: the recommended icon by words in the entity's name (reference `web_app_reference.recommended_icon`,
  `ICON_WORDS`); `WebAppLinkOnCard`: a card button only for a link with no button in its rows (reference `card_links`).
- `web.css` (every copy): the title row, eight icons as SVG masks in `--fb-primary` on an `--fb-info-soft` square
  (data: URIs, allowed by the CSP's img-src), a compact pager (Max rows beside its field).
- Found in the screenshot: the navigation's buttons scrolled away on a long page (sticky does nothing on an element as
  tall as its container). The sidebar is now sticky with its own height; the shell paints the blue column with a
  gradient the navigation's width (`--fb-nav-width`).
- Checks: `web_app_reference.py --test` (card links, icons), `check_web_app.py` (title row before the table, the icons
  in the port and the CSS, the card links, the navigation in view).

## 2026-12-11 - The web app's frame: full width, header, deep-blue navigation, footer, logos, responsive
- The author: "Do not constrain the page with, let it be full width, and make the stile of the navigation be deep blue
  like the Professional app and let there be a stationary page header and put logout button, user profile (float
  right) and theme in the header, also put a stationary footer with Imagery copyright. We need a customized logo for the
  page header (left)"; "also put the customization logo (default to Imagery logo) into the login screen."; "page content
  should be responsive as well, and resize to the constraints of the container (window)".
- `Web App Pages.incl`: `WebAppBuildHeader` (logo light and dark, title, tag-line; the theme moved here; the user),
  `WebAppBuildFooter` (the project's copyright, Imagery's), `WebAppBrand` (Web Pages.json `"brand"`).
- `Web Data Professional.incl`: `WebDataBuildUser` (initial, name, Sign Out), `WebDataShowUser`,
  `WebDataSignOutClicked`; the user name kept in the session on sign-in; the Sign In card's logo. Lite: an empty
  `WebDataBuildUser`.
- The toolkit's `WebResourceImage` (every copy): a bundle image as a `data:` URI - the app answers with text only and the
  page's CSP allows `data:` images.
- `web.css` (every copy): `--fb-nav-*` tokens (the desktop's `#112854`, `#071024` dark; a purple for Colourful, grey for
  Base), the frame's rules scoped to a page with `.fb-appheader` (the toolkit's own example keeps its look), the logo
  for dark, and the page following the window (navigation width, Form columns at 1280 / 960 px, one column on a phone).
- Generator: `AppWriteLogoPair` (App Generator.incl; `AppWriteSignInLogo` now calls it) writes `HeaderLogo.png` /
  `HeaderLogoDark.png` (and Professional's `SignInLogo.png` / `SignInLogoDark.png`: the sign-in logo, else the logo,
  else Imagery's), listed as resources; `WebGenBrand` writes `"brand"` (reference `web_app_reference.brand`).
- Learned: a rule scoped with `.fb-appheader ~ .fb-shell` outranks the phone's one-column `.fb-shell` rule - the phone
  media query needs its own scoped rule (caught in the 390 px screenshot).
- Checks: `check_web_app.py` (the header and footer, the brand, the user, the logos and resources, the CSS); the
  generated projects lint with the logo files beside them.

## 2026-12-11 - A person's title beside their name (desktop and web)
- The author: "Employee should have title or role that says who that person is."; "go ahead with the title beside the name".
- A lookup's name now carries a person's role: "Fuller - Vice President, Sales". A person: the parent row has a first or
  last name; the role: Title, then JobTitle, Role, Position (any case, "_" or not), not the display column itself, with
  a value. A product, a customer (ContactTitle is not Title) show their name alone.
- One function, `Display Formats.incl` `DisplayLookupName` (in both editions' runtimes and the web's), reference
  `pages_reference.py lookup_name`. Used by List Lookups (a List's cell, the matches, the exact name, the names in a
  message), Binding Support (a Dropdown's items, so the info popover's title too), Auto Complete (its records carry the
  shown name as "~name") and Web App Pages (its own lookup choices now, the name alone kept beside them).
- Typed back as shown, or the name alone, finds the record; the start of it or a part of it (the title too) as before.
- Checks: `pages_reference.py --test` (Fuller, not a product, the display column or an empty title, job_title, typed
  back), `check_app_pages.py` (the port's keys and every place that shows a lookup's name).

## 2026-12-11 - Web app: Start runs the newest build
- The author: "the generated Professional (Web app) still doesn't have the link to the Product page in the Order Detail
  list" (Product's Page Details: Opened from "Invoice · OrderDetail to Product (ProductId) (n : 1)").
- Read through: the reference makes the link (`column` ProductID), and so do the FB generator (`WebGenLinks`,
  `PageLinkRowColumn`) and the runtime (the part's Open Product button and the ↗ in each row). The screenshot had neither,
  so the app serving had no link in its `Web Pages.json`: an older build.
- Found: `Start.command` said "The web app is already running" whenever port 8090 answered, so after Generate Web App
  and a new build the old app went on serving. Start now stops this folder's app when the build is newer than the one it
  started (`.app.started`) or it was started by hand, starts the newest build, says when the build is older than the last
  generation (the bundle's `Web Pages.json` differs), and stops with a message when another folder's app holds 8090.
- Checked by `check_web_app.py` (a newer build restarts, the note, nothing newer: already running).

## 2026-12-11 - Where to customize, said in the generated code (desktop and web)
- The author: "make sure the designer knows where to customize the app with COMMENTS in the CODE once they complete the
  initial design."
- Desktop: the starting files (EventHandlers, Menus, Theme, Rules, App Globals, Windows) already marked each place with
  `CUSTOMIZE:` and README.md had *Where to customize*. The regenerated files that did not say where your code goes now do:
  the bindings (they spoke of "a hooks file" that does not exist), App Associations, Model Tags, the main program.
- Web: found that every hook the developer has (`AppMenusBuild`, `AppMenu`, `AppDialog`, `SessionEnded`) was in
  `Pages.incl`, which Generate Web App writes again - a change there was lost. They move to a new starting file,
  `EventHandlers.incl` (written once, never overwritten), with two new ones: `AppOwnStarting` (after the generated start)
  and `AppPageBuilt` (after the pages are built: add your own widgets and `fn WebOn`). `Pages.incl` calls both and says at
  its top that it is regenerated. `Web App.glbl` marked (every copy); `README.md` written with *Where to customize*.
- An existing web app: Generate Web App again; `EventHandlers.incl` appears beside it (the old `Pages.incl`'s empty hooks
  go with the regenerated one).
- Checks: `check_web_app.py` (every hook in EventHandlers with a CUSTOMIZE: comment; Pages.incl defines none; the build
  order; README), `check_app_pages.py` (every regenerated file points to yours; every file of yours is marked).

## 2026-12-11 - Links that work generically (the web app and the desktop app)
- The author: "We need to try everything with different scenario. Supplier, Shipper, Order and Employee"; "generically,
  the links in a app should work"; "if many to may target is a form, then have navigation over record set of targer
  entity list, if target is a list or tiles, or mapView, then show thos target related items in that view"; "rules
  should apply to both Professional (desktop) app, and Professional (web) app".
- Reference: every pair of Northwind tables and every link the designer offers between them is made and followed (120
  links, four kinds: parent, children, same, through), each against SQL (`web_app_reference.py`). A self-relationship is
  offered (an employee's manager, their staff: "Employees to Employees (whose ReportsTo it is)"); through records
  (`page_link_records`); `part_navigates` (a Detail of a set gets the navigator); `empty_key_message` (author: "When a
  Person (Employee) has no manager, he is the Leader (CEO) maybe": Open Manager from Fuller says he is at the top).
- Already so, now tested: a link only to a page designed; without one the key stays a Dropdown / Auto-complete.
- Web: `Web Generator.incl` writes `through` (parts and links) and `navigator`; `Web App Pages.incl` reads every part's
  records in one place (`WebAppPartRecords`: through a join table - its rows, then each target - or the filter); a page
  opened through a join table keeps its source record (read again after a save); the record navigator on any Detail
  of a set (`WebAppNavRead` / `NavGo`, ids `p<page>_<part>_first` ...). Designer (FB): self-relationships offered,
  `PagePartNavigates` in Page Parts.incl.
- Found: the reference's `same` filter compared whole records (NULLs never equal); the runtimes compare keys. Fixed in
  the reference.
- Desktop (Professional): `Page Links.incl` `PageLinkThroughRecords`; `App Generator.incl` writes `through`, `self` and
  `navigator` into the links and associations, `AppLinkPick` / `AppJoinTable` (the join table read with the records),
  `AppEmptyKeyMessage`, `AppPartNavClicked`; `App Shell.incl` `ShellCardNavigator` / `ShellCardNavigatorSet`. Checked by
  `check_app_pages.py` (PD-1c), which also checks the designer's self-relationships (`Pages Model.incl`).
- Caught by the generated code's lint: `if ( a ) then if ( b )` on one line cannot open a block in FB; nested blocks.

## 2026-12-11 - The web app: links between pages, the navigation down the left
- The author, on the MyNW web app's Invoice page: "user can not navigate to Product from the Invoice Line. Navigation
  from page to Page should be a left hand navigation, not buttons along the top. The Product page navigation should not
  be visible when the link is associated with detail row item." The desktop's PD-1 / PD-1b, on the web.
- `Web Pages.json`: `inNav` (`pages_reference.in_navigation`; page 0 when none is) and `links` (`{fromPart, page,
  title, how, fks, parentKeys, column}`), from `web_app_reference.web_links` and the generator's `WebGenLinks`
  (`AppPageInNavigation`, `PageLinkRowColumn`). Lite pages: all in the navigation, no links.
- Web Toolkit (every copy): a table column's `"link"` draws a small button beside the cell's value (`data-fb-link`);
  `web.js` sends `linked` `{row, column}` without choosing the row; containers `shell` and `sidebar` in `web.css` (one
  column on a phone). `web_toolkit_reference.py` clicks the button in Chromium.
- `Web App Pages.incl`: the frame is `nav` (sidebar, only the pages in the navigation, the theme under them) beside
  `main`; a part with links gets Open <Page> buttons and its table the row button; following a link keeps the target's
  filter (`WebAppLinkFilter`, read by the driver through `WebAppPageFilter`), pushes the page left on a trail and shows
  Back; Back shows that page as it was left; a page's button drops the trail and the filter. No record: "Choose a row
  first: the page opens on it."; changes not saved: "Save this page's changes first." (as the desktop's S-48).
- The simplified diagram of the Professional web app: `docs/design/Web App Professional.svg` (`tools/make_web_app_svg.py`).
- Checks: `check_web_app.py` (the keys written and read, the shell, the links, Back, the filter, every copy identical),
  `web_app_reference.py --test`. Not yet run on a Mac: Generate Web App again (WEB_APP_UAT W-12).

## 2026-12-11 - The web app no longer crashes on a page with a table
- The author's crash report (the generated Professional web app, MyNW): `-[__NSArrayM intValue]: unrecognized selector`
  in `NumberLongValue`, from `WebCommonAttributes` (`Web Render.incl`), rendering a page. A table's `columns` prop is
  its column list (an array); the web Form's columns (2026-12-11) stored its count under the same name, and the common
  attributes read `columns` as a number on every widget. Every page with a table crashed (Lite too).
- Fix: `data-fb-columns` only for a container (the form `WebSetFormColumns` sets it), in all four identical copies
  (`src/Runtime`, `src/WebToolkit`, its `Template`, `src/WebToolkitExample`). `span` and `selected` checked: numbers
  wherever set. `check_web_app.py` checks the guard; LESSONS_LEARNED 31. Not yet run on a Mac: Generate Web App again.

## 2026-12-11 - The Pages canvas a step darker than its cards (light mode)
- The author: "in light mode, the canvan should be slightly darker than the cards, and the border on the cards slightly
  darker than the background canvas. not too dark, please". `Branding.incl`: `StudioCanvasColor` (light: sRGB
  0.955 / 0.958 / 0.965; dark: the content black, unchanged), `StudioOutlineColor`'s light value an opaque soft grey
  (0.83 / 0.835 / 0.85, was the system separator). `Page Designer Canvas.incl`: `PagesCanvasBackground` fills the canvas
  and the scroll view; the cards keep `PagesCanvasPaper` (white). Dark mode as before. Not yet seen on a Mac.

## 2026-12-11 - Professional 1.0: release notes and the site's Professional page
- The author: "yes, write the release notes and site page". `docs/RELEASE_NOTES.md` opens with "Professional 1.0": what
  Professional adds over Lite, each feature labelled from `docs/PROFESSIONAL_FEATURES.md` (*verified on a Mac*: the
  data layer, sign-in, the page designer's Invoice page; everything else *in testing*), what is not in 1.0 (`include=`,
  the stale-record message, rules exchange, flow diagram, PDF, mobile, roles).
- `tools/make_site.py`: `professional_news()` reads that section; the Professional page shows "Professional 1.0" above
  "What Professional adds". The editions table: links between pages and the Map part *In testing*, the page flow
  diagram *Planned* (was one row "In development"), One New Project added, the ALS sources widened; the App Builder
  page's "Start from" says a SQLite project stays Lite. Professional stays "Coming Soon" (`APP_BUILDER_RELEASED` False).
- `docs/PROFESSIONAL_FEATURES.md`: PD-1 links, the Map part and the simplified P1 brought up to date.
- Checks: `check_site.py` (the Professional page shows the release and every bullet, still not on sale); `run_tests.sh`.

## 2026-12-11 - One New Project; the edition follows the model's source
- The author: "is it really necessary have two menu items under create? It seems to me that we should just have a
  single create project ... Pro has the Page Designer, and Lite doesn't. When there is no Professional license, then
  it is just Generate Project." Then: "SQLlite database is naturally a lite edition project and does not have Page
  Designer feature."
- *Project > New Project...* (⌘N) replaces the Create submenu (`_mCreate`, New Lite Project / New Professional
  Project). The page is headed New Project: from a SQLite database (Lite), or **From an API Logic Server Project...**
  (shown with the licence) to the ALS page, also headed New Project (Professional). The crumbs say New Project.
- Model > Open SQLite Database... (a second way to start a project from SQLite) and the hidden Open API Logic Server
  Metadata... are gone, with `OpenSQLiteDatabase` / `OpenMetadataFile`; the Model menu starts at Show Model Diagram.
- The edition already followed the source (`Project.json` `edition`, set by an ALS project, cleared by a SQLite
  one); unchanged. Without a Professional licence Generate says *Generate App* / *Generate Web App*; with one, it names
  the open project's edition as before.
- USER_GUIDE section 4 and the menu table, TEST_SCENARIOS (S-29, S-30, S-31, A-02, the page scenarios), Editions
  Design P1. Not yet on a Mac.

## 2026-12-11 - include= parked for Professional 1.0
- The author: "this is a big change, but I need v1.0 out the door", then "yes, undo it - Professional 1.0". The web
  half (9a02df6, below) is reverted; the desktop half, unfinished, is `docs/parked/desktop-include.patch`. BACKLOG says
  how to resume. `run_tests.sh` keeps naming the check that failed.

## 2026-12-11 - include= for the Professional web app (in progress, 9a02df6; reverted for 1.0)
- The author: "ALS API let you specify what relationships you want returned in a single response ... optimize the API
  calls ... in both the desktop (lite & pro) as well as Web apps"; then "Lite does not need the join, let's keep
  advanced features in the professional edition".
- Studied on a real ApiLogicServer Northwind here (SAFRS): `include=` puts to-one parents and to-many children in
  `included`; a to-many is cut to `page[limit]` unless `page[<rel>][limit]` is set (`meta.total` tells); `fields[T]`
  trims that type everywhere, so never for the entity asked or a child taken whole; a bad relationship fails the whole
  request (400), so the apps fall back to a plain read; included records carry no S_CheckSum. Northwind's designed pages:
  5 requests with include=, 17 apart (`tools/als_include_reference.py --test`).
- Web Data Professional.incl `DataFetchWith`; ALS Client.incl `ALSIncludeQuery` / `ALSIncludedRead`; Data Model.incl
  `DataRelationshipNamed` / `DataChildrenWith`; Web App Pages.incl reads the driver with its children and keeps the
  parents' names per session. Lite's `DataFetchWith` is a plain `DataFetch`. The desktop Professional app is next.

## 2026-12-11 - The web app's Form as the desktop's: columns, labels beside fields; the lookups filled
- The author, with screenshots of both apps: "needs tightening-up and not just single column form elements, but 2
  column and 3 column as well. also please review the screen shots for other differences between the WebApp and the
  Desktop professional app."
- Web Toolkit: `WebSetFormColumns( session, form, columns, labelChars )` - `data-fb-columns` / `data-fb-labels` on the
  form; web.css lays it out with CSS columns (filled down, as the desktop's XIB), each field a grid of label and input,
  the label right-aligned with a colon; numbers to the right; a read-only value plain; 3 -> 2 columns under 900 px, 1 on
  a phone. No inline style (the toolkit's Content-Security-Policy allows none). Grid cells plain until hovered. All four
  copies identical.
- Model.json carries `formColumns` (XIB Generator.incl); `WebAppFormColumns` (Web App Pages.incl) uses it, else the
  desktop's rule by field count (reference `web_app_reference.form_columns`).
- Customer ID and Employee ID were empty: a Form's lookup choices were read once, when the page was built - before
  sign-in, so ALS gave none (the grid's product names are read with its rows). `WebAppFillLookups` reads them again
  when the page loads until they have records.
- The navigator: "Invoice 8 of 830" (the page's title), as the desktop's.
- Checked: the layout rendered in headless Chromium (3 and 2 columns, a phone); `check_web_app.py`, `web_app_reference.py`.
  The other differences found are in the backlog.

## 2026-12-11 - The generated web app runs from the FB editor ("Could not launch")
- The author (Web App Professional generated, Run in the FB editor): the build succeeded, then `Could not launch
  "MyNW.app" at this path: .../WebApp Professional/MyNW.app`. FB builds `<project>.app/Contents/MacOS/<project>`;
  the `Info.plist` template named the executable `WebApp`, so macOS found none.
- Fix: `WebGenNameInfoPlist` (Web Generator.incl) sets `CFBundleExecutable` and `CFBundleName` to the project's name on
  every Generate Web App, after the templates are copied (the template is copied only when missing, so an app generated
  before is put right too). The template's own name is now `Web App` (its project, `Web App.fbeproj`), in `Info.plist`
  and the LaunchAgent's path, in `src/Templates/Web` and `src/WebToolkit/Template` alike.
- Checked: `check_web_app.py` (the template names its project's executable; the generator sets the name after the copy;
  the simulated app's Info.plist names Northwind).

## 2026-12-11 - The Professional web app: no crash, and a word when the API Logic Server is stopped
- The author: the page came up unstyled, then the app crashed (`objc_release` in `objc_autoreleasePoolPop`); "we need
  to not crash, if the ALS is not running. I stopped the service". The Build Log's three warnings were the cause (and
  were wrongly called harmless in the entry below): FB compiles Objective-C without ARC, so `__bridge_retained` retained
  nothing and `CFAutorelease` released `WebDataSyncRequest`'s already-autoreleased answer a second time - every request,
  answered or not. The pool's drain freed it twice right after the page's HTML went out, before the browser asked for
  `web.css` and `web.js`: hence the unstyled page.
- Fix: the answer is returned as it is (autoreleased once); the handler's data and error text are kept with
  `CFBridgingRetain` (a real retain) and released once in the dictionary - without that, the session freed them when
  the handler returned. A request with no answer at all records `WebDataServerProblem` ("The API Logic Server at ...
  did not answer ... Start it, then reload this page."), shown on the part's message band after its records are read
  and cleared once the server answers again; Lite's is always empty. The MapKit Points Test's casts too.
- Guards: `fblint` reports `__bridge_retained` / `__bridge_transfer` in code; `check_web_app.py` checks the request's
  memory and the message. Shown here with GNUstep under manual reference counting: the old pattern dies at the pool's
  drain, the new one drains cleanly (the request itself needs a Mac: NSURLSession).

## 2026-12-11 - Map view: a page's Map part (Professional), linked both ways with a List or Tiles
- The author: "I want a mapview for the generated apps, we'll need geo-location data in the Customer, Shipper & Supplier
  tables"; "the MapView should be a first-class section and the App Builder should suggest Map-View when it finds
  geolocation data in that entity. Professional edition only"; "a list and a map below. Map has all the points, but
  highlights the selected item in the list"; "selecting an item on the map should also highlite the same item in the
  list, and scroll to it".
- Data: `tools/geo_locations.py` (every Northwind city placed; the shippers invented in Portland, marked), the SQL for
  ALS and classic names, `samples/Northwind/NW_with_geolocation.sqlite`.
- Studio: Shown as **Map** (fifth kind); location columns found by name (`PagesLocationKeys`, in Page Parts.incl because
  the generator builds before Pages Model.incl); suggested in the item's title and chosen for a new listing part; refused
  without a location; read-only; teal on the canvas. Reference first (`pages_reference.py`: `location_keys`,
  `suggested_display`, `part_mirrors_driver`, `map_shown`).
- Generated app: `Record Map.incl` (Professional apps only, MapKit through `Tlbx MapKit.incl`): the map over the part's
  List, pins, a pin chooses its record (row selected and scrolled to on its page, tile ringed and scrolled to), the
  record chosen selects its pin and the map pans to it. A Map following the driver by *same* shows all the driver's
  records. The first design, a third segment on the Grid / Tiles switch, was reverted before commit.
- Checked: `check_app_pages.py` (three designed pages with Maps, linted with the Professional runtime; no map code in
  Lite), `pages_reference.py`, `geo_locations.py --test` (new in run_tests). Not yet on a Mac: S-49, after the MapKit
  Points Test.

## 2026-12-11 - Release 1.1 prepared; signing and the Mac App Store assessed
- The author: "let's build the DMG once more... then we need to figure out how to get it into the AppStore, and get
  it signed as well."
- `VERSION` 1.1; `docs/RELEASE_NOTES.md` 1.1 (the web app on its own, Start / Stop, one folder per edition, the
  progress sheet, the web app guides). `make_dmg.sh`: the DMG's Read Me says "notarized by Apple" when it was, and the
  Open Anyway steps only when it was not.
- `docs/design/Distribution Design.md`: the one-time Developer ID and notary profile steps, the release command, the
  checks; the Mac App Store from Apple's App Review Guidelines (2.4.5 read word for word): sandbox, no licence keys
  (Professional as an in-app purchase - FB's toolbox has StoreKit), git, quarantine, packaging. Apple's App Sandbox and
  notarization pages could not be read here (JavaScript): those points are marked to check on the Mac.

## 2026-12-11 - Fix: Edition.incl did not translate ("= EDITION_LITE")
- The author's Build Log: "Unknown variable, command or Toolbox name in line 63 of Edition.incl" and "Returned value of
  EditionOfProject () is always 0" nine times; "please be more careful, even if it takes longer".
- Cause: the folder-per-edition fns were inserted inside `EditionOfProject`'s last line (`end fn` | ` = EDITION_LITE`).
  Fixed; `fblint` now catches both halves of such a split (LESSONS 13b), run over every FB file: no other case.

## 2026-12-11 - The web app's user guide and UAT guide, screenshots to come
- The author: "we need a user's guide and UAT testing guide for users to begin testing and learning. need screen
  snippets (let me help is that makes sense, I can add the pics, and you just provide the place-holders."
- `docs/WEB_APP_GUIDE.md`: generate, build, Start, the pages, paging, records, Professional's sign-in, designed pages,
  edited grids and the one Save, Stop, a server, troubleshooting (the messages as the app and the scripts write them).
- `docs/WEB_APP_UAT.md` -> `docs/WEB_APP_UAT.pdf`: twelve scenarios, W-01 to W-12, in the test guide's format.
  `make_test_guide.py` takes `--source` and `Screen: images/x.png | caption` lines (the picture under the steps, or
  "not taken yet").
- `tools/make_screenshot_placeholders.py`: a grey placeholder for each of the 17 pictures, named for the screen; the
  author saves the real screenshot over it. It never overwrites a file; `--check` (run_tests) fails on a missing one.

## 2026-12-11 - The web app runs on its own: Start / Stop, its own HTTP server; one folder per edition
- The author: "is there a CLI?"; "the Web app should have all the content needed built into the app, so we can run it as
  a developer in dev mode (self-contained) no?"; "yes, add the start and stop scripts so I can just run it"; "lite
  edition should also get the start cmd, and stop cmd"; "the lite edition should not over right the Professional
  edition app ... they should be different names"; "fix the margin in the generate Web app dialog".
- **The app answers browsers itself.** Its pages, `web.js` and `web.css` were already inside it; only HTTP came from
  nginx. `Web Server.incl` gains an HTTP core (portable C between markers): a request becomes the parameters nginx would
  pass, so `WebRequestArrived` answers it unchanged; `HTTPServerStart`, `WebServeBrowsers( port )`. The template's server
  window serves browsers on 127.0.0.1:8090 and nginx on 9010; Open in Browser opens 8090. Every copy of the toolkit
  updated (toolkit, template, runtime, the Orders example). `tools/check_http_core.py` (in run_tests): 35 checks.
- **Start.command / Stop.command**, generated in every web app folder: Professional's API Logic Server started from its
  project when it does not answer (looked for from Project.json `alsSource`, up four folders; its venv's python), the
  newest built `.app`, the browser on 8090; Stop quits the app and stops what Start started (and nginx when its pid file
  is there). `check_web_app.py` runs both here with stand-ins; caught three slips on the way (LESSONS 15-17: `&&` with
  `&`, GNU xargs, a proxy on curl).
- **One folder per edition** (`Edition.incl` `EditionFolderName`, `EditionFolderURL`): `FBapp Lite/` / `FBapp
  Professional/`, `WebApp ...`, `Tests ...`; a project's earlier single folder is moved to the edition that built it
  (known by `App Data Professional.incl`, `Web Data Professional.incl`, `App Tests Professional.incl`).
  `make_example_dmg.sh` looks in `FBapp Lite`.
- **The Generate sheet:** the bar and Done span the sheet inside its margins (constraints to the stack's width, not a
  fixed 400); a long message wraps; the sheet grows to fit at the end.
- `Server Window.incl` is now written on every generation (nothing of the app's own in it), so existing web apps get
  the 8090 server.

## 2026-12-11 - PD-1b: a link's button in the rows; Back shown, and from what was read
- The author (Invoice -> Product): "the product page should link from the invoice row, a small button next to the
  product name would be good. the back button on the transition page is missing, and when going back, the system should
  not re-query the API, because the content is already there."
- **A row's link button:** a link from a part to its parent's page through one key (Order Details -> Product by
  ProductID) gets a 24-point column "link<Fk>" right after the key's column in the part's List XIB (at the end when the
  part does not show the key; `Page Parts.incl`: `PageLinkRowColumn`, `PagePartRowLinks`; `XIB Generator.incl`:
  `XibListLinkColumnElement`), a borderless `NSFollowLinkFreestandingTemplate` button in each row. The generated page
  calls `ShellRowLink( table, @"linkProductID", linkTag )`; App Shell's custom cell callback tags each row's button with
  its link and row (2000000 + (link - 65000) x 10000 + row) because the app's DoDialog is given no sender (FB's example
  uses `TableViewRowForView( tag, obj )`); FB's toolbox has no ViewSetTag, so the tag is set in Cocoa.
  `AppPageLinkClicked` chooses that row first, as a click on it would, then follows the link as the card's button does.
- **Back:** `ShellActionButton` makes the page actions off until `ShellSetActions` says which apply, and Back is not one
  of them: it was made off and never turned on. `ShellSetBack` now enables it, sets its alpha and brings it to the front
  of the bar. If it still does not show on the Mac, that is the thing to report (with how the page was reached).
- **Back without asking again:** the trail's entry keeps the part and the record row the link was followed from;
  `AppPageBack` keeps the entry (`gAppPageReturnTo`); `AppPageShown` shows the page from `gAppPageRecords` when the
  driver's and every part's entity are there (`AppPageAllRead`): no list, no lookups, no parts' requests; then
  `AppPageReturnRow` chooses the row again. A page whose records are not all there reads as before.
- Reference: `pages_reference.py` (`row_link_column`, `part_row_links`, `row_link_tag` / `row_link_decode`,
  `back_from_cache`, the trail's part and row); `check_app_pages.py` checks the generated wiring, the row click and Back.
  S-48 steps 5 and 5a.

## 2026-12-11 - App Builder for FutureBasic 1.0 (Lite) released
- The author built `App-Builder-for-FutureBasic-Lite-1.0-2026-12-10.dmg` with `tools/make_dmg.sh` (1.7 MB, ad hoc signed;
  sha256 637b902a...0cf2 for the first build) from main 1a55e2a (#118 PD-1 links, #120 the for ... in build fix) and
  published it on the site. Tag `v1.0` on 1a55e2a (pushed from the author's Mac: tags cannot be pushed from a session).
- Next: the posts (FB list, LinkedIn, ALS community), then Professional 1.0.

## 2026-12-11 - Pages canvas: card outlines visible in dark mode (branch `claude/web-paging-grids`)
- The author: "the Page tiles have a border in dark mode they're not bright enough. The selected page is bright enough".
  The cards were outlined with the system separator, white at about 10%, lost on the black paper. `StudioOutlineColor`
  (Branding.incl): the separator in light mode, a mid grey (0.45) in dark mode; the cards and the connectors' labels use it.

## 2026-12-11 - Build fix: for ... in over a cast (branch `claude/web-paging-grids`)
- The author's build of the Studio after #118: "Arithmetic variable expected in line 551 of App Generator.incl: for link in
  (CFArrayRef)links" (and 615, with the `next` that follows each). FB's `for ... in` takes an array variable only; the
  cast now goes into a `CFArrayRef` local first (`AppPageIsLinked`, `AppDesignedLinks`). `fblint` reports the pattern
  (Coding Rules 22, LESSONS build 13).

## 2026-12-10 - PD-1: Open <Page> from a row, and Back (branch `claude/web-paging-grids`)
- The author: "yes, build the Open Product link and Back" (Invoice -> Order Details -> Product, opened from ProductID).
- Reference first: `tools/pages_reference.py` `in_navigation`, `app_page_order`, `app_links`, `open_link`, `trail_back`
  (tests: Invoice's Order Details opens Product on its ProductID; Back returns to the order).
- App Shell: `ShellAddPage`'s nav flag (pages opened from another leave the bar unless `inNavigation`), `ShellCardLink`
  (the button on the source part's card), `ShellSetBack` (the Back button; New / Delete move right).
- Generator: the app's pages in bar order, then the links resolved (parent / children / same; through links not yet);
  `App Pages.incl` gains `AppPageLinks`, `AppPageLinkClicked` (a row must be chosen, the page not changed), `AppPageBack`,
  and `AppPageFilterShown` applies `PageLinkRecords` for the link followed.
- Studio: Page Details' "Also in the app's navigation bar" (`_peInNavCheck`, dimmed while Opened from is none).
- Checks: `check_app_pages.py` (the links, the bar, five PD-1 checks), lint of both generated modes; S-48 in the test
  scenarios. Not yet: the row's right-click item, through links, the web app's links.
- Learned: a fn's generated text must stay under FB's 2000-character line (split the appends); `@YES` is not FB
  (`fn NumberWithBool( YES )`) - fblint caught both.

## 2026-12-10 - "Control 700000 does not exist" on a designed page (branch `claude/web-paging-grids`)
- Reported: a Professional app with pages Invoice, Place Order and Product (Product opened from Invoice's OrderDetail.ProductId,
  one Detail part with a footer); choosing Product in the navigation bar: "Invalid tag. Control 700000 does not exist in
  window 2. (ViewSetHidden)".
- Cause: `Record Tiles.incl`'s `TilesPageLong` made an entry for any page it was asked about, so a page with no tiles
  (Invoice, page 0) got one when it was shown; showing the next page hid "the other pages' tiles", among them page 0's at
  `_tilesTagBase` = 700000, never made. And the tiles' range (700000 + page x 2000) overlapped the card footers'
  (700000 + a part's tag, 710000-739999), so a footer and a tile could share a tag from the sixth page on.
- Fix: a read makes no entry, and only pages whose tiles were made have theirs hidden; the tiles move to 1100000 (clear of
  the cards, titles, footers and the Row Editor). `tools/check_app_pages.py` checks both: the ranges apart, and no entry
  for a page without tiles.
- Not built yet, backlogged under PD-1: the link from the OrderDetail row to the Product page, with Back; until then a
  page opened from another stays in the navigation bar so it can be reached.

## 2026-12-10 - Build fix: fabs is C, not FB (branch `claude/web-paging-grids`)

- The author's build of a Professional app: "Bad factor in expression in line 126 of Display Formats.incl: 'fabs'".
  `fabs` -> FB's `abs` there and in three lines of App Tests.incl (the generated test app would have stopped the same
  way). `fblint` reports C math functions in FB code (LESSONS, the build). It found the same in the FlightPlanner
  sample's `Rules.incl` (never built on a Mac yet): `fn fabs` -> `abs`, four `fn fmod( x, 360.0 )` -> `FlightWrap360`.

---

## 2026-12-10 - Release 1.0 (Lite): the version, the release notes, the posts (branch `claude/web-paging-grids`)

- Author: "let's get a DMG of a new light edition and let's see if we can get some marketing out there and release
  version one. I'm hoping that other people will grab it not just the FutureBASIC guys on the list."
- `VERSION` (1.0) at the root: `make_dmg.sh` stamps it into the app's Info.plist (CFBundleShortVersionString,
  CFBundleVersion: FB writes a generic one) and names the DMG `App-Builder-for-FutureBasic-Lite-1.0-<date>.dmg`;
  `make_site.py` takes the newest by date (old date-only names too), shows *Version 1.0* and *New in 1.0* on the Lite
  page from `docs/RELEASE_NOTES.md` (one home for the news); `check_site.py` checks both.
- Posts in `docs/posts/Release 1.0/`: the FB list, and for readers outside it (Show HN, r/macapps, r/sqlite, LinkedIn,
  the API Logic Server community, an article outline). Drafts; the author posts them.
- The DMG is made on the Mac. The announced-vs-built review (`docs/PROFESSIONAL_FEATURES.md`) corrected the site's
  labels and the one-pager: the Rules page and AI rules In testing (they were Planned), declare_logic.py exchange
  Planned (it was In development, and the one-pager said it worked), server-side rules In testing, Generate Web App In
  testing (the App Builder page said "isn't ready yet"); the features built since the first download added as rows.

---

## 2026-12-10 - Display formats: dates, times, money, percentages (branch `claude/web-paging-grids`)

- Author: "figure out when a value is Date, Time, Date-Time, Currency, Percentage and make sure the data is displayed
  correctly in the generated apps, in both the forms, tiles & lists" (`docs/features/DISPLAY_FORMATS_FEATURE.md`).
- App Builder recommends a format from the column's type and name (`TypeMapRecommendedFormat`); the Format popup
  (tag 88, `ProjectDetailView.xib`) overrides it in `Design.json`; Model.json carries `"format"`.
- Runtime `Display Formats.incl` (`DisplayText`, `DisplayValue`); editable Currency / Percentage fields get AppKit's
  number formatter in the XIB; read-only fields, List cells, tiles, grid cells typed back and the web app's tables use
  the runtime.
- Reference and test: `tools/display_formats_reference.py --test` (run_tests.sh, testharness.json: 22 cases); G-32.
- Backlogged the same day (author): Print and Export on every Professional page; the Map view's moving points (a live
  feed from a phone in a plane or a car); offline mode for the hybrid app.

---

## 2026-12-10 - The generated app's tests: <project>/Tests/ (branch `claude/web-paging-grids`)

- Author: "Application is smoke tested, we'll need to see about generating test cases for the generated app, making
  that available in the folder so a user can test the app functions" - all three kinds: a test plan, automated tests
  in FB, a Testing Harness suite (`docs/features/APP_TESTS_FEATURE.md`).
- `src/Runtime/App Tests.incl`: one model-driven test runner, through the app's own data interface (the same calls
  as its pages), a step at a time on a timer so Lite (synchronous) and Professional (asynchronous) run alike;
  `App Tests Lite.incl` (a copy of the database, the rules) and `App Tests Professional.incl` (the server, sign-in).
- `src/AppBuilder/App Tests Generator.incl`: Generate App's tenth step - the plan (Markdown, HTML), the test project
  and its five-line main, `testharness.json`; templates in `src/Templates/Tests/` (globals, `run_tests.sh`, README).
- Reference and checks: `tools/app_tests_reference.py --test` (Northwind copy: 122 passed, 0 failed, 2 skipped; a sum
  rule left out is caught; tables left as found), `tools/check_app_tests.py` (the project assembled from the
  generator's lists lints, Lite and Professional; the plan's wording is the reference's). In `run_tests.sh` and
  `testharness.json` (21 cases).
- The folder is the project's, `<project>/Tests/`, beside `FBapp/` and `WebApp/` (author: "They belong in the applications test folder not in the FB app test folder").
- Learned: `fblint` reads `textField` and `searchField` as FB keywords (a `...Field` name), as it does `cls` and `record`.

---

## 2026-12-10 - Build fix: App Shell.incl read a field off a fn's result (branch `claude/web-paging-grids`)

- Author's build of MyNW: "Comma expected; too few items in line 745 of App Shell.incl" - `ShellFitPage` read
  `fn WindowContentRectForFrameRect( ... ).size.height`; FB needs the CGRect in a variable first. Fixed; `fblint` now
  reports the shape (LESSONS_LEARNED, entry 12).
- From pull request #114 (another session's fix of the same line, closed): the stricter check - the call's parentheses
  matched, however deeply its arguments nest (`fn_result_member`) - and FB Coding Rules 30.

---

## 2026-12-08 - The Page editor in dependency order, in sections (branch `claude/web-paging-grids`)

- Author: "When adding an entity or adding a new page in the page designer, we need logical separation of the controls
  from top to bottom dependencies should be considered."
- `PageEditor.xib` 120 points taller with four headings (7816-7819; their lines 7800-7803 made in code); `PageEditorLayout`
  places rows by y: Entity (title, entity, Association / Opened from), Display (Shown as + Navigation, Editable), Card
  (Header, Footer, Tags), Attributes (All / None on the heading's row, the list). The Association moved above Shown as,
  which it decides; Editable below Shown as, which decides whether it applies.
- A new part's Shown as follows the association chosen (`PageEditorProposeDisplay`: children or through a List, else a
  Detail) - when the entity or the association changes - until the user picks it (`gPageEditorShownPicked`).

---

## 2026-12-08 - A List keeps room for its rows; the window opens taller (branch `claude/web-paging-grids`)

- Author's Invoice page: the Order Details card read "2 rows" but showed none - "it's just not tall enough. Default
  window should be slightly taller". Under a tall Form the List fell to its 120-point minimum; its title, footer, column
  headings (28) and the new pager (24) took all of it.
- `App Shell.incl`: the window opens 880 points high (760 before; the screen's height at most); `_shellListMinHeight`
  (220: title, footer, headings, four rows, pager); `ShellFitPage( need )` grows the window to fit a page's Forms, text
  blocks and Lists' least, as far as the screen allows, and makes that the window's least height. The generated
  `AppPagesBuild` calls it for each page before sharing the height among its Lists.
- `check_app_pages.py` checks the minimum covers a List's parts and the call comes before the layout.

---

## 2026-12-08 - Studio build fix: PagesView.xib's duplicate ids (branch `claude/web-paging-grids`)

- Author's Build Log: ibtool "Multiple elements have the IDs "pv-txt" and "pv-txt-cel"" in `PagesView.xib`, then the
  resource copy failed. The Add Text... button reused the Pages list cell's ids; renamed `pv-addtxt` / `pv-addtxt-cel`.
- `tools/check_xib_layout.py` now reports an id used twice in any XIB under `src/` (no other XIB had one).
  LESSONS_LEARNED, build entry 10.

## 2026-12-08 - The web app: Lists a page at a time; edited grids and the page's one Save (branch `claude/web-paging-grids`)

- Author: "go ahead with the web app paging and editable grids"; "we're using FB in the WebApp to connect the Web App to
  the Database (lite) or to ApiLogicServer (professional)"; "for Lite, all transactions go through FB and fire rules.
  For Professional all transactions go through ALS and fire rules".
- Every List in the web app pages its rows (`WebAppShowRows`, `WebAppListPage`: the reference's `list_page`): "Rows
  1-50 of 830", First / Previous / Next / Last, the Max rows field (`WebAppMaxRowsValue`).
- Edited grids (`"edit": "grid"` in Web Pages.json, from the Studio's `PagePartEditMode`; an extension of the driver its
  Form): cells typed over (`WebAppCellInput`: not keys, the followed key, derived), a foreign key by the parent's name
  (`WebAppLookupFind`, the reference's `lookup_find`), Add Row (a ref to a new header), Delete Row; the edits are the
  desktop's `Page Edits.incl`. Save on such a page is the page's (`WebAppPageSave`): `PageEditsOperations` to
  `WebDataSaveAll` - Lite: LogicBank for FutureBasic in one SQLite transaction; Professional: `POST
  /api/imagery/save-all` (each update with its S_CheckSum), else one JSON:API request at a time.
- The Web Toolkit's tables edit cells: a column with `"input"` draws an input per cell (`Web Render.incl`); `web.js`
  sends `edited` `{ row, column, value }` on a change, marks the table changed (the page asks before it is left) and
  chooses a row once for clicks in its cells; `WebCellEdit` reads the event. Tested in headless Chromium
  (`web_toolkit_reference.py`). Copies kept identical (Template, the Orders example, `src/Runtime`).
- Checks: `web_app_reference.py` (pager, cell inputs, the event, the Save's operations), `check_web_app.py` (the Save
  path in both data layers, the pager and grid events, Page Edits.incl before the data layer, both projects lint clean).

## 2026-12-08 - Generate Web App: Lite and Professional (branch `claude/web-app-generator`)

- Author: "generate web application for both a light build and a professional build ... the professional build is
  enriched by the page designer and the light edition is a simple web application with the same capabilities as ... a
  desktop".
- *Generate > Generate Web App* writes `<project>/WebApp/` with the Web Toolkit for FutureBasic (`Web Generator.incl`).
  The pages are data: `Web Pages.json` (one page per table, or the designed pages with their parts, follows, headers,
  footers and texts), built in the browser by one runtime file, `Web App Pages.incl`. Two data layers with the same
  function names: `Web Data Lite.incl` (SQLite and LogicBank for FutureBasic in the app) and `Web Data
  Professional.incl` (the API Logic Server: GET page by page, POST, PATCH with S_CheckSum, DELETE; a Sign In card, the
  token in the visitor's session). The toolkit's files are copied into `src/Runtime` and `src/Templates/Web` (kept
  identical); `web.css` has the caption, label and paragraph looks. Reference `tools/web_app_reference.py`; check
  `tools/check_web_app.py` (both editions' projects assembled and linted). Docs: `WEB_APP_FEATURE.md`.
- Discovered: a web event is answered while the browser waits, and FB's toolbox has no URLSession request that waits:
  `WebDataSyncRequest` (C) waits on a semaphore. `bit` and `data` are FB keywords (fblint, in the assembled project).
  The Studio checks Pages.json as a whole, so the reference now leaves all the designed pages out when one has a problem.

## 2026-12-08 - Sections get a header and a footer; pages get labels and paragraphs (branch `claude/page-designer`)

- Author: "A section on a page needs a Header and footer ... static label and paragraph to a page that behaves
  independent of other sections"; placed on the sheet for now, a mockup with handles later.
- `Pages.json`: a part's `header` / `footer` (and `headerLook` / `footerLook`); a page's `texts` (`id`, `style` label or
  paragraph, `text`, `at` = parts above it, `look`). The Page editor has Header and Footer; Add Text… / Edit Text… /
  Remove Text; the canvas lists the blocks among the parts. The generated app: the header as the card's title, the
  footer a caption inside the card, a block its own view between the parts (`ShellTextBlock`). Reference:
  `pages_reference.py`. Docs: `PAGE_TEXTS_FEATURE.md`.
- Discovered: `text`, `block` and `width` are FB keywords (fblint), and the generator builds before `Pages Model.incl`,
  so the row helpers it shares with the canvas live in `Page Parts.incl`.

## 2026-12-08 - Lists page with Max rows; long text wraps; sections apart (branch `claude/page-designer`)

- Author: "larger text in a column ... should not truncate ... expanding the height of each row. We should be able to
  page longer lists" - "enable paging, exposes a field called max rows" - "two or more sections of the same entity ...
  do not need to be consecutive on the page".
- New runtime `List Paging.incl`; every List XIB has a foot with the pager and Max rows (list + 4 ... + 7); the
  bindings give their rows to `ListPagingSetRows`; every table row -> record mapping goes through it. Text columns wrap
  (automatic row heights, the cell's text field pinned by constraints). A Detail dropped where a Detail of its entity
  already is, anywhere on the page, is proposed as another section of that record (`drop` / `PagesDrop`).
  Reference: `pages_reference.py` (`list_page`, `page_of_row`, `max_rows_value`, sections apart). Docs: `LIST_PAGING_FEATURE.md`.
- Discovered: FB's documentation has no example of answering `_tableViewHeightOfRow`; NSTableView's automatic row
  heights are in the toolbox and the XIB format, so wrapping uses them.

## 2026-12-08 - A foreign key in a List shows its parent's name (branch `claude/page-designer`)

- Author: "related Foreign key references should some-how display a value from the related record ... the product key
  in the OrderDetail table, should provide a lookup to allow users to change the related product in an intelligent way."
- Forms already had it (Dropdowns, Auto Complete); Lists showed the key. New runtime `List Lookups.incl`; the bindings
  register their foreign keys and show `ListLookupText`; the page asks for the lookups of its Lists too (each parent
  once); a name typed in a grid cell or the Row Editor is resolved by `ListLookupFind` (exact, key, starts with,
  contains; else a message). Reference: `pages_reference.py` `lookup_text` / `lookup_find`. Docs: `LIST_LOOKUPS_FEATURE.md`.
- Discovered: `check_app_pages.py`'s small interpreter takes no `||` in the generator's conditions; one condition a line.

## 2026-12-08 - Delete cascades to the related rows (branch `claude/page-designer`)

- Author: "In the screen, there is a Delete button. it should cascade delete the related rows as well" and "delete with
  a warning, and Delete or Cancel button."
- Reference first (`pages_reference.py` `cascade_deletes`: the child parts' rows, the deepest first, then the record;
  a parent or a footer kept), then the generator: `AppPartsCascadeDeletes` (App Associations.incl, recursive),
  `AppPageDelete` warns with the count (Delete / Cancel) and sends the deletes through `AppDataSaveAll` (one
  transaction); `gAppPageDeleting` makes the answer "Deleted." or "The record was not deleted.".

## 2026-12-08 - Build fix: @YES outside a literal (branch `claude/page-designer`)

- The author's build of 564defc: "cannot take the address of an rvalue of type 'BOOL'" in XIB Generator.incl and
  Derived Attributes.incl. FB writes a bare `@YES` argument as `&YES`. Now `fn NumberWithBool( YES )` (and in the
  generated `AppPartsChangedForms`); `fblint` reports `@YES` / `@NO` outside a literal (FB Coding Rules, LESSONS).

## 2026-12-08 - The same entity twice on a page: one record, one operation (branch `claude/page-designer`)

- Author: "if the designer places two or more entities on a page that are the same entity, the system should bunch the
  API operations together ... an Invoice header, and an invoice footer ... The second and third layouts are extensions
  of the first."
- Found: reads were already once per entity (`AppPartsRequest`), but the Save sent the footer as a second update of
  the same record - a second call, refused on the server by its stale S_CheckSum, and on a new record the footer's
  fields were dropped (no key). Worse, dropping the driver's entity again as a Detail proposed no link, so the footer
  showed the first of every record, not the header's.
- Built: the drop proposes *same* to a Detail of the same entity; an extension of the driver (`PagePartExtendsDriver`)
  is edited with the driver and need not show the key; its changes go into the header's operation
  (`PageEditsMergeForm`), a new record's too; two Forms of one record elsewhere merge the same way. Reference first
  (`pages_reference.py`), then the FB port; `check_app_pages.py` generates an Order footer.
- Then, author: "this concept should also extend to a page navigation from one page to another where the top entity
  on each are the same ... Customer with orders, and the other Page shows same Customer with Service Requests."
  `AppPageShown` keeps the record and shows the records already read when the page left had the same driver entity
  (`gAppPageLastEntity`); only the parts' entities are asked for.
- Caught by `check_app_pages.py`: the generated `AppPartsChangedForms` (App Associations.incl, built before App
  Pages.incl) first read `gAppPageKeys`, declared after it; the driver's key is now passed in.

## 2026-12-08 - Derived attributes read-only; the attributes' order (branch `claude/page-designer`)

- Author: "properties with derived values should be read only in the form and columns with derived values in the grid
  also" and "we need to be able to reorder the attributes, so the forms, tiles, and grids follow that order".
- `Derived Attributes.incl` (new): the model's attributes a rule computes, marked `"derived"`, from `Rules.json` and an
  ALS project's logic read as text (`Rule.sum|count|formula|copy(derive=...)`, docstrings and comments taken out).
  `ALS Project.incl` keeps the logic as `<project>/ALS Model/logic.py`; an older project reads it once from a local
  `alsSource`. Type Mapping: Read-only text; XIB Generator: Model.json `"derived"`, the grid's and Row Editor's
  read-only columns; runtime: `PageEditsIsDerived`, left out of a page's Save and of a Professional save.
  Reference and test: `tools/derived_reference.py --test` (in `run_tests.sh`; on ALS's prototypes, 12 projects, 58
  derived attributes).
- The order: the attribute table's rows dragged or moved from a right-click menu, kept in Design.json `order`
  (`Project Actions.incl`), applied in `DesignLoad`; a tile's title is then the first attribute shown.
- Learned: FB moves a reorderable table's rows itself, and which event follows a drop is not certain - the order is read
  back from the table on the drag's end, on the drop and on a selection change.

## 2026-12-08 - The page action bar: Save, Cancel Changes on every page (branch `claude/page-designer`)

- Author: "there is not area in the page with the Save button. Perhaps these types of actions, Save, Undo or Cancel
  should be in the top of the form, in a toolbar. that toolbar needs to be a shared architype element that works for
  all cases no matter which items we have placed on the Page." Save had been only in the window's toolbar (since
  2026-11-27), easy to miss.
- `App Shell.incl`: the page action bar under the header (New, Delete | note | Refresh, Cancel Changes, Save),
  `ShellSetActions`, `ShellSetNote` (ShellSetStatus writes there too); the working area 48 points shorter. Generator:
  `AppPageCancel` (the record shown again from the list, its parts with it), `_shellCancelButton`, the bar kept in step
  in `AppPageUpdateToolbar`. `check_app_pages.py` checks it in every edition and mode.
- Paused for it: derived attributes read-only (the author: "properties with derived values should be read only in the
  form and columns with derived values in the grid also") - next.

## 2026-12-07 - PD-5: a page's editable parts, saved in one transaction (branch `claude/page-designer`)

- 2026-12-08, the author's build: "Redefined variable in line 34 of Page Parts.incl: yes" - a local named `yes` is FB's
  `YES` (names are not case-sensitive). Renamed `isEditable`; fblint now refuses FB's constants as names (LESSONS 27).
- 2026-12-08, the author's Professional app (two entities on a page): "Unknown function ... AppPageRefresh" - the Save's
  answer called it above its definition. Moved up; fblint now checks definition before use within a file (LESSONS 28).
- Author: "designer should select a checkbox when adding the entity, read-only or editable ... the rows are then also
  saved in the transaction ... a double-click action to open a dialog with the in-focus row"; the Save "should be an
  upsert"; "we need this to be generic"; then "this functionality will be enabled for a page, not for an entity on a
  page. Entities on a page will be set to read-only, or editable".
- cac7416: `POST /api/imagery/save-all` (`src/Professional/als-extensions`, installed by `install.sh`): one list of
  upserts and deletes, any entities, one SQLAlchemy session and commit with the project's LogicBank rules;
  `tools/check_save_all.py` (13 checks on LogicBank, 12 live against ALS 17.5.55's Northwind). Found: one flush for the
  batch (per operation, LogicBank judged an order before its lines); a Ready order deleted with its lines is refused by
  the commit constraint; Order and OrderDetail have no S_CheckSum in the sample.
- 65a5641, bbb11e9: the Page editor's *Editable* checkbox for every part (the driver by default, Tiles never), its
  check, the canvas line; `pages_reference.py` (`part_editable`, `part_edit_mode`, `save_operations`).
- d292fee: `Page Edits.incl`, `AppDataSaveAll` - Lite in one SQLite transaction (DataBegin / LogicFinish nest),
  Professional through the endpoint, one request at a time when it is not installed.
- This commit: the generated app - a grid edited (cells editable but the keys, + / - under it: XIB Generator.incl),
  `Row Editor.incl` (a row double-clicked, saved on its own), `BindingFormSetEditable` (read-only Forms), App
  Associations / App Pages (grid edits, the editable Forms, Save of everything, the `_appDataSaveAll` answer, a
  read-only driver without New / Save / Delete); `check_app_pages.py` lints it with seven PD-5 checks. Not yet built
  on a Mac (S-35).
- ALS's own Northwind sample has the idea for one message, `ServicesEndPoint/OrderB2B` (`RowDictMapper`, insert only,
  one shape); the author pointed at it. Compared in `features/PAGE_EDITS_FEATURE.md`; LESSONS 25, 26.

## 2026-12-07 - The Lite release: the download button and the production key

- **Released** (author, 2026-12-07: "download lite button is lighted"): `App-Builder-for-FutureBasic-Lite-2026-12-06.dmg`
  (1.6 MB, sha256 a14ff8df...f8293, ad hoc signed) on the site, imagery-fb-site cdd214e. The author's own Professional
  licence is signed with the production key. A Mac build re-packs the site's zips (same contents, other bytes).

- The author made the production key pair on the Mac (`--new-key`, its private key in `~/Imagery Keys/`); its public
  key is in `Licence.incl` (`--set-public-key`). `make_dmg.sh` now makes a release DMG; the author's TEST Professional
  licence stops working: a real one is issued with `--issue professional ... --key`.

- Author: "can we enable the lite edition download button on the site?", then "let's generate the DMG and release it".
  Lite is free and needs no licence, so its button is the DMG itself: `make_site.py` takes the newest
  `App-Builder-for-FutureBasic-Lite-<date>.dmg` (dist/, else the site's own), never a `-TEST` one; none gives *Coming
  Soon*. Professional stays *Coming Soon* (payments). `make_dmg.sh` rebuilds the site's clone, as `make_example_dmg.sh`
  does. `check_site.py`: five checks.
- The DMG waits on the production key: the repository is public, the TEST private key in it (a release with the TEST
  public key would accept anyone's Professional licence). `licence_reference.py`: `--new-key PATH` makes the production
  pair on the Mac (refused inside the repository, never overwritten, 0600), `--set-public-key` puts the public half in
  `Licence.incl`, `--issue ... --key PATH` signs a real licence (the author's own Professional one). The Mac test keeps
  the TEST key whatever `Licence.incl` carries. Tried here on a copy: a key made, set, a licence verified with it and
  refused with the TEST key; `Licence.incl` put back.
- A Lite user has no licence and no registration (author: "distribute the lite edition directly without registering"):
  *Upgrade to Professional…* opens the site's Professional page, *Get the Free Lite Edition* its Lite page
  (`LICENCE_SITE`, `LicenceOpenSite` in `Licence.incl`) - the License Server's pages are not built. Unbuilt on the Mac.

## 2026-12-07 - The Professional edition's landing page; the LinkedIn post

- MyNW on the Mac (author, 2026-12-07: "that fixed it"): the Invoice page shows an order's lines, following the record
  browser. The LinkedIn post introducing Professional, `docs/posts/` (6cddbf4): its card (the Imagery logo,
  FutureBasic's icon, the Invoice page) and the screenshot.
- The site: `app-builder/professional.html`, the card as its splash (author: "add that splash screen into the site, on
  the Professional edition landing page"), the Invoice page, what Professional adds from `EDITION_FEATURES`; linked
  from the App Builder and editions pages. `check_site.py`: two checks.
- The Lite edition's landing page, `app-builder/lite.html` (author: "the link for the lite edition landing page"): its own
  card (`docs/posts/LinkedIn Lite.png`, Northwind beside it), the Northwind example to download now, what Lite includes.
- `EDITION_FEATURES`: the page designer and three tiers move to *In testing* (built, running on the Mac); a row for the
  app's Settings (another API Logic Server with the same model).

## 2026-12-06 - Fixed: gAppPartShown declared after App Associations.incl used it

- MyNW's build: "Bad factor in expression" five times in `App Associations.incl` - `gAppPartShown` was still declared
  in `App Pages.incl`'s globals, built after it. Its declaration moved to `App Associations.incl`'s globals, with
  `gAppPageRecords`.
- `check_app_pages.py`: a new check, failing when `App Associations.incl` uses a global `App Pages.incl` declares
  (it fails on the previous generator). LESSONS_LEARNED, the build entry 9.

## 2026-12-06 - Fixed: after a sign-in the page asks for everything again; App Associations.incl

- The author's log (MyNW, ALS with security on) showed it: the page asked for the Customer and Employee lookups, the
  Orders and the OrderDetails before the app had a token - all refused, "Sign in first"; the app signed in, then asked
  again only for the Orders. The association ran for every order with 0 OrderDetails to pick from, and the Dropdowns
  had no rows. After a sign-in AppDataDone now asks for the page's lookups, its records and its associated parts'
  records. This was in every generated app with a server that has security on (the lookups too), not only in
  designed pages. `check_app_pages.py` checks it in the three runs.
- The associations' generated code is a file of its own, `App Associations.incl` (author: "there is no
  _Association.incl file in the project"), included before `App Pages.incl`: AppPageAssociations, AppPartShowRecords,
  AppPartShowRecord, AppPartOfTable, AppPartsAssociated, AppPageAssociatesEntity, AppPartsRequest (now given the
  driver's entity), AppPartTableClicked, and the globals gAppPageRecords and gAppPartShown.
- LESSONS_LEARNED: an associated part empty - ask for the log first.

## 2026-12-06 - A Professional app of designed pages carries only their XIBs

- Author: "In Professional generated apps, there is no need to generate unused XIBs, only need the ones that are built
  in Page Designer pages." `XibDesignedPagesUsed` (XIB Generator.incl: a page's driver has its XIBs - the same test
  that makes App Pages.incl's pages the designed ones) decides; then the entities' `<Entity>Form.xib` / `List.xib` are
  not written, are removed from FBapp/ when an earlier Generate App left them, and are not listed in data.fbproj. Their
  tag constants stay in Model Tags.incl: a binding's `...At` functions count a control's tag from the entity's.
- Author: a Professional app should be repointed at another API Logic Server of the same model - it is: the app's
  Settings... (Command-,), `App Settings Server.incl` (2026-12-05); S-34 step 9 now checks it with a designed app.

## 2026-12-06 - A designed page's following part stays empty: logging to find out why

- Author's Professional app (page Invoice: Order as a Detail with navigation, OrderDetail as a List following it,
  "Order to OrderDetail (OrderId) (1 : n), from part 1"): the Order shows, the Order Detail List stays empty, and the
  Order's Customer and Employee Dropdowns are empty too. Pages.json holds the link; the generator, Page Links.incl and
  the generated code read correctly here, so the fault cannot be seen without the app's own account.
- Words (author: "Label should read as Association, and generated code should be Association too ... an important
  distinction between relationships that come from the model, and apps that are generated with ... associations"):
  the Page Editor's Follows is now **Association**, a card's row says "association with Order  1 : n", and the
  generated App Pages.incl says AppPageAssociations, AppPartsAssociated, AppPageAssociatesEntity (each entry's
  earlier part under "from"). Pages.json keeps its key "follows" (projects saved already, pages_reference.py).
- Logging (gated on isLoggingOn): App Data Professional logs each request sent, each response (status, total) and each
  answer handed to the pages (records or message); the generated AppPartsFollow logs a following part's pick (its entity,
  how, keys, how many records of how many, and the record it follows).

## 2026-12-06 - FB's 2000-character line limit (Generate App's source)

- Author's build: "Translation aborted - line length limit exceeded. File: App Generator.incl Line: 578. Maximum
  supported line length: 2000 characters." The previous commit appended the generated AppPartsFollow ... AppPageAskLookups
  block in one 4163-character line. Split into 72 appends, one generated line each (the longest 328); the generated
  `App Pages.incl` is unchanged.
- `tools/fblint.py` reports any line over 2000 characters (`FB_MAX_LINE`); LESSONS_LEARNED, The build, entry 8.

## 2026-12-06 - The Professional app shows the pages designed (PD-1 started)

- Author, on a generated Professional app with one page (Order and its Order Details): "it has all entities from the
  model. We want the user to model custom apps. They only need to see the Pages in the left hand navigation, not like
  the lite edition ... this should allow the designer to dictate which [pages], and which relationships are visible and
  usable." Generate App wrote each part's XIBs, but `App Pages.incl` was still a page per entity.
- `AppPageSpecs` (`App Generator.incl`): the app's pages as specs - the pages designed (Professional, Pages.json passing
  the check) or one per entity (Lite, or no pages yet); `AppPagesSource` now loops over the specs. The navigation bar
  lists only the pages; each page stacks its parts in cards (a Detail its own height, the Lists sharing the rest, the
  autoresizing worked out per card); the driver keeps everything an entity's page had (navigator, search, New / Save /
  Delete, lookups, tiles and the divider when it is one List with detail); the parts that follow it are filled from its
  record, down the chain, and from a row chosen in their Lists. The entity pages come out as before (the layout's
  arithmetic is the same).
- `src/Runtime/Page Links.incl` (new, MIT, in every generated app): `PageLinkRecords( records, current, how, fks,
  parentKeys )` - children, parent, same, all; values compared as text (a key read as a number matches it read as
  text). Its reference `page_link_records` in `tools/pages_reference.py`: the parts picked in memory are the ones the
  database gives, for orders 10248 and 10249.
- `tools/check_app_pages.py`: its replay of the generator now runs `for` and `if` over the specs; it lints three apps
  (Lite and Professional with a page per entity, Professional with two designed pages) and checks that the navigation
  bar lists only the pages. AppDataDone now matches an answer to the page on screen by its driver's entity (two pages
  may share a driver).
- Not yet on a Mac (S-34). Next: Go to / Back between pages, links through a join table, Save on the part with the
  focus.

## 2026-12-06 - The site: the video on the home page

- Author: "make sure the build site script works and includes the video ... We need the video on the Welcome page of
  the site". The author had pushed `videos/Paper_to_Digital_Animation.mp4` to imagery-fb-site by hand; the next
  `make_site.py` build would have deleted it (and the new `.gitignore`): the build clears the folder but for `KEEP`.
  `KEEP` now has `videos` and `.gitignore`; `VIDEOS` names each video, its title and a line, and the home page plays
  it under the introduction, before the free modules (`<video controls>`, a link to the file where video does not
  play). The videos stay in the site's repository only (18.7 MB); a video whose file is missing is left out.
- `tools/check_site.py` (in `run_tests.sh` and `testharness.json`, now 20 cases): the site builds into an empty folder
  and into a copy of its clone; a rebuild keeps `README.md`, `.nojekyll`, `.gitignore` and the video; the home page
  plays it. Checked in Chromium too: 45 seconds, 1920 x 1080, no errors.
- The rebuild also published the Output Window example (already in `SMALL_EXAMPLES`) and the updated test guide.

## 2026-12-06 - Pages canvas: cards show, go top left, then down and right

- Author: "it's not showing in the canvas when I used the Add Page button". The canvas never drew again after a change:
  `PagesCanvasRefresh` looked the canvas up with `StudioFindView` (Cocoa's `viewWithTag:`), and the canvas, a `ViewSC`,
  has its number as a XIB identifier, which only FB reads as a tag - nothing was found, so it returned before every
  redraw, and the canvas's right-click menu was never attached. Now FB's `ViewWithTag`, and a flag set once
  PagesView.xib is loaded (LESSONS 8d). Dragging a card works again for the same reason: the card moved in the state, the
  canvas was never drawn again.
- Author: "when adding a page, start adding tiles to the top left and then down and right. tiles should be draggable".
  A page without a place (Add Page... from the button, the model's pages) gets the first free place in the left column,
  from the top, a grid step clear of every card; when the column is full, the next column to the right
  (`pages_reference.py`: `free_place`, `place_unplaced`, six new checks). A right-click or double-click place lands on
  the grid.

## 2026-12-06 - The Testing Harness becomes a submodule

- Author: "I want it as a sub module, and will add it to my other repositories. we need to validate that the other repos
  can accept that." `testing-harness/` is now a submodule of thomasgpeters/Imagery-Test-Harness (public), pinned to its
  `main` (734bddf, the same files as the folder had), `.gitmodules` following `main`.
- `tools/update.sh` brings submodules to the commits main names. The first update after the merge moves the old folder
  (only its ignored build output is left) aside to the temporary folder, since git will not put a submodule into a folder
  that is not empty. The harness case in `testharness.json` runs `git submodule update --init testing-harness` first.
- In the harness (its branch `claude/submodule-ready`, c18dc1e): a folder with a `.git` of its own (a submodule or a nested
  repository) is another application, so the importers skip it - otherwise the harness's own tests, and its sample that
  fails on purpose, would be imported into an application's suite. Not needed here (`"only": true`), needed for the
  applications whose tests are found, not declared.
- Learned: `git subtree split` needs the path in the working tree; the folder's history went to the new repository with
  `git commit-tree` on the folder's trees, authors and dates kept.

## 2026-12-06 - Imagery Testing Harness: one testing suite per application

- Author: "the cursor app should be a compiled C++ app using the ncurses library ... The name of the testing suite is
  called Imagery Testing Suite or Imagery Testing Harness and the testing suites are the different applications": the
  test console (fa22d61) is now the **Imagery Testing Harness** (`testing-harness/`, program `testharness`, data in
  `~/ImageryTesting`). Each application is a testing suite with a short name (the list, the banner: "Studio") and a full
  one ("Imagery LogicBank Studio Testing Suite"), from its `testharness.json` (`suite`, `short`) or its folder's name.
  Unit, UI, Lint, ... are now the suite's categories. The tests themselves can be Python or anything else.
- Loading suites (author: "a way to load new test suites one test suite at a time or maybe the bigger picture all the test
  suites"): Add Suite (`p`: a folder, then its names), Load Suites (`L`: a folder of applications scanned, a list to tick,
  each with its case count; loaded ones marked), Reload (`i`) and Reload all (`I`), Rename (`r`). A suite loaded again
  keeps its names, categories and results (found by its folder). Command line: `scan`, `import-all`, `reimport`.
- FIGlet banners (author: "use figlet banners. It makes it look nice"): `src/figlet.cpp` reads FIGlet fonts and lays text
  out with the font's fitting and smushing rules, as figlet 2.2.5 does - 40 strings in five fonts gave figlet's own output
  exactly. Five of FIGlet's fonts (BSD) are built into the program (`cmake/embed_fonts.cmake`); an installed figlet's
  fonts can be chosen too. The banner shows the suite's short name; colorful draws it as a rainbow.
- Feedback while tests run (author: "positive feedback, interactive feedback for tests as they are being performed maybe
  an ASCII spinning cursor"): a spinner on the running case (line, bounce, dots or pulse), its name marked, a progress bar
  with the count, percentage and time, each result announced on green or red as it comes, and at the end ALL PASSED /
  N FAILED in the banner for five seconds (`testharness run` prints it too).
- This repository's `testharness.json` makes it the App Builder Testing Suite: 19 cases, each `tools/run_tests.sh --only
  TEXT` (the new option), in six categories, plus the harness's own tests.

## 2026-12-06 - Cards stay where they are put

- Author: "I need to be able to move the tiles on the canvas, and arrange them, so they stay in place for the next time
  that canvas is open for that project."
- A dragged card follows the mouse with only the canvas drawing again (before, every mouse move posted the whole state
  and refilled the Pages list); past the visible edge the canvas scrolls (`ViewAutoscroll`). Dropped, it lines up on the
  canvas's grid: very light dots 20 points apart (author: "you can add very lite dots in a grid on the canvas") and its place is saved with the page in `Pages.json`.
- Every page gets a place: one without `x`, `y` (a new project's, the model's pages) has its default place written the
  first time the canvas shows it, so adding or deleting a page no longer shifts the cards placed by their order.
- Logging on, the canvas logs each card taken and dropped: if a drag still does nothing on the Mac, the log says
  whether the mouse reached the canvas.

## 2026-12-06 - The Pages view in FutureBasic, laid out in XIBs

- Author: "go ahead with the port": the Pages view's Objective-C is gone. The view is `PagesView.xib` (the Pages list,
  Add Page…, Add Entity…, Show All, the canvas, the line at the foot); the Page editor is `PageEditor.xib`, a sheet.
- One state (`Page Designer State.incl`): the pages, the page and part picked, the page focused, the status line. Every
  change goes through its fns, which save `Pages.json`, check, and post `PAGES_DID_CHANGE`; the list, the buttons and the
  canvas observe it and redraw. Before, the Objective-C view kept its own copy of the pages and views were remade with
  the same tags: the cause of "no pages are being added to the canvas" (LESSONS 8c).
- The list is not editable: a click focuses the page (only it and its navigations show on the canvas; Show All brings
  the rest back), a double-click opens Page Details…, a right-click offers Page Details… and Delete Page….
- The canvas is white; a card is white with a thin border and round corners, the title at the top right, the entities in
  bold. Its right-click menu: Add Entity…, Add Navigation to New Page…, Change Entity…, Remove Entity, Page Details…,
  Remove Page…, Show All Pages, Start from the Model's Pages.
- The entity list on the left is hidden while the Pages view shows: the canvas has the room.
- Every tag is a named constant in `My Globals.glbl` (`_pagesTable = 7702`, `_pageEditorWindow = 3`, `_peOKButton = 7841`, ...).
- Dropped with the Objective-C: reordering pages by dragging in the list (BACKLOG PD-2).
- Not built on a Mac yet. To watch: the scroll views 7700, 7709 and 7843 are reached by their identifier (as the ViewSC
  is); an alert "... does not exist" names the one FB does not find.

## 2026-12-06 - The Pages view: the pages on a canvas (the author's nine points)

- Author: "the page designer is not right. let's get it right": the list on the left is the pages; the rest of the
  work area is a canvas whose cards are the pages, picked together with the list (the same pages in Pages.json);
  right-click for Add Page; a page's primary entity chosen in a sheet with its view, attributes and link; a start page's
  driver gets search, filter and navigation, other pages the transition from the page before; the next entity's
  relation defaulted to the model's; "Canvas is the primary Page building mechanism". `design/Page Designer Design.md`
  -> The canvas of pages.
- Reference first (`tools/pages_reference.py`): page cards with a row per part (`page_card_height`, `page_place`,
  `part_row_rect`, `part_row_hit`, `page_handle`), how a page is reached (`opened_from`, `page_role`: start or
  opened), the next page's offer (`next_page_offer`) and one way into a page (`set_opened_from`); tests on the
  Customers -> Orders -> Lines flow.
- Pages Model.incl: `PagesNextPageOffer`, `PagesOpenedFrom`, `PagesIsStartPage`, `PagesSetOpenedFrom` (the same).
- Page Designer.incl (rewritten): the Pages list (rename, drag to reorder) beside the canvas, the status under it; no
  palette, parts table or popups. The sheet gains **Opened from** (the page it is opened from, or none: a start page)
  and Page Settings (title, Opened from); Add Next Page... starts from a page; Remove Part keeps the primary entity.
  The canvas's calls: `PagesDesignerPick`, `...AddPageAt`, `...LinkPages`, `...Command` (eight commands).
- Page Designer Canvas.incl (rewritten, FB toolbox): one level - each page a card (title; Start page or Opened from;
  a row per part: entity, how it shows, drives the page or follows what, the cardinality); connectors for the links
  between pages; drag to move (x, y saved), drag from the circle to open one page from another (Page Settings with the
  model's relationships; none: said, nothing changed); double-clicks; the right-click menu (Menus.incl
  `_mPagesContext`: Add Page..., Add Next Page..., Add Entity to Page..., Change Part..., Remove Part, Page
  Settings..., Remove Page, Start from the Model's Pages). This Page / All Pages, the entity drop and
  `_pagesCanvasLevel` removed (EventHandlers.incl, My Globals.glbl).
- Not built yet: point 7 in the generated app (phase 4). Not yet on a Mac: S-26 rewritten for it.
- Checked: pages_reference `--test`, fblint, run_tests.

## 2026-12-06 - Studio menus: Project > Create and Project > Customize

- Author: "We need to create sub-menus: ... New Lite Project ... and ... New Professional Project ... (gated with pro
  license)", "a sub-menu for Customize > Pages and Customize > Business Rules"; "two places where Generate is used is
  not good. Use Create rather than Generate".
- Menus.incl: the Project menu's items Create and Customize carry submenus `_mCreate` (104: New Lite Project... ⌘N,
  New Professional Project... ⇧⌘N) and `_mCustomize` (105: Pages ⌘3, Business Rules ⌘4), as FB's Submenu example
  builds them (a number of 101 or more, items from 0, `MenuSetSubmenu`, CocoaUI/Menu.incl). The shortcuts are kept.
  New Professional Project... stays hidden without a Professional licence (Licence Window.incl) and asks
  `LicenceGate` when chosen; Pages stays hidden for a Lite project. EventHandlers.incl: `case _mCreate` /
  `case _mCustomize`.
- The author offered menus in a XIB; kept in code for now, since the items are hidden, retitled and ticked as the
  licence and the open project change (StudioUpdateCommands), all by number.
- Docs: USER_GUIDE (menu table, paths), TEST_SCENARIOS (S-25, S-26, the edition scenario, Rules), features, CLAUDE.md.

## 2026-12-06 - Generated apps: the Form read in the app's window, whichever window has the typing

- Author, again with Sign In open: "Control 102 does not exist in window 91 (ControlStringValue)". The cause this time
  was not a server's answer: App Toolbar.incl's edit watcher hears `NSControlTextDidChangeNotification` from every
  window, so typing a user name in Sign In ran `AppPageUpdateToolbar` -> `AppPageHasChange` -> `AppPageFormRecord`,
  which reads the Form's fields by tag, in the output window (Sign In's).
- Runtime: `AppOutputBegin` / `AppOutputEnd` in App Data Lite.incl and App Data Professional.incl (the app's window,
  `gAppDataOutputWindow`, as the output window; the one before put back unless it closed). `AppDataAnswer` uses them.
- Generator (App Generator.incl): `AppPageFormRecord` and `AppPagesDoDialog` run between them, so every path into the
  pages' tag reads (answers, dialog events from any window, edits anywhere) names the app's window.
- LESSONS 8a: the third occurrence and the guard (look for every path into tag reads, notifications included).
- Checked: `tools/check_app_pages.py` (generated App Pages.incl lints with the runtime, both editions), run_tests.

## 2026-12-06 - Output Window example: which window FB's tag functions look in

- Author: "make a small demo on how the window selection works with two or three xibs", "one page, plus the include,
  plus the xibs and a readme". `src/OutputWindowExample/`: `Output Window.fb` (the page), `Output Window.incl`
  (`OutputWindowBegin` / `End`, `OutputWindowStringValue`, `OutputWindowSetStringValue`), `Main.xib`, `Inspector.xib`
  (a field with tag 10 too: the naive read gets its text, no error), `Settings.xib` (no tag 10: FB's Invalid tag
  alert), a README with the steps and how the generated apps apply the same rule. Reads now and from a 2-second
  timer (a server's answer). XIBs checked by `check_xib_layout.py` in run_tests.sh. Not built on a Mac yet.

## 2026-12-06 - Generated apps: "Control 102 does not exist in window 91" with Sign In open

- Author's screenshot (MyNW, Professional): the Sign In window (91) was FB's output window when a server answer
  reached the Category page, which reads its fields by tag. Fixed where every answer passes: `AppDataAnswer` (App
  Data Lite.incl and Professional.incl) makes the app's window the output window while the page handles the answer
  and puts the one before back; App Shell.incl names that window (`gAppDataOutputWindow`). LESSONS 8a. Generate App
  again. Not built on a Mac yet.

## 2026-12-06 - Running-server Create: the relationships from the server's admin.yaml

- Author: "we're not getting the relationships using the /metadata URL", then the admin.yaml their server serves at
  `/ui/admin/admin.yaml` (ALS's Northwind sample, kept as `tools/fixtures/northwind_admin.yaml`). Create now fetches
  it after `/metadata` and keeps both in `<project>/ALS Model/`; `LoadMetadataModel` reads that pair through
  `ALSProjectServerModel` (ALS Project.incl): attributes and types from `/metadata`, relationships, required flags and
  display columns from admin.yaml, keys inferred (neither names them: a column named id, else the columns a to-one
  relationship names, else `<Entity>Id`). No admin.yaml from the server: the project as before.
- Found on the way: the YAML line reader (ALS Model.incl and its reference `read_model_yaml`) assumed a section's
  items at indent 4 and `fks` items at 6. That file has them at 6 and 10, and long `info_list` texts: it read no
  attribute or relationship at all. Now the first item of a section sets the indent; deeper text is passed over.
- Tests (`tools/als_project_reference.py --test`, in run_tests.sh): the reader against PyYAML on the fixture and on the
  older layout; the server model's relationships, keys (Department keeps Id, not its own DepartmentId; Location's
  key is country, city), lookups (Order.CustomerId shown by CompanyName). Not built on a Mac yet.

## 2026-12-06 - Running-server Create: a crash when the sign-in answered

- Author's crash report: `objc_opt_isKindOfClass` in `ServerLoginNext`. The handler parsed the answer on the URL
  session's thread and passed it into `dispatchmain` unkept; it was freed before the main thread read it. Now the
  handler keeps the status, the data and the error's text in globals (`LicenceKept`) and the main thread parses
  them; `ServerFailed` shows its alert before letting the kept text go. The runtime's `App Data Professional.incl`
  had the same hand-off (every Professional app's list, save and sign-in): its handler now keeps the answer too
  (`DataKept`). LESSONS 8b. Generate App again to give a Professional app the fix. Not built on a Mac yet.

## 2026-12-06 - New project from a running server: the model first, then the project

- Author: "no project created after clicking Create, and Project window opens with no Objects listed ... re-open ...
  settings are still there", then "seems like we need to fetch the model from the running server before trying to
  create the project". The old route (`API Interface.incl`, the first code in the repository) never read the form:
  it fetched from a hard-coded host with a hard-coded login, on a private queue (its answer off the main thread),
  while Create opened the project at once from an empty dictionary.
- Rewritten: Create reads the form, signs in with the typed name and password (`/api/auth/login`, then
  `/api/authentication-User/login`), fetches `/metadata?include=attributes` with the token (Basic with the typed
  name when there is no token; none on a server with security off), and only when the model has arrived keeps it as
  `<project>/ALS Model/metadata.json` and opens it (`LoadMetadataModel`: settings, design, Recent Projects). Edition
  Professional, `alsSource` the server, `alsSecurity` on when a token came back. Errors in an alert, no project
  made. The password lives only while the requests run. The form is cleared each time it opens; Create needs a name
  and an address only. The `host`, `gAuthData`, `gAuthDictionary` and `isSecurityOn` globals are gone.
- Still true: `/metadata` carries no keys or relationships; Folder, File or Git give the fuller model. Not built on a
  Mac yet.

## 2026-12-06 - Generated apps: "Control 102 does not exist in window 90" on Settings

- Author's screenshot (Northwind, Lite): opening Settings... gave "Invalid tag. Control 102 does not exist in window
  90 (ControlStringValue)". The `window` statement made Settings FB's output window, and the Category form (102: a
  field) was read by tag there. Fixed in the runtime: the Settings window and the Sign In window hand output back to
  the app's window once built, and set it to themselves only while reading their own controls
  (`AppSettingsOutputBegin` / `End`, `AppSignInOutputMain`; `fn AppOutputWindow`, `AppSetOutputWindow`,
  Application.incl).
- Found on the way: `App Settings Server.incl` (Professional) had one `end fn` too many. `fblint` now reports an
  `end fn` with no fn open (it finds that one in the old file and nothing else in 190 files). LESSONS 8a.
- Generate App again (or Generate > Update Runtime and Templates) to give an app the new runtime. Not built on a
  Mac yet.

## 2026-12-06 - LogicBank 1.34.10: what changed upstream, and the importer

- Author: "python version of LogicBank is up to v1.34.10". Read its release notes, examples and tests (not its
  engine code: clean-room). Licence unchanged (Apache 2.0 + Commons Clause). Six releases since 1.34.04:
  `insert_parent` fixes, rule names, an exact role match, transition constraints, two-row Allocate, both forms of
  `child_role_name` (`design/Logic Engine Design.md` 4c).
- `tools/rules_bridge.py` (the reference for importing an ALS project's `declare_logic.py`): a constraint with
  `when_condition` and a sum / count with `insert_parent=True` are switched off with the reason (imported as plain
  rules they would behave differently); `child_role_name` may name the child's relationship. Found on the way: a
  rule refused before it was recorded switched off the rule before it - now it is recorded itself. Four new checks.
- Backlog: transition constraints, rule names, insert_parent, Allocate.

## 2026-12-06 - Dark mode: content black on the grey card

- Author, with a screenshot of New Lite Project in dark mode: "the grey is too warm, I need black there when in dark
  mode, and the underlying grey tile is okay. look at design guidelines for all layouts".
- The Studio's three surfaces (`Branding.incl`) are now window, card and content: in dark mode the window black, the
  card one step lighter (a cool grey, unchanged), and the content - the tiles holding fields, every table, the
  Welcome page's project tiles - black, as Apple's own content views are (`textBackgroundColor`); white in light
  mode as before. One colour, `StudioContentNSColor()` in C, so `StudioTileColor`, `StudioTableStyle` and the tables
  of the pages built in Objective-C (Page Designer, Rules) all use it.
- The guideline: `docs/reference/XIB Reference.md`, section 6, "Dark mode: three surfaces". Test: S-33 step 9; S-01
  and the Welcome scenario updated. Not built on a Mac yet.

## 2026-12-05 - Record Files: long text in a memo file; a note on every order

- Author: "255 characters ... is not good for large text like ... a curriculum based learning application, where the
  paragraphs are big"; "build the memo file with a note on each order".
- `src/RecordFilesExample/Record Memo.incl` (FB, toolbox only): 512-byte blocks in `open "R"`, a text in a chain of
  them (8 bytes: next block, bytes used; 504 of UTF-8), a free list; `RecordMemoOpen / Close / Write / Read / Free /
  Rebuild / Check / Bytes / BlocksFor`. CFStringRef in and out, no length limit. A file not closed cleanly opens
  without its free list until `RecordMemoRebuild` is given the records' first blocks.
- The example: `OrderRecord.noteMemo`, `Orders.memo`; `OrdersNoteBlocks`, `OrdersFindOrder`, `OrdersNote`,
  `OrdersSetNote` (the new text, the record, then the old text freed); the check covers the memo file. Notes come
  from a formula in the sample data's C core (`RBOrderNoteC`, 211 to 1,678 characters, 94 % longer than a Str255);
  SQLite stores the same notes in a TEXT column. Two new steps: 7. the notes of 10,000 orders, 8. 1,000 notes
  revised; 9. the check; then order 1's note shown whole.
- Tests here: `tools/record_files_reference.py --test` (the memo file in Python: written, read, revised, freed,
  reused, rebuilt after a stop, 3,000 random operations) and `tools/check_record_files_example.py` (the note formula
  and SQLite's two new steps, compiled). Discovery: FB's `long` is 8 bytes (FBHelp `dim`), so the order record's
  note column is at byte 56. Not built on a Mac yet.

## 2026-12-05 - Coding rule 29: NSString objects, never Pascal strings

- Author: "we do not want to use Pascal strings because of the limit of 255 characters ... it has to have the
  constructor for the NSString object". `docs/reference/FB Coding Rules.md` rule 29 and the CLAUDE.md summary: every
  literal `@"..."`, `CFStringRef` variables, no `Str255` / `Str63` types, no `$` names.
- `fblint` reports a string literal without `@`, a `Str` type outside `begin record ... end record`, and a `$` name.
  Exempt where FB needs a Pascal string: `open "R"` (the file mode), a fixed-size record's fields (Record Files
  example), `include` / `library` lines; or a line marked `// a Pascal string: <why>`.
- The whole code base was already clean: the only three cases are in the Record Files example (`open "R"`, two
  `Str63` record fields), which the exemptions cover. Lint: 0 problems in Api_Logic_Client and Test_Xib_View.

## 2026-12-05 - SQL Generator 1.1: text in a list must be quoted

- Author: "the lists have to be quoted values". In a comma-separated string of values, and for values written in a
  filter or column list, text is in single quotes and numbers and NULL are bare, as in SQL. A word without quotes is
  refused, not guessed at: the statement is marked, its `Generate...SQL` returns NULL, and the new
  `StatementListError( statement )` says why (`SQLListWord`, `SQLListRefuse` in `DataObject_Super.incl`; the checks in
  `DataObject.incl`). Arrays are unchanged: each string is its own value.
- The reference (`tools/sql_lists_reference.py`) refuses the same lists; tests for a bare word in a values string,
  a filter and an IN list. The demo's strings are quoted; example 17 now also shows a refused INSERT. The post, the
  README, the user guide and the landing page say so.

## 2026-12-05 - SQL Generator 1.1: the version number, a cleanup, the list post

- The module has a version: 1.1, in `DataObject.glbl`'s header, the example's README and Info.plist (1.1, build 2),
  and on its landing page (the tag and a "New in 1.1" section, `MODULE_PAGES['sql-generator']['version']` in
  `tools/make_site.py`). Raise all four together.
- Cleanup of the new module code: a leftover `end fn = valueList = ( digits > 0 )` (lint does not catch it) fixed,
  declarations merged, a quoted value copied a run at a time (a base64 image is long), the header's examples tidied.
- `docs/FB List Post - SQL Generator 1.1.txt`: the short post for the list.

## 2026-12-05 — The SQL Generator takes lists and JSON; IN takes a list

The author: "a comma separated list of table names in one method that method will enumerate and add the table names
to the dictionary", the same for columns ("let me know if this is possible because of the type field"), associations,
filters and order; "a JSON as an input"; plural names, not overloads ("add column to query ... add columns to query");
and "Maybe it won't work IN". All in the module, so App Builder's runtime, the free module, the Web Toolkit example and
Test_Xib_View get it at once.

- New at the end of `DataObject_Super.incl`: `AddTablesToQuery`, `AddColumnsToQuery`, `AddAssociationsToQuery`,
  `AddFiltersToQuery( statement, list, values )`, `AddOrdersToQuery`, `AddColumnsToInsert`, `AddColumnsToUpdate`,
  `QueryFromJSON`, `QueryFromDictionary`; each tokenizes its text and calls the one-at-a-time builder per item, so the
  dictionaries and the SQL are unchanged. The reference is `tools/sql_lists_reference.py` (13 + 2 tests, on SQLite).
- The type field: nothing reads it when the SQL is written or bound (SQLite binds by the value's class), so the lists
  take it from the value (`SQLValueType`). Every value - `?`, `'text'`, numbers, NULL - is bound, never pasted.
- IN: `IN ( ? )` took a single value. A filter whose value is an array now writes one `?` per value (`FilterInSQL`),
  and `QueryParameterValues` gives each (an empty array, one NULL). `tools/jsonapi_reference.py` follows.
- `QueryNull` moved to `DataObject_Super.incl` (the lists use it before `DataObject.incl`).
- Then (the author): values "can be added as a comma-separated list", "all strings", with dates and timestamps "in the
  correct format", base64 for images, and "a place where we can check for quotes". Values: an array or one string;
  strict numbers (04101, 2026-12-05 and 608-555-0199 stay text); dates as SQLite's text, an NSDate in UTC
  (`SQLDateText`); `'base64:...'` / data URIs to BLOBs (`SQLBase64Encode`, `SQLBase64Decode`, `SQLImagePNGData`);
  quotes need no escaping in bound values (tested with an injection attempt), `SQLQuoteText` for text in a list. The
  module's comments carry examples of each (numbers, dates, times, timestamps, NULL, text, images).
- And the results "as a comma separated list", the column names first, every value quoted: `ResultsToCSV( query,
  rows )` (the author's name for it, first "get results as list"), on `RowsToCSV` and `QueryColumnNames`; example 14.
- Then (the author): the demo must exercise every new method, annotated, the caller kept apart from the module.
  Examples 15 to 18 (quotes from JSON, dates and times, what a string becomes, an image in a BLOB), a `note` table,
  `// Module:` lines on every example and a map at the top of `CRM Examples.incl`; the README's table.
- The example app: examples 11 (example 2 as lists), 12 (a query from JSON), 13 (INSERT and UPDATE with lists); the
  user guide, README, feature doc, H-02 in TEST_SCENARIOS. fblint caught `text` (an FB keyword) and `for ... in fn`
  (FB needs an array variable): fixed before hand-over.

## 2026-12-05 — The SQL Generator's diagram names all three layers

The author asked whether a query is "a dictionary of arrays" or "an array of dictionaries". Checked in
`DataObject_Super.incl`: `InitQueryDictionary` makes a dictionary whose keys hold arrays (selecttables, selectcols,
associations, filter, metadata) and a results dictionary; each `Add...ToQuery` adds one dictionary to its array - a
dictionary of arrays of dictionaries (the author: "there was a third layer"). The diagram's title now says so
(`tools/make_sql_generator_svg.py`, the SVG in both places, the example's PNG, the site's alt text). Noted, not
changed: `InitAssociationsDictionary` makes an array; renaming it touches every copy of the module.

## 2026-12-05 — Landing pages for the free modules

The author: "make landing pages for the free modules too". `/sql-generator/`, `/logicbank/` and `/web-toolkit/` are
now landing pages like the examples' (`landing()`): a lead, the download buttons with Read the README and Read the
user guide, a picture (the SQL Generator's object model, LogicBank's rules diagram, the Orders example in a browser),
What it does, The downloads. Each README moved to `readme.html` beside it, with the downloads and Back to the summary.
The text is in `MODULE_PAGES` in `tools/make_site.py`. Checked in headless Chromium, desktop and phone.

## 2026-12-05 — Northwind: a landing page like the Responsive Window's

The author: "make a landing page for the Northwind example too". `/examples/northwind/` now has the same layout as
`/responsive-window/` (`landing()` in `tools/make_site.py`, used by both): the tag, the title, a lead, the download and
About App Builder buttons, a screenshot of the app (`docs/brief/mac-app.png`), What it shows, In the DMG, Open it, How
it was made, the download again. Each example's text and picture are in `EXAMPLE_PAGES`. Checked in headless Chromium.

## 2026-12-05 — Responsive Window: a branded landing page for the post's link

The author: "a download page with summary information, very high-level, and a button to download this demo ... so
when people click on a link in one of my posts they get my branding." `/responsive-window/` is now a summary (the
lead, what it shows, what is in the download, how to run it, the download button twice, Imagery's header and footer);
the README moved to `/responsive-window/readme.html`. `SMALL_EXAMPLES` holds the summary's text; a `Screenshot.png`
in the example's folder is shown on the page when there is one. Checked in headless Chromium: light, dark, phone.

## 2026-12-05 — Responsive Window on the site: its page and its zip

The author: "make a zip of the folder for the download link". `tools/make_site.py` now has small examples
(`SMALL_EXAMPLES`): `/responsive-window/` shows the README with a download button, `/downloads/Responsive-Window-Example-<date>.zip`
holds the folder (`Responsive-Window-Example/`: the .fb, the XIB, the README), and the home page has a *Small examples*
card. Headings on the site now carry GitHub's anchors, so a README's contents links work. The post links to the page,
which keeps its address when the zip's date changes.

## 2026-12-05 — Responsive Window: setting it up in Interface Builder; boxes that never resized

The author: "tell the user how to set up the view so that it works as a responsive window design ... where in the
properties are the settings under interface builder" (the author takes the screenshots). The example's README has a
new section, *Set it up in Interface Builder*: the inspectors (Identity, Attributes, Size, File), Layout set to
Autoresizing Mask, the Autoresizing box, Embed In > Custom View / Box, the tile's box attributes, names, tags, a
heading label, popup items, the Return key, the window's minimum size, resizing on the canvas - with seven marked
screenshots. Writing it found a real fault: the boxes our scripts added had `translatesAutoresizingMaskIntoConstraints="NO"`
without `fixedFrame="YES"`, so their masks were ignored and they kept their drawn size - the White Tile, and the
Studio's page cards and tiles in ProjectSettingsView, ProjectDetailView and ProjectCreateView (likely part of "not
using the whole window"). Fixed in all four XIBs; `tools/check_xib_layout.py` now reports it (LESSONS 6c, XIB
Reference section 3). Not yet seen on a Mac.

## 2026-12-05 — Responsive Window: a XIB example for the FB list

The author: "make a list post with a small example of a xib file that has hierarchy and best practices for
responsive UI design, including items that are not inside the hierarchy like the buttons that are pinned to the
bottom and floating to the right ... a lot of guys use hand coded UI in FutureBASIC and shy away from xib design";
then "a single file and read me in a folder ... the FB code, the xib file and the read me"; "an address ... and some
contact information like phone number or email ... a read only label that says address and another that says contact
information ... a button ... a plain old FB window"; "the form fields should be responsive ... the button ... should
float right to the bottom of this window"; then "State and postal code can remain the same width ... pinned to the
right and the city field scales"; and "I was wrong about a plain old window. I'd like to have a white tile in the
window and the title of the tile is above, outside of the tile, a little bit larger: Customer". `src/ResponsiveWindowExample/`: `Responsive Window.fb` (about 50 lines,
built as a single file with `Window.xib` beside it, as FB's *Tabless TabView* example is), `Window.xib` ("Customer"
above a white tile - a custom box in `controlBackgroundColor`, width- and height-sizable - holding two plain group
views, Address and Contact Information, each a bold read-only heading over label / field rows; the fields scale,
labels stay left; on the City row, State (a two-letter popup) and Postcode keep their size and slide right; Save
outside the tile, pinned to the bottom right; minimum size 560 x 450), and a
README (why a XIB, the hierarchy drawn, the masks as a table, the lessons, tabs in the XIB). Save shows "You clicked
Save" and its tag. The post: `docs/FB List Post - Responsive Window.md`. To check on a Mac: H-10. `check_xib_layout.py` now lets a fixed-size field pinned right (flexibleMinX) pass as well as a scaling one.

## 2026-12-05 — Review: the tab group and the XIBs

The author: "take a note and review the work you did with the tab group and xibs so that you can do better. Next time
... build the tab groups in the nib." Reviewed in LESSONS 6b: `NSTabView` was ruled out on an untested assumption
(that FB cannot reach a hidden tab's controls) - FB's own *Tabless TabView* example shows it can - so the tabs became
controls hidden one by one in code, and the rounds that followed fixed symptoms of that structure. The rule for tab
groups is now in `reference/XIB Reference.md` 6 (a segmented control over a tabless `NSTabView`, one item per tab, in
the XIB); the New Professional Project page is to be rebuilt that way (backlog UI-2); the wrong reason is corrected in
`features/ALS_PROJECT_FEATURE.md`.

## 2026-12-05 — Every page nested in its XIB: the review, and the first pages converted

The author: "please review all the pages in the app, including the welcome page for this proper design trend", then
"can you validate the design pattern is also used in the pages and views of the generated apps?" Two audits, the
Studio's pages and the generated apps, against the pattern the create pages now follow (page card > white tiles >
controls, nested in the XIB, autoresizing masks; code only for colours and for what varies in number): responsive
window design (the author's term), every page following the window's size as it changes.

**The Studio.** Only the two create pages followed it. Converted now:
- *Entity Details* (`ProjectDetailView.xib`): a page card holds the summary, a white tile with the design row
  (Control, Form, icon and its preview: tags 79-82), the auto-complete row under the tile (83-87, hidden until the
  attribute is one; the table still gives way, `ProjectFitAttributeTable`) and the attribute table. The nine controls
  `Windows.incl` made and placed from the view's top are gone; only their tool tips are set in code. The fixed popups'
  items (Form, letters, results) are in the XIB; Control, icon and Show keep being filled in code.
- *Project Settings* (`ProjectSettingsView.xib`): a page card with an About tile and a Branding tile; the symbol label,
  popup and preview and the sign-in logo (306-310), made in code until now, are in the Branding tile.
- *Raised cards*: `StudioRaisedCard` made a box in code behind the page's controls; `StudioRaisedCardAround` now styles
  the XIB's page card (found from a control in it) and adds the shadow.
- *The running server form* (`ProjectCreateView.xib`): its titled system box is a white tile with a heading.
- *Welcome*: the List / Tiles switch, the search field and the nothing-found line (300002-300004) are in the card in
  `WelcomeView.xib`. The tiles' scrolling area stays in code (a scroll view in a XIB has no tag FB finds, and its
  tiles come and go), placed once at the table's frame under the nothing-found line.

Still to convert (backlog UI-2): the Rules, Licence and Pages pages (built entirely in code, card included), the
Settings window, the main window's footer, the Welcome tiles from `ProjectTileView.xib`.

**The generated apps** do not follow the pattern yet: their Form and List XIBs are flat, and the shell makes the
cards and titles in code beside each part and moves them by hand (`ShellCard`, `ShellPlacePart`,
`ShellScrollingPart`, the hand-made splitter). The plan - a page XIB per page with an `NSSplitView`, the Form's fields
in a white tile, an `AppShell.xib` - is in the backlog (UI-2); it changes the generator and the runtime together, so it
is its own step. To check on a Mac: S-33.

Then the author: "buttons should float right, and fields should scale. Logo should float left. stuff like that matters
when it comes to UX design." Now a rule with a check (`tools/check_xib_layout.py`, in `run_tests.sh`; the rule in
`reference/XIB Reference.md` 6). It found: the running server form's fields and its tile at fixed widths (now they
scale; the Project Name label stays left), the Welcome search field fixed (it scales, the switch beside the heading),
Connect to a Running Server and New Professional Project… on the left (both now float right).

The author's build had one warning, clang's "unused variable 'r'" in `BuildSubViews` (`Windows.incl`): the bounds it
held were for the controls now in the XIB. Removed; `fblint` now reports a local that is declared and never used
(LESSONS, the build).

Then, with screenshots of both create pages: "we're not using the whole window for the white tile/card view. Same on
both views." The page cards had been kept at their XIB height at the top of the page (a choice made here on
2026-12-05, now reversed): both cards and their white tiles now stretch with the window's height; on the Professional
page the drop area grows with the tile (the summary under it, the API Server row at the card's bottom), on the Lite
page the tables found; Cancel, Create and New Professional Project… stay at the page's bottom right.
`check_xib_layout.py` now also checks that a page card is width- and height-sizable and that the page's buttons keep
to the bottom.

## 2026-12-05 — New Professional Project: the form's spacing

The author, on the Folder or File build: the tabs half on grey and half on white looked wrong; the drop area too tall;
the spacing around the white card to match the API Server's; the Project Name and API Server rows as wide as the drop
area; the card's heading smaller than the view's title. The tabs are now above the white card on the page card's grey, 12 pt over it (first
inside it, but there the chosen tab could not be told from the others - the author: "put the tabs above the card
with some spacing"); the white card is 156 pt tall on both pages; the drop
area is a 48 pt well with the summary under it, in the card; 16 pt above and below the white card; both rows (label
left-aligned, field) run from the drop area's left edge to its right; the heading is Title 1 (the product's name
stays Large Title). The page card keeps its height at the top of the page (Cancel and Create under it), so the form
no longer stretches with a tall window. The New Lite Project page follows (author: "the form fields on the New lite
Project view should also be on a white card ... the same as the white card on the Professional tab"; the heading's
size the same): its fields on a white card of the same size and place (`NewProjectSetUp`), the heading Title 1, the
labels left-aligned. Then the author: "the fields and cards should be embedded. there is a hierarchy to the xibs" -
and they then follow the window. Both pages are now nested in their XIBs: page card > white card (a box) > the tab's
controls; on the Professional page the drop zone is a subclassed view in the XIB (`ViewSC`, `identifier="415"` is its
FB tag - FB's ViewProperty example), holding the grey well, which holds a small view with the icon over its label; the
tabs are the XIB's segmented control (tag 423). Cocoa's autoresizing places everything; the code that placed views
made in code (`ALSProjectIntoCard`, `StudioIntoCard`, `ALSProjectDropWellCentre`) is gone, and only the colours are
set in code (`StudioBoxAround`: the nearest box around a control, as `StudioCardAround` finds the card; the page card
is now found from the line under the heading, tags 407 and 428, since Project Name sits in the white card on the Lite
page). Both white cards then moved in to 54 pt from the page card's sides, the margin of the Welcome page's
project tiles (author: "should match the margin in the welcome screen ... more space"), the rows inside and the
Project Name and API Server rows lined up with them. To check on a Mac: B-01 step 1, B-05 steps 1-2.

## 2026-12-05 — New Professional Project: Folder or File, and Git (GitHub or another server)

The author, on the white-card build: "We only need one drop area for both folder and files. also, put the GitHub as
Git, and allow generic git repositories as well. maybe use radio group." Three tabs now: **Folder or File** (one drop
area, one **Choose…** whose panel takes a folder or a model file), **Git** (a radio group, GitHub or Another Git
server, the address, Read) and **Running Server**. Another Git server is cloned with `/usr/bin/git clone --depth 1`
into `Application Support/.../Git Clones/<repo>` and read as a folder (`ALSProjectReadGit`, FB's NSTask wrapper; git
asks nothing - `GIT_TERMINAL_PROMPT=0`, ssh in batch mode - and its message is shown when the clone fails). The drop
icon had drifted far above its label in the author's screenshot: Cocoa shares a view's growth among its flexible
margins in proportion to their sizes, so the two now sit together in one small view centred in the well
(`ALSProjectDropWellCentre`). Tag 414 (the Model File button) is the GitHub radio; 427 the Another Git server radio.
To check on a Mac: B-05.

## 2026-12-05 — New Professional Project: one tab at a time, on a white card

The author's build of the tabs (screenshot: "it's all wrong") had the tabs and the drop box at the bottom of the card,
the label outside the box. The views made in code were placed with the XIB's coordinates in a card that had already
grown; `ALSProjectIntoCard` now places them as Cocoa's autoresizing would have from the XIB's 642 x 344. Each tab's
section is a white card (`_alsTabCard`, the Studio's tile colour; author: "the sections within each tab should appear as
a white card"), the tabs across its top edge, the tab's line and button and the drop well (light grey) inside it with
16 pt margins. The author: "not all methods visible at once ... switch to the desired tab, and see the controls
appropriate for that method": the tabs are now the last view made, so the transparent drop zone can never lie over them
and take their clicks; the other tabs' controls start hidden in the XIB too. To check on a Mac: B-05 steps 1-2.

## 2026-12-05 — New Professional Project: a tab for each way in

The author: "the Professional, Create Project is too confusing, can you create tabs for each of the ways we can create
a project? ... put the tab group into the create project card." The card now has Project Name, then four tabs -
**Folder** (Choose Folder… or drop), **Model File** (Choose Model File… or drop), **GitHub** (address, Read),
**Running Server** (Connect to a Running Server…, moved into the card) - a line saying what the tab asks for, and
the summary and API Server shared by all. The tabs are a segmented control made in code, not an NSTabView (its hidden
tabs' controls leave the window, where FB finds controls by tag); the drop box is made in code with a tag so it hides
with its tab (`Open ALS Project.incl`: `ALSProjectSetUp`, `ALSProjectIntoCard`, `OpenALSShowTab`). On Folder and Model File
the drop zone fills the tab, a download symbol (`square.and.arrow.down`) centred in it over "Drop folder or file"
(author: "fill the whole area with the dropbox on that tab ... a simple download drop icon in the middle"); the
Choose buttons sit at the right of the tab's line. fblint caught `tab`
as a keyword before hand-over. To check on a Mac: B-05, B-06.

## 2026-12-05 — Build fixes from the author's first build of Groups A-C

The author's build (FB 7.1.6, macOS 15.8) stopped in translation with 9 errors:
- `handle` as a local in `PagesCanvasMouseDown` (Page Designer Canvas.incl): FB's `Handle` type. Renamed
  `handleIndex`; also in the Record Files example (`indexHandle`).
- `for path in ALS_SECURITY_FILES` (ALS Project.incl): a `#define` cannot be iterated; now a `CFArrayRef` local.
- Warnings for `·` and `©` in string literals: written `\u00B7` / `\u00A9` (Page Designer Canvas, the Studio's footer,
  App Shell's copyright pattern, App Sign In, a Mac test).
- `fblint` now reports all three (LESSONS 5, 5a, 5b), so the same mistakes are caught here before a hand-over.

## 2026-12-05 — The Professional app signs in (Group C: P6)

- ALS security detected (`ALS Project.incl`): `SECURITY_ENABLED` from `config/config.py`, `config/default.env`, `.env`
  (the last one set wins; anything but false / no / 0 is on; the `security/` folder every project has is no evidence),
  from a folder, a model file or GitHub. The API Logic Server Project page says which; `Project.json` keeps
  `alsSecurity`. Reference and test: `tools/als_project_reference.py` (ten cases; 25 checks on Northwind).
- `App Sign In.incl` (new, Professional runtime): the sign-in window, at start when security is on and on Log In.
  Branded (author: "branded with a imagery logo and a small copyright. The logo should be in the preferences"): the
  logo from Project Settings' new **Sign-in logo** well (`<project>/Branding/signin_logo.png`, Project.json
  `signInLogoPath`), Imagery's when empty (`Templates/App/SignInLogo.png`, `SignInLogoDark.png` for dark mode;
  copies of the canonical logos), deployed by Generate as `SignInLogo.png` / `SignInLogoDark.png`; the project's
  copyright small at the bottom, else Imagery's.
- The password (author: "This password needs to be stored as encrypted"): looked up across the suite - the Imagery
  apps keep login passwords on the server as werkzeug pbkdf2:sha256 hashes (`app_user.password_hash`, Imagery
  LogicBank Studio's SQL auth provider). The app cannot sign in with a hash, so its own copy, only when the user ticks
  *Remember the password*, is a Keychain item (encrypted by macOS; the Security calls declared in the file, as
  Licence.incl does). The author confirmed the split: the Keychain for the desktop app, the user record in ALS, and
  authentication against ALS for the token. The password in memory is dropped once the login is answered.
- `App Data Professional.incl`: login failures in LogicBank Studio's words (not reachable, no sign-in turned on,
  internal error, wrong password); a 401 drops the token ("Your session has expired. Sign in again"); with security
  on and no token, requests answer "Sign in first (Log In)." without reaching the server. Lite's `AppDataSignIn`
  just answers.
- Edition.incl: `EditionWindowRuntimeFiles` (Lite: the Settings database part; Professional: App Sign In, the
  Settings server part). The generated `AppPagesLogin` opens the window; the main program does at start when
  security is on.
- Editions Design: a business may own both App Builder and Imagery LogicBank Studio; then LogicBank Studio writes the
  Professional rules, which live in ALS (author). LogicBank for FutureBasic stays the Lite edition's.
- To check on a Mac: S-32.

## 2026-12-05 — The Professional app: everything through API Logic Server (Group B: P2, P3, P4)

- `App Data Professional.incl` (new runtime): the same data interface as `App Data Lite.incl` over `ALS Client.incl` -
  one request at a time in a queue (a page asks for lookups, then records), answers on the main thread, lists paged
  by offset to `meta.total`, rows made into Lite-shaped records (the key from `id` when missing), `S_CheckSum` kept per
  record and sent with each update (optimistic locking), the server's answer merged into the saved record, 401/422
  told as "sign in again" (P6 does the sign-in). The server is read for every request (`AppDataServerURL`).
- The Settings window split by edition: `App Settings.incl` (the window, the menu) with the edition's part before it -
  `App Settings Database.incl` (Lite, as before) or `App Settings Server.incl` (Professional). Group A's
  `AppSettingsServerUse` / `AppSettingsServerURL` became `AppDataServerUse( url, security )` / `AppDataServerURL` in
  the data layer: the data layer comes before the shell in the build order, the Settings part after it.
- Edition.incl: the Professional runtime list (`Data Model`, `ALS Client`, `App Data Professional`), the Settings
  part, the start-up (`AppDataServerUse` with the project's API Server and `alsSecurity`, P6), the refusal (a
  Professional project needs an http(s) server). App Generator: no rule files for Professional; a README paragraph.
  P2 holds by construction: every screen file is shared; only the data layer, the Settings part and the rules differ.
- `tools/check_app_pages.py` now lints a generated project in each edition (Lite 30 files, Professional 21: no
  SQLite, no rules - every call resolves).
- To check on a Mac: S-31 (a running Northwind ALS), S-30.

## 2026-12-05 — Editions: Lite and Professional projects; the server in the app's Settings (Group A: P1, P5)

- P1: *Project > New Lite Project…* (⌘N) and *New Professional Project…* (⇧⌘N, with the licence); the two pages are
  headed the same. The open project's edition decides the rest (`StudioUpdateCommands`, Menus.incl): Pages and Import /
  Export Rules are hidden while a Lite project is open (shown, greyed, with none open); the Pages view refuses a Lite
  project; *Generate* names the edition - Generate Lite App / Generate Professional App (author: "smart enough to know").
  `LicenceUpdateMenus` now keeps the licence's answer in two BOOLs and leaves the hiding to `StudioUpdateCommands`
  (Menus.incl comes before Licence.incl and Edition.incl in the build order, so it reads `Project.json` itself:
  `StudioProjectIsProfessional`). Generating a Professional app still stops with an alert until P3+P4.
- P5: the generated app's Settings show **API Logic Server** (Use, Default) when the main program has called
  `AppSettingsServerUse( url )`; the generated address is registered (`UserDefaultsRegisterDefaults`, never saved), the
  user's choice is the user default `Server URL`; `AppSettingsServerURL` is what the Professional data layer reads per
  request. A Lite app shows the database folder as before.
- Checked here: fblint 0 problems (Studio and runtime), run_tests. To check on a Mac: S-29 now; S-30 after P3+P4.

## 2026-12-05 — Page designer: the canvas, in FutureBasic (branch claude/page-designer)

- Author: "go ahead and build the canvas in FutureBASIC". Reference first: `canvas_place`, `page_place`, `smart_anchors`
  (VCP's eight anchors per card, the closest pair; middles first on a tie, so cards in line meet in the middle),
  `canvas_hit`, `relate` in `tools/pages_reference.py`, with tests.
- `Page Designer Canvas.incl` (new, before `Page Designer.incl`): a subclassed view in a scroll view where the parts
  table was; `_viewDrawRect` draws a faint grid, the connectors (dashed `BezierPath`, an arrowhead, a badge with the
  association's name and cardinality) and the cards (system colours: light and dark follow); `_viewMouseDown` /
  `Dragged` / `Up` pick, move (saved as "x", "y"), and draw a connector from a card's circle (`PagesProposedLinks`
  decides); double-click; `_viewMenuForEvent` and a new right-click menu `_mPagesContext` (Menus.incl); an entity
  dropped from Entities (`ViewRegisterForDraggedTypes`). This Page / All Pages switch. No Objective-C in it: the Pages
  view (still Objective-C) gets a canvas callback and nine small C functions the canvas calls; the parts table is
  hidden and keeps the selection; a dropped entity's card lands where it was dropped.
- Author's requirements for Professional, recorded (not built): P1 New Lite / New Professional Project and the Studio
  following the project's edition; P2 Professional keeps every Lite feature; P3 App Builder reads ALS projects, never
  makes them; P4 every operation through the API; P5 the server's URL in the app's Settings; P6 security detected,
  login and token (`design/Editions Design.md` -> Requirements; `BACKLOG.md`, priority 4).
- Checked here: fblint 0 problems, the reference's tests, the Objective-C block with GNUstep (only its known AppKit
  gaps). To check on a Mac: S-26 steps 11-15 - above all the drop (FB's drag events with a custom type) and the
  right-click (`_viewMenuForEvent`), which no FB example shows.

## 2026-12-05 — Page designer: the Add Entity to Page sheet; the canvas designed (branch claude/page-designer)

- Author: New Page asks first for the primary entity; the entity's attributes as checkboxes, the key always on
  (read as read-only); Detail ("scalar"), List, Tiles ("grid"), List with detail; navigable or not; Add Entity to
  Page; more entities by right-click, double-click or a toolbar button, the relationship defaulted from the model.
- Reference: `part_shows` (a part's attributes, the key always), `tiles` as a display, the check for an attribute
  the entity does not have and a key left out; tests in `tools/pages_reference.py`.
- FB: `Pages.json` parts gain `attributes` and `navigator`; `PagePartAttributes` (`Page Parts.incl`) hides the others
  in a part's XIBs, each keeping its tag; Tiles uses the part's List. `Page Designer.incl`: the sheet
  (`ABPagesEntitySheet`) on New Page..., Add Entity... (button, right-click menus, a double-click in the palette) and a
  double-click on a part; `PagesDesignerFields` gives it each entity's attributes, key and hidden ones.
- VCP's Stack Builder read (read-only): cards at saved places, dragged; connectors with 8 anchors per card, the
  shortest pair, a badge. Designed the Pages work area the same way, at two levels (a page's parts; all pages), with
  the author's Customer -> Orders -> Open Order -> Order + items + summary example (`Page Designer Design.md`, "The work
  area as a canvas"). Filtering on pages added to the backlog (author: "a later step").
- Author: FutureBasic and its Cocoa toolbox before any Objective-C or C - a coding rule (7a), the canvas designed on FB's
  view events and BezierPath calls (headers checked), the Studio's existing `BeginCFunction` blocks in the backlog to
  port. Author: building an app that integrates with ALS stays Professional; Lite is the marketplace's seed
  (`Editions Design.md`); marketing material later (backlog).
- Not yet on a Mac (S-26 steps 7-10).

## 2026-12-05 — Page designer, phase 3: every page part its own XIBs and tags (branch claude/page-designer)

- Author: "create a new branch ... we're gonna start working on the page designer"; answers: the design document is
  enough; the generated app first; running pages wait for ALS; Generate App overwrites a part's XIBs; Save saves the
  part with the focus (recorded in `Page Designer Design.md`, Decided 2026-12-05).
- Reference first: `part_name`, `part_nibs`, `part_constants` and the check for two parts named alike in
  `tools/pages_reference.py` (tests: names, a second part numbered, titles with punctuation or starting with a digit,
  XIB names, a hidden attribute keeping its place, a List 20000 above, the clash reported).
- FB: `Page Parts.incl` (new, before `XIB Generator.incl`): `PagePartName`, `PagePartNib`, the part tag constants.
  `XIB Generator.incl`: `XibViewDocument` / `XibListDocument` take the name their constants are made from (the
  entity's or the part's); `XibGeneratePart` writes a part's XIBs and Model Tags block; `XibPartNibs` lists them for
  the project's Resources (`App Generator.incl`). `Binding Generator.incl`: the `...At` functions on any Form's or
  table's tags, the old names wrapping them. `Pages Model.incl`: the check reports two parts with the same name.
  `Project Actions.incl`: `ProjectPagesIntoDictionary` hands the checked pages to Generate App (Professional only).
- `tools/check_app_pages.py` now lints bindings shaped as the generator writes them, with a page part's call.
- Not yet on a Mac. Next: phase 4, the pages in the generated app.

## 2026-12-05 — Backlog: git for generated apps, GitHub or a generic server

- Author: a local git server on the Mac ("not GitHub ... but it does have some user interface"); Git on / off and the
  server's base URL in App Builder's Settings, a repository name per project, "each generated app has its own
  repository", the same whether GitHub or a generic git server. Recorded in `BACKLOG.md` (it replaces the plainer
  "Generate App commits to git" item) and decided in `Generator App Design.md` (Git). Not built.

## 2026-12-05 — Review: Imagery LogicBank Studio's ALS connection (C++)

- Author: "review how my C++ code builds applications using Wt C++ and most importantly, the API Logic Server
  connections". Read-only, at its main (a6d7a92).
- Found: Studio does not generate applications. Its screens are hand-written Wt views over its own ALS (made by
  `genai-logic create` from its schema); a customer's ALS project is named by its folder (and a Git remote), the model
  read from `database/models.py`, `docs/db.dbml` or `app_model.yaml` - never `/metadata`. Its JSON:API client
  (libcurl, JWT from `/auth/login`, one large `page[limit]`, foreign keys as attributes) carries lessons from live
  servers the FB side lacks: a client key on POST for PostgreSQL, null not "", `filter[x]=null` read as text, errors
  made readable. Backlog: *From Imagery LogicBank Studio's ALS client*.
- The FB side already does more on two points: paging by offset until `meta.total`, and a model from a public GitHub
  repository.

## 2026-12-05 — After delivery: App Builder or FutureBasic (user guide 12.1)

- Author: "We'll need a section in the documentation that represents the developers need to update an existing
  application after it's been delivered. Do we go back to app builder or do we give them the way forward as a normal
  FutureBASIC developer".
- Answer, in `USER_GUIDE.md` 12.1: both, by what changes. What the model drives (tables, columns, controls, rules as
  sentences, About, branding) goes back through App Builder and Generate App, which rewrites only its own files; what
  the developer owns (actions, menus, windows, reports, rules in FB) is plain FutureBasic in the files that are theirs.
  Taking the app over for good (copying `FBapp/` out) is allowed and one way.
- Found while writing it: a new version of a delivered app opens the user's existing copy of the database, which no
  one upgrades - a new column is not there. The guide gives the hand fix (`ALTER TABLE ... ADD COLUMN` at start-up);
  the runtime doing it is a backlog item, with git after Generate App.

## 2026-12-05 — The generated app's Settings: the database's folder

- Author: "The generated app should also have a settings dialogue ... the database with a button to open the folder
  ... I think it's better just to open the folder. The location is a folder setting for where the database lives".
- `src/Runtime/App Settings.incl` (new, in `AppRuntimeFiles` after `App Toolbar.incl`): Settings… (⌘,) in the
  application menu, a window with the database's folder and file, Choose…, Default, Show in Finder. The generated
  `.main` calls `AppSettingsMenu` after `BuildMenus`. Everything answers through FB's callbacks
  (`MenuItemSetActionCallback`, `ControlSetActionCallback`), so existing projects get it on the next Generate App with
  their own Menus.incl and EventHandlers.incl untouched.
- `Data Model.incl` (and its copies in the LogicBank and Web Toolkit examples): `gDataDefaultDatabase` keeps where the
  app keeps its database; `DataDatabaseUpdate` picks the file in the chosen folder (user default `Database Folder`)
  while it is there; `DataDatabasePath` for the window.
- Choose closes the database (its last changes written into the file), copies it into the folder (or uses / replaces
  the file of that name already there), reopens and shows the page's records again. Default goes back; the copy keeps
  what was changed in it. `check_app_pages.py` lints it with the generated pages. G-08.

## 2026-12-05 — The workspace in Settings

- Author: "add another setting for the workspace ... a path setting for the workspace and it should be defaulted to the
  workspace. There should be a button to open workspace from that Settings button in the Finder."
- Settings (⌘,) has a Workspace row: the path (selectable, middle truncated, the whole path as its tool tip),
  Choose… (a folder; a new one can be made in the panel), Default (dimmed until another folder is chosen), Show in
  Finder. Kept in the user default `Workspace Path`; not set means Application Support's `workspace`, as before.
- One place decides: `StudioWorkspaceURL` (Studio Library.incl) reads the setting, makes the folder when missing, and
  falls back to the default one when the chosen folder cannot be made (a drive not connected). Project Workspace.incl's
  three paths and Open Project's starting folder now ask it instead of building Application Support's path.
- Projects made before stay where they are: Recent Projects keeps their paths. The runtime and templates are put into a
  new workspace the first time Generate App or the diagram needs them (`StudioLibraryReady`). S-06a.

## 2026-12-05 — Help › Your Licence… did nothing: macOS moves the Help menu's items

- Author: "I can't open the License page in the app", then "that menu shows no window", "no alerts".
- Found on the Mac with temporary alerts (be05ed3, 1f97489, 15789cd; the second crashed the app itself, an autoreleased
  string kept in a static and a menu item's target messaged): the menu command never reached `LicenceShow`. macOS
  15 puts "Send Studio for FB Feedback to Apple" and two separators at the top of the Help menu, and FB's item number
  in `DoMenu` is the item's place: Your Licence… arrived as item 6, not 4. App Builder Help and Show Workspace were
  moved too.
- Fixed: each Help item carries its number as its tag, `DoMenu` reads the tag (`MenuItemTag`), and the licence's
  title change finds the item by it (`StudioHelpItem`, Menus.incl). The same fix in the SQL Generator and LogicBank
  examples, whose Help menus are built the same way. The temporary alerts removed. LESSONS 12f; FB Coding Rules 28.
- Then the page opened blank (the trail right, nothing under the heading): its contents were built into the view
  `StudioFindView( _licenceView )` returned, and Cocoa's tag search does not reliably find a view FB made (LESSONS 7):
  nothing, or another view tagged 9. Now `fn WindowViewWithTag( _window, _licenceView )`, FB's own lookup; the same for
  the Pages and Rules pages, made the same way and not yet tried on a Mac (S-26).
- At first not a Licence page problem: the page was never asked for. A window of its own was tried and taken back (author:
  "building it as a cocoa window is not an option. we need to identify this issue").

## 2026-11-29 — PDF Designer: the design, the route decided

- Author: a new module, "a PDF designer with templates", in Professional and sold on its own; the C++ version is
  Imagery ECM's banded engine (`render/`, about 1,300 lines, MIT, ours; PDFGen public domain). ECM has no visual
  designer (its TODO planned pdfme).
- First draft: the engine ported to FB (it can be: FB draws a PDF with four `CGPDFContext` calls declared by hand and its
  own AppKit calls). Then the author: "This engine should not be shareable ... I could just sell them Imagery ECM, and
  we just need a client side"; "eliminate the Wt libraries from Imagery ECM ... you have to have the client. Is that
  feasible?" (yes: ECM's engines are Wt-free libraries already; Wt is the console, 13 pages, and the HTTP layer, 7
  endpoints as `WResource`s, lightly coupled); "transfer the PDF designer from Imagery ECM Professional to Imagery
  MyDocuments Professional, as well as migrate the application to FutureBASIC ... integrated into the generated apps".
- `docs/design/PDF Designer Design.md`, rewritten on that: ECM headless renders; two designers (MyDocuments in Wt, the FB
  module) save versions into ECM and preview by pinning the version on `/render` (ECM never follows a draft); every
  template carries its data format (author: "the template that a developer designs, and a data format to fill the data
  in"), filled in FB by path (`PDFDataSet`); licence bit 10. The port is kept as a note for Lite, not planned.
- Learned: FB's view subclass events (`_viewDrawRect`, `_viewMouseDown`, `_viewMouseDragged`) make an FB canvas possible.
- Author: a reason to upgrade from Lite to Professional (included there), and sold on its own by the year for developers
  who embed it in their own apps, with documentation: the user guide is part of the module (design, Licensing and the
  offer).

## 2026-12-04 — The example DMG picks the build of this generation

- On the Mac the script kept refusing ("Model.json is newer") with no way to see why. It now gathers every build of
  the app (FBapp, and Spotlight's) and takes the newest whose `Contents/Resources/Model.json` is the generated one,
  byte for byte - a build of this very generation, wherever FutureBasic put it. When there is none it lists each build
  with its time beside the generation's time and names the project to build. The time check is left for the code
  (`.incl`, `.main`, `.glbl` newer than the program), with both times in the message. Tried here with stand-ins: no
  matching build (listed), a matching build (made), a newer source file (refused with times).

## 2026-12-04 — The example DMG refuses a stale app

- The first Northwind DMG on the Mac held an app with no data: the generated source still had the 26 November runtime
  (Generate App had not run since the update), so the app had no `DataDatabaseFound` and looked for the database at
  a bare file name. `tools/make_example_dmg.sh` now refuses when any runtime file in the generated source differs from
  `src/Runtime` (Generate App copies them verbatim), and when a generated file is newer than the built program; it
  says what to do (Generate App, build, run again). Tried here with stand-ins: both refusals, then a pass. LESSONS 16a.

## 2026-12-04 — The example DMG in one command

- Author: "I need a self-contained script". `tools/make_example_dmg.sh` with no arguments (or a project's name) finds
  everything itself: the project in App Builder's workspace (its name, with or without " Project"), the database
  (Project.json's `source`, read with `plutil`), the built app (the newest `.app` in FBapp with a Model.json, else
  Spotlight's); it says what it found and warns when the app is older than the generated source. When the site's
  clone (`../imagery-fb-site`) is beside the repository and the DMG was made, it rebuilds the site with the DMG on the
  Examples page and prints the command that publishes it. The three paths can still be given.
- Tried here with stand-ins for the Mac's tools (codesign, hdiutil, plutil, ditto): the project, app and database
  found; the staged DMG holds the app, the source, the database, LICENSE, NOTICE and the Read Me; Model.json is
  `"database" : "db.sqlite"` in both; data.fbproj lists it; a source file naming `/Users/...` is refused, and so is
  an unknown project (with the workspace's projects listed). That first try also rebuilt this container's clone of the
  site before any DMG existed: the site step now runs only when the DMG was made (the clone was put back).

## 2026-12-04 — Northwind as a free example app: a DMG with the app, its source and its database

- Author: "post the source code and compiled app for Northwind, as well as the database file into a DMG file, share
  it on my fb site, and then post a note to the list". The author chose MIT for the whole source, App Builder's runtime
  included: the runtime files without a licence line now carry it (`App Shell`, `App Data Lite`, `Binding Support`,
  `Data Model`, `Data Records`, `Data SQLite`, `Logic *`, `Record Popover`; the copies in the LogicBank and Web
  Toolkit examples follow).
- A generated app opened its database at the path Model.json names - a path on the developer's Mac, so a copy given
  to anyone else found nothing (and SQLite would have made an empty file there). `Data Model.incl`:
  `DataDatabaseFound` - Model.json's path while the file is there; else the user's copy in
  `~/Library/Application Support/<app>/`, made on the first run from the file of the same name in the app's
  Resources. The app bundle is never written to; the user's changes survive an update of the app. Its Objective-C
  could not be compiled here (GNUstep's runtime lacks the CF types and the syntax): the Mac build is its check.
- `tools/make_example_dmg.sh` (on the Mac): the source without build products, the database beside it and in its
  Resources (`data.fbproj`), Model.json's database made the bare file name, in both the source and the app; refuses
  any text file naming a `/Users/` folder (JSON's `\/` too) and any FutureBasic toolbox file; LICENSE (MIT), NOTICE,
  README, Read Me First; signed (Developer ID or ad hoc), notarized with `NOTARY_PROFILE`.
- `tools/make_site.py`: `/examples/` and `/examples/northwind/`, the DMG in downloads, a card on the home page; a
  rebuild without the DMG in `dist/` keeps the one the site has.
- `docs/Northwind Example Post.md`: the note to the list.

## 2026-12-04 — The API Logic Server Project page in the Welcome page's style

- Author: "do the API Logic Server page too". `ALSProjectView.xib` as the New Project page: the logo (tag 108,
  `_alsProjectLogoImage`), the form in a card, From a Running Server... / Cancel / Create below it. The drop zone (a
  subclassed view) was placed from fixed offsets off the page's top; it now takes the frame and resizing of the XIB's
  drop box, found under the drop label in the card (`ALSProjectSetUp`), so a layout change in the XIB cannot leave it
  behind. The summary grows and shrinks with the window; the API Server row keeps to the card's bottom.

## 2026-12-04 — The New Project page in the Welcome page's style

- Author: "the create project should have the same style". `NewProjectView.xib`: the Imagery logo (tag 107,
  `_newProjectLogoImage`), the product's name and line at the top; the form in a card (`StudioCardAround(
  _newProjectNameEdit )`); API Logic Server Project... left, Cancel and Create right, below the card. The page is its
  own heading (`FitOwnHeadingView`; the window's heading hides while it shows, `Menus.incl`). The tables found fill
  the card's lower part and grow with the window.

## 2026-12-04 — The Welcome page's buttons below the card

- Open Project... and Create Project moved out of the Recent Projects card to the page under it, at the right
  (author: "should not be in the card view, but outside, below"). `WelcomeView.xib`: the card is 44 pt shorter and
  starts 64 pt above the page's bottom; the buttons sit 16 pt from the bottom, right-aligned with the card, and keep to
  the bottom right as the window grows. The table, the tiles, the search and the List / Tiles switch follow the
  table's frame in the card, so nothing in code moved.

## 2026-12-04 — FutureBasic 7.1.6: the headers indexed; a bug in its Control.incl

- The author upgraded to FutureBasic 7.1.6 and pushed its headers and examples to FutureBasic_Documentation (`b000148`;
  the previous set in `older/`). Against the previous set: 34 toolbox names added (ServiceManagement's SMAppService,
  CIRAWFilter, two String calls, dispatch semaphores ...), one removed (a misspelled AVSpeech callback we never used),
  73 headers changed; `Toolboxes/OptionalHeaders/` new; the examples folder is now `FB Examples` (587 programs).
  None of our own toolbox declarations clashes with a new one; every check passes against 7.1.6's headers.
- The build error ("Unknown variable type ... NSControlEvents", `CocoaUI/Control.incl` 187-188) is 7.1.6's: the two
  `ControlAddControlEvents` / `ControlRemoveControlEvents` lines were taken out of their `>= 270000` guard (lines 176
  and 189 commented out) while the type stays defined only inside one (line 26), so with Base SDK 26.x every Cocoa
  project stops. A local fix restores the two lines (the file then equals the previous one; tested here), until the FB
  team ships one. `FB Documentation Map.md` records the version, the bug and the rename.
- `fblint` finds the examples under `FB Examples` (or `FBExamples` before 7.1.6): with the old name only it would have
  learned no opt-in headers from them and become lenient.

## 2026-12-03 — Right-click menus that open: the menus built before the window; Control-click

- Author: no menu on the list or the tiles; "it's a mac, so only one button, and a right-click is usually interpreted
  as a Ctrl-Click". Cause: `Studio for FB.main` ran `BuildWindow`, `BuildSubViews` (which attaches the menus) and only
  then `BuildMenu`, so `ResponderSetMenu` attached menus that did not exist yet - on the list since 2026-11-27, and on
  the tiles. `BuildMenu` now comes first (it touches no view), which also lets the launch's `StudioUpdateCommands` set
  the items. The tiles' watcher also takes a left click with Control held. Generated apps already build menus first.
  LESSONS 12e.

## 2026-12-03 — The Welcome page's tiles: a right-click menu

- Author: "can you add right click dropdown context menu to the Welcome screen project cards?" The list's own menu
  (`_mRecentContext`: Open, Show in Finder, Remove from Recent Projects, Delete Project...) is attached to each tile's
  panel, click area and name (`ResponderSetMenu`), so its commands are the list's code. A right-click must act on the
  tile clicked, as a list's right-click selects its row first: a local event monitor (`NSEvent`, installed once by
  `ProjectTilesWatchRightClicks`) sees each right-click before its menu opens and, over a tile, picks it
  (`ProjectTilesRightClicked`: the ring, the table's selected row). S-03 steps 7-9, the user guide, PROJECTS_FEATURE.
  Not yet on a Mac.

## 2026-12-03 — Web Toolkit: the Orders example on SQLite (the first step to 1.0)

- Author: "Yes" (to starting the SQLite example). The example's in-memory layer (`Data Memory.incl`) is replaced by the
  data runtime App Builder's generated apps use - `Data SQLite.incl`, the SQL Generator (`DataObject.glbl`,
  `DataObject_Super.incl`, `DataObject.incl`), `Data Model.incl`, `Data Records.incl` - identical copies of
  `src/Runtime`'s (`run_tests.sh` checks), the project linking `-lsqlite3`. Same functions, so LogicBank and
  `Web Binding.incl` run on it unchanged.
- `Orders Database.incl`: the database in `~/Library/Application Support/Orders Web Toolkit Example/Orders.sqlite`, made
  the first time from `Orders Schema.sql` (opened by `DataSQLiteOpen`, then the statements run one by one; `DataOpen`
  refuses a missing file); `OrdersDatabaseIsEmpty` so the sample data goes in once; `OrdersDatabaseStartOver`.
  `Pages.incl`: `AppStarting` opens it before the rules; a Data menu, Start Over with the Sample Data (asked first).
- `Orders Schema.sql` matches `Model.json` (`tools/check_orders_schema.py`, 10 checks: the file run as the app runs it,
  the tables, the sample data through the rules on SQLite - 450 and 2,490.90, balances, a save over the limit refused).
  Numeric columns default to 0; no NOT NULL, so a missing value meets the rules' message, not SQLite's.
- Docs: the example's README, the toolkit's README and user guide (the limitation gone), the feature page, TESTING,
  H-04 steps 9-10. Not yet on a Mac.

## 2026-12-03 — Document templates: one template in App Builder, MyDocuments and ECM

- Author: "Templates in App Builder are identical to [PDF] templates in MyDocuments and Imagery-ECM." Recorded as
  decision 6 of `PDF Designer Design.md`: one format (ECM's specification the only contract; additions go there first),
  one store (ECM), one gallery, one check (ECM's parser, the clients held to a shared conformance set), and one name
  (*document templates* in App Builder, apart from `src/Templates`, the generated app's starting files). Backlog: the
  conformance set.
- Then the author: "AppBuilder stores PDF templates in local workspace, and can be selected. When selected they are
  copied to the application support folder for the selected generated app, unlike templates in ECM which are stored in
  ECM database schema." Corrected: one format, two stores - App Builder's library (`workspace/Document Templates/`),
  a project's selection copied into its app's Application Support folder (and, proposed, its resources, for other
  Macs); ECM's database for ECM and MyDocuments; the same JSON moved between them. The designer's Save writes the
  library. New questions: how an app renders a template it keeps (proposed: `/render` takes the template in the
  request), and whether Lite apps print.

## 2026-12-02 — Web Toolkit: the docs and the test case for a 0.9 preview

- Author: "Where do we stand? ... Is it at release level yet and what do we need to do to get it there?", then "start on
  the docs and the template test case". Assessed: complete for what it promises and partly tried on the Mac; not at
  release level for want of a Mac pass, accurate docs and the author's name decision. Proposed: 0.9 as a preview for
  your own Mac or network, then 1.0 (SQLite, HTTPS and sign-in, hardening, unattended running).
- `src/WebToolkit/README.md` rewritten (0.9; getting started from nothing; what you get, the phone included; what has
  been tried; known limitations - no sign-in, plain HTTP, records in memory in the example, no live updates, one address
  per app; the way to 1.0). `Template/README.md`: the first run step by step with what you should see, stopping, a table
  of what goes wrong (502, address in use, `fastcgi_params`, nginx not found, port 9010 taken, the red band), the
  LaunchAgent. `User Guide.txt`: version, before you start, limitations. `WEB_TOOLKIT_FEATURE.md`: its status (it said
  "not yet compiled on a Mac"). TEST_SCENARIOS H-04a (the template from scratch, step for step with its README), H-04
  steps 7-8 (the crash fix, a reload), H-05 step 3 (a saved XIB in Interface Builder). Every claim checked against the
  code (`Server Window.incl`, `web.js`'s message when the server does not answer, nginx's pid in the folder).

## 2026-12-02 — The Studio's footer: the copyright centred, the window taller to match

- Author: the copyright "is too close to the bottom of the window, please center it in the space below the card. If you
  have to increase the size of the footer, also increase the size of the whole window." The footer is 32 points (was
  22), the copyright centred in it top to bottom (`Windows.incl`); the window 10 points taller to match (`MainWindow.xib`
  807 high, the heading and the entity list moved with it; `_mainWindowHeight` 807; minimum heights 630 / 650), so the
  pages keep their size. Everything above the footer is placed from `_studioFooterHeight`. A1 step 6. Not yet on a Mac.

## 2026-12-02 — The Studio builds without warnings

- The author's Build Log (after pull request #55): five clang warnings. Four "discards qualifiers": a `CFTypeRef` from
  `DictionaryObjectForKey`, `ArrayObjectAtIndex` or `LicenceKept` assigned uncast to a mutable array or dictionary
  (`Rules Model.incl` 437 and 449, `Rules Page.incl` 583 and 605): cast. One "set but not used": `docView` in
  `ProjectTilesBuild`, left when the tiles' parts moved inside their tiles: removed.
- `fblint` now reports an uncast assignment of those fns to a variable declared `CFMutableArrayRef`,
  `CFMutableDictionaryRef` or `CFMutableStringRef` (per function, and the globals), with the cast to write; it finds
  the four in the old files and none in the new (`FB Coding Rules.md` 9a).

## 2026-11-30 — Generated apps: a list shows at once again (the tiles made only when shown)

- Author: "strange behavior for all the generated apps. The record lookup is too slow now, it was not slow earlier",
  then "it's when the results are being retrieved when user selects one of the Entities in the navigation bar".
- Cause: `AppPageShowRecords` called `RecordTilesShow` for every list, and it made or refilled a tile per record (up to
  400; four views each, each placed by tag, FB finding each by searching the window) though the grid was showing; the
  hidden tiles then made every tag lookup slower (`RecordTilesSelect`, the Form's fields). It came with records as tiles
  (2026-11-27) and grows with the table.
- Fix (`src/Runtime/Record Tiles.incl`): the records are kept on the page and the tiles marked stale; they are made when
  the page shows tiles (`RecordTilesApplyMode`, which now follows `RecordTilesShow`), and the navigator's record is
  ringed then (`pending`). With the grid showing, a list costs only the grid. LESSONS 12d. Generated apps get it at
  their next Generate App. Not yet on a Mac.

## 2026-11-30 — The Studio's surfaces a step apart; the tiles' text white or black, coloured icons; Return kept for the field

- Author, after two tries (white tiles; cooler greys): "background in dark mode is black, and the card is one step
  lighter, and the tiles are lighter than that, with text as white. In light mode, the background is light grey, the
  card is one step darker, and the tiles are white with black text. Add some color to the icons and make them a few
  pixels bigger." `Branding.incl`: `StudioWindowColor` (given to the window after it loads, `Windows.incl`),
  `StudioCardColor`, `StudioTileColor`, each a fixed, slightly cool value per appearance (so every card in the Studio
  follows). The tiles' text solid white or black (`ProjectTilesInk`; the name an attributed title, a button's title
  taking no text colour otherwise). The project icon 44 points (was 36), blue / green / orange by target; the calendar
  red and the person indigo, 16 points.
- Author: typing a description and pressing Return also pressed Create Project. A button's key equivalent gets the key
  before the field being edited: Create Project's Return is taken away while a description is edited and given back
  when editing ends (LESSONS 12c). S-03, S-04, B-04a updated. Not yet on a Mac.

## 2026-11-30 — Collection View for FutureBasic: the lesson kept, a module for the FB list

- Author: "okay, but we learned, please capture that"; "let me share the CollectionView with registered xib views for
  the FB list, so others can benefit from this".
- Kept: LESSONS 12b and `XIB Reference.md` -> *Repeating views* (Apple's two repeating views, how the copies are made
  and filled, what FB's toolbox wraps and what it does not).
- Built: `src/CollectionViewExample` (MIT). `Collection View.incl`: the data source (`CVTiles`: the count, a copy of the
  registered XIB per record with its `representedObject`, each tile's width from the columns, a click and a
  double-click to FB functions), a flow layout laid out again on every width change, the item class drawing the ring
  (`CVTileItem`); FB calls `CVTilesMake` / `SetItems` / `SetActions` / `SetColumns` / `Selected` / `Select`.
  `TileItem.xib`: one `NSCollectionViewItem`, its fields bound to `representedObject.<key>`. Twelve sample tiles, a 2 / 3
  / 4 switch, the About Imagery window (its copies checked identical by `run_tests.sh`). README with the post's text;
  item 4 of the one FB list post, held until it runs on the Mac (H-09) and has its page on the site.
- Author: "can the data be a JSON, rather than an XML?" (the records were FB dictionaries; the XIB is the tile's design and
  stays a XIB), then "JSON can hold images as base64 encoded values": `Sample Records.json` (thirteen records, the first
  with App Builder's icon as a base64 PNG, the others an SF Symbol's name), read with `NSJSONSerialization`; each record's
  `icon` from `DataWithBase64EncodedString` + `ImageWithData`, or the symbol.
- Found on the way: `SegmentedControlSetSegmentLabel` (not `...SetLabel`); a function given with `@fn` is defined
  before the call that gives it (the tiles' actions in their own file, before `Windows.incl`); `index` kept out of FB
  names (LESSONS 5), though FB's Key Words file does not list it.

## 2026-11-30 — Repeating views, the Apple way: NSCollectionView (researched)

- Author: the tiles should come from a XIB loaded with `nibview`; then "we need to learn how Apple does that with
  repeating views". Apple's answer is NSCollectionView: one item designed in a XIB, a copy per record (reused while
  scrolling), a flow or grid layout, selection built in, and each copy reaching its parts through its item, never
  window-wide tags (the clash a XIB loaded once per tile with `nibview` runs into). View-based tables do the same for
  rows. FB wraps NSCollectionView but documents it nowhere (no example, no page, no wrapper source in the documentation
  repository), so a Mac test comes first (BACKLOG). `ProjectTileView.xib` drafted as the item's view, not yet loaded.

## 2026-11-30 — The Welcome page's tiles: each tile's parts inside it

- The Studio built (FB had been running through the pulls: the old file list; quit, `update.sh`, built). The author's
  screenshot: "stuff is not bound to the tiles", "there should be a hierarchy". The icons, dates and pencils sat on the
  scrolling page beside the panels, so the window's first resize left them behind (or, the pencils, a tile further).
  `ProjectTilesPutInTile`: every part is now a subview of its tile's panel (`BoxContentView`; no title, no margins),
  its frame from the tile's corner, the name, description and author stretching with it, the pencil at its right
  (LESSONS 12a). Not yet on a Mac.
- The tiles' fill in dark mode is a step lighter than the card (the author asked on 2026-11-29 for "lighter than the
  window but not white"); white is the light mode's.

## 2026-11-30 — Build after pull request #51: the old file list again

- The author's build: 60 translation errors, every unknown function in the four files added on 2026-11-29 (`Rules
  Model.incl`, `Rules Page.incl`, `Project Tiles.incl`, `Settings Window.incl`). The project file on main lists them, in
  order: FB had written its in-memory list over the pulled one (LESSONS 1, a third time). The fix on the Mac: quit FB,
  `tools/update.sh`, open the project from Finder. `update.sh` now names any Studio source file the project leaves
  out (its count of at least 40 entries let four missing files pass).

## 2026-11-29 — The backlog reviewed: every item Planning, Doing or Complete

- Author: "go back through the backlog ... anything that's been completed is taken care of as well as any updates ...
  new items ... a status: planning, doing, complete". `docs/BACKLOG.md` rewritten with the three statuses (Complete:
  done, or tried on the author's Mac; Doing: being built, or built here and waiting for the Mac; Planning: designed or
  agreed, not started): 51 Complete, 46 Doing, 150 Planning.
- Brought up to date: the priorities (dated 2026-11-25, half done) rewritten for today; items done since but still open
  (the generated app's toolbar, the rules bridge in FB, the Rules page, right-click menus, Settings, the site live, the
  licensing decision); built-but-untried items moved to Doing with the Start here test case that tries them; the License
  Server's progress (catalog, Stripe in test mode, renewals). New: the user guide as a book, the commits report, the
  Welcome page tiles and the tile link, the iOS decision, the Page Designer's next steps, a warning when an app has no
  rules. Checked: Test_Xib_View's `BuildMenu` is still never called.

## 2026-11-29 — A tile's name opens its project

- Author: "I presume you've already got the app title in the tile view clickable". It was not (a click picked the tile,
  a double-click opened it). The name is now a borderless button above the tile's clear button (as the pencil is):
  one click opens the project; elsewhere on the tile a click still picks it. `ProjectTilesNameClicked`; S-03, B-04a.

## 2026-11-29 — The Page Designer and the PDF Designer together

- Author: the Page Designer "is a key piece to selling a usable tool ... but we need a PDF designer as well"; "in page
  designer, an option to save as PDF template", a shell to brand, lay out, make single or multi-page, with page numbers.
- Designed (`PDF Designer Design.md` -> *From the Page Designer*): the Page Designer decides what a document holds, the
  PDF Designer how it looks. Each part maps to a band (branding -> page header; driver and parent Details -> report
  header blocks; a child List -> column heading and detail rows; a Detail following a row -> a column; totals -> report
  footer; copyright and page numbers -> page footer); a sheet chooses paper, one per record or the list, single or
  multi-page, page numbers, branding, totals. Samples from the project's database; the template remembers its page
  (Update from Page). ECM needs `max_pages` / `{{#more:}}` and, for three levels, groups.

## 2026-11-29 — Test scenarios: Start here (28 test cases)

- Author: "I have not been able to test anything but a plain old vanilla generated app ... I haven't seen any business
  rules. I haven't seen the tile view either." A plain app has an empty `Rules.incl`; the Welcome page's tiles were not on
  main yet (the branch is merged by pull request; `tools/update.sh` follows main).
- `docs/TEST_SCENARIOS.md`, area S, *Start here*: 28 test cases in order, from `tools/update.sh` to the Telecom sample with
  its rules copied in (the step plain apps lack), each rule case with the record, the change and the exact result,
  checked on the reference engine first (Silva 120 -> 485; Kenji refused at 545 over 500; Maria 240 -> 75; the suspended
  phone; the full plan; reversed dates; Tokyo 140 -> 100). Then the lookups, tiles, navigator, auto-complete, theme,
  diagram, Rules page, Lite and the licence, the Pages view (no scenario before), menus, the web app.
- Corrected on the way: location and the camera in Safari need a secure page (H-07 now says so): Responsive Design Mode on
  the Mac, or HTTPS on an iPhone.

## 2026-11-29 — The Welcome page: tiles, search, Settings

- Author: tiles in a grid (three columns) beside the list, the default chosen in Settings ("default project view"), a
  search for a long list; each tile an icon for the target (desktop, enterprise on API Logic Server, mobile), the name,
  a short description, created and the author. `Project Tiles.incl` and `Settings Window.incl` (new, in
  `data.fbproj` before / after `Recent Projects.incl`); `Project.json` gains created, author, target; 200 projects kept.
- Built here, not on a Mac yet: FB statements as the generated apps' tiles (proven), a few `cln` lines (the card, the
  click count), FB's `searchfield` (its events are a text field's, plus `_searchFieldDidEndSearching` for the x).
- No API Logic Server logo is in any repository: a server symbol for now.

## 2026-11-29 — The three ways to deliver, in order

- Author: page 2's picture "focused only on the iPhone and iPad. We need to focus first on standalone applications for
  the lite edition. Second, professional applications and third mobile applications." `docs/design/Delivery Simple.svg`
  (`tools/make_hybrid_svg.py`): three rows in that order, App Builder beside them; page 2 of the brief uses it, with
  its bullets in the same order. Then (author): the Imagery logo above App Builder's name in the green column (the white
  logo in dark mode), and FutureBasic's own leaf with the FB pencil (the editor's icon, `fb_logo.png` from
  FutureBasic_Documentation's examples, kept as `docs/design/images/futurebasic_leaf.png`) on each box that is
  FutureBasic code, with a key. The images are embedded in the SVG, so it stands alone. Then (author): "just use the IB portion of the logo ... like it is an icon on the Mac" -
  App Builder's own icon (`docs/design/App Icon.png`) in place of the full logo.

## 2026-11-29 — The brief stored on the site, unlinked

- Author: "add this document to the site but not visible by any links". imagery-fb-site `briefs/FutureBasic-for-Many-More-People.pdf`
  (no page links to it; anyone with the address can open it). `tools/make_site.py` keeps `briefs/` when it rebuilds.

## 2026-11-29 — The brief for Brian and Bernie (off list)

- Author: the screenshots and the opener in a single PDF, at most five pages, for Brian and Bernie before the list.
  `tools/make_fb_brief.py` writes `docs/brief/FutureBasic for Many More People.pdf` (5 pages): the opener, what exists
  (with Available / In testing / Designed), the Mac app, the web and the iPhone, the hybrid design. The Web Toolkit
  screenshots are rendered from the real web.js and web.css each run; the Mac app's (`docs/brief/mac-app.png`) and the
  Orders example's (`docs/brief/orders-web.png`) come from the author's Mac: the Northwind app and the Orders example
  the author pasted on 2026-11-28, recovered from the session's transcript.

## 2026-11-29 — The hybrid app, built: pages on the phone, the bridge, the Swift shell

- Author: "move through some steps to get the basis of the Web app built ... a discussion I'm gonna have with Brian
  and Berni"; "we need comments ... developers can add code that has to be FutureBASIC code ... minimize the C code".
- Step 1 (69f342a): web.css fits an iPhone and an iPad (safe areas, 44-point controls, 16px fields, a phone's table
  rows as cards from `td data-label`); Web Render.incl writes `viewport-fit=cover` and the Home Screen tags.
- Step 2 (69f342a): the bridge's page side in web.js (`ImageryNative`), not a separate native.js (no new file to
  serve); `WebNativeButton` and its readers in `Web Widgets.incl`, FB with CUSTOMIZE notes, no C. Found by the tests:
  the page's CSP refuses `blob:` images, so a browser photo is decoded with `createImageBitmap`. An event carries at
  most 1 MB (the FastCGI core), so photos are sent at 1280 pixels as JPEG, with no upload route needed.
- Step 3: `src/iOSShell` - the Swift shell (SwiftUI, WKWebView, `Shell.json`, the bridge heard only from its own
  server's main frame, location, photo, VisionKit scan, Face ID, share, haptic, a page when the server is out of
  reach). No Swift compiler here: its first build is in Xcode (README: making the project, Info.plist keys).
- Step 4: the Orders example's On the phone card (Where am I?, Take a Photo, Scan a Code), all FB.
- Tests: `tools/web_toolkit_reference.py` gains 20 phone checks; TEST_SCENARIOS H-07 (Safari), H-08 (the shell).

## 2026-11-29 — iOS: the hybrid app, Lite and Professional

- Author: a native shell (Swift or C++, not Wt) using the phone's services, with the FB Web Toolkit app inside, hosted
  on a server; Lite (free, open source) or Professional. `design/iOS Design.md` route 1 rewritten: a Swift/SwiftUI shell
  with WKWebView, configured by `Shell.json`; the bridge (`native.js` <-> Swift, own origin only, browser fall-backs);
  the services table; Lite (rules and SQLite in the FB app) and Professional (the FB app as an ALS client); risks
  (App Review 4.2, offline). Swift on the server (Vapor, Hummingbird) recorded as an alternative, not the plan.
- `tools/make_hybrid_svg.py` draws `Hybrid Lite.svg` and `Hybrid Professional.svg` (light and dark), checked as
  screenshots in headless Chromium.

## 2026-11-29 — iOS: designed

- Author: Brian says FB is not for iOS; can an FB app be transformed into one? `design/iOS Design.md`: FB's runtime
  is AppKit, so no; the model and the rules carry over. Three routes: the Web Toolkit on the phone now; an iOS target
  in App Builder (Swift, from the same model, rules from the neutral expressions; Professional first); FB's logic
  compiled for iOS, a question for the FB team with an experiment to bring. BACKLOG → iOS.

## 2026-11-29 — Rules as sentences: the Rules page

- Author: "I need to be able to try building rules with natural language". Built the design's steps 3 to 5 (with
  rules written in FB for now): `AI Connector.incl` (Claude, Messages API, key in the Keychain, structured output,
  fallbacks), `Rules Model.incl` (model text, the answer's rules, the check, Rules.json, Studio Rules.incl),
  `Rules Page.incl` (Project > Rules, ⌘4). Generate App now writes the approved rules (it wrote an empty file).
- The prompt and schema are templates (`src/Templates/AI`), tunable in the workspace; the page copies them in when
  the workspace predates them (the menu item to update templates is hidden outside debug builds).
- The reference first, then the port: `tools/rules_ai_reference.py` (40 checks), and `rules_bridge.generate` gained
  bodies and the helpers. The test holds the FB port to the reference's helpers and patterns, character for character.
- fblint caught `resources` and `block` as names (FB keywords) and `for ... in` over an expression; fixed before
  hand-over. Forward references (the page's action, the network's handler) are pointers in globals, as `ALS App.incl` does.
- `samples/*/Rule Sentences.md`: every sample rule as a sentence with the rule expected (written by three helpers in
  parallel from the rules files). The sample databases were checked against fresh builds; Flight Planner's was rebuilt
  (its stored schema text predated the Professional rename).
- Not built on a Mac yet: the page's Cocoa is C.

## 2026-11-29 — The ib icon on generated apps

- Author: "can you apply the same app ICON to the build apps". `src/Templates/App/AppIcon.icns` (written by
  `tools/make_app_icon.py` with the Studio's), copied into `FBapp/` only when missing, listed in the generated
  `data.fbproj`, named in the main program (`#plist CFBundleIconFile @"AppIcon"`, with a `CUSTOMIZE:` note).
- No menu item makes a DMG yet: the Studio's comes from `tools/make_dmg.sh` on the Mac; a Generate > Package for
  Release item for generated apps is proposed (BACKLOG).

## 2026-11-29 — Quotes in pairs inside C blocks; reading a Build Log

- The Studio runs. The generated app stopped at translation: "Quoted string expected ... line 260 of App Shell.incl" -
  the comment above `ShellScrollingPart`, inside a C block, quoted the author over two lines. FB's translator wants
  double quotes in pairs on each line of a C block, comments included. Paraphrased; `fblint` reports an unpaired quote
  in a C block (it finds the old lines, and none elsewhere). Lessons 23 and 24 (a build that compiles one part reused
  the rest - incremental, not empty).

## 2026-11-29 — The generated app's Form scrolls when its card is too short

- The author: "if there are too many fields to fit in the space, e.g. Customer has 11, then the form should have a
  vertical scroll bar, until the container is taller when user moves the slider control up." `ShellScrollingPart`
  (App Shell.incl) wraps the Form in a scroll view of the card's size; the document is flipped and keeps at least the
  Form's own height, so the fields stay at the top and scroll, and the scroller hides when they fit. App Pages.incl
  calls it after placing each Form. The splitter now resizes the scroll view; the scroll view follows the Form's
  hidden state (KVO), so a hidden page's scroll view cannot sit over the page shown and take its clicks.
- C, not yet built on a Mac (LESSONS_LEARNED: hand-over checklist 3); test scenario G-01c 3a, 3b.

## 2026-11-29 — A leading colon, dropped by FB's translator even in C

- The author's build: `_13_Page_Designer.incl.m:229: error: expected ':'`. A `? :` in the Pages view's C was written
  over three lines, each continuation starting with `:`; FB's translator drops a colon that starts a line, in C
  blocks too, so clang saw the choices without their colons. The same shape was in the runtime's theme-menu handler
  (`App Toolbar.incl`), which every generated app would have hit. Both are plain if / else now; `fblint` reports any
  line that starts with `:`, and `FB Coding Rules.md` has the rule.

## 2026-11-29 — tools/update.sh: one step to update the Mac

- The first build after the merge failed: "Unknown function ... PagesShow". The files were there; the FB editor had
  the project open during the pull and wrote its old file list back into `data.fbproj`, leaving out the two new
  files. The author: "let's avoid that with more explicit instructions. I am in a time crunch."
- `tools/update.sh`: refuses while FutureBasic runs, puts back every project's `data.fbproj` and `Window.plist`,
  stashes other local changes (and says so), fast-forwards to origin/main, and says what to open. CLAUDE.md now says
  to give exactly that: quit FutureBasic, run `tools/update.sh`.

## 2026-11-28 — Lite needs no licence; Professional hidden until it is licensed; the menus cleaned up

- The author changed course: "lite needs no license key, but it should have an upgrade menu in the help menu. we also
  need to clean-up the menus, so they don't have unnecessary developer type things", then "hide professional features
  until the user upgrades. the only indication of any professional features will be in the marketing screen" (the
  Licence page).
- `Licence.incl`: `LicenceAllows` always allows Lite's features (`_licenceLiteFeatures`, core + the AI Assistant); a
  licence adds Professional's. `LicenceEdition` says Lite without one; the summary lists only what is on.
- `Licence Window.incl`: nothing at launch; the Licence page for Lite says it is free with no licence, lists what
  Professional adds, and offers Upgrade to Professional, the licence on the clipboard and Enter Licence. Professional's
  menu items (New Project from API Logic Server, Pages, Import / Export Rules and their separator) and the New Project
  page's API Logic Server button are hidden until a Professional licence is entered (`MenuItemSetHidden`, in place, so
  no item is renumbered); a gated command reached through a hidden item's shortcut beeps, with no word of Professional.
- `Menus.incl`: the App Builder menu's Licence item is gone; **Help → Upgrade to Professional…** ("Your Licence…" once
  Professional). The developer's commands - Generate XIBs, one entity's XIB, the binding code, Update Runtime and
  Templates, Open API Logic Server Metadata, the entity menu's Generate XIB - are hidden unless `STUDIO_DEBUG_MENU`.
- The documents follow (user guide, test scenario A-02, the licensing feature and design, editions, the site, the About
  window in the free modules' examples, the DMG's Read Me). The author noted FB apps can have two menu sets, Lite and
  Pro: hiding in place gives the same menus and switches the moment a licence is entered.

## 2026-11-28 — A DMG for App Builder Lite, with or without Apple

- The author parked the Apple enrollment, but: "we should still be able to ship a package installer (DMG)".
  `tools/make_dmg.sh` (run on the Mac after FB builds Studio for FB): copies the app, puts the runtime and templates
  inside it (`Contents/Resources/Library/Runtime`, `/Templates`), signs it - with a Developer ID when `SIGN_ID` is set,
  else ad hoc (Apple silicon needs at least that; macOS then asks once, Open Anyway, which the DMG's Read Me shows) -
  and makes `dist/App-Builder-for-FutureBasic-Lite-<date>.dmg` (the app, a link to Applications, the Read Me);
  notarized and stapled when `NOTARY_PROFILE` is set too.
- **It refuses a release with the TEST licence key**: that key's private half is in this repository, so anyone could
  sign a licence the app accepts - the back door the author does not want. `--test` makes a DMG marked TEST.
- `Studio Library.incl`: a released Studio (no repository beside it) copies its own runtime and templates from the
  app, on first launch and every Generate App, as one built from the repository copies from there.
- Exercised here with stand-ins for macOS's tools (ditto, codesign, hdiutil): the refusal, then a --test DMG with the
  right contents. The real run is on the Mac.

## 2026-11-28 — App Builder's icon; the FutureBasic products in the License Server's catalog

- The author: "AppBuilder needs a favicon or an app ICON of the ib logo". `tools/make_app_icon.py` draws it from the
  canonical logo (never edited): the ib mark alone (the words cannot be read at Dock size) on a white rounded square
  with a soft shadow, Apple's proportions (1024 canvas, 824 body), every size from 16 to 1024 in
  `src/AppBuilder/AppIcon.icns`. The Studio uses it as FB's Build System page says: `resources "AppIcon.icns"` in
  `data.fbproj` and `#plist CFBundleIconFile @"AppIcon"` in `Studio for FB.main` (without them FB's generic BlueLeaf
  icon shows). The site has it as its favicon (`docs/design/App Icon 64.png`).
- The author: "add AppBuilder and the other free modules to the catalogue on Imagery License Server ... you create a
  script, I will run it". Done in that repository (6514b9d there): App Builder for FutureBasic (`app_builder_fb`,
  slug `appbuilder`, editions Lite 0x0003 and Professional 0x01FF, the Studio's nine feature bits; inactive until its
  signed Lite licence exists), SQL Generator, LogicBank and Web Toolkit for FutureBasic (free, no licence check);
  `scripts/add_futurebasic_products.sh` adds them to the live database (`PATCH_001_futurebasic_products.sql`, safe to
  run twice, proved on a PostgreSQL 16 copy).

## 2026-11-28 — Page designer: tags assigned and changeable; XIBs per part (designed); inline C, the Mac questions

- **Tags** (author: "auto assign the tag numbers ... but allow the developer to change it"): each part has a
  `tagBase`, 100 tags of its own (Form at the base, fields after it, List 20000 above), 10000 to 19900 in hundreds so
  the radio buttons' tags stay under the cards'. `tools/pages_reference.py` (the reference, 6 new checks) and its FB
  port (`PagesAssignTags`, the check in `PagesCheck`); the Pages view shows each part's tags and takes another base in
  *Tags from* (empty: assigned again).
- **XIBs per part** (author: "UI in xibs, auto generated and updated and the developer makes changes ... smaller
  components such as the individual layouts in multi-entity pages"): designed in `Page Designer Design.md` - a Form and
  a List XIB per part, regenerated from the model, the developer's changes kept by a merge on the stable tags
  (proposed, to confirm).
- **No inline C in generated apps** (author): the runtime's C is ~640 lines in C blocks and 35 one-liners. FB has
  what most of it needs - `toolbar` / `nibtoolbar` (the author: "we can build the toolbar in FB, and in xib":
  confirmed in FB's manual), `popover`, `subclass view` (mouse, drag, draw and cursor events, for the splitter), its
  Cocoa wrappers by tag with `WindowSetOutput`, `kCFNull`, and `def fn ... using` for calls through an address. Two
  Mac tests answer what the manual leaves open before any rewrite: `src/MacTests/Fn Pointer Test.fb`,
  `src/MacTests/FB Wrappers Test.fb`.
- fblint now knows `def fn` names (a prototype, or a call through an address).

## 2026-11-28 — The generated app: CUSTOMIZE: marks where developers change it

- The author: "COMMENTS in the various places within code for developers to understand where they can customize the
  generated app". One searchable word, `CUSTOMIZE:`, at each place meant for the developer's code: the templates that
  become theirs (`App Globals.glbl`: logging, globals and keeping them alive; `EventHandlers.incl`: app events, menus,
  sign-in, a generated control's behaviour before the pages see it, their own controls and free tag ranges;
  `Menus.incl`; `Rules.incl`; `Theme.incl`, each group of colours) and the generated `Windows.incl` (another theme,
  their own pages, the first page). Each file's header says to search for it.
- `App Pages.incl` (overwritten) says not to edit it and where each thing it holds is changed instead (Entity
  Definitions, Project Settings, EventHandlers, Theme, Rules, Windows / Menus). The README has a *Where to customize*
  table. Theme.incl and Windows.incl no longer place the theme menu in the header (it is in the toolbar).
- The templates are written only when missing: existing apps keep their copies.

## 2026-11-28 — The Pages view (page designer 2b); the splitter moves the List and the Form again

- **The Pages view** (`src/AppBuilder/Page Designer.incl`, Project > Pages, command-3, Professional): a page of the
  Studio's window on a raised card - the pages, the entity palette, the page's parts. Drag an entity onto the parts
  (or double-click it): a sheet asks Detail / List / List with detail and, after the driver, the part it follows, the
  proposed link chosen (`PagesProposedLinks`). The selected part's display and link change in place; Remove Part keeps
  the later parts' links and the page's links to other pages right; pages are added, removed, renamed (their links
  follow) and reordered by drag; Start from the Model's Pages. Each change is saved to `Pages.json` and checked
  (`PagesCheck`), the problems under the parts. The view is Cocoa, the model work FB's, called back. Wired as the
  Licence page is: `_pagesView`, the menu item (ticked when shown, "(Professional)" when not licensed), hidden by every
  other page, moved with the pages when the entity list shows, a "Pages" crumb.
- Tried to compile the view's Objective-C here against GNUstep's AppKit: its runtime has no object literals or
  subscripts, so the check gave only noise - the view waits for the Mac build.
- **The splitter** (author: "the white background is responsive, but the form elements are not ... same for the
  grid"): `ShellSplitterMake` found the List and the Form with Cocoa's `viewWithTag:`; a part loaded with `nibview` is the
  nib's own `NSView`, whose tag FB keeps itself, so only the cards moved. FB now hands over the views
  (`WindowViewWithTag( _shellWindow, tag )`). The tiles were not affected: they reach the List through FB's tags.

## 2026-11-28 — Page designer, phase 2 begun: its model in FB

- The author: "let's start implementing the forms builder" - the page designer (Professional), confirmed when asked.
  Phase 2a: `src/AppBuilder/Pages Model.incl`, the FB port of `tools/pages_reference.py` - the tables and join tables
  of the model, an association's cardinality and proposed name, the links proposed when an entity is dropped on a
  page (`PagesProposedLinks`: the parts in page order, the same entity, the model's relationships, then many to many
  through a join table), the associations between two pages (`PagesAssociations`), the model's own pages
  (`PagesDefault`), a drop (`PagesDrop`), the check (`PagesCheck`, the reference's messages), and `Pages.json` in the
  project folder (`PagesLoad`, `PagesSave`). In the build order after `Project Workspace.incl`.
- fblint caught `resources`, an FB keyword: the model's dictionary is `modelResources`, as in `App Generator.incl`.
- Not built on a Mac yet; nothing calls it until the Pages view (2b).

## 2026-11-28 — The generated app: the theme menu works; the copyright in a centred footer strip

- The author: the toolbar's theme menu "does not function, it does not need a title, and it should have a separator".
  The menu was made in the window and moved into a toolbar item; there, its choice did not reach the app's `DoDialog`
  (not confirmed on a Mac why - FB's control events and a view moved into the toolbar). It now answers itself:
  `AppToolbarThemeWire` (App Toolbar.incl) gives it a Cocoa target that sets the app's appearance and remembers the
  choice (`App Theme` in the app's defaults), so the app opens in the theme it was left in; `ShellPopupIndex`,
  `ShellApplyThemeChoice` and the theme branch of `ShellDoDialog` are gone. No label under it ("Theme" stays the
  palette's name), and a separator before it, the same as the one after Search.
- The author: "the copyright is needed, in a footer section, centred". The footer is two rows (66 points): the
  navigator's, and under a line, a strip with the copyright centred, stretching with the window.
- A toolbar the app already saved (autosaved configuration) keeps its old arrangement: the new separator appears in
  View > Customize Toolbar; drag the default set back, or remove the app's saved toolbar, to see it in place.

## 2026-11-28 — The site and the downloads say only what is true today

- The landing page opens with the author's introduction, in the first person, with a sentence on what the site holds.
  The author asked for shortcomings to be caught; found and fixed:
  - **App Builder offered registration** (five buttons and links) though it is not released until it can be paid for:
    `APP_BUILDER_RELEASED = False` in `tools/make_site.py`; its buttons are disabled and say *Coming Soon* (the
    author's words), the landing card's tag too.
  - **Claims ahead of the code:** "you write rules as plain sentences, and App Builder checks and tests them" (the
    landing card), the same on the App Builder page and in its table, and in LogicBank's README - the Rules page and
    the AI assistant are *Planned*. Now in the future tense or marked *coming*.
  - **A dead address inside the downloads:** the SQL Generator module's README and the About window in every example
    app pointed at fb.imagery-business-systems.com, which does not answer yet. Now the live GitHub Pages address
    (`SITE_URL`, `ABOUT_IMAGERY_SITE`).
  - **The About window** said "Lite is free when you register" and offered App Builder's registration: now "will be".
  - **The footer** named two of the three MIT modules: the Web Toolkit added.

## 2026-11-28 — Payments: Stripe and PayPal, the buyer chooses; no release before

- The author: Studio for FB is not released, Lite or otherwise, until payments work. Surveyed the other repositories:
  Stripe and PayPal were chosen everywhere; the shared library `Imagery-Payments` (v0.1.0, 42 tests) is built, but no
  provider is connected anywhere - the License Server's payment page is a simulation, switched off; the CRM, meant to
  host the providers, is not started.
- Decided (author): "Stripe or PayPal it is. We can provide both, and let the user choose." Recorded in the License
  Server's `docs/BACKLOG.md` (ac52462 there): hosted pages only, the licence issued on the provider's confirmation, the
  first sale App Builder for FutureBasic before the CRM, and the order of work with the owner's open items (accounts
  and test keys, prices, tax - Stripe Tax covers Stripe Checkout; PayPal needs the amount from elsewhere).

## 2026-11-28 — The site's downloads: named for what they are, with their release dates

- The author: "the source code downloads should be simple zip files naming according to their purpose with release
  dates." Each download is now `<what>-<purpose>-<YYYY-MM-DD>.zip` and unzips to one folder of the same name without
  the date: `SQL-Generator-Module`, `SQL-Generator-Example-App`, `LogicBank-for-FutureBasic-Example-App`,
  `Web-Toolkit-Module`, `Web-Toolkit-Orders-Example-App`, `<Name>-Sample`.
- The date is the last commit that changed the download's folder (`released()` in `tools/make_site.py`, `git log -1
  --format=%cs`): nobody keeps it by hand, it moves only when the contents do, and a rebuild of an unchanged site
  gives the same names and bytes. The pages link the dated names; old files go at the next build.

## 2026-11-28 — The FutureBasic site on GitHub Pages

- The author can't open the firewall for fb.imagery-business-systems.com today, and has GitHub Team: the site goes on
  GitHub Pages, from a new repository, `thomasgpeters/imagery-fb-site` (first commit 7d13652 there: the built site, a
  README saying it is built from here and not edited there, `.nojekyll`). Address once Pages is on:
  https://thomasgpeters.github.io/imagery-fb-site/; the custom name can point there later (a CNAME record).
- Checked before publishing: every link relative (the site works under a sub-path), 154 links, none broken; no prices,
  no toolbox files, no keys or private files in the zips.
- `tools/make_site.py`: building into a clone of the site repository used to delete the folder first, `.git` too; it
  now keeps `.git`, `.nojekyll`, `README.md` and `CNAME`. Its zips' generated `README.txt` was dated at build time, so
  every rebuild changed a download; it is dated as its newest file now, and two rebuilds give identical bytes.
- `docs/FB List Post.md` names the address. **Live** (author, 2026-11-28): Pages serves `main` of `imagery-fb-site`;
  the post's link is filled in.

## 2026-11-28 — One post for the FutureBasic list, for all the free modules

- The author: "a single post for all the mods so as to not tire the men." `docs/FB List Post.md`: the SQL Generator,
  LogicBank for FutureBasic and the Web Toolkit in one post, a few lines each, one link. The per-module drafts stay as
  the longer text for each module's page. Record Files is left out until it has run on a Mac.
- The site's address cannot be set up today (the author has no access to the firewall). The post's link is a
  placeholder; the file lists what it can point at meanwhile (GitHub Pages, a public repository, shared zips).

## 2026-11-28 — Web Toolkit: a draft post for the FutureBasic list

- The author wants to share the module on the FB list. It had everything but the post: `src/WebToolkit/ANNOUNCEMENT.md`,
  in the SQL Generator's style (short, the point first, a page in a few lines of FB, no attachments - a link to the
  module's page on the site). It says what is true today: early, a working name, tried on the author's Mac.
- `tools/make_site.py` zipped each module's whole folder, so the SQL Generator's draft post was in its download. Both
  drafts are now skipped (`SKIP`); the zips checked.

## 2026-11-28 — Web Toolkit: the Orders example on the Mac; hosting planned

- The author's run of the Orders example after the `WebTableRefresh` fix: totals and the balance follow an added item,
  Ship Today moves the unshipped count, the theme menu works (with the page, a customer chosen and a refused credit
  limit from the first run). Two browsers side by side and saving on a tab switch are still to try.
- The author: the Web Toolkit "will become the new path forward for my apps ... serve to anyone. Just need to be
  hosted on macOS." `Web Toolkit Design.md` has a new section, *Hosting a Web Toolkit app*: what is in place (escaping,
  the session cookie and token, limits, nginx in front) and what a first public app needs, in order - the Mac, HTTPS,
  running unattended, sign-in, hardening, data and backups, deploying, scale. The backlog has the items.

## 2026-11-28 — Web Toolkit: a crash after a save (use after free in WebTableRefresh)

- The author's run of the Orders example on the Mac: the page, choosing a customer and a refused credit limit all
  worked; the next save (the limit raised back) crashed in `DataKeyValues`, called from `WebTableRefresh`.
- Cause: `WebTableRefresh` took the selected record from the table's rows, then replaced the rows (`WebSetRows`), which
  freed the old rows - the selected record with them - and then read the record's keys. The refused save never reached
  the refresh, so the first successful save was the first to crash. The same rule as `AppPageChooseRow`'s crash
  (`FB Coding Rules.md`: replacing an object in a dictionary frees the old one), behind a setter this time.
- Fix: the key values are read before `WebSetRows`. `WebFormShowRecord` had the same shape (it replaces the form's
  `record`, then read from the record passed in, which could be that one): it copies first now. `Web Binding.incl`,
  identical in the toolkit, the template and the example.

## 2026-11-28 — Web Toolkit: FastCGI on 9010; the FastCGI Test runs from its folder

- **Passed on the Mac** (author, 2026-11-28): FastCGI Test.fb behind nginx, started from `src/MacTests`, beside the
  author's Apache (8080) and PHP-FPM (9000). With the Web Server Test, both halves of the Web Toolkit's pattern are
  proven on a Mac: FB serving HTTP itself, and FB behind nginx over FastCGI. Next: the Orders example.
- On the author's Mac, Apache (`httpd`) holds 8080 and PHP-FPM holds 127.0.0.1:9000 - both common with Homebrew PHP.
  Homebrew's nginx loads its default site on 8080 (so it would not start beside Apache), and our FB programs listened
  for FastCGI on 9000, PHP-FPM's port. The FastCGI port is now **9010** in the toolkit's template, the Orders example
  and the FastCGI Test (the `.glbl` constants, `nginx.conf`, the docs).
- `src/MacTests/FastCGI Test nginx.conf` is now a complete configuration run from its folder
  (`nginx -c "$PWD/FastCGI Test nginx.conf" -p "$PWD"`) with its own `fastcgi_params`, the way the Orders example
  runs: no Homebrew `servers/` folder, no default site. `run_tests.sh` checks it with `nginx -t`; `.gitignore` keeps
  out the `nginx.pid` and `nginx-error.log` a run writes.

## 2026-11-28 — Web Server Test passed on the Mac

- The author ran `src/MacTests/Web Server Test.fb`: the page appears, Add One counts up without reloading, Greet shows
  `<b>Bob</b>` as typed (escaped, not bold), and two tabs with fast clicking keep up. FB can serve a page and take its
  clicks: the Web Toolkit's feasibility question is answered yes.
- The FastCGI Test's instructions assumed `/opt/homebrew/etc/nginx/servers/` exists: it only does once Homebrew's nginx
  is installed, and on an Intel Mac it is under `/usr/local`. The docs and the conf's header now say
  `$(brew --prefix)/etc/nginx/servers/`, after `brew install nginx`.

## 2026-11-28 — Web Toolkit: fastcgi_params beside nginx.conf

- Before the author's Mac run of the web tests: the Template's and the Orders example's `nginx.conf` include
  `fastcgi_params` by a relative path, which nginx resolves against the config's own folder when started as the docs say
  (`nginx -c "$PWD/nginx.conf" -p "$PWD"`) - and the folder had none: nginx would have refused to start (tried here:
  "open() .../fastcgi_params failed"). Both folders now carry their own `fastcgi_params` (the CGI variables the toolkit
  reads; request headers are passed by nginx anyway), and `run_tests.sh` runs `nginx -t` on both configs when nginx is
  installed. The FastCGI Test's config was fine (it sits in Homebrew's servers folder, beside Homebrew's copy).

## 2026-11-28 — The Licence page; the Studio's frame (header across, black footer, raised cards)

- **Author:** Licence... "can't find the view"; Licence... should show a read-only page with the licence (not the key)
  and the registered user, with buttons to upgrade or renew; the licence entered elsewhere, from a button; a link to the
  Imagery License Server to get one; "simple, not too many menus" (Manage Licence Online folds into Renew); "less
  resistance means more takers"; "Lite edition". Layout: the header across the whole window with the entity list and
  the details below it; a black, low footer across the window with the copyright small and centred; Entity Details and
  Settings as raised rounded cards, white in light mode, a step lighter than the window in dark mode.
- **Licence** (`Licence Window.incl`, rewritten): the separate Licence window (FB tags in another window: the "View
  does not exist") is gone. Licence... shows a page of the main window (`_licenceView`, contents in Cocoa:
  `LicencePageBuild`) - with no licence: Get the Free Lite Edition (one big button), Use the Licence on the Clipboard
  when the clipboard holds one that verifies, Enter Licence... (an NSAlert with a field, the clipboard's licence filled
  in); with one: licensed to, account, edition, number, issued, valid until, what it includes (ticks and locks),
  Upgrade to Professional (Lite), Renew, Enter Licence. The application menu keeps Licence... only. `LicenceGate`
  without a licence offers Get the Free Lite Edition first. The page's button handler is a global set by `LicenceShow`
  (the page and its handler call each other: FB needs each defined before use).
- **Frame** (Windows.incl, Menus.incl, Branding.incl): the heading and the crumb trail start at the window's left and
  no longer move with the entity list; the entity list starts under them (`StudioLayoutFrame`) and ends above the
  footer; the footer is a black box, 22 points, "© 2026 Imagery Business Systems, LLC" in 10 pt, centred (the Welcome
  card's own copyright line removed); the pages sit above it (`PageFrame`). `StudioRaisedCard`: a rounded box with a
  soft shadow behind Entity Details and Settings, `StudioCardColor`. Not built yet on a Mac.

## 2026-11-28 — Crash fix: Licence... from the application menu

- **Author:** the Studio crashed on Licence... (no crash report yet). Reading the code: every menu command ends with
  `StudioUpdateCommands`, which reads the main window's views by tag (`ViewIsHidden( _welcomeView )`, the Recent
  Projects table, the crumb trail - more of them since the context menus and the layout fix). Licence... opens the
  Licence window and leaves it FB's output window, and FB's tag functions look only there. Now `StudioUpdateCommands`
  notes the output window (`window( _windowOutput )`), sets the main window (`WindowSetOutput( _window )`), updates
  (`StudioUpdateCommandsInMain`) and puts the old one back. Rule in FB Coding Rules. If it still crashes, the crash
  report decides.

## 2026-11-28 — No default copyright; less room above the List

- **Author:** "the Northwind at the bottom is redundant. Still too much space at the top above the list view; that only
  needs 5 or 10 px." App Generator no longer makes a copyright of `© <app name>` when the project has none: the footer
  then shows none. `_shellMarginTop` = 8 above the first card (the sides and the bottom keep 16).

## 2026-11-28 — The record navigator as icons

- **Author** (a Northwind screenshot, dark mode, 13 tables): the pills' |< < > >| were not centred, the words redundant;
  icons better than pills, if they can be disabled. Now four borderless icon buttons - SF Symbols
  `backward.end.circle.fill`, `chevron.backward.circle.fill`, `chevron.forward.circle.fill`, `forward.end.circle.fill`,
  22 pt semibold, the accent colour, no words - centred in the footer round "Supplier 1 of 29" (flexible margins). A
  borderless symbol button dims itself when disabled, and `ShellSetEnabled` fades it too.

## 2026-11-27 — The splitter remembers its place, per page

- **Author:** "yes, remember the splitter position per page." The Form card's height is saved in the app's preferences on
  mouse-up (`Splitter <page title>`) and put back when the splitter is made at launch; the moving is one method
  (`moveBy:`) for a drag and for the restore, so the minimums hold for both. Test scenario G-01c step 7.

## 2026-11-27 — A splitter between the List and the Form

- **Author:** "a splitter in between the list and the scalar view in the generated app."
- `ShellSplitter` (App Shell.incl; App Pages calls it per page after `RecordTilesBuild`): an `ABSplitHandle` (Cocoa
  view) in the gap between the cards. Dragging moves the line between them - above, the List card, the List and its
  tiles area; below, the Form card and the Form, the Form's title with its card's top - within minimums (List 140,
  Form card 90). Chosen over an NSSplitView: that would have re-parented each card, its title, its XIB part and the
  tiles area; the handle leaves the layout as it is. The views it moves are gathered without nils (an array literal
  with a nil stops the app). Not compiled here (GNUstep has no AppKit on this machine): the Mac build is its first.
  Test scenario G-01c.

## 2026-11-27 — The theme menu in the toolbar; a slimmer header; full screen

- **Author:** the theme selector into the toolbar, to gain back the header's unused space; the app able to go full
  screen, width and height, with responsive controls.
- **Theme menu:** still made in `ShellBuildWindow` (FB popup, tag `_shellThemePopup`, its clicks to `ShellDoDialog`),
  then the view of a toolbar item at the toolbar's right after a flexible space (`AppToolbarBuild`). FB's tag functions
  do not look in the toolbar, so `ShellFindView` now searches the toolbar items' views too and the choice is read
  through Cocoa (`ShellPopupIndex`).
- **Header** 72 -> 56 points: the icon 40, the name 20 pt (centred on the icon, or with the tag-line under it), Log In
  re-centred.
- **Full screen:** `ShellAllowFullScreen` (`NSWindowCollectionBehaviorFullScreenPrimary`). Checked what stretches: the
  cards and the content (autoresizing), the List (height and its columns, `uniform`), the Form's fields (width-sizable
  with flexible margins, in the XIB generator), the navigator's five cells (proportional), the toolbar. Test scenario
  G-01 step 3. Waits for a Mac build.

## 2026-11-27 — Studio: the entity list hides on Projects with a project open

- **Author** (several SQLite databases opened and imported - Northwind, Chinook, contacts): going back to Projects, the
  last project's table list stayed beside the page. The list was hidden only with no project open. Now
  `StudioUpdateCrumbs` shows it only when a project is open **and** one of its own pages is showing: Projects, New
  Project and the API Logic Server pages fill the whole width. `ShowWelcome`, `ShowEntityDefinitions`,
  `ShowNewProject` and `ShowOpenALSProject` update the layout themselves (`StudioUpdateCommands`), whichever way they are
  reached (crumb, toolbar, menu, button).

## 2026-11-27 — No stripes: plain rows, a super-light line between them

- **Author:** "you took the liberty to set alternating row backgrounds. I don't like it, because it creates strips."
  Undone everywhere, and the generated Lists' own stripes too: the XIB generator no longer writes
  `alternatingRowBackgroundColors`; `StudioTableStyle` (Studio) and `ShellListHeadings` (generated Lists) set plain rows
  with a horizontal line at 6% of the label colour (the look the author asked for on the Welcome list), the larger
  headings kept. Lesson: the one style for every table was the author's to choose - asked for consistency, I picked the
  generated Lists' stripes without asking.

## 2026-11-27 — One table style everywhere

- **Author:** "match the grid on the welcome screen with the other grids in the app ... a little funny to have all those
  different styles." The Welcome list had been made transparent with grid lines (`StudioQuietTable`); the generated
  Lists alternate their rows. Now one `StudioTableStyle` (Branding.incl) for the Studio's three tables - Recent
  Projects, the entity list, the attribute table: alternating rows, no grid lines, 13 pt semibold headings in a 28 pt
  header row - the look of the generated Lists (their XIBs alternate the rows; `ShellListHeadings` does their headings).

## 2026-11-27 — White panels in the Studio; larger column headings throughout

- **Author** (screenshots of the Studio and a generated app): the Studio's panel with the table should be white, as the
  generated app's panels are; a clean, slightly larger column heading throughout.
- `StudioCardColor` (Branding.incl): white in light mode (the window behind it is grey), a step lighter than the
  window in dark mode. `StudioTableHeadings` (the Studio's Recent Projects, Objects and attribute tables) and
  `ShellListHeadings` (App Shell.incl, each generated List, called from App Pages): the headings 13 pt semibold, the
  header row 28 pt. The blue sidebar for the Studio: later (author).

## 2026-11-27 — Crash fix: going back to a page (AppPageChooseRow)

- **Author:** the generated Northwind app crashed when a page was clicked "after a while" (EXC_BAD_ACCESS in
  objc_msgSend `count`, AppPageChooseRow <- AppDataDone <- ShellShowPage).
- **Cause:** `AppDataDone` took the page's old list (`previous`, to find a record just added), then replaced it in
  `gAppPageRecords`; the dictionary held the old list's only reference, so it was freed, and `AppPageChooseRow` asked
  it for its count. Only the second time a page's records arrive, hence "after a while".
- **Fix** (App Generator.incl, the generated AppDataDone): `previous = fn ArrayWithArray( previous )` before the
  replace. Rule added to FB Coding Rules ("Replacing an object in a dictionary ... frees the old one"); test scenario
  G-02a step 10 (back and forth between pages). Regenerate the app.

## 2026-11-27 — The generated app's footer: a pill navigator across the window; less space above the Lists

- **Author** (after a Mac run: "generated app look really nice"): too much white space above the Address list; the
  navigation arrows as pill buttons stretching across the whole bottom of the window; the copyright in the window's
  footer, not at the foot of the navigation bar.
- **Footer** (App Shell.incl): the copyright on the left; First, Previous, "Customer 3 of 91", Next, Last in five equal
  cells across the rest, the buttons pills with a title and an SF Symbol (`ShellNavigatorButton`, `PillButton`),
  proportional autoresizing so they stretch with the window. `ShellSetEnabled` also fades a dimmed control (alpha
  0.4): on macOS 15 the pill is the layer's drawing and does not grey itself.
- **Status** ("Saved.", a refusal, "5 of 91 match") moved to the window's subtitle, under its title beside the
  toolbar (`ShellSetStatus`, the same call): the footer is the navigator's.
- **Window title** (author: "Imagery Business Systems, LLC | <app name>"): *Company | App*, the company taken from
  the project's copyright (`ShellCompanyName`, a regular expression strips ©, (c), "Copyright" and the years), so
  other developers' apps carry their own company; the app's name alone when the copyright names none.
- **Spacing:** around the cards 24 -> 16 points, inside them 16 -> 12, the title row 30 -> 26, between cards 16 -> 12:
  about 26 points less above each List. The navigation bar's list runs to the bar's foot now. Waits for a Mac build.

## 2026-11-27 — Generate App's progress sheet: tried on a Mac

- **Author:** "the generate popup window looks fantastic." First build failed with "Unknown function
  GenerateProgressStep": the FB editor had saved its own older `data.fbproj` over the pulled one, so the new
  `Generate Progress.incl` was not in the project. Adding it back to the Generators group (before XIB Generator.incl)
  fixed it. Lesson: a new source file means the editor's project list must include it - close the project before
  pulling, or check `git status` on `data.fbproj` after.
- The site's editions page: Generate App's progress moves from In testing to Available.

## 2026-11-27 — One coding style, checked

- **Author:** make sure every lint test works, and one consistent coding style throughout the application and the
  generated apps, for other developers reading it (the FB editor indents and colours; the style is for other editors).
- **Measured first** (146 FB files): the style was already the majority - 7,350 calls with spaces inside the
  parentheses against 5 without, 2,782 `if ( ... )` against 77 `if (...)`, 103 files with the banner, 89 with a
  header block. The outliers were the oldest Studio files (EventHandlers, API Interface) and the shared modules' logging
  lines.
- **Fixed** (a fixer that leaves strings, comments, `cln` lines and C blocks alone): `if ( x )` in 77 places, calls
  spaced, `fn Name (` -> `fn Name(`, `//text` -> `// text`; tabs replaced by spaces with each run of tab-aligned lines
  kept as a table (constants, `case` lines, declarations, the `nibview` lines); 10 files given a header (the Studio's
  main program, EventHandlers, Validations, My Globals, Windows; the examples' main programs); dead code removed (the
  CRM's Person / Address / Contact calls left in EventHandlers, a test query in Project Actions); two functions
  nothing called removed (`ShowdProjectCreateView`, and `ShellFooterButton` now the footer's buttons are in the
  toolbar). The generators' code templates checked: already in style.
- **fblint** reports the style (`style_problems`): a header comment, a tab, a call's or a condition's parentheses
  without spaces, a space before a call's parenthesis, `//` without a space, trailing spaces; strings, `cln`, C
  blocks, CleanApp and FB's `Tlbx` files exempt. Tried on a file written badly on purpose: every rule reported, text
  in strings left alone. The rules: FB Coding Rules, "Style"; CLAUDE.md.
- **Test_Xib_View** (a412db2): the same fixes and headers; the SQL Generator module synced (identical again).
- **Generated files:** Model Tags.incl now starts with a header (the XIB generator); the bindings, App Pages and
  Studio Rules already did. `check_app_pages` lints them with the style rules. `run_tests.sh`: every lint clean
  (the generator and runtime, Test_Xib_View, the logic test project, the samples, the generated pages).

## 2026-11-27 — The site: Lite and Professional compared

- **Author:** a page on the site's App Builder pages comparing the Lite and Professional editions, feature by feature.
- `tools/make_site.py`: `EDITION_FEATURES` (one list: groups, features, Lite, Professional, status) ->
  `app-builder/editions.html`, linked from the App Builder page ("Compare the editions"). Each feature carries an
  honest status - Available (built and tried on a Mac), In testing (built, waiting for the Mac), In development,
  Planned - kept true with `design/Editions Design.md` and the roadmap; no prices. The page designer and the links
  between pages are Professional. Looked at in Chromium, light and dark; no sideways scroll at phone width.

## 2026-11-27 — Associations and the page flow diagram

- **Author:** a page flow diagram (Show Page Flow Diagram: the application's logical flow between the pages); and
  associations as proper objects: named, with their direction and cardinality (one to many, many to many, one to one).
- `tools/pages_reference.py`: an association is `{ name, how, cardinality, relationship, fks, parentKeys, through }`
  (a part's follows; a page's links add fromPart and page). Cardinality from the keys: children one to many (one to
  one when the foreign key is the child's whole key), parent many to one, the same record one to one, a join table
  many to many. `join_tables`: two foreign keys to two tables that are, together, the primary key -
  EmployeeTerritories, CustomerCustomerDemo, and Order Details (Orders and Products: "the orders that include this
  product"); many-to-many links come after every direct one. Names: *Customers to Orders*, *Orders to Shippers
  (ShipVia)*, *... (through EmployeeTerritories)*, *Orders, the same record*.
- `page_flow_svg`: the diagram (pages as cards with their parts, arrows labelled with name and cardinality, back
  links in lanes under the cards, light and dark); `--flow Pages.json`, `--flow-example` ->
  `docs/design/Page Flow Example.svg`. Looked at in Chromium, light and dark, and laid out again after the first
  look (back links had crossed the cards). 58 checks.
- Design: "Associations" and "The page flow diagram" in `design/Page Designer Design.md`.

## 2026-11-27 — The page designer: links between pages

- **Author:** drag and drop a relationship between pages; the first thing shown is the relationship between the two
  pages, from the relationships of their entities.
- `tools/pages_reference.py`: `page_associations( model, a, b )` (from each part of a to b's driver: children,
  parent, the same record; the proposed one first), `resolve_link` (b's driver records for a's current record), a
  page's `links` in `Pages.json` and in the check. 13 more checks (49 in all): Customers -> Orders, Orders ->
  Customers, the invoice page to Customers and to Products, pages with nothing in common, the check's three new
  reports. The design (`design/Page Designer Design.md`, "Links between pages"): the sheet in the designer; Go to in
  the part's card, the crumb trail and Back in the generated app.

## 2026-11-27 — The page designer, phase 1: Pages.json and the links

- **Author:** the proposals accepted (Detail / List / List with detail; the toolbar on the part with the focus; the same
  entity twice later; the Web Toolkit later); the page designer is **Professional only** (Lite keeps one page per
  entity and ignores `Pages.json`).
- `tools/pages_reference.py`: the `Pages.json` format (pages, parts with a display and what they follow), the links
  proposed on a drop (`children` / `parent` from the model's `toone` / `tomany`, `same` for a Detail of a List's
  row; parts in page order, the driver first), the default pages, the check, a page resolved from a driver record.
  `tools/fixtures/northwind.sql`: the classic Northwind schema with its foreign keys (13 tables, `Order Details` with
  its space, `Orders.ShipVia` -> `Shippers`) and a few rows. 36 checks: the invoice page built from drops and
  resolved for 10248 (its customer, three lines, the first line's product, Buchanan, Federal Shipping) and 10249 (a
  line whose product is missing shows none); every relationship of Northwind and the samples (12, 34, 21, 18) offered
  both ways. In `run_tests.sh`.
- Next: phase 2, the Pages view in the Studio.

## 2026-11-27 — The page designer, designed

- **Author:** pages composed by dropping entities from a palette, each asked for its display (a list or a "scalar",
  one record), linked to what is already on the page through the relationship, as an invoice page holds several
  object types. This is the "new layout manager" asked for earlier (the backlog item now says so).
- `design/Page Designer Design.md`: pages and parts (Detail, List, List with detail), links proposed from the
  model's `toone` / `tomany` relationships, the driver and the parts that follow it, the invoice example, what the
  generated app needs (above all: a part generated per page with its own tag base, the binding taking the base), five
  phases, four open decisions. Nothing built yet.

## 2026-11-27 — The search dialog; a separator in the toolbar; a scrolling navigation bar (6b9fa7d)

- **Author:** a scrolling navigation bar (the full Northwind, about twenty tables); a separator keeping Search apart
  from the record actions; Search opening a dialog: *Search by* a field from a dropdown, and the value in a text box,
  a date picker (a little calendar) for a date field, and, for a field with distinct values such as a type, a
  second dropdown of those values - dynamic, for every field type, built into the generated app.
- **Search dialog** (App Toolbar.incl, Cocoa popover): the field popup (Any Field + the page's fields), then a
  search field, a value popup or a graphical date picker (`NSDatePickerStyleClockAndCalendar`, year-month-day).
  Distinct values come from the page's records: at most 15, each used more than once on average; keys and parents
  get a text box (their values are numbers). Queries `{ field, mode, text }`; `RecordSearchQuery` (Record
  Search.incl): text (every word, in that field or any), value (exact), date (that day: the value starts with
  yyyy-mm-dd). Generated: `AppPageSearchFields` per page (`AppSearchFieldsLiteral`: kind date / key / text from the
  control kind, the SQL type, the key and the lookup), `gAppPageQuery`.
- **Separator:** a toolbar item whose view is a vertical `NSBoxSeparator` box (`ToolbarItemSetView`).
- **Navigation bar:** `ShellNavScroll` moves the entity buttons and the highlight into an NSScrollView with a
  flipped document view (Cocoa, `ShellNavScrollViews`) the first time a page is shown; `ShellNavItemY` measures
  from the list's top then; the page's button is scrolled into view. Test scenarios G-01a, G-02b. Waits for a Mac
  build.

## 2026-11-27 — The navigator in the tiles; the list and toolbar checked against FB's reference

- **Author:** check the list view's selection (-1 when nothing is selected, else from 0), the callbacks available
  for the list view and the toolbar; make the navigator work in the tiles view, with a ring round the selected tile.
- **Checked** (FutureBasic_Documentation): `TableViewSelectedRow` wraps Cocoa's `selectedRow` (-1 with none,
  rows from 0); `TableViewClickedRow` the same for a right-click or double-click. The table events FB's reference
  documents for apps are `_tableViewSelectionDidChange` (we use it: a row clicked or the arrow keys) and
  `_tableViewDoubleAction`; the header lists more delegate events (`_tableViewShouldSelectRow`,
  `_tableViewSelectionShouldChange`, ...) with no documented way to answer them. The toolbar has
  `_toolbarItemClick` (we use it) and `_toolbarItemValidate` (no documented answer either, so the items'
  autovalidation is off and `AppToolbarSetEnabled` sets them).
- **Tiles:** `RecordTilesSelect( page, index )` (Record Tiles.incl): the ring (3 pt, the accent colour) moves to the
  tile and the tiles scroll to show it. `AppPageGoTo` calls it, so the navigator, a tile click, a row click, the
  search and a list arriving all move it; New clears it. `TilesMark` now through Cocoa. Test scenario G-05.

## 2026-11-27 — Save in the toolbar; the toolbar knows the context

- **Author:** Save in the toolbar too; the toolbar's buttons context-aware: Save only when there is a change (the
  dirty bit), Delete only when a record is in focus. The navigator stays in the footer, below the list.
- Save moved to the toolbar (the footer now holds the navigator and the status line). `AppToolbarSetEnabled` (App
  Toolbar.incl) with the items' autovalidation off. The dirty bit is a comparison, not a flag: `gAppPageClean` is the
  Form read just after a record is shown (and again after its lookups fill in); `AppPageHasChange` reads the Form
  now and compares, so undoing an edit dims Save again. `AppPagesDoDialog` now wraps the handler
  (`AppPagesHandleDialog`) and updates the toolbar after every event; `AppToolbarWatchEdits` (Cocoa,
  NSControlTextDidChangeNotification) at every keystroke. Waits for a Mac build.

## 2026-11-27 — Studio: Generate App's progress sheet

- **Author:** Generate App needs a confirmation, a progress dialog with the steps enumerated, the bar moving forward
  as each part is generated; "Generated" at the end and a Done button; no closing it while it generates.
- **`Generate Progress.incl`** (new, before the generators in the build order): a Cocoa sheet on the Studio's window
  with nine steps (screens, binding code, runtime and templates, model and About, main program and project file,
  starting files, App Pages, runtime files, business rules), each marked waiting / under way / done / failed, a
  determinate bar, the message and Done (dimmed until the end; Return closes it). Generation runs on the main
  thread, so the sheet is redrawn after each step and held 0.18 s (the run loop in the modal-panel mode: no events
  are handled meanwhile). `AppGenerate` calls `GenerateProgressStep( n )`; it does nothing for the other Generate
  commands, which show no sheet. Waits for a Mac build.

## 2026-11-27 — Studio: the Welcome list without its box

- **Author:** "I don't like the square box at all": the Recent Projects list should be transparent, with super-light
  grid lines, on a card shaded a little lighter than the window in dark mode and a super-light grey in light mode.
- `StudioQuietTable` (Branding.incl): the table's and scroll view's backgrounds cleared, no border, horizontal grid
  lines at 6% of the label colour. `StudioCardColor` is now worked out from the window's own background (3.5% darker
  in light mode, 7% lighter in dark), so it always stands apart from it. Waits for a Mac build.

## 2026-11-27 — The generated app's toolbar and search

- **Author:** a toolbar at the top of the window, customisable as Mac toolbars are; its first item Search, linked to
  the object in focus ("Search Customers", "Search Products"); then, on the author's direction, FB's own toolbar items
  (tags, click events) with icons, a magnifying glass for Search, and New and Delete moved from the footer into it.
- **`App Toolbar.incl`** (runtime): `toolbar` / `toolbaritem` with SF Symbols (Search, flexible space, New, Delete,
  Refresh), customisation and autosave on. FB has no search toolbar item, so Search opens a Cocoa popover with an
  NSSearchField under the item (`showRelativeToToolbarItem:`, macOS 14+; the apps need 15). Its label follows the
  page (`AppToolbarShowPage`, with a plural: Category -> Categories).
- **`Record Search.incl`** (runtime): `RecordSearchFilter`: every word of the search in some value of the record,
  Finder-style (`StringLocalizedStandardContainsString`).
- **App Pages** (generated): `gAppPageSearch`, `gAppPageShown` (the List's records: those that match);
  `AppPageSearchChanged` as you type (the List, the navigator, "5 of 91 match"); the toolbar's clicks; a new page
  clears the search. Rows, tiles and the navigator all work on the records shown.
- **Footer:** Save only, under the Form (New, Delete, Refresh are in the toolbar; all four in the Records menu).
- Test scenario G-02b. Waits for a Mac build. A first version built the whole toolbar in Cocoa (an
  NSSearchToolbarItem); replaced, before commit, by FB's toolbar items at the author's direction.

## 2026-11-27 — The record navigator

- **Author:** the generated app should behave like a record navigator: the first item of a List selected (as the
  Studio's entity list is), the List focused and that row loaded; buttons at the bottom to move one record at a time,
  Previous dimmed at the start, Next at the end; the footer naming the entity and the record count.
- **The footer** (App Shell.incl): First, Previous, *"Customer 3 of 91"*, Next, Last at its left (SF Symbols,
  borderless), then the status line, then New / Save / Delete / Refresh. The copyright moved to the foot of the
  navigation bar. `ShellSetNavigator` (the label and which buttons apply), `ShellSelectRow` (select, scroll, focus),
  `ShellSetEnabled`, all through Cocoa.
- **The pages** (App Pages.incl, generated): `AppPageGoTo( row )` selects, shows and updates the navigator;
  `AppPageChooseRow` runs when a list arrives: the record that was showing (after Save or Refresh), the new one
  (after adding: the one not in the list before), the one in the deleted record's place, else the first. A row
  clicked, the arrow keys or a tile clicked move the navigator too. The "91 records" status message is gone (the
  navigator shows the count).
- Test scenario G-02a. Waits for a Mac build.

## 2026-11-27 — The info button is off until a parent is chosen

- **Author:** "If no related record is chosen disable the info button so that you never see the dialogue. Intuitive."
  `RecordPopoverRefresh` (Record Popover.incl) turns each lookup's info button on only while its field has a parent
  chosen; App Pages calls it after a record is shown (`AppPageShowRecord`: also New and after a delete), after a
  lookup's rows arrive (`AppPageFillLookup`) and after any click (a Dropdown's choice). An auto-complete updates its own
  button as a match is chosen, the text is cleared, or a record is shown (`updateInfoButton`). The "No Customer chosen"
  popover is gone.
- The click path no longer uses any FB tag function: the chosen record, its title, the button's look all through
  Cocoa (`ShellFindView`), so "View does not exist" cannot come from it.

## 2026-11-27 — Right-click menus; a Project menu that follows the page

- **Author:** "the Project menu needs to better understand context. Also, right-click on a project should display a menu
  to delete the project, or open the project ... people expect these type of thing when using a mac app."
- **Right-click menus** (FB's `ResponderSetMenu` on the list, as FB's *View Contextual Menu* example; menus 101 and 102,
  not in the menu bar): a project in Recent Projects (Open, Show in Finder, Remove from Recent Projects, Delete
  Project...) and an entity in the Objects list (Generate XIB, Show Model Diagram). The row right-clicked is selected
  first (`ContextRow`, `TableViewClickedRow`), so the page and the menu bar agree with it.
- **The Project menu names its target:** on the Welcome page the project selected in Recent Projects, elsewhere the
  open one (`StudioRecentTargetRow`); Delete, Show in Finder and Close carry its name; a tick on the page showing;
  Clear Recent Projects is dimmed when the list is empty. Before, Delete on the Welcome page deleted the open project
  even with another selected. `ProjectDelete` split into `ProjectDeleteFolder` (the one place a folder goes to the Trash).
- Test scenario B-08. Waits for a Mac build.

## 2026-11-27 — The info button's popover: a tag-range clash

- **Still no popover** (author). Not a scope problem: every page's Form and List are already loaded when the app opens
  (`AppPagesBuild`, two `nibview`s per entity) and hidden until their page is shown. The click was taken earlier in
  `AppPagesDoDialog`: `BindingRadioClicked` claimed every tag from 30000 to 59999 as a radio button, and the lookups'
  info buttons are 40000 + the field's tag, so it answered "mine" and `RecordPopoverClicked` never ran. Radio buttons
  now start at 100000 (`_xibRadioTagBase`, `_bindingRadioTagBase`) and their range ends at 199999, clear of everything
  else. Regenerate the app (Generate App rewrites the XIBs with the new tags).

## 2026-11-27 — "Call to undeclared function 'StudioFindView'"

- **The build error** (author): FB compiles a project in several chunks; a C function written only in `BeginCFunction`
  is seen in its own chunk, not in `Project Actions.incl`'s. Every C function FB calls now has its prototype in a
  `BeginCDeclaration` block (FB's reference pattern, as `Web Server.incl` already did): `StudioFindView`,
  `ShellFindView`, the auto-complete's, the Record Files example's (53 in all; the generated apps and the example would
  have failed the same way). fblint reports a `toolbox` C function with no declaration; rule in FB Coding Rules.

## 2026-11-27 — Auto-complete on local values

- **Asked** (author): auto-completes on other fields too, "based on in-memory values (called local values), not just
  lookups of related tables"; the designer chooses a Dropdown or an Auto-complete.
- **Built:** an attribute's Values list feeds the auto-complete (`AutoCompleteSetValues`; labels shown, codes stored);
  **Allow other values** keeps typed text (default on for a plain list, off for codes; `acOthers` in Design.json); the
  settings row shows "From the Values list" and the check box. Test scenario G-07. Waiting on the Mac.
- **New values remembered** (author: they "would revert back to the original list when the app is recycled, unless
  stored in a plist"): a value typed under Allow other values joins the suggestions and is kept in the app's preferences
  (`NSUserDefaults`, `Auto-complete <Entity.attribute>`), merged in at the next launch.

## 2026-11-27 — Auto-complete for related records; "View does not exist" found for good

- **"Cannot find a view with tag: 40100"** (author, the info button again): the tag is the info button itself. FB's
  `ViewWithTag` looks only in its current output window, which is not the app's window when the click arrives. Views are
  now found with Cocoa's `viewWithTag:` across the app's windows: `ShellFindView` (runtime) and `StudioFindView` (App
  Builder), used by the popover, the tiles, the auto-complete, the cards and the entity list. Rule in FB Coding Rules.
- **Auto-complete** (author): a foreign key as a text field that finds the parent record as you type; the matches in a
  list under the field (above it near the bottom of the window), the name shown, the key stored. `Auto Complete.incl`
  (runtime, Cocoa), the generator (`_xibKindAutoComplete`), and in App Builder a settings row under the Control popup:
  the field shown, the letters before results, the most results (`features/AUTO_COMPLETE_FEATURE.md`). Test scenario
  G-06. Waiting on the Mac: its AppKit code could not be compiled here (no AppKit headers).

## 2026-11-27 — The lookup's info button: "View does not exist", the popover never opened

- **The report** (author, a generated app): clicking the info button beside a lookup (Person) showed "View does not
  exist" and no popover. The popover was an FB `popover` with tagged labels inside it, filled through those tags; one of
  those look-ups failed. `RecordPopoverShow` (`Record Popover.incl`) now builds the popover in Cocoa: a heading and a
  grid of titles and values, anchored to the info button itself, with no tags inside it. Waiting on the Mac.

## 2026-11-27 — The Studio's cards: "View does not exist ... tag: 110"

- **The alert** (author, at launch): the cards were set up by the tags 110 and 111 given to their boxes in the XIBs;
  an NSBox is not a control, so the tags never reach it. Now `StudioCardAround` finds each box from a control inside
  it (the Recent Projects table, the form's Project Name field) and styles it. Rule added to FB Coding Rules.
- **The entity list only with a project open** (author: "not needed until the user actually opens a project ... the
  welcome screen should fill the whole working area"): `StudioLayoutForProject` (Menus.incl, run with the crumb trail)
  hides the list and its + / - without a project, and moves the pages, the crumb trail and the heading to the left.
- **Derived attributes, stored or in memory** (author): designed (`design/Derived Attributes Design.md`), two
  questions open; not built.
- **A project opens on its first entity** (author): `ProjectModelLoaded` selects it, highlights it (the list has
  the focus) and shows its definitions.

## 2026-11-27 — Documentation cleanup (author: "remove redundancies and fix wording to be professional but warm and readable")

- **README** rewritten (bd477b6): what App Builder is, a four-step start, editions, the free modules, the repository,
  a documentation map. The details live in the user guide; the README links to them.
- **USER_GUIDE.md**: shorter sentences, "you", "App Builder" throughout; licences and editions in section 2; the
  Welcome page's new layout, the project icon, grid or tiles; repeats merged. Stale facts fixed: the example
  `Windows.incl` (it showed functions the generator no longer writes), Open Project is Command-O, Delete Project is in
  the Project menu, FutureBasic 7 (not 7.1.x), every Generate command needs a licence.
- **DOC_ONE_PAGER.md**: App Builder throughout, the editions, grid or tiles. Its .html and .pdf are hand-made and now
  lag the Markdown (backlog).
- **ROADMAP**: current statuses; phase 6, the free modules and the site.
- **Editions Design.md** (was Editions and Licensing.md): the editions, the two data layers, the rules split;
  licensing is in Licensing Design only.
- **The modules' READMEs**: the gentle start first; the Templates README corrected (it described bundled templates,
  listed three of seven, and showed an old start-up).
- **docs/archive/**: the LinkedIn post and the dated summary report.

## 2026-11-27 — The test scenario guide (PDF)

- **Asked** (author): "a test scenario guide to enable people to test and validate all the various features.
  Professional style pdf document".
- **Built:** `docs/TEST_SCENARIOS.md` (the source: 32 scenarios, 94 steps, in nine areas - the Studio's launch and
  licence, projects, entity definitions, settings, the model diagram, generating, the generated app with its tiles,
  the free modules, the checks without a Mac) and `tools/make_test_guide.py`, which builds `docs/TEST_SCENARIOS.pdf`:
  a cover with the tester's record, a results summary, and each scenario's steps in a table with Pass / Fail boxes.
- **On the site** (`tools/make_site.py`): `/downloads/Test-Scenario-Guide.pdf`, a card on the home page and a "Test it
  yourself" section on the App Builder page.

## 2026-11-27 — Generated apps: records as tiles beside the grid

- **Asked** (author): a "grid-bag" of tiles beside the grid for multi-record results: popping style, the name as a
  subheading, other details smaller, three or four across.
- **Built:** `src/Runtime/Record Tiles.incl` (copied into every app), a Grid / Tiles switch in each List card's
  title row; the generator picks each entity's name field and four details from the model (`AppTilesCall`).
  `docs/features/APP_SHELL_FEATURE.md`, "Records as tiles". `tools/check_app_pages.py` lints the generated calls
  with the new runtime file. Waiting on the Mac.

## 2026-11-27 — The SQL Generator for the FB list: a short post, a small download

- **The post** (`src/SQLGeneratorExample/ANNOUNCEMENT.md`), in the author's style (author: "the apology is too much ...
  they will stop there"): one line of apology, then the code; the one-file demo first, the example app second; a link,
  no attachments (the list's storage fills up).
- **The small download** (author: most on the list share a single-file app; the example app may overwhelm):
  `SQL-Generator-Module.zip` on the site (`tools/make_site.py`), about 50 KB - the module's four files, the one-file
  demo, the licence and a README.txt of three steps. It is the first button on the SQL Generator page and the home
  page's Download link; the example app is the second button.

## 2026-11-27 — Record Files for FutureBasic: record files and B-tree indexes, timed against SQLite

- **The idea** (author): FB's `begin record` types in random-access files as legacy FB did, with index files beside
  them, as Btrieve; "I would love to see how it performs"; if stable, a developer choice in App Builder to generate
  record databases with B-tree indexes instead of SQLite. Answered first: nothing has to be loaded into memory -
  record n is at n x the slot length, and a B-tree finds a key in three or four pages.
- **Built** (`src/RecordFilesExample/`): `Record File.incl` in FutureBasic (`open "R"`, `record`, `read file`,
  `write file`; a header slot, a free list, recovery after a stop); `Record Index.incl`, the B-tree in C inside the
  .incl (key segments, equal keys kept apart by the record number, seven seeks, next / previous along chained leaves,
  `RICheck`); `Orders Records.incl` (Customer, Order, Item with six indexes: what the generator would write);
  `Benchmark.incl` against `SQLite Comparison.incl` on the same data (`Sample Data.incl`).
- **Tested here:** `tools/check_record_index.py` compiles the B-tree exactly as written and runs six random runs
  (keys of 8 to 220 bytes, many equal keys, deletes, every seek, next / previous) against a sorted list; every file is
  read back by `tools/record_files_reference.py`, which checks the tree with its own walk. 300,000 keys: inserted in
  0.43 s, 300,000 lookups 0.29 s, scanned in 0.02 s (Linux, this machine). `tools/check_record_files_example.py`:
  the SQLite side and the sample data. The FB parts lint clean; they are built on the Mac first.
- **Learned:** fblint caught `width` (an FB keyword) and a `for ... in fn ...` in the new code before the Mac did.

## 2026-11-27 — The LogicBank example's opening page; the Studio's heading with no project open

- **LogicBank example, opening page** (author: "needs paragraph breaks... we need to see the rules as natural
  language, so the user gets a sense of what they're about to see"): short paragraphs, then **The rules, in plain
  words** - each rule in `Rules.incl` as one sentence, grouped item / order / customer - then **What you will see**
  (the thirteen steps, and the buttons). `StoryIntro`, `StoryRule` in `Story.incl`.
- **The Studio's Welcome page** (author, a screenshot: "the heading is redundant on the welcome page, and the Imagery
  logo should not be inside the box ... heading, then working part of the app"): the logo, the product's name and the
  tag-line ("Business rules and native Mac apps from your data model", no longer repeating "for FutureBasic") are the
  page's own heading, above the box; the box holds Create Project, Open Project and Recent Projects. The window's
  heading hides while the Welcome page shows (`StudioUpdateCrumbs`), and the page takes its place (`FitWelcomeView`).
  The running API Logic Server form has the same treatment (author: "yes, same treatment for the server form"): the
  logo, the name and "A project from a running API Logic Server" above its box (`FitOwnHeadingView`).
  Build error on the Mac: `CGRect r = gStudioHeadingFrame` became `= &gStudioHeadingFrame` (FB passes a global record
  by address); the heading keeps only its left edge (`gStudioHeadingLeft`) and reads its frame from the view. fblint
  now reports a record declared with a global record as its value.
  More room around that heading (author: "still too squished"): 24 points above the logo and 24 below it, before the
  box, on both pages.
  The working area as a card (author): rounded corners (12), no outline, a background a shade apart from the window -
  white on the light one, a lighter grey on the dark one (`StudioCardColor`, `StudioCard`, Branding.incl). Its buttons
  float right, the main action rightmost (Open Project..., then Create Project; Cancel, then Create on the server form),
  and on the Welcome page they sit below the project list (author: "the action buttons should be below the project list").
  Project pages: the project's icon and name, no Imagery logo (author: "each project should have an ICON"): its
  picture from Project Settings, else its SF Symbol (`ProjectIconImage`, `ProjectShowHeading`), updated when
  Project Settings is closed.
- **The generated app's header** (author: the suggested icon does not show; the title should be centred on the icon):
  the app name is centred up and down on the icon, tag-line or not; the tag-line sits under it, smaller (11 pt); the
  symbol is drawn at 34 points (`ImageWithSymbolConfiguration`), not stretched from its text size. Waiting on the Mac.
- **Back to Projects with a project open** (author: the heading stayed): the heading follows the page now -
  `ProjectShowHeading` (`Project Workspace.incl`): the product's name on the Projects page, the project's on its entities.
- **Studio for FB, no project open:** the heading said "Untitled Project"; it now shows the product's name
  (`APP_DISPLAY_NAME`), in `MainWindow.xib` and when a project is closed (`ProjectResetToEmpty`).

## 2026-11-27 — Three Mac reports: StringRef, the Web Toolkit's Objective-C, LogicBankExample's crash; globals swept

- **Generated app (Northwind): "Unknown variable type StringRef"** in `App Shell.incl`'s colour provider, written from
  the example in FB's `Color.incl`; that header now defines `StringRef` (2026-09-30), the author's FB 7.0.38 does not.
  Fixed: `CFStringRef`. fblint had the check, but it ran after the fn-definition check, which ends a line's checks, so
  parameters were never looked at; it runs first now.
- **Web Toolkit example: clang "incompatible operand types (CFStringRef and NSString *)"** in `Web Render.incl`: the
  `?: @""` stood outside the bridge cast. Now inside: `(__bridge CFStringRef)([... description] ?: @"")`. The
  "discards qualifiers" warnings on `gWebSessions` / `gWebStylesheets`: the kept value is cast back to its mutable type.
- **LogicBankExample crashed in `DataMemoryCopyAll`** (Story, Next): `Data Memory.incl`'s in-memory database, made with
  `fn MutableDictionaryNew` and held in a global, was freed when the launch event ended. Kept with `DataKept` now, and
  its snapshot too.
- **Every global swept**, with a new fblint rule (an object global set from a fn and not kept). It found, besides the above:
  - generated apps: `gLogicRules` (the rules, registered at launch), `gAppPageKeys` (the record Save and Delete act on),
    the page lists, the lookups (`Binding Support.incl`, `Record Popover.incl`), the shell's pages and colour pairs,
    the theme's colours (kept by `ShellKeepTheme` when the window is built, so `Theme.incl` stays plain);
  - the Studio: the project dictionary, the project name, the crumb trail's actions, the ALS project's model text,
    the selected entity (`objectName`); its scratch globals used inside one function are locals now (author: "if it's
    only one call, why not a local variable?") and gone from `My Globals.glbl`;
  - the SQL Generator example's code samples; the Professional JSON:API model and last error; *TXV*: `gDatabaseURL`.
- **Learned:** the question to ask first is whether a value needs to be global at all.

## 2026-11-27 — Crash fix: globals keep their values (retain, release)

- **The crash:** Studio for FB crashed on Generate App, in `LicenceFeaturesOf` (`objc_msgSend` on a freed object).
  - **Why:** the licence's payload comes from `JSONSerializationJSONObjectWithData`, autoreleased, and was stored in the
    global `gLicence`. FB's CF types are plain pointers, so the global did not retain it. The event that loaded the
    licence ended, the payload was freed, and the next check read freed memory.
- **The fix:** `LicenceKept` retains the new value and releases the old one, for `gLicence` and `gLicenceProblem`.
- **The same in the other modules:**
  - `DataKept` in the shared data module: `gDataEntities`, `gDataDatabasePath`, `gLogicMessage`. The copies in the
    LogicBank and Web Toolkit examples are identical.
  - `WebKept` in the Web Toolkit: the page builder, the hooks, the script and style text, the sessions.
  - The Studio's `gAuthDictionary`.
- **FB Coding Rules:** a global does not keep its value alive.

## 2026-11-27 — Build fixes: NSLog.incl where it was missing; fblint checks opt-in headers

- **The author's build of the Web Toolkit example** stopped at 47 errors:
  - 44 were "Unknown statement 'NSLog'". The SQL Generator's files include `NSLog.incl` themselves, but the Web Toolkit
    example, its template and the LogicBank example have no SQL Generator. Each now includes `NSLog.incl` in its globals,
    as does the generated app's `App Globals.glbl` template.
  - 3 came from `CFDateFormatterRef`, which is in `Tlbx CFDateFormatter.incl`; FB's own `DateFormatterRef` is now used.
- **`MapKit Points Test.fb`** had the same `NSLog` problem.
- **`fblint`: names from opt-in headers.** It now finds a name from an opt-in header that the project never includes.
  - The opt-in headers are `NSLog.incl` and the `Tlbx` headers FB's own examples include by hand, plus `Tlbx
    Security.incl` and `Tlbx CFDateFormatter.incl`.
  - It reads the includes of a file included from beside it, and skips comments and C blocks.
  - On the old files it reports exactly the author's errors.
- **The author: our files are never named `Tlbx ...`.** That prefix is for toolboxes that wrap C code (FB Coding Rules).

## 2026-11-27 — Build fix: our own Security declarations

- **The author's build after the rename** stopped at `include "Tlbx Security.incl"` ("Missing or invalid source
  file", error 1234), and every licence call failed with it.
- **Learned:** FutureBasic_Documentation's headers can be newer than the author's FutureBasic. `Tlbx Security.incl` is
  dated 2026-05-05.
- **The fix:** the top of `src/AppBuilder/Licence.incl` declares the calls the licence uses (first tried as a new file, `Licence Security.incl`: the editor, with the project open, never read it - the second build gave the same errors): `include library
  "Security"`, the C `#import`, the `system` constants and the `toolbox fn` declarations, written from Apple's
  headers.
  - `My Globals.glbl` no longer includes FB's header.
  - The Mac licence test carries the same declarations.
  - FB Coding Rules: check a header's date before including it.

## 2026-11-27 — The generated app's look: dark nav, cards on a backdrop, full width

- **The author's first look at a generated app:** "looks great at first glance". Three changes asked for: a darker nav
  bar in dark mode; a working area that stands apart from the forms; layouts and grids across the full width, with
  ample margins.
- **`App Shell.incl`:**
  - `ShellDynamicColor` gives light and dark pairs (FB's `ColorWithName` with a provider function).
  - New theme colours: the content backdrop, the card, and the card border.
  - `ShellCard` and `ShellPlacePart` put each part on a rounded card, with margins of 24 and 16 pt.
- **`App Generator.incl`:** pages place their Form and List on cards across the full width, and list the cards with
  the page's views.
- **`XIB Generator.incl`:** Form controls stretch in proportion; fixed-width ones move with their column. The List's
  columns are `uniform`.
- **`Theme.incl` (the template):** the new colours.
- Learned:
  - **A part's card must exist before the part:** the part's `nibview` lands on top, and `ViewAddSubview` moves the
    card into the content view.
  - **Proportional autoresizing** (`flexibleMinX` + `widthSizable` + `flexibleMaxX` on every control) spreads a
    multi-column form across any width without Auto Layout.

## 2026-11-26 — Enterprise is now Professional; seats on the network

- **The rename:** the author renamed App Builder's paid edition from Enterprise to Professional. It applies across
  the code, the tools, the docs and the licence payload (`"edition": "professional"`). `src/Enterprise` is now
  `src/Professional`, and `ENTERPRISE_DATA_FEATURE.md` is now `PROFESSIONAL_DATA_FEATURE.md`.
  - Projects and licences that say "enterprise" are still read as Professional (`Edition.incl`, `Licence.incl`).
  - The Mac licence test was regenerated.
  - Earlier entries of this log keep the old name, as written.
- **Seats:** designed in `Licensing Design.md` -> Seats, from the author's answers.
  - Bonjour finds copies with the same licence on the local network; past the seat count, the newest copy is
    read-only until resolved.
  - Each Mac is activated online once, then works offline.
  - Lite: one copy at a time.

## 2026-11-26 — The Web Toolkit is the third free module; pricing

- **The author:** the Web Toolkit is a free module, like the other two. Those who take it write their own pages;
  App Builder automates them, "that's why it's incentive to buy the subscription".
- **Pricing:** an annual subscription under $299, monthly 20% more. This is recorded in `Licensing Design.md` ->
  Pricing, with two questions for the author: is it the Enterprise subscription, and is the web target (feature
  bit 9, proposed) in it? It is kept out of the marketing repository until it is public.
- **The module:**
  - its user guide (`src/WebToolkit/User Guide.txt`);
  - its page on the site (`make_site.py`: the module, the Orders example and the guide, each downloadable);
  - the About Imagery window in the Orders example (checked identical by `run_tests.sh`).
- **The template:** gained `AppMenusBuild`, `AppMenu` and `AppDialog`, so an app's own menus and windows need no
  change to the shared `Server Window.incl`.
- Commit 573c365 (XIB layouts and the Layout Tool) preceded this.

## 2026-11-26 — Web Toolkit: XIB layouts and the layout tool

- The author: "go ahead with the XIB templates and layout tool". A XIB is now a web page's layout:
  - `WebLoadLayout` (`Web Layout.incl`) reads a `.webxib` and makes its widgets: controls, labels joined to their
    fields, rows in twelfths, boxes as cards or forms, an empty named label as a message band, Identifiers as
    widget ids.
  - The layout tool (`src/WebToolkit/Layout Tool/Layout Tool.html`) lays them out, previews them as the web shows
    them, writes the FB code, and saves `.xib` and `.webxib`.
  - The Orders example is laid out in three `.webxib` panels (a table beside a form, each).
- The rules have one reference (`tools/web_layout_reference.py`) and three implementations, each tested against it:
  - Python (the reference itself);
  - the Objective-C in `Web Layout.incl`, compiled here with GNUstep: `tools/check_web_layout.py`;
  - the tool's JavaScript, in Chromium: `tools/check_layout_tool.py`.

  The comparisons use the reference's test layout and the repository's 15 XIBs, which all lay out with unique ids.
- Commit 752eb47 (the widget library) preceded this.
- Learned:
  - **FB compiles a `.xib` resource into a nib,** so there is no XML at run time. Hence `.webxib`: the same file
    under another name, copied as it is (to confirm on a Mac).
  - **GNUstep's runtime has no object literals or subscripts,** so the Objective-C is written without them. It then
    compiles here and on a Mac alike.
  - **Python's `round()` rounds halves to even,** while C and JavaScript round them up. The reference uses
    `floor( x + 0.5 )` so that the three agree on spans.

## 2026-11-26 — Web Toolkit for FutureBasic: the widget library, the lifecycle, the app template

- The author: the widget library for all HTML controls, with event handlers back to FB and binding to the
  database - FB as the middleware, serving pages that behave as any normal page. Added during the work:
  - every widget AJAX;
  - a page lifecycle so data is saved back;
  - an FB app template for the events in and out of FastCGI;
  - the core tied to no data model, because App Builder will target a desktop or a web app;
  - XIB files as page templates, with a layout tool (designed, next).
- What was built:
  - `src/WebToolkit/`: Server (the tested FastCGI core, verbatim), Session, Widgets (16 kinds), Render (escaped HTML,
    Bootstrap class names), Events (routing, CGI answers, the lifecycle, `WebStart`), Binding (optional: forms and
    tables through LogicBank), `web.js`, `web.css` (four themes as tokens).
  - The template: `src/WebToolkit/Template/`.
  - The example: `src/WebToolkitExample/` (Orders on the LogicBank example's model and rules).
- Tests:
  - `tools/web_toolkit_reference.py`: the protocol in Python, and `web.js` in headless Chromium, 30 checks.
  - `run_tests.sh` also checks that the copies are identical.
- Learned:
  - **Define before use** shapes the module: the core cannot call the binding, so the binding registers two hooks
    (field edited, save dirty) when a form is first bound. That is also what keeps the core free of any data model.
  - **`data` is an FB keyword** (so are `line`, `text`, `record`, `select`, `button`): fblint caught `line`.
  - **Beacons:** `navigator.sendBeacon` with a JSON Blob carries the cookie, so "leaving" reaches the FB app without
    an answer awaited.

## 2026-11-26 — Feasibility: web applications in FutureBasic, replacing Wt

- The author's pattern: FastCGI, with nginx in front and a long-running FB app behind it answering requests with
  HTML from our own widgets; Foundation throughout (`design/Web Toolkit Design.md` -> The pattern).

- The author asked whether a standalone web server and web UI, with the business logic in FB, could replace Wt and
  its licence: a feasibility question for now.
- `docs/design/Web Toolkit Design.md` covers:
  - the purpose: replace Wt, clean-room, no Wt code or licence;
  - what FB offers;
  - an architecture in Wt's spirit: sessions, widget dictionaries, events through `@fn`, incremental updates, a
    small `web.js`, CSS themes;
  - security, HTTPS (a proxy at first, then Apple's Network framework), and the limits.
- `src/MacTests/Web Server Test.fb` is the proof: a C HTTP server (`BeginCFunction`, BSD sockets, GCD on the main
  queue) calls an FB handler through an `@fn` pointer. The page is a counter and a greeting, updated without reloading.
- Learned:
  - FB has no web-server example or HTTP library.
  - `BeginCDeclaration` / `BeginCFunction` ... `EndC` with `toolbox fn` brings in C the size of a small server.

## 2026-11-26 — Imagery's FutureBasic site, generated

- The author hosts the site on his own server at `fb.imagery-business-systems.com` (a domain name, so the host can
  change without redeploying the apps). `ABOUT_IMAGERY_SITE` points there.
- `tools/make_site.py` builds the static site from the repository:
  - the home page;
  - each module's page (README, download, user guide);
  - the examples' user guides as web pages (`User Guide.txt`'s markup), ready for web Help;
  - the samples' pages and zips;
  - App Builder's page, with registration on the License Server.

  Standard library only. Checked in Chromium: light and dark, phone width, tables and nested lists.

## 2026-11-26 — Licensing built in App Builder; logging gated everywhere

- Licensing (`docs/features/LICENSING_FEATURE.md`):
  - `Licence.incl`: ES256 licences verified offline with the Security framework, kept in the Keychain,
    `LicenceAllows`.
  - `Licence Window.incl`: the Licence menu and window, and `LicenceGate` on ALS projects, rules exchange and every
    Generate command. `Edition.incl` follows the licence.
  - `tools/licence_reference.py`: issue and verify; 10 cases; it writes the Mac test program, which carries
    `Licence.incl`'s verify part unchanged.
  - The keys here are TEST keys; the production pair is made on the License Server.
- Logging (author): every `NSLog` - errors too - is gated on `isLoggingOn`, NO by default, declared in the app's own
  globals.
  - Generated apps get a new template, `App Globals.glbl` (first in the build order); the generated main no longer
    sets `isLoggingOn = YES`.
  - The runtime's `Data SQLite.incl` and the LogicBank example's `Data Memory.incl` no longer declare it. The Studio's
    `My Globals.glbl` has it NO.
  - The examples' "Log to NSLog" menu items toggle `isLoggingOn`; their separate flag is gone.
  - Test_Xib_View likewise (279496a).
  - 62 calls gated here, 21 in Test_Xib_View. `fblint` now reports an ungated `NSLog` (FB Coding Rules 27).
- Learned:
  - macOS verifies ECDSA P-256 natively (`kSecKeyAlgorithmECDSASignatureMessageX962SHA256`, DER signatures - what
    OpenSSL and Python's `cryptography` produce). The Security framework is `include "Tlbx Security.incl"`.
  - Rather than an output parameter, a verify function reports why it refused in a global (`gLicenceVerifyProblem`).

## 2026-11-26 — LogicBank for FutureBasic as a free module, with its example app

- The author: LogicBank's sample is its own app, on three objects that never touch a database - Customer, Order,
  Item - with hand-written rules; App Builder is what adds the AI, the checks and the tests. Open-sourcing the module
  also keeps faith with LogicBank for Python, which is open source. And like the SQL Generator's, the example gets a
  Help window with the user guide and examples.
- `src/LogicBankExample`:
  - `Data Memory.incl`: the engine's data calls answered from memory - copies out, a snapshot rolled back on a
    refused save, generated keys.
  - The module's files are identical to the runtime's.
  - The example: `Rules.incl` (all rule kinds), a 13-step story with Next / Run All / Start Again and the engine
    log, Help with `User Guide.txt` and a rules diagram, About Imagery.
  - `tools/logicbank_example_reference.py` checks the story on the reference engine and writes `Model.json`.
- Learned:
  - The engine depends on its data only through about fifteen `Data…` calls, so a data layer is a file:
    memory today, ALS tomorrow (the Enterprise client's preview of the rules).
  - `%-8@` widths do nothing for objects in NSString formats: pad with `StringByPaddingToLength`; numbers keep
    `%8.2f`.

## 2026-11-26 — The free modules and the About Imagery window

- The author: the SQL Generator and LogicBank for FutureBasic are free modules, downloadable from the GitHub Pages
  site, each with a sample app. Both apps have *About Imagery Business Systems…*, describing Imagery's FutureBasic
  work. App Builder is the licensed app Imagery resells. Design: `docs/design/Free Modules Design.md`.
- `src/Shared/About Imagery.incl`:
  - one self-contained window: the logo following light and dark mode, the text from the resource
    `About Imagery.txt` (simple markup), *Visit the Website*, Close;
  - added to the SQL Generator example's application menu and build order;
  - `run_tests.sh` checks the copies are identical.
- Learned: FB's application menu takes items after its required separator (`menu _mApplication, item,, title`,
  FBExamples MainMenu). A window closes with the `window close` statement.

## 2026-11-26 — Licensing designed: one app, signed licences from the Imagery License Server

- The author: App Builder is one app for Lite and Enterprise, the Enterprise features gated by the licence. Lite is
  licensed too: users register on the Imagery License Server before they can download, and upgrade from a Licence
  menu in the app. Design: `docs/design/Licensing Design.md`.
- Decided:
  - App Builder's source goes private; LogicBank for FutureBasic and the SQL Generator stay public modules.
  - Licences are bound to the registered account, signed for both editions, and checked offline.
  - Generated apps never check a licence.
- Learned:
  - The License Server's current tokens can be forged (a published salt, a non-cryptographic hash) and use
    `std::hash`, which differs between Linux and macOS.
  - macOS verifies ECDSA P-256 natively (`SecKeyVerifySignature`, in FB's Security headers); Ed25519 would need
    a library. Licences are therefore ES256.
  - Fleet Dispatcher's editions-as-bit-bundles is the pattern App Builder follows (Lite `0x0003`, Enterprise
    `0x01FF`).

## 2026-11-26 — Rules: the line between Lite and Enterprise; the AI Assistant's decisions

- The author drew the line for rules by where they run and who shares them (`docs/design/Editions and Licensing.md`):
  - **Lite** defines, tests and runs rules on one Mac: the whole engine, authoring, sentences, Explain, scenarios,
    and the AI Assistant with the user's own key.
  - **Enterprise** covers rules shared through a server: enforcement, `declare_logic.py` import and export,
    equivalence tests, multi-user, integration and scheduled rules, authorization, governance, `genai-logic`.
  - An Enterprise client previews the rules locally.
- AI Assistant decisions:
  - Claude first, behind a narrow interface.
  - Enterprise uses both routes (ALS `genai-logic`, else the Studio's connector).
  - The neutral expression language.
  - LogicBank for FutureBasic is published as its own module.

## 2026-11-26 — AI Assistant designed: rules as sentences in the model's language

- The author: a schema brings no rules, so an AI connector in App Builder. Rules are natural language using the
  model's entities and attributes, and the same rules go to ALS as `declare_logic.py`. LogicBank for FutureBasic
  should be a module of its own, as LogicBank is to ALS. Design: `docs/design/AI Assistant Design.md`.
  - The sentence is the source of truth, grounded in the model as it is typed.
  - The AI translates it into the engine's rule kinds, or asks a question when the sentence is ambiguous.
  - App Builder checks and the user approves each translation.
  - A neutral expression language generates both FB and Python.
  - Suggest Rules and Suggest Controls (into `Design.json`).
  - The three samples are the evaluation set.
  - Generation never calls the AI.

## 2026-11-26 — Customs elaborated from the research: automated clearance

- `samples/Customs` rebuilt: 22 tables, 93 rules, 88 scenarios, `--prove` 93 of 93.
  - Value on the price paid (FOB, Bermuda's Public Notice 17) at the week's exchange rate, rounded first.
  - Ad valorem, specific, compound and stepped rates.
  - Wharfage 1.25 %; none on personal baggage.
  - Relief for approved importers; resident and visitor allowances.
  - Master and house bills with a manifest check; late security filing.
  - Agency permits, holds, prohibited goods.
  - Risk score and lanes: green, yellow, red, blue, plus a random draw.
  - `ReleaseReason` / `Releasable`: automatic release is the app releasing what the rules call releasable.
  - Monthly statements within the bond; required bond.
  - The port gate, kept.
- Learned:
  - A child's formula that reads its parent's aggregate sees it before the child is counted. Ten house bills
    reading their master bill's "manifest match" kept a stale value. Read the aggregate from the row that
    needs it, not through the child: the declaration copies `MasterBillId` and reads the master bill.
  - A cycle (an inspection lowers the importer's points, which raise the same entry's risk) leaves the
    entry's own score stale. Break it the way the domain does: score with the points as they were when the
    entry was lodged (a copy rule).
  - CIF (in the earlier sample) was wrong for Bermuda: duty is on the transaction value.

## 2026-11-26 — Flight Planner elaborated from the research; Flight Service filing designed

- The author asked for research on both samples' domains, then for everything it suggested. Research notes:
  `docs/research/Flight Planning Research.md`, `docs/research/Customs Clearance Research.md` (c52efcc).
- `samples/FlightPlanner` rebuilt: 14 tables, 104 rules, 104 scenarios, `--prove` 104 of 104.
  - Wind triangle per leg.
  - Weight and balance from loading stations, with a sloped forward CG limit.
  - Runways: takeoff and landing distance at the density altitude (x 1.5), crosswind with the gust.
  - Weather: flight category and the VFR minimums by airspace, tighter for students.
  - NOTAMs that close an airport.
  - Medical expiry from exam date and age, or BasicMed; flight review.
  - Landings and night landings in 90 days from the logbook. Night currency counts only with passengers
    (the research's correction).
  - Student solo, cross-country and Class B endorsements.
  - Annual, transponder, ELT and battery; the 100-hour inspection for hire.
  - Draft - Filed - Active - Closed (old-value constraint), ETA and the search-and-rescue time.
  - Each leg's `Problem`; the plan's `NoGoReason`.
- Learned:
  - Recency windows ("90 days") need a reference date the rules can see. Without max / min aggregates the
    "third-latest landing" cannot be found, so the logbook counts back from the pilot's `AsOf` date (today in
    the app), and a child formula reads it from the parent.
  - The data loader steps a status through its life cycle (`STEPS`) when a rule guards the transitions.
- The author: file the plan with the FAA, simulated, Enterprise only, inside ALS. Researched: Leidos Flight
  Service web services (REST / SOAP, vendor access only), the ICAO fields, the life cycle (expiry after 2 hours,
  overdue at ETA + 30, QALQ, INREQ, ALNOT). Designed: `docs/design/Flight Service Filing Design.md`. Built later.

## 2026-11-26 — Flight Planner sample (VFR in New England)

- `samples/FlightPlanner`: 7 tables, 44 rules, 45 scenarios, `--prove` 44 of 44; the same pattern as Telecom and
  Customs (schema, lookup, sample, purge; `build_db.py` through the rules; `Rules.incl` in FB, linted with the runtime).
  A leg's distance and true course by the great circle (haversine, initial bearing) from the airports'
  coordinates; magnetic course, ground speed, minutes and fuel; the VFR hemispheric altitude rule (14 CFR 91.159),
  runway length; the plan's totals, the reserve (30 / 45 minutes, 91.151) and the margin; `NoGoReason` - no legs,
  medical, night currency (61.57), annual, altitude, runway, fuel - and filing needs a GO; the logbook from closed
  plans; position reports for a flown track and other traffic (for the Map view).
- Learned: FB's `sin`, `cos` and `asin` are keywords (radians), `atan2( y, x )`, `sqrt`, `floor`, `fmod` and `M_PI`
  come from math.incl. Rounding is `floor( x + 0.5 )` in both the reference and FB, so the numbers agree.
- Next (author): research both domains (flight planning; customs clearance and automated release) and elaborate
  the two samples from it.

## 2026-11-26 — Customs sample (Bermuda); lookup data and sample data apart

- The author chose customs clearance next, set in Bermuda. No land border: goods arrive by sea and air, and
  pre-clearance is at the port gate - transponder read, seal matching the declared one, truck and driver
  cleared on the day, a registered and approved route. `samples/Customs`: 15 tables, 35 rules - duty from
  the tariff (copied rates), the declaration's totals and balance, the deferment bond, the green and red
  lanes, release (goods, lane or inspection, no failed inspection), and `Movement.Reason`: the first gate
  check that fails, recomputed when its source changes. 41 scenarios; `--prove` 35 of 35. Sample duty rates
  in Bermuda's style, not the official tariff; companies and people made up.
- Learned: constraints of a parent run in the same save (the importer's bond refused a release before the
  entry's own inspection rule) - scenarios must isolate the rule they test; delete actions run in declared
  order - refuse (payments) before cascading (lines), or the cascade changes the entry and another rule
  refuses it for the wrong reason.
- The author: as on the C++ side, the schema and the data are separate files, lookup data (stays) apart from
  sample data (the demo scenario), which can be purged. Both samples now have `lookup.sql`, `sample.sql`
  (plain INSERTs of the typed columns) and `purge_sample.sql`; `samples/sample_loader.py` replays them
  through the rules (forward references deferred, guarded statuses last); `--lookup-only`. The rebuilt
  databases are identical to the earlier ones, table by table; the purge leaves exactly the lookup-only build.

## 2026-11-26 — The sample applications: one lifecycle, use case by use case

- The author: a SQLite database for each use case (Telecom, the flight planner, oil and gas assets, customs
  clearance), made right first; App Builder generates each business application; each is added as a
  sample to the GitHub Pages site and posted on the FutureBasic list - the whole lifecycle, many use cases
  and user stories. `BACKLOG.md` -> Sample applications: the parts every sample has (as `samples/Telecom`),
  its steps, and a table of the four. The Telecom README gained its user stories.

## 2026-11-26 — Telecom sample: travel plans priced from roaming agreements, 39 rules

- The author: a second application from a database, to show the business rules on a real-world case
  unlike orders and products - a mobile carrier: customers, accounts, plans, phones (a phone is part of
  a plan); networks matter for roaming abroad; customers buy a travel plan for their countries and dates,
  priced from the carrier's agreements with partner networks. `samples/Telecom`.
- The pricing engine is rules over data: a country's cost per day at its preferred agreement's rates,
  the zone's markup and a rounding step; a trip's countries copy the day price (a quote keeps it), are
  free in the home zone; purchased trips add up phone -> plan -> account against the credit limit. LogicBank
  has no max/min aggregate, so the design uses formulas, copies, sums and constraints only.
- Every seed row goes in through the rules (`build_db.py`, the reference engine): the database's prices and
  totals are the rules' own. 30 scenarios, `--prove` 39 of 39; FB `Rules.incl` lints with the runtime. Days
  between ISO dates in FB with the Julian day formula and `fix` (FB's `int` rounds) - checked against
  Python's calendar over 20,000 days.
- Backlog: four more applications from the author - the flight planner, oil and gas asset management, national
  customs clearance (with the Telecom sample's Map and Page Layouts items).

## 2026-11-26 — SQL Generator example: how to put the module in your own app

- The author: the example needs further instructions for including the module's files in one's
  own application - in the plain FutureBasic editor, by drag and drop (open source users will not
  have the Studio). The Help (`User Guide.txt`) has a new part, "Using the SQL Generator in your own
  app": copy the four files; drag them into the project window above your own files, in build order
  (FB builds the list from the top; definition before use); Build Settings > Compiler options
  `-lsqlite3 -Wno-unused-command-line-argument` and why; the single-file way (`include` + `#build`,
  which FB allows in single files only); opening the database and creating its tables; describe,
  generate, run; the names the module uses, using your own SQLite code, updating, errors. The
  README's section follows it in short.
- `SQL Generator - Smallest Program.fb`: the module in the fewest lines - a single-file program
  (an in-memory database, a table, one INSERT of three rows, a SELECT with a filter and an order).

## 2026-11-26 — Names: App Builder for FutureBasic, built as Studio for FB

- The author: the product is **App Builder for FutureBasic** - without "Imagery", which the FB
  community does not know - and apart from Imagery LogicBank Studio (C++/Wt, a different product).
  The built app is **Studio for FB** ("Studio" alone is the other product). Done:
  - the name in the app (`APP_DISPLAY_NAME`: window, Welcome view, server form, About box, Help
    menu), the generated apps' templates and file headers ("Generated by App Builder for
    FutureBasic"), the docs, the architecture diagram (script redrawn), the one-pager and its PDF
    (remade with headless Chromium, Letter, scale 0.5: two pages as before);
  - the Application Support folder `App Builder for FutureBasic`; on first launch the folder of
    either earlier name (`Imagery LogicBank Studio for FutureBasic`, `Api_Logic_Client`) is moved
    over and the paths stored in its JSON files fixed (`StudioMoveOldSupportFolder( url, oldName )`);
  - `src/Generator` -> `src/AppBuilder` (32 files, and `check_app_pages.py`, which built the path
    in pieces); `Api Logic Client.fbeproj` / `.main` -> `Studio for FB.fbeproj` / `.main` (the
    built app takes the project's name; `data.fbproj` and FB's `Window.plist` updated).
  - Kept: "Imagery LogicBank Studio" where it means the C++ product (rules design notes); the
    repository's name; past entries of this log.
- Open the project from its new place: `src/AppBuilder/Studio for FB.fbeproj`. The old
  `src/Generator` build folder FB made can be deleted.

## 2026-11-25 — SQL Generator example: a Help window to read, preview and export

- The author: the Help window stays - a heading and opening paragraph, the architecture diagram, then
  each function explained one by one; it should print as PDF; then, instead of printing, Preview and
  Export (PDF or Rich Text). Done: `User Guide.txt` rewritten in that order (every public function of
  the module and the runner); the diagram as a PNG (`tools/svg_to_png.js`: the SVG in headless
  Chromium, light colours, 2x) placed by a new `![name]` markup line (`RichAppendImage`, a text
  attachment); **Open in Preview** (a print job saved to a temporary PDF, in the light appearance so
  it is black on white in dark mode, opened in /System/Applications/Preview.app), **Export…** (PDF, or
  RTFD with the diagram), **View Diagram** (full size, zoom, full screen); Help menu items too.
- FB has no wrapper for a print job to a file with a copied NSPrintInfo, for RTFD, or for opening
  with a given app: those are single `cln` lines. fblint caught `textView` (an FB keyword) and a
  function placed before one it calls.

## 2026-11-25 — SQL Generator example: one scrolling output with every result

- The author merged and pulled; the Studio and the example compile and run. For the example: no
  popup to choose an example - a scrolling text with all the results - and a blank line between the
  building of the dictionaries and the results. The window now opens with every example run
  (`ExampleRunAll` at launch, under a short introduction); Run All (Return, ⌘R) runs them again;
  the example popup and Run button are gone (the Examples menu still runs one). `ShowIntroText`
  moved to Example Output.incl: fblint caught it called before its file in the build order.
- The branch merged `origin/main` (merges only, no other changes there).

## 2026-11-25 — SQL Generator example: window title; Run All shows what it ran

- The author: the window title is now "SQL Generator Example by Imagery Business Systems, LLC";
  Run All "does not seem to work". Its wiring is right (button, menu ⌘R, `ExampleRunAll` runs
  1-10), but every example scrolls the output to its own end, so after Run All only the end of
  example 10 was in view - it looked like nothing, or one example, had run. Run All now starts
  with a heading, logs each example (when the output is logged), ends with a note and scrolls
  back to the top (`TextScrollRangeToVisible`). If it still does nothing on the Mac, the cause is
  elsewhere: the author's report decides.

## 2026-11-25 — Value lists with codes: "R = Retail" stores R, shows Retail

- The author: a type field should be able to be a Dropdown whose values the developer types,
  written into the FB code, not a lookup but behaving like one. Most of it existed (Control:
  Dropdown, the Values column, `BindingFillChoices` with the list in the generated binding); what
  a lookup did and a value list did not was storing a key while showing a name. Values now take
  `code = label` pairs: `TypeMapValuePart` / `TypeMapValueParts` / `TypeMapValuesArePairs` (Type
  Mapping); a Dropdown's binding calls `BindingSetChoices( tag, titles, codes )`, Radio buttons
  get the labels as titles (XIB) and the codes in their show / take. A plain list is generated as
  before.

## 2026-11-25 — SQL Generator example builds and runs; its warnings fixed

- The author's build of `SQLGeneratorExample` compiled, linked and ran, with two warnings:
  - `-lsqlite3: 'linker' input unused`, once per file: FB passes Build Settings' "Compiler options"
    to every compile, and that is where its reference says a library goes. The example lacked
    `-Wno-unused-command-line-argument`, which the Studio, the app template and Test_Xib_View
    already have; added.
  - `selectfilterArrayRef is used uninitialized` (`GetSelectFilterArray`, DataObject_Super.incl):
    a query without a filter returned an unset variable; it starts at NULL now - in the runtime,
    the example and *TXV* `e045def` (the copies stay identical).

## 2026-11-25 — Build fix: SQL Generator example, a text-view function newer than the author's FB

- The author's build of `SQLGeneratorExample`: "Unknown … Toolbox name … TextViewAppendAttributedString"
  (Rich Text.incl, lines 85 and 122). It is in FutureBasic_Documentation's `TextView.incl`
  (its "Convenience" block) but not in the FB that builds. `RichAppendAttributed` now appends to
  the text view's text storage (`TextViewTextStorage`, a mutable attributed string) with
  `MutableAttributedStringAppendAttributedString`, which the same file already used without trouble.
- fblint: `NEWER_THAN_FB`, names the headers have but the author's FB lacks, each with its way
  round; on the old file it reports both lines. Coding rule 26.

## 2026-11-25 — Build fix: a parameter named like a global

- The author's build: "Redefined parameter in line 359 of ALS Project.incl: projectName" -
  `ALSProjectKeepCopy( projectName … )`, and `projectName` is a Studio global (`My Globals.glbl`).
  Renamed `nameOfProject`. fblint already caught locals that reuse a global's name but skipped
  `local fn` lines: it now checks parameters too (and not a function's own name, which FB
  accepts); run on the old file it reports exactly line 359. Every other parameter and local in
  the Studio checked: none other. Coding rule 25.

## 2026-11-25 — Map view: Apple's MapKit decided; a Mac test for its points

- The author: use Apple's MapKit (not an HTML / JavaScript map). `src/MacTests/MapKit Points Test.fb`
  (new folder: single-file programs that answer a question on a Mac first) shows five points and
  answers `_mapViewViewForAnnotation` four ways, logging what FB passes. Found in FB's headers: the
  event's getters / setters are generic (`DialogEventObject`, `DialogEventSetObject`,
  `DialogEventSetView`), and `MKMarkerAnnotationView` has setters but no constructor - the test
  makes one with a `cln` line (`cln return (__bridge_retained CFTypeRef)…`).

## 2026-11-25 — Record popover: a related record's details beside its Dropdown

- The author (Lite): an Order's Customer Dropdown needs a small icon that shows that Customer's
  details in a popup - for every relationship. Built generic: the XIB generator puts an info
  button beside every lookup Dropdown (tag 40000 + the field's); the binding registers the
  parent's shown fields and titles; Binding Support keeps the lookup's rows so the chosen parent is
  at hand; `src/Runtime/Record Popover.incl` shows it in an FB popover (FBExamples' pattern:
  `popover`, labels made into it, `PopoverShow` beside the button). No new query: the same in
  both editions. `features/RECORD_POPOVER_FEATURE.md`.
- From FB's reference: `textlabel tag, text, rect, wndTag` alters a label in another window
  (the popover) without making it the output window.

## 2026-11-25 — Map view backlogged: native MapKit or an HTML map, to decide later

- The author asked whether the map is an HTML view with a JavaScript map or a native Cocoa view,
  then backlogged the Map view with everything gathered so the decisions can be made later. Cocoa
  has MKMapView (FB: `mkmapview`, three FBExamples); the comparison (look, key and cost, events,
  icons and bubbles, geocoding, code) and the one native risk (`_mapViewViewForAnnotation`
  untried in FB) are in `design/Map View Design.md`; step 0 of the Map view in `BACKLOG.md`.

## 2026-11-25 — Map points: icon, expandable bubble, menu (noted for later)

- The author: the map's points are the result set's rows, each shown as an icon with a bubble that
  expands to more details and an interactive menu - details to be worked out later. FB's MapKit
  header has the parts (marker glyph image and tint, callout, detail accessory view, callout
  buttons, clustering); the per-point view comes through `_mapViewViewForAnnotation`, which no
  FBExample uses, so a small Mac test comes first. `design/Map View Design.md`, step 5.

## 2026-11-25 — Map view made generic: a result set with latitude / longitude

- The author: more generic - choose the Map view and show a result set whose rows carry a
  geographic location in latitude and longitude columns; start with an entity's records (Customer,
  Supplier). The design changed: the map takes rows and the names of their location and title
  columns (`App Map.incl`), so any entity, several at once (layers) or a query's rows can be shown.
  Geocoding becomes how a table's location columns are filled (written into the rows), not a cache
  beside them. Northwind has no location columns: adding them (Lite: ALTER TABLE in the project's
  copy; Enterprise: on the server, then an ALS rebuild) is step 4. `design/Map View Design.md`.

## 2026-11-25 — Map view designed (records on a map, addresses geocoded)

- The author: a look with a map - an entity's records (Customers) on a map, addresses translated
  into locations. Found in FutureBasic: `mkmapview`, `MKPointAnnotationWithTitle`,
  `MKMapViewShowAnnotations`, the pin-selected event `_mapViewDidSelectAnnotationView`, and Apple's
  geocoder `CLGeocoderGeocodeAddressString` (no key, no location permission; FBExamples *Coordinates
  from address*); macOS 26 adds `MKGeocodingRequest`. Northwind's places: Customer, Employee,
  Supplier (Address, City, Region, PostalCode, Country) and Order (Ship…). Design with open
  questions: `design/Map View Design.md`; steps in `BACKLOG.md` (Modern look).

## 2026-11-25 — Docs brought up to date; the backlog reviewed and prioritized

- The author: bring the user guide, the development log and especially the backlog up to date, then
  prioritize. `BACKLOG.md` rewritten in full: a proposed order at the top (a green Mac build, the
  Form layout bug, the Modern look controls, the Lite release, Enterprise data, rules in FB), what
  waits on the author, one "Verify on a Mac" list for everything built since the last build, and
  every area's open items. Fixed on the way: ORDER BY was still open (done: `AddOrderToQuery`);
  the old "ALS edition" section merged into Enterprise (relationships now come from models.py);
  the diagram's "relationships from /metadata" (it has none) dropped; Open Project is ⌘O; the
  bundled-runtime check dropped (the runtime is in the workspace now). `IN` with one `?` per value
  is still open.
- `ROADMAP.md`: Phase 2 is the Modern look; Phase 4 (Enterprise) started, licensing still parked.
  `USER_GUIDE.md`: the pill buttons (§12), what is not built yet (§18). `DOC_ONE_PAGER.md`: an ALS
  project is opened from its folder, file or repository. Commit hashes added to the last entries.

## 2026-11-25 — Pill buttons; the Modern look backlog (`c36220b`)

- The author: a modern Mac look with pill-shaped buttons, and a backlog for the UI transformation
  (toggle switch, combo box, date / time display, calendar picker, colour picker for generated
  apps) - `BACKLOG.md`, Modern look.
- `Pill Buttons.incl` (the Studio and the runtime, identical): AppKit's capsule border shape on
  macOS 26 (`ButtonSetBorderShape`, found in FB's headers as macOS 26.0+); on macOS 15, the
  project's minimum, the property does not exist, so the layer draws the same shape. Works on XIB
  buttons as on code-made ones (found by tag). The Studio's push buttons; the generated app's
  footer and Log In (`gThemePillButtons` in Theme.incl). `features/PILL_BUTTONS_FEATURE.md`.

## 2026-11-25 — Open ALS Project: a project from the model API Logic Server generated (`e909058`)

- *Project > New Project from API Logic Server…* (⇧⌘N) and **API Logic Server Project…** on New
  Project open `ALSProjectView.xib`: an ALS project's folder, its model file or a public GitHub
  repository - typed, chosen (Folder…, Model File…) or dropped. Create keeps a copy in
  `<project>/ALS Model/` and opens the project from it; `Project.json` gets `alsSource` and
  `edition: enterprise`. `features/ALS_PROJECT_FEATURE.md`.
- The drop zone: the author pointed out FB's translator writes the subclass code, so only its own
  classes exist - made in code with `subclass view` over the XIB's box, not a class name in the XIB.
- `ALS Model.incl` moved to `src/Generator/` (the Studio reads ALS models); `ALS Project.incl`
  (finding, GitHub, the copy, the ALS model -> the Studio's with lookups); `LoadALSModel`;
  App Generator treats `.py` / `.yaml` sources as no database (Generate App: Enterprise).
- Learned from the public repositories: `ApiLogicServer/demo`'s models.py writes
  `class X(SAFRSBaseX, Base):` and trailing `# comments`; the reader (FB and reference) takes both.
  Its admin.yaml lists 11 relationships, models.py 26 including all 11: models.py first.
  `ApiLogicServer/basic_demo` and `demo` read over raw.githubusercontent.com from here.
- `tools/als_project_reference.py` (25 checks) in `run_tests.sh`; String(15) now VARCHAR(15).

## 2026-11-25 — The ALS model from database/models.py, parsed as text (`dedb93b`)

- In the sandbox: `ApiLogicServer create` (17.05.44) on Northwind and on the CRM's contacts.sqlite.
  Both projects have the model only in `database/models.py` (no `app_model.yaml`): the same file in
  the same place whatever the database.
- The author: the Studio parses models.py; no Python interpreter inside FutureBasic.
  `tools/models_py_reference.py` reads it line by line, as the FB port does, and its test imports
  the same file with SQLAlchemy and compares every class, table, attribute, key and relationship:
  Northwind (17 classes) and CRM (3) equal. Learned on the way: `back_populates` names are not
  unique (Customer, Employee and Location each have an `OrderList`), so a to-many's key columns come
  from the child's to-one that points back by name *and* class; composite keys only in
  `ForeignKeyConstraint` (Order -> Location by Country, City); `Table(...)` blocks are views.
- `src/Enterprise/ALS Model.incl`: `ALSModelFromModelsPy` (the port), `ALSModelFromText` (models.py
  or YAML, by contents, so a dropped file works whatever its name); `ALSModelFromURL` uses it. The
  model is keyed by resource, like admin.yaml's. fblint clean; FB-type names avoided (`single`).
- `run_tests.sh`: the reader vs SQLAlchemy when `ALS_PROJECTS` and `ALS_PYTHON` are set.

## 2026-11-25 — The JSON:API side in FB; the ALS model from app_model.yaml

- The author: `app_model.yaml` is the model source (not admin.yaml). Found: ALS 17.04+ (17.05 here)
  no longer writes it (`app-create` is gone); the C++ Studio reads it with a line-by-line reader
  and its notes say the same; its onboarding guide ranks `models.py` first. So one reader for both
  layouts (`entities/columns/primary_key/favorite` and `resources/attributes/user_key`), preferring
  `app_model.yaml`; checked against PyYAML on the live server's admin.yaml and on the C++ Studio's
  app_model.yaml sample (primary keys, display column).
- `src/Enterprise/ALS Model.incl` and `src/Enterprise/DataObject_JSONAPI.incl`: the FB port of the
  reference (19 checks). FB has no `continue`: the reader handles one line per call, state in
  globals. fblint caught `record` (an FB keyword).
- `run_tests.sh`: the side-by-side test when `ALS_DB` names the server's db.sqlite.

## 2026-11-25 — The SQL Generator's JSON:API side (reference), ORDER BY, the ALS model's relationships

- `AddOrderToQuery` (ORDER BY) in the shared SQL Generator - all three copies (runtime, example,
  *TXV*); the example's first query uses it instead of SQL added by hand.
- `tools/jsonapi_reference.py`: the same statement dictionaries -> SQL or a JSON:API request
  (filters as the JSON list, OR on one column as `in`, sort, a join to a parent as `include=` with
  inner-join rows, POST / PATCH with `S_CheckSum` / DELETE by the record's id). 17 checks: every
  query run both ways (SQL on the server's db.sqlite, JSON:API on the server) gives the same rows;
  writes through JSON:API read back through SQL; OR across columns, filters on a parent and an
  UPDATE without a key are refused.
- The author: "ALS does give relationships" - right: `/metadata` leaves them out on purpose, but
  `/ui/admin/admin.yaml` (no auth) has them (`tab_groups`: direction, name, resource, fks; role
  names; composite keys) and `user_key` (a lookup's display column). The reference reads it with a
  YAML-subset reader checked against PyYAML; relationship names are never guessed.
- Resource names are not table names (Northwind: Category -> CategoryTableNameTest).

## 2026-11-25 — ALS filters measured; the JSON:API side of the SQL Generator (design)

- The author: the Enterprise edition should use the SQL Generator's own dictionaries and arrays and
  write JSON:API requests instead of SQL, from the ALS model the Studio already reads.
- Filters measured (`als_contract.py`, now 25 checks; `design/ALS Contract.md` -> Filters): only the
  JSON list `filter=[{"name","op","val"}]` is reliable; ops eq ne lt le gt ge like ilike notilike in
  notin; null with eq / ne is IS NULL / IS NOT NULL; filters AND together (ALS's SAFRSBaseX); no OR
  (`{"or":...}` refused, OR on one column is `in`); `filter[attr][op]=val` is SILENTLY IGNORED (0 rows).
- The C++/Wt Studio's ApiClient (imagery-logicbank-studio, read-only here) agrees: it uses `include=`
  for parents and notes that `filter[x]=null` matches the text "null".

## 2026-11-25 — Enterprise: the API Logic Server contract, measured

The author: start on API Logic Server now (multi-user, three tiers); Enterprise code in this
repository for now; a real ALS in the cloud session for tests.
- API Logic Server 17.05.44 installed in a scratch venv; the Northwind sample with SQL security
  and credit-limit rules, run with `SECURITY_ENABLED=true`.
- `tools/als_contract.py` (18 checks) and `docs/design/ALS Contract.md`. Found:
  - `links.next` comes one page short (830 rows, pages of 200: offset 600 has no next) - page by
    offset until `meta.total`;
  - an update's answer carries the OLD `S_CheckSum` - read the record again before the next save,
    or it is refused as "row altered by another user";
  - a rule's message is `errors[0].title`; `detail` is a dictionary;
  - a wrong password is a bare JSON string (needs fragments allowed); a non-token is 422.
- `ALS Client.incl` fixed for all four: `ALSErrorMessage` (title first, msg, bare strings),
  `ALSNeedsSignIn` (401 / 422), `ALSListPage` + `ALSResponseTotal`, `ALSGet`, fragments allowed.
- `run_tests.sh` runs the contract when a server answers on localhost:5656.
- Backlog: the Enterprise steps; Kafka (through ALS first - the author already does this - then a
  plain-HTTP module for Kafka's REST Proxy and Redis).

## 2026-11-25 — The SQL Generator as a shared module: an example project for the FB list

The author wants to share the SQL Generator (the DataObject query builder) on the FutureBasic
list, open source (MIT), as an example app built from `src/CleanApp`.
- `src/SQLGeneratorExample/`: the module; `SQL Generator SQLite.incl` (a runner, our own SQLite
  declarations, `SQLGen` prefix); `CRM Database.incl` (person / address / contact, five made-up
  people inserted through the builder); ten examples (`CRM Examples.incl`, the FB each shows in
  `Example Code.txt`); output in colour with results as a SQL command line prints them (`sqlite>`
  prompt, Menlo, `+---+` tables, "n rows in set", "Query OK"); a Help window with the user guide
  (`User Guide.txt` in simple markup -> `Rich Text.incl`, system colours for light and dark);
  About box (`Credits.rtf`); README, LICENSE (MIT), ANNOUNCEMENT (draft post).
- Module changes, in all three copies (runtime, example, *TXV* 2293f73): joins fixed (the
  `associations` entry was a dictionary used as an array: the first join would have crashed,
  `-[__NSDictionaryM addObject:]`; nothing had used joins yet); INSERT of an array of dictionaries
  (author): `InitInsertRowsDictionary`, `AddRowsToInsert`, `SetInsertColumns`,
  `GenerateInsertRowsSQL`, rows in `QueryParameterValues`; MIT headers; unused leftovers removed.
- `tools/make_sql_generator_svg.py` -> `docs/design/SQL Generator Object Model.svg` (the
  dictionaries and arrays a statement is described with; author's idea), in the user guide (17)
  and the example's README. `run_tests.sh` checks the three copies are identical.
- `src/CleanApp`: the Hello function, button, label and menu removed (author).
- fblint caught `line` (an FB keyword), `for ... in` over a function call, and
  `FileManagerURLForDirectory` called with five arguments (it takes two).

## 2026-11-25 — One-pager: "app builder" (author)

- The Studio is introduced as "An app builder that runs on your Mac" instead of "A generator"
  (author: say app builder where it says generator). The SQL Generator keeps its name (it builds
  SQL, not apps); its paragraph says "It writes the SQL". PDF reprinted, page republished.

## 2026-11-24 — One-pager: the SQL Generator (author)

- `docs/DOC_ONE_PAGER.md` / `.html` / `.pdf`: a section on the SQL Generator (the DataObject
  query builder): FB code describing a two-table query with a join and a filter, the exact SQL
  `GenerateSelectSQL` writes for it (quoted names, `?` placeholders, the values apart), and what it
  guarantees: SELECT / INSERT / UPDATE / DELETE, parameterized, names quoted, no UPDATE or DELETE
  without a filter. "Data, done properly" names it. PDF reprinted (still two pages); the published
  page republished (new link: https://claude.ai/artifact/4h8NeeASNMggnnztHuicky).

## 2026-11-24 — Crumb trail rebuilt from buttons

- The `NSPathControl` trail highlighted when clicked but did nothing (author): the item handed
  back by `PathControlClickedPathItem` is most likely not the object we stored, so the action was
  never found. Replaced with up to four borderless buttons (symbol and title, sized to fit,
  `_crumbButtonBase` 611-614) and chevron image views between them (621-623), made once in
  `BuildSubViews` and titled, placed and shown by `StudioUpdateCrumbs`; the last crumb is bold.
  Clicks are `_btnClick` -> `StudioCrumbClicked` (EventHandlers.incl, logged). The square-icon
  workaround (`StudioCrumbImage`) went with the path control: a button keeps a symbol's proportions.

## 2026-11-24 — Crumb icons kept square; the entity line's placeholder

- The path control draws each item's image in a square, so SF Symbols were squeezed (author's
  screenshot). `StudioCrumbImage` draws the symbol centred in a 16-point square, proportions kept
  (`ImageWithSize`, `ImageLockFocus`, `ImageDrawInRect`), as a template image.
- With a project open and no entity chosen, the summary line showed the XIB's placeholder
  "an object"; it now says "Choose an entity in the Objects list" (`StudioUpdateCommands`).

## 2026-11-24 — The Studio's crumb trail (author: "a way to navigate back to the Project screen")

- `Menus.incl`: `StudioUpdateCrumbs` builds an `NSPathControl` trail from the visible view and the
  state (Projects › project › entity or Settings; › New Project; › API Logic Server), keeping an
  action beside each item (`gStudioCrumbActions`); `StudioCrumbAction` reads the clicked one
  (`PathControlClickedPathItem`, `_btnClick`). Projects -> the Projects screen, the project -> its
  entity definitions.
- `Windows.incl`: the trail at the top of the page area, the heading moved down under it
  (`_crumbTrailHeight`; `_pageHeadingHeight` 60 -> 86 so the pages start below both).
- A "< Projects" button beside the heading was written first and replaced by the trail before
  committing (the author's suggestion).

## 2026-11-24 — Keyboard shortcuts for the Studio's commands (author)

- `Menus.incl`: ⌘1 Recent Projects, ⌘2 Entity Definitions (a new Project menu item, the
  toolbar's Entities), ⌥⌘R Show Project in Finder, ⌥⌘I / ⌥⌘E Import / Export Rules, ⌥⌘G Show
  Generated App, ⌥⌘U Update Runtime and Templates, ⇧⌘K Show Workspace; the option-command ones
  through the `menu` statement's modifier mask. Delete Project has none on purpose. Toolbar
  tooltips name the shortcut (in words: no new non-ASCII string literals).

## 2026-11-24 — Studio review step 1: menus, toolbar, commands enabled by state

- `Menus.incl` (moved before the other includes so every file can call it): Project / Edit /
  Model / Generate / Window / Help; `StudioUpdateCommands` enables each menu item, toolbar item
  and design popup from the state - a project, an entity selected (the Generate XIB item names
  it), an attribute selected, a project selected in Recent Projects (Delete). Called at launch,
  after every menu command, toolbar click and button, on table selection, when a model loads,
  on Close and Delete.
- `Toolbar.xib`: Projects, Entities, Diagram, Generate, Settings (tags 600-604, handled in
  `_toolbarItemClick`); the old items were never implemented (author: they came from
  Test_Xib_View) and shared tags with view controls.
- New commands: New Project (⌘N), Close Project (⇧⌘W, `ProjectClose`, sharing
  `ProjectResetToEmpty` with Delete), Show Project / Generated App / Workspace in Finder, Help
  (the user guide from the repository, else GitHub). The ALS form's Cancel works.
- Open One Xib is behind `STUDIO_DEBUG_MENU` (off). Docs follow the new menus.

## 2026-11-24 — Studio review: inventory and proposal

- `docs/STUDIO_REVIEW.md`: every toolbar item, menu item and view control, with its status.
  Found: the toolbar is dead (no `_toolbarItemClick` handler) and its tags collide with view
  controls (205 = the ALS form's Cancel, 303 = the tag-line field); Preferences and Help are
  empty; the ALS form's Cancel and the Objects list's + / − do nothing; nothing is ever disabled.
- Proposal: Project / Model / Generate / Window / Help menus, a state table for enabling,
  a five-item toolbar with its own tag range, context menus on the Objects list, the attribute
  table and Recent Projects. Waiting for the author's answers before changing anything.
- FB facts for the work: `_toolbarItemClick` (Toolbar.incl), `ToolbarItemSetEnabled`,
  `MenuSetAutoenablesItems` / `MenuItemSetEnabled`, a context menu is a `menu` not in the menu bar
  attached with `ResponderSetMenu` / `ViewSetMenu` (FBExamples, View Contextual Menu).
- Users and roles for generated apps (author) added to the backlog.

## 2026-11-24 — Form designer 3: Dropdowns, radio buttons, value lists; the Form layout popup

- `SQLite Model.incl` (and `tools/sqlite_model.py`): a single-column foreign key gets
  `lookup` { entity, key, display }; `SQLiteModelDisplayAttribute` picks the column to show.
  contacts.sqlite: `address.personID` and `contact.personID` look up `person` showing `givenName`.
- `Type Mapping.incl`: `_xibKindRadio`, `_xibKindDropdown`; a lookup recommends Dropdown;
  `TypeMapAttributeValues` (the Values column), fallbacks when a choice has nothing to offer;
  the Values column shows a lookup as `→ person.givenName`.
- `XIB Generator.incl`: an empty `popUpButton`; radio groups in their own view (side by side or
  stacked); heights per attribute (`XibFormFieldHeight`); Model.json fields carry `values` / `lookup`.
- `Binding Generator.incl`: Choice and Radio show / take; `<Entity>FormSetUp`, `<Entity>Lookups`,
  `<Entity>FillLookup`.
- Runtime: `Binding Support.incl` choices (keys per tag, the wanted value kept for late rows,
  radio tags and exclusivity); `App Data Lite.incl` `AppDataLookup` -> `_appDataLookup`.
- App Pages: lookups requested when a page is shown, filled on the answer; value lists set up
  when the page is built; radio clicks handled first in AppPagesDoDialog.
- The Studio: the Values column in the attribute table (ProjectDetailView.xib).
- Form layout popup (author: "pops back to automatic and never sets"): cause not found by
  reading; the choice now logs the item and the entity, and the popup is redrawn from what was
  stored - the log will show where it is lost.
- fblint caught `text` (an FB keyword) as a variable name.

## 2026-11-24 — App and entity icons; a larger app name centred on the icon

The author asked for the app's name in larger type, centred up and down beside the icon, and
for the developer to choose icons for the app and for each entity.
- App Shell: the name is 24-point bold, centred on the 52-point icon (with a tag-line, the two
  lines together); a picture icon also becomes the Dock / About box icon (`AppSetIconImage`);
  `ShellSetAppSymbol` puts the chosen SF Symbol in the header when there is no picture.
- Type Mapping: `TypeMapIconChoices` (33 SF Symbols), `TypeMapRecommendedIcon` (moved from App
  Generator's `AppNavSymbol`), `TypeMapEntityIcon` (designer's choice first). Model.json carries
  each entity's `icon`; App Pages.incl uses it for the navigation button and defines `APP_SYMBOL`.
- The Studio: the entity view has a design row under its summary - Control, Form layout, Icon
  (with a preview); Project Settings' well is now the *app icon*, with a symbol popup and preview
  for apps without a picture (`appSymbol` in Project.json).
- fblint again caught functions used before their definition (Project Workspace builds before
  Project Settings); moved.

## 2026-11-24 — Form designer 2: time and date-and-time pickers, the Control popup; nav heading

- `Type Mapping.incl`: `_xibKindTime`, `_xibKindDateTime` ("Time picker", "Date and time picker");
  DATETIME / TIMESTAMP recommend the date and time picker, TIME the time picker;
  `TypeMapRecommendedKind` (before the designer's choice), `TypeMapControlKinds` (the popup's order).
- `XIB Generator.incl`: one date-picker writer for the three, with their `datePickerElements`.
- `Binding Support.incl` (runtime): `BindingShowTime` / `BindingTakeTime`, `BindingShowDateTime` /
  `BindingTakeDateTime`; formatters are en_US_POSIX so a user's region never changes stored digits.
- The Studio: the **Control** popup in the entity view (`_controlPopup`): its items are rebuilt
  for the selected attribute, the first naming the recommendation; `DesignSetAttributeValue` is
  shared with cell editing and keeps the row selected.
- App shell: a **Business Objects** heading above the entity buttons (author), coloured by
  `gThemeNavHeadingText` (Theme.incl template; NULL falls back to the buttons' colour).
- fblint caught `DisplayAttributeControl` called before its definition; moved up.

## 2026-11-24 — Navigation items at the top of the bar (second fix)

- The flipped scroll-view document (78be389) still left the navigation buttons at the bottom on
  the author's Mac. Replaced: no scroll view, no flipped view. The buttons and the highlight are
  placed in the window, measured from the navigation bar's top edge (`ShellNavItemY`), with a fixed
  top margin (`NSViewMinYMargin`), the plain Cocoa way. A model with more entities than the bar's
  height holds needs scrolling again later (BACKLOG).

## 2026-11-24 — Generated app builds without warnings

- clang warned about five unused variables in `DataObject.incl` (`selectfilterArrayRef`,
  `filterDictionaryRef`, `sqlFilterCount`, `columnLogic`, `aLogic`): names in the `local mode` dims
  before `GenerateSelectSQL` that it never uses (the filter code has its own locals). Removed from
  both copies, which stay identical: here and *TXV* 32cfa32.

## 2026-11-24 — Form designer 1: layout columns, Hidden, read-only keys

The author asked for a richer Form designer: 1 / 2 / 3-column forms, hidden fields, read-only
keys, and widgets (time, date-and-time, checkbox, radio buttons, dropdowns from lookup tables or
value lists). Split into three features (BACKLOG, *Form designer*); this is the first.
- `Type Mapping.incl`: kinds `_xibKindReadOnly`, `_xibKindHidden` ("Read-only text", "Hidden" in
  the Form Control column); a key the database generates is read-only by default;
  `TypeMapFormColumns` (designer's choice or automatic), `TypeMapShownAttributes`.
- `SQLite Model.incl` (and `tools/sqlite_model.py`): `"generated"` on the key column of an
  identity / autoincrement table.
- `XIB Generator.incl`: the Form lays out in 1-3 columns, labels as wide as the longest title,
  Hidden attributes left out (tags keep model order), read-only fields without a bezel; the List
  has no column for a Hidden attribute.
- `Binding Generator.incl`: no code for Hidden fields; read-only fields are shown, not read back.
- The Studio: a *Form layout* popup in the entity view (`Windows.incl`, `DesignFormColumnsChosen`),
  saved under `"@entity"` in `Design.json` (`DesignSave` / `DesignLoad`).
- An assigned key (typed by the user, e.g. a customer code) stays editable: a new record needs it.

## 2026-11-24 — First generated app runs: navigation, fields, list

The author's Northwind app built and ran (Address page). Three cosmetic faults, fixed:
- **Navigation buttons at the bottom, on top of each other** (`App Shell.incl`). The flipped
  navigation document was shorter than its scroll view, so it sat at the bottom; and FB's
  buttons keep a flexible top margin, so each time the document grew for a new button the
  earlier ones moved down onto it. Now the document is at least the scroll view's height and
  grows with it, and buttons and the highlight have a fixed top margin (`NSViewMaxYMargin` in a
  flipped view).
- **Every text field a 90-point text area** (`Type Mapping.incl`): SQLite declares every string
  `TEXT`, which mapped to a text area. `TEXT` is now a one-line field (280 wide); CLOB / MEDIUMTEXT /
  LONGTEXT stay text areas, and the designer can still choose Text area per attribute.
- **The list's first row under its header** (generated `<Entity> Binding.incl`): the list view is
  resized when the page is laid out and kept its old scroll position; `<Entity>RecordsToList` now
  scrolls to the first row after reloading.
- Answered: the pages are XIBs (`<Entity>Form.xib`, `<Entity>List.xib`, loaded with `nibview`);
  the frame around them (navigation, header, footer) is built in code by `App Shell.incl`.

## 2026-11-24 — Generated apps always get the Studio's own runtime

- The generated app crashed again in `DataExecute` ("index 0 beyond bounds for empty array"):
  the fix (23ced18) was in the repository, but not in the app. *Update Runtime and Templates*
  copied from the **remembered** folder (`Studio Library.json`), which after the bisect pointed at
  an older clone; Generate App copied only when the workspace had no runtime at all.
- Now (`Studio Library.incl`): when the Studio runs from the repository it was built in,
  `StudioLibraryReady` copies `src/Runtime` and `src/Templates` from there on every Generate App
  (and at launch); *Update Runtime and Templates* also tries that repository first. The
  remembered folder and the folder panel are only for a Studio that is not inside a repository.
- Learned: a cache of our own code must never be preferred over the source the Studio was built
  from; during development the two drift as soon as the author switches clones.

## 2026-11-24 — Delete Project

- *Model > Delete Project…* (`ProjectDelete`, Project Actions.incl): the open project, or the one
  selected in Recent Projects, after a confirmation, to the Trash (`FileManagerTrashItemAtURL`);
  its Recent Projects entries removed; the Studio back to an empty Welcome page.

---

## 2026-11-24 — The first generated app builds and runs: an unsigned loop bound

- The author generated an app (from Test_Xib_View's contacts database), opened it in FB, built it:
  it compiled. At launch it stopped in `DataExecute` (`index 0 beyond bounds for empty array`):
  `for i = 0 to fn ArrayCount( params ) - 1` with no parameters - `ArrayCount` is unsigned, so
  `0 - 1` wraps and the loop runs. Eight such loops (runtime, Studio, logic engine) now cast to
  `long`; `fblint` reports the uncast form; `FB Coding Rules.md` records it.

---

## 2026-11-24 — The Studio's folder takes the product's name

- The Studio builds and launches again (the author's screenshot: the first-launch prompt for the
  runtime and templates). The author: the location is `~/Library/Application Support/Imagery
  LogicBank Studio for FutureBasic`. `APP_SUPPORT_FOLDER_NAME` changed; on first launch an existing
  `Api_Logic_Client` folder is moved over, and the paths in `Recent Projects.json` and each
  `Project.json` are rewritten (plain and JSON-escaped). Generated apps take the new path on their
  next Generate App.
- FB: `Redefined variable … projectFolderURL` — a local named like a global (FB forbids it).
  Renamed; `fblint` now reports a local that redeclares a global of the same project.
- The Studio builds and launches; the open panel was read as asking for a place in `~/Library`
  (hidden). It asked for the repository. Now the Studio finds the repository itself from its own
  app's location (FB builds it in `src/Generator`) and copies without asking; the panel remains a
  fallback, with clearer words. The Application Support folders are created as needed.
- Welcome view: the logo and the heading drifted apart in a wide window (both floated with
  flexible margins). The logo is anchored left; the heading and subtitle start beside it and stretch.

---

## 2026-11-24 — The crash is gone; FutureBasic 7.0.38's own errors fixed

- With the folder resources off the build list (the Xcode project last), FutureBasic translates the
  Studio again: no crash. Its errors: `width` used as a variable (an FB keyword); the newer type
  names `URLRef`, `StringRef`, `DataRef`, `DictionaryRef`, `ArrayRef` unknown in FB 7.0.38; a `…` in
  a string literal.
- Fixed: `colWidth` in XIB Generator; every FB source (Studio, runtime, templates, generated code,
  the FB logic test, Test_Xib_View) back to the CF names; the alert's `Locate...`. `fblint` now
  reports the newer names and `width`. Learned: FutureBasic_Documentation's headers are newer than
  the author's FB — a name the linter accepts can still be unknown to the translator.

---

## 2026-11-24 — Runtime and templates in the workspace, not the Studio's bundle

- The headers change (below) did not stop the crash. What every crashing version shares: the
  project listed two real folders outside the project as resources (`../Runtime`, `../Templates`,
  added 16 Nov), something FB's project model (pseudo-folder groups, file items) does not have.
- The author: they live in the workspace, not the bundle. `Studio Library.incl`: `workspace/Runtime`
  and `workspace/Templates`, copied from the repository folder (chosen once, remembered in
  `Studio Library.json`) the first time they are needed; *Model > Update Runtime and Templates*.
  Generation and the ERD read from there. The Studio's project lists neither folder.
- Still listed: `Api_Logic_Client.xcodeproj` (the author's, a folder too) — the next suspect if FB
  still crashes.
- It still crashed; `Api_Logic_Client.xcodeproj` (listed since the first commit, used by nothing in
  the Studio) is taken off the build list, so the project lists only files, like a fresh FB project.

---

## 2026-11-24 — The FB crash (not the cause): FB headers listed as project items

- Bisecting in a fresh clone (the author's builds): every commit crashed, the 16 Nov one included;
  so not a code change — the clone lacks something. The Studio's `data.fbproj` listed FB's own
  headers (`Tlbx XML.incl`, `NSLog.incl`) as project items; FB looks for them beside the project,
  finds nothing, and its translator scans a null text (the crash report's instruction bytes: a byte
  read at 0 followed by character comparisons). FB's examples include them from source instead.
- Fixed: the Studio's Headers group is empty and `My Globals.glbl` includes both headers; generated
  apps and the FB logic test get an `App Headers.incl` that includes `NSLog.incl`. `fblint` reports
  any project item that is not beside the project. `FB Coding Rules.md` rule 9.
- The earlier SDK and tools changes stay (they match a fresh FB project and the no-Python rule).

---

## 2026-11-24 — FutureBasic crashed building the Studio: the SDK in the build settings

- The author's build of the Studio crashed FutureBasic 7.0.38 itself (a null read after a path,
  `NSPathStore2`). A fresh project from the FB editor (`src/CleanApp`, added by the author) builds;
  comparing the two: our `Settings2.plist` asked for `BaseSDK` 13.1 (and Intel, macOS 10.13, a
  precompiled header, an old `-m64 -DDECARBONATE` option); the clean one has 26.2, Apple Silicon,
  macOS 15.0. The 13.1 SDK is no longer in current Xcode — the likely cause, and why the same
  project built on 2026-11-16.
- Fixed in the Studio's project, the generated apps' template (`src/Templates/Project/`, also used
  by the FB logic test) and Test_Xib_View (*TXV* `6fa70e2`); our `-lsqlite3` options kept.
- `.gitignore`: every project's `build_temp_*/` and `*.app/`.
- Learned: keep project settings like a fresh FB project (`FB Coding Rules.md` rule 8).
- The SDK fix did not stop the crash (same place in FutureBasic). Next: the `tools` folder
  resource (new since the last good build: `.py`, `.sh`, a local `__pycache__`). The author: no
  Python in anything FB builds. Rules Bridge.incl no longer runs `python3`; Import / Export say
  "coming" and Generate App writes an empty `Studio Rules.incl` until the FB port. Commits
  `d6df05e` (tools by name) and the follow-up removing them.

---

## 2026-11-24 — Editions: the Lite data interface; Enterprise on the roadmap

- Two editions (author): **Lite**, free and open source, SQLite in the app; **Enterprise**, paid,
  three-tier over API Logic Server (open source, the same in both). Lite ships first; Enterprise is
  roadmap (`design/Editions and Licensing.md`). Commits `b9c6565` and the docs follow-up.
- Runtime: `App Data Lite.incl`, the app's data interface (`AppDataList`, `AppDataSave`,
  `AppDataRemove`, `AppDataLogin`, `AppDataKeyValues`), answering through one handler so an
  asynchronous server can sit behind the same calls. `App Shell.incl`: footer status line and page
  actions (New, Save, Delete, Refresh), Records menu numbers, `ShellDoAppEvent`, `ShellShowLogin`.
- Generator: `Edition.incl` (Lite-only hook the paid build replaces); `App Pages.incl` now drives
  the actions through App Data (saves through the rules; a refused save shows the rule's message);
  templates no longer call the old ALS runtime, which is no longer copied into apps; an ALS-sourced
  project is refused for Generate App with the way to a Lite app.
- `tools/check_app_pages.py` (test only): plays `AppPagesSource` for two entities and lints the
  output with the runtime and templates; in `run_tests.sh`.
- Licensing: decided offline and Studio-only; the check itself is open. Found in the License
  Server: keys use C++ `std::hash` (not the same on a Mac) and a published salt, so the FB Studio
  cannot verify them as they are. Options written up: portable checksum, signed licence file,
  online activation.
- `docs/LINKEDIN_POST.md`: the post, kept with the one-pager.

---

## 2026-11-24 — One-pager

- `docs/DOC_ONE_PAGER.md`: what the Studio is, for the FB community — how it works, what a
  generated app has, rules declared once (with what one save does), what stays yours, needs and
  status. Also published as a designed page (claude.ai artifact) with the same text.
- The big picture added (data model → Studio → FutureBasic project → Mac app, and the loop back
  to the database through the rules); the page widened to fill the screen and made responsive.
- `docs/DOC_ONE_PAGER.html` (the page, standalone) and `docs/DOC_ONE_PAGER.pdf` (two Letter pages,
  printed from it with headless Chromium) for sharing.

---

## 2026-11-24 — Model diagram: an interactive ERD with the rules on it

- *Model → Show Model Diagram* (⇧⌘D): `ERD Generator.incl` (FB) fills
  `Templates/ERD/Model ERD.html` with the model as the generator holds it and the project's
  `Rules.json`, writes `<project>/Model ERD.html` and opens it.
- The page: crow's-foot ERD with PK / FK markers, optional relationships dashed, self
  relationships looped; rule symbols (ƒ Σ # ⇣ ! ✓ ⚡ ⊘), faded when switched off; drag, open /
  close, select (relationships highlighted, side panel with rules, parents, children,
  attributes), find, zoom and pan, Arrange, five themes, Export SVG; state kept per project.
- `tools/check_erd_page.py` (test only) fills the page the same way and drives it in headless
  Chromium; added to `run_tests.sh`.
- Decision (author): the Studio's tools are FutureBasic, not Python. A first Python generator for
  the diagram was dropped before commit; `rules_bridge.py` is now a backlog item to port.
- Northwind has no foreign key from Product to Supplier, so Supplier stands alone in the diagram —
  the diagram shows the database as it is.

---

## 2026-11-24 — App shell: a common look for generated apps; branding in the Studio

- `src/Runtime/App Shell.incl`: the frame of every generated (SQLite) app, built in code from
  FB's per-control functions — a dark blue navigation bar of white, bold, icon buttons; a header
  with the logo, app name, tag-line, theme menu (System / Light / Dark) and Log In; a footer with
  the copyright; pages in a content view. `ShellDoDialog` handles navigation and the theme menu.
- Templates: `Theme.incl` (yours: `ApplyTheme`, the colours); `EventHandlers.incl` rewritten with
  developer notes, routing `ShellDoDialog` → `AppPagesDoDialog` → `DoLogin` → `ALSDoDialog`.
- Generator: `App Pages.incl` (a page per entity: `nibview` List and Form into `_shellContent`,
  `ShellAddNavItem` with an SF Symbol picked from the entity's name, `AppPageShown` fills the List
  with `DataFetch`, a row fills the Form); `Windows.incl` for SQLite projects builds the shell;
  `README.md` in `FBapp/` tours the project; the project file gains Pages, `Theme.incl`, `AppLogo.png`.
- Studio: Project Settings has a logo well (paste / drag → `<project>/Branding/logo.png`), a
  tag-line (≤ 80) and a copyright, saved in `Project.json`. An Edit menu (`editmenu`) so Paste
  works; Generate XIBs moved from ⌘X to ⇧⌘X.
- `fblint`: a template may declare fns the generator writes beside it (`// generated: Name`).
- Learned: generated code is read by FB developers who never saw the generator — each file now
  says what it is, whether it is regenerated, and where your own code goes.

---

## 2026-11-24 — User guide: FutureBasic's nib keywords

- New §9 "Screens: FutureBasic's nib keywords": `nibwindow`, `nibview` (with `identifier`,
  `origin`, `superviewTag`), `nibtoolbar`, `nibmenu`, `nibpopover`, each linked to FutureBasic's
  reference page; the generated `Windows.incl` and the generator's own calls as examples; what
  to know (tags, names, embedding with `superviewTag`, bottom-left origins, load once).
  Later sections renumbered.

---
