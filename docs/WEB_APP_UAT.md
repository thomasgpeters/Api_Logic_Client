# Web App UAT Guide

User acceptance testing: the web app App Builder generates, Lite and Professional

<!--
  The source of docs/WEB_APP_UAT.pdf: python3 tools/make_test_guide.py --source docs/WEB_APP_UAT.md docs/WEB_APP_UAT.pdf
  Same format as docs/TEST_SCENARIOS.md ("## Area", "### ID Title", "Purpose:", "Before:", steps "action -> expected"),
  plus "Screen: images/web/NN-name.png | caption" lines: the screenshot the step should look like (a placeholder until
  a real one is saved over it; tools/make_screenshot_placeholders.py). The how-to is docs/WEB_APP_GUIDE.md.
  The full developer scenarios are S-45 to S-47 in docs/TEST_SCENARIOS.md; keep both true.
-->

## About this guide

This guide is for people trying the web app for the first time: each scenario is something a user does, with what you should see. Work through them in order; the later ones build on the earlier ones. Mark each step Pass or Fail, and write down anything unexpected, with a screenshot.

The Web App User's Guide (docs/WEB_APP_GUIDE.md) explains every screen; the pictures there are what each step should look like.

You need: a Mac with macOS 15 or later, FutureBasic 7, App Builder for FutureBasic, and the Northwind sample (a SQLite database for Lite; an API Logic Server project for Professional, with a Professional licence). Any browser.

Results: Pass (every step as expected), Fail (a step was not; note the step and what you saw), Blocked (could not be run; say why).

## 1. Lite: generate, start, stop

### W-01 Generate the Lite web app
Purpose: App Builder writes a web app you can build and run.
Before: App Builder open on a Lite project from the Northwind SQLite database.
Screen: images/web/02-generate-progress.png | The progress sheet, every step ticked
1. Choose Generate > Generate Lite Web App (shift-command-G). -> A sheet ticks each step and says it is done; its controls sit inside the sheet.
2. Click Done, then Project > Show in Finder. -> The project folder holds WebApp Lite, with Northwind.fbeproj, Start.command and Stop.command in it.
3. Double-click Start.command before building. -> Terminal says the web app is not built yet, and how to build it.

### W-02 Build and start it
Purpose: Start runs the app and opens the browser; nothing else to install.
Before: W-01.
Screen: images/web/05-start-terminal.png | Terminal: Start.command starting the app
Screen: images/web/06-server-window.png | The app's window: Serving http://127.0.0.1:8090/
1. Open WebApp Lite/Northwind.fbeproj in FutureBasic and build it (Command-B). Quit the app if FutureBasic runs it. -> The build succeeds with no errors.
2. Double-click Start.command. -> Terminal says "Starting ..." and "Opening http://127.0.0.1:8090/"; the browser opens on the app.
3. Look at the app's window. -> "Serving http://127.0.0.1:8090/ - and nginx on 127.0.0.1:9010"; the requests answered go up as you use the site.
4. Double-click Start.command again. -> "The web app is already running."; the browser opens; no second app starts.
5. Generate Lite Web App again, build again (Command-B), quit the app if FutureBasic runs it, double-click Start.command. -> "Stopping ..." then "Starting ..."; the browser shows the new build. Generate again without building, Start. -> "Note: the app was built before the last Generate Web App - build it again ...".

### W-03 Find your way around
Purpose: The pages, the theme and the search work as the guide says.
Before: W-02, the app open in the browser.
Screen: images/web/07-lite-page.png | The Lite web app: page buttons, search, List, Form
Screen: images/web/08-themes.png | The Dark theme
1. Look at the page. -> The whole width of the window. A header at the top: the logo (Imagery's, or the project's), the app's title and tag-line on the left, the Theme on the right. Down the left, in deep blue, a button per table; beside them the first table's page: a search field, the List, the Form. A black footer at the bottom: the project's copyright and "© <year> Imagery Business Systems, LLC.", centred.
2. Click another table's button. -> Its page: its List and Form.
3. Choose each theme: Light, Dark, Colourful, Base, As the system. -> The page follows each at once; the text stays readable.
4. Type part of a name in the search field and press Return. -> Only the rows that match; the first is chosen and fills the Form.
5. Look at a List with a foreign key (Orders: its customer). -> The customer's name, not a number.
6. Scroll down a long List. -> The header stays at the top and the footer at the bottom.
7. Make the window narrower, then as narrow as a phone. -> The page follows: the navigation narrows, the Form's columns drop to two then one, a wide List scrolls inside its card, never the page sideways; as a phone, the page buttons move above the page.
8. Choose Dark. -> The navigation and footer a darker blue; the logo white. Choose Light again. -> The footer black.

### W-04 Lists a page at a time
Purpose: Long Lists page; Max rows sets how many rows a page holds.
Before: W-02, the Orders page.
Screen: images/web/09-pager.png | The pager under a List
1. Look under the List. -> "Rows 1-50 of 830" (the count of your orders); First and Previous dimmed.
2. Click Next, then Last. -> "Rows 51-100 of ...", then the last rows; Next and Last dimmed.
3. Type 20 in Max rows and press Return. -> 20 rows a page.
4. Empty Max rows and press Return. -> Every row on one page ("830 rows").
5. Type abc in Max rows and press Return. -> The number before it stays.

### W-05 Add, change and delete a record
Purpose: The Form saves through the business rules.
Before: W-02, the Customers page.
Screen: images/web/10-rule-message.png | A rule's message under the Form
Screen: images/web/11-delete-sure.png | Delete asking: Delete - Sure?
1. Click a row, change a field (the phone), Save. -> "Saved."; the List shows the change.
2. New, fill the fields, Save. -> "Added."; the new row is in the List.
3. Make a change a rule refuses (a rule your project has, e.g. a credit limit below the balance), Save. -> The rule's message under the Form; nothing saved (choose another row and back: the old value).
4. Choose the customer you added, Delete. -> The button reads "Delete - Sure?" and the band asks you to click again.
5. Click another row instead. -> Nothing deleted.
6. Choose it again, Delete, Delete. -> "Deleted."; the row is gone.

### W-06 Stop it
Purpose: Stop quits what Start started.
Before: W-02.
Screen: images/web/17-stop-terminal.png | Terminal: Stopped.
1. Double-click Stop.command. -> Terminal says "Stopping ..." and "Stopped."; the app's window has gone.
2. Reload the browser page. -> The site no longer answers.
3. Double-click Start.command. -> The app starts again, the data as you left it.

### W-06b The menu bar item
Purpose: the app's icon in the menu bar runs it as LogicBank Studio's does: Open, Stop / Start, the control window, Start at Login, About, Quit.
Before: W-02.
1. Look at the menu bar, top right. -> The ib icon. Click it. -> The menu: "Northwind is running (web 8090, nginx 9010)" (grey), Open Northwind, Stop Northwind, Show Control Window, Start at Login, About Northwind, Quit Northwind.
2. Close the app's window, then choose Show Control Window. -> The window comes back, in front; the site kept answering while it was closed.
3. Choose Open Northwind. -> The browser opens on http://127.0.0.1:8090/.
4. Choose Stop Northwind. -> The first line says "Northwind is stopped", the item reads Start Northwind, Open is greyed; the window says Stopped and its button reads Start. Reload the browser. -> The site does not answer.
5. Choose Start Northwind. -> "is running" again; reload the browser. -> The page, as you left it (signed in still, Professional).
6. Choose Start at Login. -> Ticked (or macOS asks you to allow it: Open System Settings, allow it under Login Items). Log out and in. -> The app is running, its icon in the menu bar. Choose Start at Login again. -> Not ticked; it no longer opens at login.
7. Choose About Northwind. -> The About window, in front.
8. Choose Quit Northwind. -> The icon and the window go; the site no longer answers.

## 2. Professional: sign in, designed pages, one Save

### W-07 Generate and start the Professional web app
Purpose: Start starts the API Logic Server too; Lite and Professional stay apart.
Before: A Professional licence; App Builder open on the Northwind project from its API Logic Server project folder, with the pages designed (Order Entry: Orders, Customers, Order Details, Products; Order Details ticked Editable); the server not running.
Screen: images/web/03-webapp-folder.png | The project folder: WebApp Lite and WebApp Professional side by side
1. Generate > Generate Professional Web App. -> WebApp Professional is written beside WebApp Lite; WebApp Lite is untouched.
2. Build WebApp Professional/Northwind.fbeproj in FutureBasic, then double-click its Start.command. -> Terminal says "Starting the API Logic Server in ..." and, once it answers, starts the app and opens the browser on http://127.0.0.1:8090/.

### W-08 Sign in
Purpose: Each visitor signs in with the API Logic Server's users (when its security is on; otherwise skip to W-09).
Before: W-07, security on.
Screen: images/web/12-sign-in.png | The Sign In card
1. Look at the page. -> The header (logo, title, Theme) and footer, and the Sign In card with the logo at its top (the sign-in logo of Project Settings, else the app's logo, else Imagery's); no pages.
2. Sign in with a wrong password. -> "The user name or password is not right."
3. Sign in with the right one. -> The pages; in the header on the right, your initial in a circle, your user name and Sign Out.
4. Click Sign Out. -> "Signed out." and the Sign In card; the name and Sign Out leave the header.
5. Sign in again, then open the site in a private window. -> The Sign In card again: each visitor signs in for themselves.

### W-09 A designed page
Purpose: The page you designed, its parts following each other.
Before: W-07 (signed in, if security is on).
Screen: images/web/13-pro-page.png | Order Entry: the order, its customer, its lines
1. Open the Order Entry page. -> The parts in the order you designed, each in a card with its header and footer; your label and paragraph where you put them.
2. Look at the order's card. -> The record navigator: First, Previous, "1 of N", Next, Last.
3. Click Next. -> The next order; its customer and lines change with it.
4. Click a line. -> Its product shows in the part that follows the lines.
5. Look at the order's Employee. -> The person with their title beside the name: "Fuller - Vice President, Sales" (the select's items too); a customer or product shows its name alone.

### W-10 Edit the lines and save the page
Purpose: An editable grid; the page's one Save in one transaction, through the server's rules.
Before: W-09, an order with lines.
Screen: images/web/14-grid-edit.png | A line changed and a new row, not saved yet
Screen: images/web/15-saved.png | Saved (3 changes, one transaction)
1. Type a new quantity in a line and press Return. -> "Changed - not saved yet: Save saves the page."
2. Type the first letters of a product over a line's product. -> One match: its name; several: asks you to type more; none: "No Products matches ...".
3. Look at the lines' card. -> Its title with a receipt icon on the left, Add Row and Delete Row on the right of the title row, above the grid; the page's title has an icon too.
4. Add Row; fill a product and a quantity. -> A new line, not saved yet.
5. Choose another line, Delete Row. -> It is gone from the grid, not saved yet.
6. Click another page's button. -> The browser asks before leaving; stay.
7. Save. -> "Saved (3 changes, one transaction)."; the lines read again; the order's total changed (the server's rule).

### W-11 A rule refuses the page
Purpose: Nothing is written when a rule refuses; your edits stay.
Before: W-10.
Screen: images/web/16-refused.png | The changes were not saved, with the rule's message
1. Change a quantity so a rule refuses it (the customer's credit limit, e.g. 100000), Save. -> "The changes were not saved." and the rule's message.
2. Look at the grid. -> Your edits are still there.
3. Reload the page. -> The order as it was before: nothing was written.

### W-12 Open a page from a line, and Back
Purpose: A page opened from another (Opened from) is reached through its link, not the navigation; Back returns to where you were.
Before: W-09, a designed page whose lines link to a Product page opened from it (MyNW: Invoice, its lines, Product).
1. Look down the left. -> A button for Invoice; none for Product.
2. Click the small button beside a line's product. -> The Product page, on that line's product; a Back button at the top; Invoice still marked on the left.
3. Click Back. -> The Invoice page as you left it: the same invoice, the same line chosen.
4. Look at the lines' card. -> No Open Product button on the card: the small button in each line does it.
5. Open a line's product again, then click Invoice on the left. -> The Invoice page; no Back.

### W-14 A Map part (Professional)
Purpose: Records with a location on a map, the record chosen shown by the parts that follow (author, 2026-12-11: "web app, add the map with Leaflet and OpenStreetMap"; a Map and a Supplier Detail "linked 1 to 1").
Before: W-07 on an API Logic Server over `samples/Northwind/NW_with_geolocation.sqlite`; in App Builder a page Suppliers with Supplier shown as Map (suggested), then Add Entity: Supplier shown as Detail, following the Map (same); Generate Web App, build, start. The Mac on the Internet.
Screen: images/web/17-map.png | A Map part: the suppliers as pins, the Supplier Detail under it
1. Click Suppliers on the left. -> A map with a pin per supplier, all in view, no List under it; "OpenStreetMap contributors" at the map's bottom right; under the map the Supplier Detail shows one supplier, its pin larger, in another colour.
2. Point at a pin. -> Its company name and, under it, the next field.
3. Click another pin. -> The Detail shows that supplier; the pin is larger, in another colour; the map stays where it is on screen.
4. In App Builder add a third part, Product shown as List (any entity with many rows), following none; Generate Web App, build, start, click Suppliers. -> The List scrolls in its own box, its header in view, the map staying on screen while it scrolls.
5. Theme Dark. -> The pins in the dark theme's colours; the map keeps its place.
6. Turn the Wi-Fi off, reload. -> The pins and the Detail still work; the map's tiles are grey.

### W-13 Stop the Professional app
Purpose: Stop quits the app and the server Start started.
Before: W-07.
1. Double-click Stop.command in WebApp Professional. -> "Stopped."; the app quits and the API Logic Server stops.
2. Start the API Logic Server yourself, then Start.command, then Stop.command. -> The app quits; your server keeps running.
