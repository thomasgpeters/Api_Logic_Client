# Test Scenario Guide

App Builder for FutureBasic, its generated apps, and the free FutureBasic modules

<!--
  The source of docs/TEST_SCENARIOS.pdf: python3 tools/make_test_guide.py
  Format: "## Area" groups scenarios; "### ID Title" starts one; "Purpose:", "Before:" lines; then numbered steps,
  each "action -> expected". Keep it true when a feature changes (CLAUDE.md, Workflow).
-->

## About this guide

This guide walks a tester through every feature, one scenario at a time. Each scenario says what it checks, what to have ready, and then lists steps: what to do, and what you should see. Mark each step Pass or Fail, and write down anything unexpected.

Test on a Mac with macOS 15 or later and FutureBasic 7. Where a scenario says "light and dark", switch the Mac's appearance (System Settings, Appearance) and look again.

When something fails, keep what the Mac shows: the Build Log for build errors, the crash report for a crash, and a screenshot for anything that looks wrong. Note the scenario and step number with it.

Results: Pass (every step as expected), Fail (a step was not), Blocked (could not be run, say why).

## S. Start here: this week's features, one test at a time

Run these first, in order. They start from a plain update and end with a sample app where the business rules, the tiles and the lookups can be seen; each test case is short and says exactly what to look for. The expected numbers were checked on the reference rules engine (tools/logic_reference.py), which the FB rules follow function for function. The detailed scenarios (A to I) follow for each area.

A plain generated app shows no business rules: an app's rules are its Rules.incl, which starts empty. S-10 puts the Telecom sample's 39 rules in. The tiles are behind a switch (S-19), and the Welcome page's tiles (S-03) arrive only when the branch with them is merged to main.

### S-01 Bring the Mac up to date
Purpose: The Mac has the latest merged work, and the project files FB rewrites are put back.
Before: The latest pull request merged on GitHub (the Welcome page's tiles were still on the branch on 2026-11-29: S-03 to S-06 need it merged).
1. Quit FutureBasic (Command-Q). In Terminal, in the repository's folder: tools/update.sh -> "update: up to date with main (...)" with the latest commit, then how many files the Studio's project lists; no "too few" warning.
2. Run git log --oneline -3 -> The top commit is the one named in the last hand-over.

### S-02 Build the Studio
Purpose: Studio for FB builds from a clean checkout.
1. Double-click src/AppBuilder/Studio for FB.fbeproj in Finder (not FB's recent list), build and run. -> The Build Log ends without errors; the Welcome page opens.
2. If the build fails. -> Keep the whole Build Log; stop here and send it (later tests depend on this build).

### S-03 The Welcome page opens with tiles
Purpose: Projects as tiles by default, three across.
Before: S-02; two or three projects already made (any SQLite databases; the samples' databases will do: samples/Customs/customs.sqlite, samples/FlightPlanner/flightplanner.sqlite).
1. Look at the Welcome page. -> The projects as tiles inside the rounded card, three across; each tile's icon, name, description, date and author inside it. Light mode: the window light grey, the card one step darker, the tiles white with black text.
2. Look at one tile. -> An icon for the target (a desktop), the project's name large and bold beside it, a short description, a calendar with the created date, a person with your name.
3. Switch the Mac to dark mode. -> The window black, the card one step lighter (a cool grey), the tiles black again, their text white (the date and author a little softer). The project icons in colour (a desktop blue, a server green, a phone orange), the calendar red, the person indigo.
4. Click the List / Tiles switch beside the search field, choosing List. -> The list; choose Tiles again -> the tiles.
5. Click a tile away from its name. -> The tile gets a ring (picked); the project does not open.
6. Click a tile's name (pointing at it shows "Open <name>"). -> The project opens, as a double-click on the tile does.
7. Back on the Welcome page, Control-click (or right-click, or click with two fingers) a tile that is not picked. -> That tile gets the ring at once, and a menu: Open, Show in Finder, Remove from Recent Projects, Delete Project...
8. Choose Show in Finder. -> Finder shows that project's folder (not the one picked before).
9. Right-click another tile, Remove from Recent Projects. -> Its tile goes; the project's folder stays in the workspace. Right-click the empty card between tiles. -> No menu.

### S-04 A tile's description, edited in place
Purpose: The pencil changes a project's description.
1. Click the pencil beside a tile's description, type "Testing the tiles", press Return. -> The tile shows the new text, and nothing else happens (Return does not press Create Project).
1a. Press Return again, with no description being edited. -> Create Project, as before.
2. Open that project, Project Settings. -> The tag-line is "Testing the tiles".

### S-05 Search the projects
Purpose: A long list found by typing.
1. Type part of one project's name in Search projects. -> Only the projects that match, in the tiles (and in the list, when switched).
2. Type "zzz". -> "No project matches ...".
3. Clear the field with its x. -> Every project again.

### S-06 The Default project view
Purpose: Settings chooses how the Welcome page opens.
1. App Builder menu, Settings... (Command-,). -> A small Settings window: Default project view, Tiles chosen.
2. Choose List, close the window, quit and start App Builder. -> The Welcome page opens with the list.
3. Set it back to Tiles. -> The Welcome page shows tiles at once.

### S-06a The workspace in Settings
Purpose: Settings shows the workspace, opens it, and moves it.
1. App Builder menu, Settings... (Command-,). -> Workspace: the path ending in "App Builder for FutureBasic/workspace"; Default is dimmed.
2. Show in Finder. -> A Finder window with the workspace folder selected.
3. Choose..., make a new folder (for example "FB Projects" in Documents), Choose. -> The path is that folder; Default is enabled.
4. Create a project from samples/Telecom/telecom.sqlite. -> Help, Show Workspace in Finder shows the new folder, with the project in it (and Runtime and Templates after Generate App).
5. Recent Projects: open a project made before the change. -> It opens from where it was.
6. Settings, Default. -> The path is the Application Support workspace again; Default is dimmed.

### S-07 The Telecom project
Purpose: A project from a sample database with rules.
1. Create Project, Choose..., pick samples/Telecom/telecom.sqlite in the repository. -> The page lists 12 tables (Zone, Country, PartnerNetwork, ..., TravelPlanCountry) and fills in the name.
2. Create. -> The entity list fills in; the crumb trail reads Projects > the project's name.

### S-08 Value lists for the status codes
Purpose: Codes stored, words shown (Q stored, "Quoted" shown).
1. Select TravelPlan, then its Status attribute. Control: Dropdown; Values: Q = Quoted, P = Bought, X = Cancelled. -> The row shows the Dropdown and the three values.
2. Phone, Status: Dropdown, Values: A = Active, S = Suspended. Account, Status: the same. -> Saved (the list keeps them when you select another attribute and come back).

### S-09 Generate App
Purpose: The progress sheet and the app's icon.
1. Generate menu, Generate App. -> A sheet lists nine steps, ticked in turn as the bar fills; at the end "Generated" and Done.
2. Generate menu, Show Generated App in Finder. -> FBapp Lite/ holds the .fbeproj, the XIBs, Rules.incl, Studio Rules.incl, AppIcon.icns and the runtime files.

### S-10 Put the sample's rules into the app
Purpose: The Telecom rules in the generated app (the step a plain app does not have).
1. In Finder, copy samples/Telecom/Rules.incl from the repository over FBapp Lite/Rules.incl (Replace). -> FBapp Lite/Rules.incl now begins with the Telecom sample's header (travel plans, credit limit).
2. Open FBapp Lite/<name>.fbeproj in FutureBasic and build. -> It builds; the app opens on its first page, with the ib icon in the Dock.
3. Generate App again in the Studio, then look at FBapp Lite/Rules.incl. -> Still the Telecom rules: Generate App never overwrites Rules.incl.

### S-11 A rule: buying a trip charges the account
Purpose: Sums and a formula follow a change.
Before: S-10. The Silva Family's account is NS-100109: credit limit 900, travel charges 0, balance 120.
1. Account page, select NS-100109. -> Travel Charges 0, Balance 120, Credit Limit 900.
2. TravelPlan page, select "Silva family in Portugal and Brazil" (Status Quoted, Price 365). Set Status to Bought, Save. -> "Saved."
3. Account page, NS-100109 again (Refresh if needed). -> Travel Charges 365, Balance 485.

### S-12 A rule refuses: over the credit limit
Purpose: A save that breaks a rule is refused, and nothing changes.
Before: S-10. Kenji Watanabe's account is NS-100110: credit limit 600, balance 75.
1. Account NS-100110: set Credit Limit to 500, Save. -> Saved (75 is within 500).
2. TravelPlan "Australia and New Zealand" (Quoted, 470): set Status to Bought, Save. -> Refused: "Account NS-100110: the balance 545 would exceed the credit limit 500" (the numbers may show decimals).
3. Look at the trip and the account. -> The trip is still Quoted (after Refresh); the account's balance is still 75.

### S-13 A rule: cancelling a trip takes it off the bill
Purpose: A sum with a condition (only bought trips count).
Before: Maria Delgado's account NS-100101: travel charges 165, balance 240.
1. TravelPlan "Italy in June" (Bought, 165): set Status to Cancelled, Save. -> Saved.
2. Account NS-100101. -> Travel Charges 0, Balance 75.

### S-14 A rule refuses: a suspended phone
Purpose: A constraint that reads the parent.
Before: Phone 614-555-0105 is Suspended (the Okafor family's fourth line).
1. TravelPlan page, New: Phone 614-555-0105, Name "Test", Start 2027-05-01, End 2027-05-03, Status Bought, Save. -> Refused: "Phone 5 is not active: the travel plan cannot be bought".
2. Set Status to Quoted, Save. -> Saved (a quote is allowed; only buying is refused).

### S-15 A rule refuses: a plan with no free line
Purpose: A count checked against the plan's lines.
Before: Maria Delgado's plan allows 1 phone, and has 1.
1. Phone page, New: Plan = Maria Delgado's plan (account NS-100101), Number 512-555-0199, Status Active, Save. -> Refused: "The plan allows 1 phone(s); it would have 2".

### S-16 A rule refuses: dates in the wrong order
Purpose: A constraint on one record.
1. TravelPlan "Tokyo conference" (2027-03-02 to 2027-03-08): set End Date to 2027-03-01, Save. -> Refused: "The trip ends (2027-03-01) before it starts (2027-03-02)".

### S-17 Rules keep derived values: days and amounts
Purpose: A formula and a sum follow a child's change.
Before: Tokyo conference's country is JP, 2027-03-02 to 2027-03-08: 7 days at 20, Amount 140; the trip's Price 140.
1. TravelPlanCountry page, the JP row of Tokyo conference: set Leave Date to 2027-03-06, Save. -> Saved; Days 5, Amount 100.
2. TravelPlan "Tokyo conference". -> Price 100.
3. To start again with the sample's own data: Delete Project (B-07) and do S-07 to S-10 again. -> The numbers are back as in the Before lines.

### S-18 The lookup and its info button
Purpose: A foreign key as a Dropdown, and the parent's details.
1. Account page, select NS-100109. -> The Customer field is a Dropdown showing "The Silva Family".
2. Click the info button beside it. -> A popover with the customer's fields (Name, Type, Email, City, State).
3. Click New. -> The Dropdown is empty and the info button dimmed.

### S-19 Records as tiles in the app
Purpose: The tiles view beside the grid.
1. Customer page: click the tiles symbol at the right of the List card's title. -> Rounded tiles, the customer's name as a subheading, other fields smaller; three or four across.
2. Click Next in the footer twice. -> The ring moves to the third tile; the Form shows it; "Customer 3 of 12".
3. Click a tile. -> The Form shows that customer.
4. Click the list symbol. -> The grid, the same customer selected.

### S-20 The record navigator, toolbar and search
Purpose: The footer and the toolbar work together.
1. Customer page. -> "Customer 1 of 12" in the footer; First and Previous dimmed.
2. Toolbar Search, type "Family". -> Two customers (The Okafor Family, The Silva Family); "2 of 12 match" under the title.
3. Search by: Type, choose B. -> The three businesses.
4. Show All. -> All twelve.

### S-21 Auto-complete for a parent record
Purpose: A foreign key found by typing.
1. In the Studio: Account, CustomerId, Control: Auto-complete (Show: Name). Generate App, build, run. -> The app builds.
2. Account page, New, type "Pr" in Customer. -> A list offers Priya Raman.
3. Choose it. -> The field shows Priya Raman; the info button is on.

### S-22 The theme menu and the splitter
Purpose: The frame's look, and the List / Form split.
1. Theme menu at the right of the toolbar: Dark, then Light. -> The whole app follows; quit and reopen: the last choice is kept.
2. Drag the gap between the List and the Form up and down; go to another page and back. -> Each page keeps its own split, also after quitting.

### S-23 The model diagram
Purpose: The ERD in the browser, with the rules.
1. Model menu, Show Model Diagram. -> The browser shows every Telecom entity and the relationships.
2. Click Account. -> The side panel lists its relationships and attributes.

### S-24 The Rules page (needs an Anthropic API key)
Purpose: A sentence becomes a rule (E-02 to E-05 in detail).
Before: The Telecom project; an API key from console.anthropic.com (each translation costs a few cents).
1. Project menu, Customize, Business Rules (Command-4); AI Key..., paste the key. -> The status shows the key's last four characters.
2. Type: A TravelPlan's Price is the sum of its TravelPlanCountry Amount. Translate. -> Within two minutes, a sheet with a sum rule on TravelPlan.Price; Approve: it is in the list.
3. Generate App. -> FBapp Lite/Studio Rules.incl has the rule; the app builds.

### S-25 Lite and the Licence page
Purpose: Nothing Professional shows without a licence (A-02, A-03 in detail).
1. With no licence: open the Project, Model and Generate menus. -> No API Logic Server, Pages or Import / Export Rules items.
2. Help, Upgrade to Professional... -> The Licence page: the Lite edition, what Professional adds, Enter Licence...
3. Enter a test Professional licence (python3 tools/licence_reference.py --issue professional tester@example.com "Test User"). -> Professional; Project > Customize > Pages and the API Logic Server items appear.

### S-26 The Pages view (Professional)
Purpose: Pages built on a canvas: the pages listed on the left, the same pages as cards on the canvas, kept in step.
Before: S-25 step 3; the Telecom project open, with no Pages.json in it (delete the file if an earlier run made one).
1. Project menu, Customize, Pages (Command-3). -> A card titled Pages: Add Page..., Add Entity... (greyed) and Show All (greyed) at the top right; the Pages list on the left; a white canvas beside it ("No pages yet ..."); the line under them says how to start. The entity list on the far left is hidden and the canvas is wider; the crumb trail ends in Pages.
2. Right-click an empty place on the canvas. -> Add Page..., Add Navigation to New Page..., Add Entity..., Change Entity..., Remove Entity, Page Details..., Remove Page..., Show All Pages, Start from the Model's Pages; only Add Page... and Start from the Model's Pages enabled.
3. Add Page.... (the button) -> A sheet in four sections, each heading with a line under it: Entity (Page title, Primary entity, Opened from - its last choice "None: a start page ..."), Display (Shown as with Navigation, Editable), Card (Header, Footer, Tags from), Attributes (All and None beside the heading, the list). Choose Account: the title follows it. Detail; uncheck two attributes (the key's box is checked and greyed); Add Page. -> A white card with a thin border at the top left of the canvas, "Account" at its top right, "Start page: search, filter, navigation", one row with "Account" in bold, then "Detail with navigation · drives the page"; Account in the Pages list, picked in both. Cancel instead: no page is made.
4. Add Entity... (the button). Choose Plan. -> Association, right under Entity, offers the relationship from Account, chosen; Shown as is proposed from it (List for Account's plans) and changes when another association or entity is chosen; choose Tiles yourself (Editable greys and unchecks) - choosing another association now leaves Tiles; Add Entity. -> A second row on the card: Plan, "Tiles · association with Account  1 : n".
5. Double-click the Plan row. -> The sheet headed "Plan on Account", its choices shown; change it to List and Save. -> The row says List. Double-click the card's head. -> Page Details: the title, Opened from, and the page's two entities listed; rename it Accounts and Save. -> The card and the Pages list both say Accounts. Rename it to a title another page has: the sheet says so in red and stays open.
6. Right-click the Accounts card, Add Navigation to New Page.... -> The sheet for a new page, Opened from set to Accounts, an entity related to Accounts proposed. Choose Plan, Detail; Add Page. -> A second card, "Opened from Accounts"; a connector with an arrow from Accounts to it, its badge the association's name and cardinality.
7. Add a third page with Add Page... (a start page, an entity not related to Account): its card goes under the first two, in the left column (the next column when the column is full). Drag it to the right: it follows the mouse and lines up on the dots when let go. Click the Accounts card. -> Only Accounts and the page it opens are on the canvas; under them "2 of 3 pages ... Show All". Click the third page's name in the Pages list. -> Only that page. Show All. -> All three; the button greys.
8. Right-click a page in the Pages list. -> Page Details..., Delete Page.... Double-click a page in the list. -> Its Page Details. The list's titles cannot be edited in place.
9. Drag the second card to the right and down. -> The card follows the mouse and the connector with it, meeting the cards at their nearest edges; let go: the card's corner lines up on the canvas's grid of very light dots, 20 points apart ("x" and "y" in Pages.json are multiples of 20). Drag a card past the canvas's right edge: the canvas scrolls. Arrange the three cards; close the project and open it again, Pages: every card is where you left it. Delete a page: no other card moves.
10. Drag from the small circle at the foot of the Accounts card onto the third page. -> "... cannot open ...: their entities are not related in the model." in red under the canvas; nothing drawn. Drag from Accounts' circle onto the second card. -> Page Details, Opened from Accounts, its relationships offered; Save. -> Still one connector into the second card (a page is opened from one page only).
11. Page Details on the second card, Opened from "None: a start page"; Save. -> The connector is gone; the card says "Start page: search, filter, navigation".
12. Right-click the Plan row on Accounts. -> Remove Entity enabled; on the Account row (the primary entity) it is not. Remove Entity. -> The row is gone. Right-click a card, Remove Page.... -> Asked first; Remove. -> The card and its name in the list are gone, with the connectors to it.
13. Switch the Mac to dark mode. -> The canvas and the cards turn black, their text and borders follow.
14. Right-click an empty place, Start from the Model's Pages. -> Asked first (pages exist); Replace. -> A page per entity (List with detail), three cards across, in the list too.
15. Generate App (Command-G). -> No alert about the pages. FBapp Professional/ holds "<page> - <Entity> Form.xib" and "... List.xib" for each part; Model Tags.incl has a block per part; the project builds in FutureBasic (the app shows the pages designed: S-34). The unchecked attributes of step 3 are hidden in the Account part's Form XIB, every field still at its tag.
16. Give two pages titles that differ only in punctuation ("Plans" and "Plans!") with the same entity, then Generate App. -> An alert: the pages are left out, naming the two parts; the app is generated.

### S-27 Right-click menus
Purpose: The context menus and a Project menu that follows the page.
1. Right-click an entity in the Objects list. -> Show Model Diagram, Generate XIB (B-08 has the rest).
2. Right-click a project on the Welcome page that is not open. -> Open, Show in Finder, Remove from Recent Projects, Delete Project...

### S-28 The web app and the phone
Purpose: The Web Toolkit's Orders example (H-04, H-07, H-08 in detail).
1. Run H-04 (the Orders example in a browser). -> The page works: orders, items, totals by the rules.
2. Run H-07 in Safari on the Mac, Develop > Enter Responsive Design Mode, an iPhone's size. -> Tables become cards; the On the phone card: Where am I? gives a location. (On a real iPhone, location and the camera need the page over HTTPS: from the Mac's plain address Safari refuses them.)

### S-29 Lite and Professional projects
Purpose: The open project's edition decides the menus, the views and what Generate makes (author, 2026-12-05: a seamless transition).
Before: S-25 step 3 (a test Professional licence); a Lite project (from a SQLite database) and a Professional one (from an API Logic Server project).
1. Open the Project menu. -> New Project... (Command-N) at the top, no Create submenu; one submenu, Customize (Pages Command-3, Business Rules Command-4); no Generate item in it (Generate is its own menu). The Model menu has no Open SQLite Database... or Open API Logic Server Metadata....
2. New Project... -> The page is headed New Project, "From a SQLite database (Lite): ..."; its button From an API Logic Server Project... opens the page headed New Project, "From an API Logic Server project (Professional): ...".
3. Open the Lite project; open the Project, Model and Generate menus. -> No Pages, no Import / Export Rules; Generate's first item is Generate Lite App.
4. Open the Professional project. -> Pages and Import / Export Rules are back; the item is Generate Professional App (S-31 generates it).
5. Close the project. -> Pages and Import / Export Rules are shown, greyed; the item is Generate App.
6. Remove the licence (or run without one) and open the Professional project. -> Lite's menus only; the item is Generate App (one edition without the licence).

### S-30 A Professional app's server
Purpose: The generated Professional app's Settings name its API Logic Server.
Before: S-31 steps 1-3 (a Professional app generated, built and running); a second server, or the same one under another address (http://127.0.0.1:5656 for http://localhost:5656).
1. The app's menu, Settings... (Command-,). -> API Logic Server: the address the app was generated for; Use and Default (Default greyed).
2. Type ftp://example and Use. -> An alert: that is not a server address; nothing changes.
3. Type another running server's address and Use. -> The page shows that server's records; Default is enabled. Quit and reopen: the same server.
4. Default. -> The generated address again; Default greyed.
5. A Lite app's Settings... -> The database folder, as before (no server).

### S-31 A Professional app: everything through the server
Purpose: A Professional app lists, adds, changes and deletes through API Logic Server, with every Lite screen (P2, P3, P4).
Before: A test Professional licence; the Northwind ALS project running (ApiLogicServer run, http://localhost:5656, security off); a Professional project from it (New Project, From an API Logic Server Project..., API Server http://localhost:5656).
1. Generate Professional App. -> The progress sheet ends Done. FBapp Professional/ has App Data Professional.incl, ALS Client.incl, App Settings Server.incl; no Data SQLite.incl, Logic *.incl, Rules.incl or Studio Rules.incl. The .main calls AppDataServerUse( @"http://localhost:5656", NO ).
2. Clear the API Server field, Project Settings saved, Generate Professional App. -> An alert: the project names no server; nothing generated. Put the address back.
3. Build the app in FutureBasic and run it. -> The Build Log has no errors; the window as a Lite app's: navigation, the Customer page lists the server's customers (all of them, more than one page's worth for Order).
4. Choose a Customer, change its City, Save. -> "Saved."; the list shows the new City; the ALS Admin app (http://localhost:5656) shows it too.
5. New, fill in a Customer with a new Id, Save. -> It is in the list and on the server.
6. Change the same Customer in the Admin app, then change it in the app without Refresh and Save. -> "The record was not saved.": row altered by another user. Refresh, change, Save: saved.
7. Delete the new Customer. -> Gone from the list and the server.
8. An Order: change its Quantity on a detail so a rule refuses it (beyond the credit limit). -> The rule's message from the server, as the alert's text.
9. Stop the server; Refresh. -> The status line says the server could not be reached; start it again; Refresh lists again.
10. The page's lookups (an Order's Customer Dropdown), search, tiles, the record popover. -> As in a Lite app.

### S-32 A Professional app signs in (security on)
Purpose: A secured ALS project's app signs in with the server's login, sends the token, and asks again when it expires; the sign-in window is branded; a remembered password is in the Keychain (P6).
Before: A test Professional licence; the Northwind ALS project with security on (SECURITY_ENABLED=true in its .env, a user in its app_user table), running at http://localhost:5656; a second copy of the project with security off.
1. New Project, From an API Logic Server Project..., the secured project's folder. -> The summary says "Security on: the app will sign in"; from the other copy, "Security off". Create the secured one.
2. Project Settings: the Sign-in logo well is shown (it is hidden for a Lite project). Leave it empty; a copyright "© 2026 Example Co". Done. Generate Professional App. -> FBapp Lite/ has App Sign In.incl, SignInLogo.png, SignInLogoDark.png; the .main calls AppDataServerUse( @"http://localhost:5656", YES ) and then fn AppDataSignIn( APP_COPYRIGHT ).
3. Build and run. -> The Sign In window opens before any list: the Imagery logo at the top, "Sign in to http://localhost:5656", User name, Password, "Remember the password (in the Keychain)" off, Cancel / Sign In, "© 2026 Example Co" small at the bottom. Switch the Mac to dark mode: the white Imagery logo.
4. Cancel. -> The window closes; the pages say "Sign in first (Log In)."; no request reached the server (its log).
5. Log In; a wrong password; Sign In. -> "Sign-in failed. Check the user name and password."
6. Log In; the right password, Remember ticked; Sign In. -> The pages list the server's records; saves and deletes work.
7. Quit and run again. -> The user name and password are filled in, Remember ticked; Return signs in. Keychain Access lists an item "Sign-in to http://localhost:5656"; the app's preferences (defaults read <bundle id>) hold the user name, not the password.
8. Run again, untick Remember, Sign In; quit and run. -> The password field is empty; the Keychain item is gone.
9. Let the token expire (or restart the server with a new JWT secret); Refresh. -> "Your session has expired. Sign in again (Log In)."; Log In signs in again and Refresh lists.
10. Stop the server; Log In, Sign In. -> "The server is not reachable (http://localhost:5656)." Start it again.
11. The app from the security-off copy: Log In, Sign In. -> "This server has no sign-in turned on (its security is off): the app works without signing in."; the app lists without signing in, and does not open the sign-in window at start.
12. Project Settings: paste your own logo into the Sign-in logo well; Done; Generate; build and run. -> The sign-in window shows your logo (in light and dark mode).

### S-33 Responsive window design: pages nested in their XIBs
Purpose: The Studio's pages follow the window as it is resized: each page's card, its white tiles and their controls are nested in the page's XIB (UI-2).
Before: A project open (Northwind).
1. Projects (the Welcome page); resize the window, narrow and wide, short and tall. -> The card follows; the List / Tiles switch and the search field stay at the right of the card's title row; typing in the search filters the list and the tiles; a search that finds nothing shows "No project matches ..." centred over the list; the x clears it.
2. Open the project; select an entity. -> Entity Details is a raised card: the summary, a white tile with the Control, Form and Icon popups and the icon's preview, the attribute table under it. Resize the window: the tile and the table widen with it, the popups stay at the left.
3. Select an attribute whose control is Auto-complete. -> The Auto-complete row appears under the tile (Show, After 1 letter, Up to 8 results); the table gives it room. Select another attribute. -> The row hides; the table takes the room back.
4. Change the Form popup to 2 columns, the Icon popup to another symbol; select another entity and back. -> Both kept.
5. Project Settings. -> A raised card with an About tile (the text, its count) and a Branding tile (the icon well, Tag-line, Copyright, Sign-in logo on the right for a Professional project, the symbol row at the bottom); Done at the bottom right. Resize: the tiles widen, the Sign-in logo stays at the tile's right, Done at the corner.
6. Choose a symbol; type a tag-line over 80 characters; paste a picture into the icon well. -> The preview shows the symbol; the tag-line stops at 80 (a beep); the picture shows; Done saves (Project.json).
7. New Project from a running server (the Running Server tab, then the form). -> Its fields sit on a white tile headed "API Logic Server".
8. On every page above and on both New Project pages (from a SQLite database, from an API Logic Server project), widen and narrow the window, make it taller and shorter. -> The grey card and its white tile fill the window, wide and tall (the drop area grows with it); buttons stay at the bottom right (From an API Logic Server Project…, Connect to a Running Server… included); text fields and the search field widen and narrow with the window; the logo stays at the top left.
9. Switch the Mac to dark mode and visit every page above, the Licence page, the Rules page and the Pages page. -> The window black; each page's card one step lighter, a cool grey; on it, the tiles that hold fields (New Project's Project Name and Database, the API Logic Server tile, Entity Details' popups, Project Settings' About and Branding), every table and the project tiles are black with white text - no lighter grey inside the card. Back to light mode: the tiles and tables white on the grey card.

### S-34 A Professional app shows the pages designed
Purpose: The generated app's navigation bar lists only the pages designed (author, 2026-12-06: "they only need to see the Pages in the left hand navigation, not like the lite edition"); each page stacks its parts, those that follow the driver filled from its record (PD-1, phase 4).
Before: S-31's Professional project (Northwind on API Logic Server); in its Pages view one page, Order Entry: Order (Detail, with navigation), then Add Entity... Order Detail (List, follows Order: the order's lines) and Add Entity... Customer (Detail, follows Order: the order's customer).
1. Generate Professional App; build and run the app. -> The Build Log has no errors. The navigation bar has one item, Order Entry (no Category, Customer, ... items); the app's model is whole (Model.json lists every entity). FBapp Professional/'s project lists only the parts' XIBs ("Order Entry - Order Form.xib", ...): no <Entity>Form.xib or <Entity>List.xib, and none left in FBapp Professional/ from an earlier Generate App.
2. Look at the page. -> Three cards, top to bottom: the Order's Details, the Order Detail List filling the space between, the Customer's Details at the bottom. The footer: "Order Entry 1 of 830" (the orders the server has).
3. Click Next in the footer. -> The next order in its card; the List shows that order's lines only; the Customer card shows that order's customer.
4. Click a line in the Order Detail List. -> The line is chosen; nothing else changes (no part follows the lines).
5. Resize the window: taller, shorter, wider. -> The cards span the width; the Order card stays at the top, the Customer card at the bottom, the List takes the height gained or lost.
6. Change the order's Freight, Save. -> "Saved."; the order keeps its lines and customer. Search (the toolbar) for an order: the navigator moves over the orders found; the parts follow each.
7. Add a page Customers (Customer, List with detail) in the Pages view; Generate App, build, run. -> Two items, Order Entry and Customers, in the Pages list's order; Customers shows its List above its Form with the divider and the Grid / Tiles switch, as a Lite page does.
8. Delete Pages.json in the project (or open a Professional project with no pages) and Generate App. -> A page per entity again, as in a Lite app (the entities' XIBs written and listed again).
9. In the app, App menu > Settings... (Command-,). -> The API Logic Server's address; type another server of the same model, Use: the page asks it for its records. Default: back to the server the app was generated for.

### S-35 A page's changes saved in one transaction (PD-5)
Purpose: Each part of a designed page is editable or read-only; the editable ones are saved with the page in one transaction (author, 2026-12-07: "Entities on a page will be set to read-only, or editable (in which case they will participate in the transaction for that page"). Design: docs/features/PAGE_EDITS_FEATURE.md.
Before: S-34's Order Entry page. For Professional, App Builder's extension installed in the ALS project (src/Professional/als-extensions/install.sh) and the server restarted.
1. In the Pages view, Page Details... on the Order part. -> "Editable: its changes are saved with the page (one transaction)" is ticked (the driver's default). On the Order Detail part: not ticked; tick it, OK. On a Tiles part: the box is off and dimmed. -> The canvas shows each part's line with ", editable" or ", read-only".
2. Generate App, build, run; Order Entry. -> The Build Log has no errors. Under the Order Detail List, a + and - control. The Customer card's fields are shown, not editable (a read-only part).
3. Type a new Quantity over a line's cell, press Return. -> The page action bar (above the cards): "Changed: Save saves the page's changes together."; its Save and Cancel Changes come on. Cancel Changes. -> The old Quantity is back; type the new one again.
4. Click +. -> A new row, chosen; type its ProductId and Quantity. Choose another line, click -. -> "Row deleted: Save deletes it with the page's other changes."
5. Change the order's Freight too, then Save. -> "Saved."; the page shows again: the new line there, the deleted one gone, the changed quantity, the order's AmountTotal recomputed by the rules.
6. Make a change a rule refuses (a Quantity that takes the customer past the credit limit), Save. -> "The changes were not saved." with the rule's message; nothing in the database changed (Refresh: the page as before); before the Refresh the edits are still on screen.
7. New, fill in the order, + a line, Save. -> The order and its line saved together (the line takes the new order's Id).
8. Double-click a line's Id (a read-only column) with no changes pending. -> A window with that row's fields (the keys dimmed); change Quantity, Save: the row is saved on its own, the order's total follows. With a change pending, the double-click says "Save the page's changes first...".
9. Make Order read-only in the designer (untick its box), Generate, run. -> The Order card's fields are shown, not editable; New and Delete do nothing but say "This page's records are read-only."
10. Professional without the extension installed (remove api/api_discovery/imagery_save_all.py, restart). -> Save still works, one request after another; a refusal says how many changes were saved before it and suggests installing the extension.
11. Lite: the same steps 2-7 on a Lite project with the page designed. -> One SQLite transaction: a refused Save leaves the database as it was.

### S-36 The same entity twice: an Invoice header and footer
Purpose: Two layouts of one record are read once and saved in one operation (author, 2026-12-08: "they should be considered one entity, but separate UI layouts").
Before: A Professional project; a page Invoice whose driver is Order (Detail: OrderDate, CustomerId, ...).
1. Add Entity... Order again as a Detail, with Freight, ShipVia, ShipName only. -> It follows the Order "the same record"; the key need not be among its attributes; the check is clean.
2. Generate App, build, run; Invoice. -> The footer shows the same order as the header, moving with the navigator. The server's log: one list request for Order, none for the footer.
3. Change the header's OrderDate and the footer's Freight, Save. -> One update of the order with both fields (server log: one request, or one operation in save-all); no "changed by another user" refusal. Refresh: both changes kept.
4. Change only the footer's Freight, Save. -> The order is saved (the footer's change alone is enough).
5. New, fill in the header and the footer, Save. -> One new order with the fields of both layouts.
6. Make the Order part read-only in the designer, Generate, run. -> The footer is read-only too.

### S-38 Delete takes the related rows with it
Purpose: A page's Delete warns, then deletes the record and the child rows the page shows, in one transaction (author, 2026-12-08).
Before: S-34's Order Entry page (an Order, its Customer, its Order Details).
1. Choose an order with 3 lines; Delete. -> A warning: "Delete this record and its 3 related rows?", with Delete and Cancel.
2. Cancel. -> Nothing deleted; the order and its lines still shown.
3. Delete, then Delete in the warning. -> "Deleted."; the form starts over; the list shows the order now in its place. The customer is still there (Customers page).
4. With a rule that refuses the delete (or the server stopped), Delete, Delete. -> "The record was not deleted." with the reason; the order and its lines unchanged.
5. On a page with no child part (Customers), Delete. -> "Delete this record?"; Delete deletes that record alone, as before.

### S-39 A foreign key shows its parent's name, and takes a name
Purpose: A List's foreign key shows the parent's name; typed over in a grid or the Row Editor, a name finds the key (author, 2026-12-08).
Before: S-34's Order Entry page; Order Details editable.
1. Choose an order. -> The lines' Product column shows the products' names, not their numbers; the Customers page's List shows names for its foreign keys too.
2. In a line's Product cell type "hokkien", Return. -> The cell shows "Singaporean Hokkien Fried Mee"; Save; the line keeps that product after Refresh.
3. Type "a" over a Product cell. -> The status line lists the products that match, "type more of the name"; the cell shows the name it had.
4. Type "zzz". -> "No Products matches "zzz"."; nothing changes.
5. Type a product's number (e.g. 72). -> The cell shows Mozzarella di Giovanni.
6. Double-click a line (with nothing pending). -> The Row Editor's Product field shows the name; type "chai", Save -> the line's product is Chai.
7. On a page with Orders, look at an order's Employee (the Form's Dropdown or auto-complete, and an Orders List's Employee column). -> The person with their title: "Fuller - Vice President, Sales". Type "fuller" (or "Vice President") in an Employee cell of an edited grid. -> Fuller is chosen. A product's or customer's name shows no title.

### S-40 A List a page at a time, with Max rows
Purpose: Lists page their rows; Max rows sets how many (author, 2026-12-08).
Before: a generated app with a page of more than 50 records (Northwind Orders: 830).
1. Open Orders. -> Under the List: "Rows 1-50 of 830", Max rows 50, Next and Last on, First and Previous dimmed.
2. Next; Last; Previous; First. -> "Rows 51-100 of 830"; "Rows 801-830 of 830"; "Rows 751-800 of 830"; "Rows 1-50 of 830".
3. Type 20 in Max rows, Return. -> "Rows 1-20 of 830"; quit and reopen the app: still 20.
4. Empty Max rows, Return. -> "830 rows": every row, the pager dimmed.
5. Max rows 50; the record navigator's Last (page foot). -> The List turns to its last page, the last order selected.
6. Search for a customer with 12 orders. -> "12 rows".
7. On Order Entry, an order's lines grid with more lines than Max rows: page it, type over a cell on page 2, Save. -> The right line is saved.

### S-41 Long text wraps in a List
Purpose: A text column's long text wraps and its row grows (author, 2026-12-08).
1. Open a page whose List has a long text column (Customers' Address, or Categories' Description). -> Long values wrap onto two or more lines, the row taller; short rows stay one line; numbers and dates are not wrapped.
2. Widen the column. -> The text re-wraps, the rows get shorter.

### S-42 Sections of the same record apart on a page
Purpose: Two Details of the same entity need not be next to each other (author, 2026-12-08).
1. In Pages, a page: Orders (Detail), Order Details (List), Customers (Detail), Orders (Detail) again. -> The last Orders follows the first by "the same record" (Page Details), not a relationship.
2. Generate App; on the page change a field in each Orders section, Save. -> One save of the order, with both fields.

### S-43 A section's header and footer
Purpose: A part has a header (its card's title) and a footer (a caption at its foot) (author, 2026-12-08).
Before: S-34's Order Entry page (Orders, Order Details).
1. Pages; double-click Order Details' row on the card. -> Page Details shows Header (placeholder "Order Details List") and Footer.
2. Header "The lines", Footer "Prices are per unit", OK. -> The card's line says header "The lines", footer.
3. Type 81 characters in Header, OK. -> Refused: the header is longer than 80 characters.
4. Generate App, build, run Order Entry. -> The lines' card is titled "The lines"; "Prices are per unit" under the grid, inside the card; drag the divider: the caption moves with the card.
5. Clear the Header. -> The card's title is the default again.

### S-44 Labels and paragraphs on a page
Purpose: Static text on a page, apart from the sections (author, 2026-12-08).
Before: S-43's page.
1. Pick the page; Add Text…. -> Style Label, Position "Top of the page", Text.
2. Label "Order Entry" at the top, OK; Add Text… again, Paragraph, Position "After Order Details", two lines (Option-Return), OK. -> The card lists "T Label · Order Entry" first and "T Paragraph · …" last.
3. Double-click the label's row. -> Edit Text with its values; change it, OK -> changed. Right-click -> Remove Text removes it; add it back.
4. Remove the Order Details part. -> The paragraph is now "After Orders" (the foot of the page).
5. Generate App, build, run. -> The label above the order, bold in the title's colour; the paragraph at the foot, wrapped to the window's width, both lines; the parts share the rest of the height.

### S-45 Generate a Lite web app
Purpose: The same project as a web app, Lite (author, 2026-12-08: "a simple web application with the same capabilities as ... a desktop").
Before: A Lite project from a SQLite database (Northwind). No nginx needed.
1. Generate > Generate Lite Web App (shift-command-G). -> The progress sheet ticks every step and says Generated; Done sits inside the sheet, 24 points from its right edge, as the bar does. <project>/WebApp Lite/ holds Northwind.fbeproj, Pages.incl, Web Pages.json, Model.json, nginx.conf, Start.command, Stop.command.
2. Double-click Start.command before building. -> Terminal says "The web app is not built yet: open Northwind.fbeproj in FutureBasic, build it (Command-B), then run Start again."
3. Open WebApp Lite/Northwind.fbeproj in FutureBasic and build it (Command-B); quit the app if FB runs it. Double-click Start.command. -> Terminal says "Starting ..." and "Opening http://127.0.0.1:8090/"; the browser shows the app's title, a button per table, the theme menu, the first table's page: search, the List, the Form. The app's window says "Serving http://127.0.0.1:8090/ - and nginx on 127.0.0.1:9010".
4. Click a row. -> Its fields in the Form. Change one, Save. -> "Saved."; the List shows the change.
5. Save a change a rule refuses (e.g. a negative quantity, if the rules say so). -> The rule's message in red; nothing saved.
6. New, fill the fields, Save. -> "Added."; the row in the List. Delete, then Delete again ("Delete - Sure?"). -> "Deleted."
7. Type in the search field. -> Only the rows with that text. Change the theme to Dark. -> The page follows.
8. Double-click Start.command again. -> "The web app is already running."; only the browser opens. Build again in FutureBasic (Command-B) and Start. -> "Stopping ..." and "Starting ...": the new build runs.
9. Double-click Stop.command. -> "Stopping ...", "Stopped."; the app has quit; http://127.0.0.1:8090/ no longer answers.
10. (A server, optional) Start the app, then in Terminal, in WebApp Lite/: nginx -c "$PWD/nginx.conf" -p "$PWD" ; open http://127.0.0.1:8088/. -> The same pages through nginx. Stop.command stops nginx too.

### S-46 Generate a Professional web app
Purpose: The pages designed, on the web, with the data through the API Logic Server.
Before: A Professional project with S-43 / S-44's page (Orders, Customers, Order Details, Products; a header, a footer, a label, a paragraph), opened from its ALS project folder (Open ALS Project, Folder or File); the server not running.
1. Generate > Generate Professional Web App; build WebApp Professional/<project>.fbeproj; double-click Start.command. -> Terminal says "Starting the API Logic Server in ..." (its log: ALS Server.log), then starts the app and opens http://127.0.0.1:8090/. With security on: a Sign In card first. Sign in with a wrong password -> "The user name or password is not right."; with the right one -> the pages.
2. The Order Entry page. -> The label at the top; the order's card titled by its header; the record navigator "1 of N"; the customer, the lines and the first line's product under it; the footer under the lines; the paragraph at the foot.
3. Next. -> The next order, its customer and lines. Click a line. -> Its product.
4. In the lines, New, fill a product and quantity, Save. -> "Added."; the line has the order's key; the order's total (a rule on the server) changes when the page is read again.
5. Stop the server's token (wait for it to end, or restart ALS with a new key) and click Next. -> The Sign In card again.
6. A second browser changes the same order first; Save in the first. -> The server's message ("row altered by another user"); nothing overwritten.
7. Double-click Stop.command. -> The app quits and the API Logic Server Start started stops. (A server you started yourself is left running.)
8. With the Professional licence, switch the project to Lite and Generate Lite Web App, then Generate App. -> WebApp Lite/ and FBapp Lite/ are written; WebApp Professional/ and FBapp Professional/ are untouched.
9. The frame. -> The page fills the window; a header that stays at the top (the project's logo, else Imagery's; title, tag-line; on the right the Theme, your initial and name, Sign Out); the pages down the left in deep blue; a footer that stays at the bottom with the project's copyright and Imagery's. The Sign In card shows the sign-in logo. Sign Out -> the Sign In card. Narrow the window to a phone's width -> the Form's columns drop to one, the page buttons move above the page, nothing scrolls sideways.

### S-47 The web app: Lists a page at a time; edited grids and the page's one Save
Purpose: Paging and editable grids on the web, as on the desktop (author, 2026-12-08: "go ahead with the web app paging and editable grids"; "for Lite, all transactions go through FB and fire rules. For Professional all transactions go through ALS and fire rules").
Before: S-45's Lite web app; S-46's Professional web app with the Order Entry page's lines ticked Editable in the page designer (generate the web app again).
1. Lite, the Orders page. -> Under the List: "Rows 1-50 of 830", First and Previous dimmed, Next and Last, Max rows 50.
2. Next, then Last. -> "Rows 51-100 of 830", then "Rows 801-830 of 830"; Next and Last dimmed.
3. Max rows: 20, Return. -> 20 rows a page. Empty, Return. -> "830 rows", every row on one page. Type abc, Return. -> The number before it stays.
4. Search for a customer's name. -> The rows found, paged; the first chosen.
5. Professional, the Order Entry page, an order with lines. -> The lines' cells are fields (Quantity, Discount, the product by name); OrderID and what a rule computes are not.
6. Change a quantity, Return. -> "Changed - not saved yet"; the grid is marked changed. Type a product's first letters over the Product cell. -> One match: its name; several: "... matches ...: type more of the name."; none: "No Products matches ...".
7. Add Row, fill the product and quantity; choose another line, Delete Row. -> The new row; the deleted one gone. Leaving the page now asks first.
8. Save. -> "Saved (3 changes, one transaction)."; the lines read again; the order's total (a rule on the server) changed.
9. Change a quantity so a rule refuses it (past the customer's credit limit), Save. -> "The changes were not saved." with the rule's message; nothing written (refresh to see), the edits still on the page.
10. New order (New), Add Row in the lines, fill it, Save. -> The order and its line saved together; the line has the new order's key.
11. Lite with a designed page is not possible (Lite has a page per table): its grids are the List with the Form, as in step 1.

### S-48 Open a page from a row, and Back
Purpose: A page opened from another is reached from its row, not the navigation bar (author, 2026-12-10: "It does not have a link available to make the navigation"; "yes, build the Open Product link and Back").
Before: A Professional project with the pages Invoice (Orders, then Order Details), Place Order, and Product opened from Invoice's Order Details by ProductID.
1. Generate App, build, run. -> The navigation bar lists Invoice and Place Order, not Product. No "Control ... does not exist" alert.
2. Invoice: the Order Details card. -> An "Open Product" button with an arrow at the card's top right.
3. Click it with no line chosen. -> "Choose a row first: Product opens on it."
4. Choose a line, click Open Product. -> The Product page, on that line's product; a "‹ Invoice" button at the left of the toolbar row, New and Delete moved right of it; no navigation item highlighted.
5. Click ‹ Invoice. -> The Invoice page on the same order, the same line chosen; the server's log shows no request (the page is shown from what was read); the Back button gone.
5a. On an Invoice line, click the small arrow right after the Product column (no line chosen first). -> That line is chosen and the Product page opens on its product, with ‹ Invoice; Back returns to that line.
6. Change a quantity on Invoice (not saved), click Open Product. -> "Save or cancel this page's changes first."
7. In the Studio, Page Details of Product: tick Also in the app's navigation bar (it is dimmed while Opened from is none), OK, Generate App, build, run. -> Product is in the navigation bar too; chosen there, it starts on the first product with no Back button.
8. Untick it again; Generate Web App, build and start it (WEB_APP_UAT W-12). -> The page buttons are down the left: Invoice and Place Order, not Product. A small arrow beside a line's product opens Product on it, with Back at the top; Back returns to the same invoice and line; with a quantity changed and not saved: "Save this page's changes first."

### S-49 A Map part, and a List with a Map below it
Purpose: Records with a location on Apple's map, linked both ways with a List or Tiles (author, 2026-12-11: "the MapView should be a first-class section and the App Builder should suggest Map-View when it finds geolocation data in that entity. Professional edition only"; "a list and a map below. Map has all the points, but highlights the selected item in the list"; "selecting an item on the map should also highlite the same item in the list, and scroll to it").
Before: First run `src/MacTests/MapKit Points Test.fb` (Run, click each pin) and paste its "MapTest:" lines. A Professional project on an API Logic Server over `samples/Northwind/NW_with_geolocation.sqlite` (copy it over the ALS project's `database/db.sqlite`, then `ApiLogicServer rebuild-from-database`, start the server), its model loaded again in the Studio.
1. Pages: Add Page..., entity Customer, open Shown as. -> The fifth item reads "Map (suggested: Latitude, Longitude)", and Map is chosen. Choose an entity with no location (Category). -> "Map (needs a Latitude and a Longitude)"; List or Detail is chosen.
2. Choose Map for Category, OK. -> "Map needs a Latitude and a Longitude in Category." in red; the sheet stays. Choose Customer again; title "Customers and Map"; Shown as List; OK.
3. Add Entity..., Customer, Association: the same record (Customers), Shown as Map, OK. -> The card lists the Map part (teal "Map"); the Editable box was dimmed.
4. Generate App, build, run; Customers and Map. -> The List on top; below it Apple's map with a pin per customer (about 90, across Europe and the Americas), all in view. No "Control ... does not exist" alert.
5. Click a row in the List. -> The same customer's pin is selected on the map (its bubble: the company and its city); if it was out of view, the map moves to it.
6. Next, Previous, Last in the navigator; switch the List to Tiles and click a tile. -> The selected pin follows each time.
7. Click a pin far from the selected one (choose a page of the List that does not hold it first: Max rows 10). -> The List turns to that customer's page, its row selected and scrolled into view; the navigator says its number; in Tiles, its tile is ringed and scrolled to.
8. Add Page "Customer Map", Customer shown as Map (the first part), then Orders (children) shown as List. Generate, run. -> No Grid / Tiles switch; clicking a pin shows that customer's orders below.
9. Lite: Customer in a Lite project. -> No Map (Lite has no page designer); the Lite app has no map.

### S-37 Two pages with the same top entity keep the record
Purpose: Going between pages whose first entity is the same keeps the record (author, 2026-12-08: "a page that shows Customer with orders, and the other Page shows same Customer with Service Requests").
Before: A Professional project with two pages whose driver is Customer (one with its Orders, one with another child list).
1. Generate App, build, run; the first page; move to the third customer. -> Its orders.
2. Click the second page in the navigation bar. -> The same (third) customer, with its other child records; the server's log: no customer list request, one for the child entity.
3. Back to the first page. -> Still the third customer.
4. Go to a page with another entity, then to a Customer page. -> It starts on the first customer (the last page's entity was not Customer).
5. On a Customer page, New, then go to the other Customer page. -> It starts on the first customer (nothing saved to keep).

## A. Studio for FB: first launch and licence

### A-01 Build and launch the Studio
Purpose: The Studio builds and opens on its Welcome page.
Before: The repository cloned on the Mac; FutureBasic 7 installed.
1. Open src/AppBuilder/Studio for FB.fbeproj in FutureBasic and build it. -> The Build Log ends without errors and the app starts.
2. Look at the Welcome page. -> At the top: the Imagery logo, "App Builder for FutureBasic", and the tag-line under it. There is no second heading above it.
3. Look below the heading. -> A rounded white card on the grey window (in dark mode a cool grey a step lighter than the window; the list on it black): "Recent Projects", the list in the same style as every other table in the Studio and the generated apps (plain rows, a super-light line between them, no stripes), then, outside the card and below it, Open Project... and Create Project at the right, with room around them. The column headings (Project, Model) are semibold, a little larger than the rows.
4. Switch the Mac between light and dark. -> The logo, the card and the text follow; the card still stands out from the window.
5. Resize the window, down to its smallest. -> The card and the list stretch; the buttons stay at the right.
6. Look at the black footer under the card. -> The copyright is centred in it, left to right and top to bottom, clear of the window's bottom edge.

### A-02 Lite: no licence, nothing Professional shown
Purpose: Lite works with no licence, and Professional appears only on the Licence page.
Before: No licence on this Mac (a fresh install, or the Keychain item "App Builder for FutureBasic" removed).
1. Open App Builder. -> It opens on Recent Projects; nothing asks for a licence.
2. Create a project from a SQLite database and choose Generate App. -> It generates; nothing asks for a licence.
3. Open the Project, Model and Generate menus. -> No API Logic Server item, no Pages, no Import / Export Rules, no "(Professional)" anywhere; Generate has only Generate App and Show Generated App in Finder.
4. Open New Project. -> No API Logic Server Project button.
5. Right-click an entity in the list. -> Only Show Model Diagram.
6. Help menu. -> App Builder Help, Show Workspace in Finder, then Upgrade to Professional...
7. Choose Upgrade to Professional... -> The Licence page: "You are using the Lite edition: free, with no licence needed", what Professional adds (its features listed as Professional), Upgrade to Professional... and Enter Licence...
8. Open the Project menu. -> New Project... only; no Create submenu, nothing about API Logic Server.

### A-03 Professional licence
Purpose: A Professional licence opens everything.
Before: A test Professional licence: python3 tools/licence_reference.py --issue professional tester@example.com "Test User"
1. Licence..., Enter Licence... -> A small dialog with a paste field (filled in when the clipboard holds a licence).
2. Paste the Professional licence, Enter. -> The page shows Professional edition, every feature included; no Upgrade button; no command shows "(Professional)" any more.
3. Quit and start the Studio again. -> The licence is still there (it is kept in the Keychain).
4. Click Renew... -> The browser opens the account page on the Imagery License Server.

## B. Studio for FB: projects

### B-01 Create a project from a SQLite database
Purpose: A new project from a database, and the project's heading.
Before: A SQLite database, for example Northwind.
1. Click Create Project. -> The New Project page opens, in the Welcome page's style: the Imagery logo, App Builder for FutureBasic and its line at the top; a card headed New Project, "From a SQLite database (Lite): ..." (the same size as the API Logic Server page's heading) and, in it, a white card the size and place of the API Logic Server page's tab card (in from the page card's sides as far as the Welcome page's project tiles are), holding Project Name, Database with Choose..., and room for the tables found; the labels start where the fields' white card does (left-aligned). From an API Logic Server Project... at the left and Cancel and Create at the right, below the card. A taller window leaves the form at the top.
2. Click Choose... and pick the database. -> The page lists what it found, for example "14 tables, 2 views: Category, Customer, ...", and fills in the Project Name.
3. Click Create. -> The entity list on the left fills in; the crumb trail reads Projects > the project's name.
4. Look at the heading. -> The project's icon (a building, until one is chosen) and the project's name.
5. Help menu, Show Workspace in Finder. -> The workspace folder holds "<name> Project" with Project.json and Database/ (a copy of the database).

### B-02 A project that already exists
Purpose: Creating a project with a name already used.
Before: B-01 done.
1. Create Project again with the same database and name, then Create. -> The Studio asks whether to open the existing project instead.

### B-03 Back to Projects and return
Purpose: The crumb trail and the heading follow the page.
Before: A project open.
1. Click Projects in the crumb trail. -> The Welcome page, with its own heading; the project's name is not shown.
2. Click the toolbar's Entities. -> The project's entity definitions, with its icon and name in the heading.
3. With the project open, click Projects (crumb trail or toolbar). -> The Projects page fills the whole width: the Objects list is hidden. Entities again: the list is back, the entity still selected.

### B-04 Open a project again
Purpose: Recent Projects and Open Project.
Before: A project created earlier; the Studio restarted.
1. On the Welcome page, double-click the project in Recent Projects. -> It opens, with its entities.
2. Close it (Project menu, Close Project), then Open Project... and choose its Project.json. -> It opens the same way.
3. Project menu, Clear Recent Projects. -> The list is empty.

### B-04a Projects as tiles, and the search
Purpose: The Welcome page shows the projects as a list or as tiles, and finds one by typing.
Before: Three or more projects (for example from the samples' databases).
1. Start App Builder for the first time (or with the Default project view never set). -> The projects as tiles, three across: an icon (a desktop, or a server for an API Logic Server project) with the name beside it, large and bold; the description; a calendar with the date and a person with your name.
1a. Click the pencil beside a description, type a new one, press Return. -> The tile shows it (Create Project is not pressed); Project Settings of that project shows it as the tag-line.
2. Click a tile, then the Project menu. -> The tile has a ring; Show "<name>" in Finder and Delete "<name>"... name it.
3. Double-click a tile, or click its name once. -> The project opens.
4. Back to Projects; type part of a name in Search projects. -> Only the matching projects, in the tiles and in the list. Type something no project has. -> "No project matches ...". Clear it with x. -> All of them again.
5. App Builder menu, Settings... (Command-,), Default project view: Tiles. Quit and start App Builder. -> The Welcome page opens with tiles. Set it back to List. -> The list.

### B-05 A project from an API Logic Server project (Professional)
Purpose: The model read from an ALS project, never run.
Before: A Professional licence; an ALS project folder, a public GitHub address of one, and (for step 5) an ALS project on another Git server (GitLab, Bitbucket) with Xcode's command line tools installed.
1. Project menu, New Project..., From an API Logic Server Project... -> The page opens, in the Welcome page's style: the logo heading, then a card headed New Project, "From an API Logic Server project (Professional): ..." (smaller than the product's name above it) with Project Name, three tabs under it on the grey (Folder or File, Git, Running Server; Folder or File chosen, standing out from the others), and a white card a little below the tabs; the white card is in from the page card's sides as far as the Welcome page's project tiles are. Inside the white card: only that tab's controls - a line saying what it asks for with Choose... at its right, a short light grey drop area, a download icon just above "Drop folder or file" in its middle, and room for the summary under it. Below the white card: API Server; Cancel and Create at the right, below the page's card. The gap above the white card and the gap below it are the same; the Project Name and API Server rows (label and field) start and end where the drop area does.
2. Click each tab. -> Only that tab's controls show. Git: two radio buttons, GitHub (chosen) and Another Git server, an address field and Read. Running Server: only Connect to a Running Server.... Folder or File again: as at first. The line under the tabs changes with each. Make the window wider and taller: the tabs stay centred, the white card, its drop area and the two rows grow in width together; the form keeps its height at the top of the page, and the icon stays just above its label in the middle.
3. Folder or File: drop the ALS project's folder on the drop area. Then drop its database/models.py instead, then use Choose... for each. -> Each time the page shows what the model holds and where it came from, and fills in the Project Name. The Choose... panel takes a folder or a model file.
4. Git, GitHub: type a public repository's address and Read (or Return). -> The same, from the repository.
5. Git, Another Git server: the line and the field's placeholder change (https://gitlab.com/owner/repo.git or git@server:owner/repo.git). Type the repository's address and Read. -> After a few seconds the same, with the address as where it came from. A wrong address: git's own message in the summary, Create dimmed.
6. Enter the API Server address (http://localhost:5656 by default) and Create. -> The project opens with the model's entities; ALS Model/ in the project folder holds a copy of the model.

### B-06 The running server form
Purpose: The form's layout.
1. On the New Project page from an API Logic Server, the Running Server tab, Connect to a Running Server... -> At the top: the logo, the product's name, "A project from a running API Logic Server". Below: a rounded card with the form.
2. Look at the fields and buttons. -> Project Name empty, Base URL http://localhost:5656, user name and password empty; Cancel, then Create, at the right; Create is dimmed until the project has a name.
3. Cancel. -> Back to where you were.
4. Before: an API Logic Server running, security on. Open the form again, type a new project name, the server's address (a trailing / is fine), its user name and password, and Create. -> Create dims while the Studio signs in and reads the model; the project opens with the server's entities in the list, the first one selected. In its folder: ALS Model/metadata.json and ALS Model/admin.yaml. On Northwind: Order's CustomerId and EmployeeId are lookups (Dropdowns showing the company name and the last name); Location's key is country and city; the model diagram (Model > Show Model Diagram) draws the relationships. Recent Projects lists it; open it again from there with the server stopped: the same entities.
5. Open the form again. -> Empty again (nothing from step 4 carried over).
6. A wrong password and Create. -> "The server refused the user name and password."; no project is made; Create is on again.
7. A server that is not running (or a wrong port) and Create. -> "Could not reach <address>." with the network's reason; no project is made.
8. A server with security off: the name and address only, Create. -> The project opens as in step 4.

### B-07 Delete a project
Purpose: A project goes to the Trash, and can come back.
Before: A project you can spare.
1. Select it in Recent Projects, Project menu, Delete Project..., confirm. -> The item reads Delete "<its name>"...; it leaves the list; its folder is in the Trash. The database you started from is untouched.

### B-08 Right-click menus and a Project menu that follows the page
Purpose: The commands act on what you are looking at, as in any Mac app.
Before: Two projects in Recent Projects; one of them open.
1. On the Welcome page, Control-click (or right-click) the project that is not open. -> A menu: Open, Show in Finder, Remove from Recent Projects, Delete Project...; the row is selected.
2. Choose Show in Finder. -> Finder shows that project's folder.
3. Open the Project menu. -> Show "<that name>" in Finder and Delete "<that name>"... name the selected project; Close "<open project>" names the open one; Recent Projects has a tick.
4. Right-click it again, Remove from Recent Projects. -> It leaves the list; its folder is still in the workspace.
5. Open the other project, right-click an entity in the Objects list, Generate XIB. -> That entity is selected and its XIB is generated.
6. Open the Project menu. -> Entity Definitions has the tick; Delete and Show in Finder name the open project.

## C. Studio for FB: entity definitions

### C-01 Change a title
Purpose: An adjustment is saved and kept.
Before: A project open.
1. Click an entity, double-click a Title cell, type a new title, Return. -> The row shows a tick under Adjusted.
2. Close the project and open it again. -> The new title is still there (Design.json).
3. Clear the cell and press Return. -> The recommendation comes back; the tick goes.

### C-02 A field's control
Purpose: The Control popup.
1. Select an attribute in the table, then choose Date picker in the Control popup. -> The Form Control cell says Date picker.
2. Choose the first item, "Recommended: ...". -> The control goes back to the generator's choice.

### C-03 A value list
Purpose: Radio buttons and Dropdowns from a value list.
1. In a text attribute's Values cell type "R = Retail, W = Wholesale, O = Online" and choose Radio buttons. -> The cell keeps the list.
2. After generating the app (F-01), open its page. -> Three radio buttons, Retail, Wholesale, Online; saving one stores R, W or O.

### C-04 Form layout and icon
Purpose: The Form's columns and the entity's icon.
1. Choose "Form: 2 columns" for an entity, then Generate XIBs. -> The entity's Form has its fields in two columns.
2. Choose an icon in the Icon popup. -> The preview beside it shows the symbol; the generated app's navigation button uses it.

### C-05 The attributes' order
Purpose: The Form, the List and the tiles follow the designer's order.
1. Drag an attribute's row to another place in the table. -> It stays where it was dropped.
2. Right-click another row, Move to Top. -> It is first.
3. Close the project and open it again. -> The order is kept (Design.json).
4. Generate App and open the entity's page. -> The Form's fields, the List's columns and the tiles' lines are in that order; a tile's title is the first attribute shown.
5. Right-click a row, Reset to the Model's Order. -> The database's order is back.

### C-06 Derived attributes are read-only
Purpose: A value a rule computes cannot be typed over, and is not sent on a save.
Before: Northwind with its rules (Rules page, or an ALS project with its logic), Order.AmountTotal and Order Detail.Amount derived.
1. Click Order. -> AmountTotal's Form Control is Read-only text.
2. Generate App, open an Order. -> AmountTotal shows but cannot be edited.
3. On a page with an editable Order Detail grid, click into Amount. -> The cell does not edit; Quantity does. The row editor (double-click) shows Amount read-only.
4. Change a Quantity, Save. -> The Order's AmountTotal and the row's Amount are the rules' values, not the old ones.

## D. Studio for FB: project settings

### D-01 About text, tag-line, copyright
Purpose: What the generated app shows beyond the model.
1. Project menu, Project Settings... and type an About text. -> A counter shows how many of the 250 characters are left; it stops at 250.
2. Type a tag-line and a copyright, then Done. -> Back on the entities; the settings are in Project.json.

### D-02 The app icon
Purpose: A picture or a symbol for the app, and for the project's heading.
1. In Project Settings, choose a symbol (without a picture). -> The preview shows it.
2. Click Done. -> The project's heading shows the chosen symbol beside its name.
3. Open Project Settings again and paste a picture into the icon well, then Done. -> The heading shows the picture.
4. Select the picture in the well, press Delete, then Done. -> The heading shows the symbol again.

## E. Studio for FB: the model diagram

### E-01 The diagram in the browser
Purpose: The entity-relationship diagram and its tools.
1. Model menu, Show Model Diagram. -> The browser opens Model ERD.html: every entity, its attributes and keys, and the relationships.
2. Drag an entity by its header; click its triangle. -> It moves; it opens and closes.
3. Click an entity. -> A side panel shows its relationships, rules and attributes; the others dim.
4. Scroll to zoom, drag the background, use Find, switch the theme, Export SVG. -> Each works; the SVG file is saved.

### E-02 The Rules page and the API key
Purpose: The Rules page opens, and the key is kept in the Keychain.
Before: A project made from samples/Telecom/telecom.sqlite; an Anthropic API key (console.anthropic.com).
1. Project menu, Customize, Business Rules (Command-4). -> The Rules page: a sentence field, Translate, an empty list of rules; the crumb trail ends in Rules; the menu item is ticked.
2. AI Key..., paste the key, OK. -> The status says the key ending in its last four characters is used. Keychain Access shows an item "App Builder for FutureBasic AI".
3. Type "Trav" in the sentence field. -> The model's names starting with it are offered (TravelPlan, TravelPlanCountry, ...).

### E-03 A sentence translated and approved
Purpose: A sentence becomes rules, checked, and is saved only when approved.
Before: E-02.
1. Enter: A TravelPlan's Price is the sum of its TravelPlanCountry Amount. Translate. -> The spinner turns; within two minutes a sheet shows the rule: a sum, TravelPlan.Price = sum of TravelPlanCountryList.Amount.
2. Discard. -> Nothing is added to the list.
3. Translate it again and Approve. -> The rule is in the list (On, TravelPlan, sum); <project>/Rules.json holds it with the sentence.
4. Select it, Switch Off; then Switch On. -> The On column follows; Rules.json too.
5. Enter a sentence that names a column the model lacks (A TravelPlan's Colour is red). -> Not translated, with the reason; nothing is added.
6. Enter an ambiguous sentence (A Phone's total is the sum of its plans). -> A question, or rules that name an existing child list; answering a question continues the translation.

### E-04 The approved rules in the app
Purpose: Generate App writes the approved rules, and the app enforces them.
Before: E-03, with a few rules from samples/Telecom/Rule Sentences.md approved (the app's own Rules.incl left as the template).
1. Generate App. -> FBapp Lite/Studio Rules.incl holds the helpers (StudioDays, ...), a function per rule and DeclareStudioRules.
2. Build the app in FutureBasic. -> It builds.
3. In the app, change a value a rule reads (a TravelPlanCountry's dates). -> The values the rules keep follow (Days, Amount, the plan's Price).

### E-05 A rule that no longer fits the model
Purpose: A rule the model has outgrown does not stop the app from building.
Before: E-04.
1. In Rules.json, change a rule's attr to a name the model lacks, and Generate App. -> A notice lists the rule and why; Studio Rules.incl has it as "switched off" with the reason; the app builds.

## F. Generating the app

### F-01 Generate App
Purpose: The generated project.
Before: A project open.
1. Generate menu, Generate App. -> A sheet, "Generating <name>", lists nine steps; each is ticked in turn as the bar moves forward; Done is dimmed meanwhile.
2. Wait for the end. -> Every step ticked, the bar full, the message "Generated"; Done is on; Return or a click on Done closes the sheet.
3. Generate menu, Show Generated App in Finder. -> FBapp Lite/ holds <name>.fbeproj, the XIBs, the bindings, App Pages.incl, Model.json, README.md and the runtime files, Record Tiles.incl among them.

### F-02 Build the generated app
Purpose: The generated app builds and runs.
1. Open FBapp Lite/<name>.fbeproj in FutureBasic and build it. -> The Build Log ends without errors and the app opens on its first page.

### F-03 Your files are kept
Purpose: Regenerating never overwrites the files that are yours.
1. Change a colour in the generated app's Theme.incl, then Generate App again in the Studio. -> Theme.incl still has your change; App Pages.incl is rewritten.

## G. The generated app

### G-01 The app's frame
Purpose: Navigation bar, header, footer.
1. Look at the window. -> A dark blue navigation bar with a button and an icon per entity; a header with the app icon, the app's name centred on it and the tag-line under it; a toolbar with Search, New, Save, Delete, Refresh; a footer with the copyright at its left and the record navigator in the middle (four icons round the record's number).
2. Use the theme menu at the right of the toolbar (after a separator, with no label under it): Light, Dark, System. -> The whole app follows; in dark mode the navigation bar is darker; the cards stand apart from the area behind them in both. The header is slim: the app's icon, name and tag-line. Quit and open the app again -> it opens in the theme you chose. The footer: the record navigator centred, and under it the copyright centred in its own strip.
3. Click the green button (full screen), then Escape or the green button again. -> The app fills the screen: the List grows, the Form's fields and the List's columns widen, the navigator's pills spread across the footer; back to a window, everything returns.
4. Click each navigation button. -> Each page shows its List card above its Form card, both filling the width.

### G-01b The window's title
Purpose: Company | App.
Before: In Project Settings, the copyright "© 2026 Imagery Business Systems, LLC"; Generate App.
1. Look at the window's title. -> "Imagery Business Systems, LLC | <app name>".
2. Clear the copyright in Project Settings, Generate App, build and run. -> The title is the app's name alone.

### G-01a Many entities
Purpose: The navigation bar scrolls.
Before: The full Northwind database (about twenty tables), Generate App.
1. Look at the navigation bar. -> A button per table under "Business Objects", down to the foot of the bar.
2. Scroll the bar (two fingers or the wheel). -> The buttons scroll; a thin scroller shows while scrolling.
3. Make the window short, then click the last button. -> Its page shows, and the bar scrolls to keep its button in view.

### G-01c The splitter between the List and the Form
Purpose: The height shared by dragging.
1. Point at the gap between the List card and the Details card. -> The cursor shows the up-and-down arrows; a short grip line marks the middle.
2. Drag it up. -> The Details card grows, the List card shrinks; the List still shows at least a few rows when dragged all the way.
3. Drag it down. -> The List grows; the Details card keeps at least its title and first fields.
3a. On a page with many fields (Customer, 11), drag the divider down until the Details card is shorter than its fields. -> A vertical scroll bar in the Details card; scrolling shows every field; the first fields stay at the top. Drag the divider up until all fields fit. -> The scroll bar goes away.
3b. With the Details card scrolling, switch to another page and click its List and Form. -> Every click reaches that page (no other page's Form is in the way).
4. Switch to tiles, drag again. -> The tiles area follows the List card.
5. Resize the window, go full screen. -> The divider stays between the cards.
6. Go to another page. -> Its own divider, at its own place; back again: as you left it.
7. Drag the divider on two pages to different places, quit the app and open it again. -> Each page's divider is where you left it.

### G-02a The record navigator
Purpose: A page opens on its first record, and the footer moves through them.
1. Open the app, click Customers. -> The first customer is selected in the List (the List has the focus) and shown in the Form; the footer reads "Customer 1 of 91" (your count) between four icons (circled arrows, no words), centred; First and Previous are dimmed.
2. Make the window wider and narrower. -> The navigator stays in the middle of the footer; the copyright stays at the left.
3. Click Next three times. -> "Customer 4 of 91"; the List's selection and the Form follow; First and Previous are on.
4. Click Last. -> The last customer; Next and Last are dimmed.
5. Press the up arrow key. -> The one before it; the footer follows.
6. Change a field and Save. -> The same customer stays selected and shown.
7. New, fill in the Form, Save. -> The new customer is selected and shown.
8. Delete it. -> The customer that took its place in the list is selected and shown.
9. Click Products. -> "Product 1 of ..." and the first product shown.
10. Click Customers again, then Products again, a few times. -> Each page comes back on its record; the app does not quit (a crash here was fixed on 2026-11-27).

### G-02b The toolbar and the search dialog
Purpose: Search follows the page and the field; New, Save, Delete and Refresh work from the toolbar.
1. On Customers, look at the toolbar. -> Search (a magnifying glass) labelled "Search Customers", a thin separator, then New, Save, Delete, Refresh; Save is dimmed (nothing changed yet), Delete is on (a customer is shown).
2. Click Search. -> A dialog under the item: "Search by" with Any Field, and a text box.
3. Type part of a company name. -> The List narrows as you type; under the window's title, "n of 91 match"; the first match is shown.
4. Search by: Company Name, type a word from a city. -> No match (it searches that field only); type part of a name instead: matches.
5. Search by: a field with few values (a country, a region, a type). -> The text box gives way to a dropdown of that field's values; choose one: only those records.
6. On Orders, Search by: Order Date. -> A small calendar (day, month, year); click a day with orders: only that day's orders; another day: those.
7. Show All. -> Every record; Search by is back on Any Field.
8. Click Products. -> The toolbar reads "Search Products"; the dialog offers Products' fields.
6. Type one letter in a field of the Form. -> Save comes on at once. Save. -> The record is saved; Save is dimmed again.
7. Toolbar New. -> An empty Form; Delete and Save are dimmed. Fill in a field. -> Save comes on; Delete stays dimmed until the new record is saved.
8. Choose a record you can spare, Delete. -> The same as the Records menu's Delete.
8b. Look under the header, above the cards. -> The page action bar: New and Delete on the left, Refresh, Cancel Changes and Save on the right; Save and Cancel Changes dimmed. Type in a Form field. -> Save and Cancel Changes come on, the bar says "Changes not saved". Cancel Changes. -> The field shows its saved value again, "Changes cancelled.", both dimmed. Change it again, the bar's Save. -> "Saved." in the bar. The same bar on every page, designed or not.
9. Right-click the toolbar, Customize Toolbar..., drag Refresh before New, Done; quit and reopen. -> The new order is kept.

### G-02 Records: choose, add, change, delete
Purpose: The Form and the List work together.
1. Click a row in the List. -> Its record fills the Form.
2. Change a field and Save (or Command-S). -> The List shows the change; "Saved." under the window's title.
3. New (Command-N), fill in the Form, Save. -> The new record is in the List.
4. Select it and Delete; confirm. -> It is gone from the List.

### G-03 The business rules
Purpose: A save that breaks a rule is refused, and nothing changes.
Before: Rules in the app's Rules.incl (for example a credit limit).
1. Make a change that breaks a rule, and Save. -> The rule's message is shown; the record is as it was.
2. Make a change the rules allow, and Save. -> It is saved, and the values the rules keep (totals, balances) follow.

### G-04 Lookups and the info button
Purpose: A foreign key's Dropdown and its details.
1. On a page whose Form has a Dropdown for a parent (an Order's Customer), open the Dropdown. -> It lists the parent's records by a readable name.
2. Choose one and click the info button beside it. -> A popover shows that record's fields and values.
3. Click New. -> The Dropdown is empty and the info button is dimmed; clicking it does nothing.
4. Choose a parent again. -> The info button is on again. For an auto-complete: clear the text, and it dims; choose a match, and it comes back on.

### G-05 Records as tiles
Purpose: The tiles view beside the grid.
1. Click the tiles symbol in the switch at the right of the List card's title. -> The grid gives way to tiles: rounded panels with a soft shadow, the record's name as a subheading, up to four other fields under it in smaller text.
2. Make the window wide, then narrow, and click Refresh. -> Four tiles across when the List is wide, three when it is narrower.
3. Look at the first tile. -> It has a ring in the accent colour: the navigator's record ("Customer 1 of 91"), shown in the Form.
4. Click Next in the footer, three times. -> The ring moves tile by tile; the Form follows; "Customer 4 of 91".
5. Click Last. -> The ring is on the last tile, the tiles scrolled to show it; Next and Last are dimmed.
6. Click a tile. -> Its record fills the Form; the ring moves to it; the navigator shows its number.
7. Search for a name (toolbar). -> Only the matching tiles; the ring on the first of them.
8. Switch to the grid. -> The same record is selected in the grid; switch back: the ring is on it.
9. Switch to another page and back. -> The page still shows tiles; switch back to the grid with the list symbol.
10. Switch the theme to dark. -> The tiles still stand out from their card; the ring still shows.

### G-06 Auto-complete for a related record
Purpose: Finding a parent record by typing.
Before: In App Builder, a foreign key (an Address's Person, an Order's Customer) set to Control: Auto-complete, then Generate App.
1. In App Builder, select that attribute. -> A settings row appears under the Control popup: Show (the parent's field), After 1 letter, Up to 8 results.
2. In the generated app, type the first letters of a parent's name into the field. -> A list of matches opens under the field (above it, if the field is low in the window); names that start with the letters come first.
3. Choose one with a click, or with the arrow keys and Return. -> The field shows the name; the list closes.
4. Save, then choose another record and come back. -> The field shows the chosen parent's name.
5. Click the info button beside the field. -> A popover shows the chosen parent's fields.
6. Type, then press Escape. -> The list closes.

### G-07 Auto-complete on local values
Purpose: An auto-complete fed by the attribute's own Values list.
Before: In App Builder, a text attribute with Values "R = Retail, W = Wholesale, O = Online" and Control: Auto-complete; another with a plain list ("Small, Medium, Large"), Auto-complete, Allow other values on. Generate App.
1. In App Builder, select the first attribute. -> The settings row shows "From the Values list"; Allow other values is off (a list of codes).
2. In the generated app, type "wh" in the first field. -> The list offers Wholesale; choosing it shows Wholesale.
3. Save, then look at the record in the List. -> The stored value is W.
4. In the second field, type "Extra large" and Save. -> The value is kept as typed (other values allowed).
5. Quit the app, start it again, and type "ext" in that field. -> Extra large is offered with the list's values.

### G-08 The database folder in the app's Settings
Purpose: A generated app shows where its database is, opens the folder, and moves it.
Before: Generate App for Northwind and build it.
1. In the app, the application menu, Settings... (Command-,). -> A Settings window: Database folder (the folder of northwind.sqlite) and the file's name under it; Default is dimmed.
2. Show in Finder. -> A Finder window with the database file selected.
3. Choose..., make a folder (for example "Northwind Data" in Documents), Choose. -> The folder is shown; Default is enabled; the page shows the same records; the folder holds a copy of the database.
4. Change a record and Save; quit and start the app. -> The change is there, and Settings still shows the new folder.
5. Default. -> The app's own database again: the change from step 4 is not in it (it stays in the copy).
6. Choose the new folder again. -> "northwind.sqlite is already in that folder": Use It. -> The change from step 4 is back.

### G-32 Display formats: dates, currency, percentages
Purpose: dates, times, money and percentages are shown in the Mac's style everywhere in the app; typed values are kept plain.
Before: Quit FutureBasic, run `tools/update.sh`, start App Builder, open Northwind.
1. Select OrderDetail, then UnitPrice. -> The Format popup reads "Format: Currency"; Discount reads "Format: Percentage".
2. Select Order, then RequiredDate. -> "Format: Date". OrderDate reads "Format: Text" (Northwind keeps it as VARCHAR).
3. Choose Date for OrderDate (an override), Generate App, build and run. -> OrderDate shows "Jul 4, 1996" like RequiredDate; the popup shows Date selected.
4. Open Orders in the app. -> The list shows the dates as "Jul 4, 1996", Freight as "$32.38".
5. Open an Order's details. -> Freight shows "$32.38"; a read-only date is "Jul 4, 1996".
6. Type 45.5 in Freight, tab out, Save, reopen. -> "$45.50"; the database holds 45.5.
7. Open OrderDetail; type 15% in Discount, Save. -> "15%"; the database holds 0.15.
8. Switch a List to Tiles. -> Tiles show the same formatted values.
9. Generate Web App, open the page in a browser. -> The table shows "$32.38", "15%", "Jul 4, 1996".

### G-31 The app's tests (<project>/Tests)
Purpose: Generate App writes a test plan, a test app and a Testing Harness suite beside the app.
Before: Quit FutureBasic, run `tools/update.sh`, start App Builder, open Northwind, Generate App (Command-G).
1. Watch the progress sheet. -> A tenth step, "Tests: the test plan and the test app", is ticked; Generated.
2. In Finder, open the project's Tests folder (workspace/Northwind/Tests Lite, beside FBapp Lite; a Professional project's: Tests Professional). -> Test Plan.md, Test Plan.html, Northwind Tests.fbeproj, Northwind Tests.main, Model.json, Rules.json, testharness.json, run_tests.sh, README.md, App Tests Globals.glbl and the runtime files.
3. Open Test Plan.html in Safari. -> The app's cases (A1 to A5), a section per page (the list, paging, Grid and Tiles, search, details, new, change, each lookup, delete), the business rules (a case each), a Pass / Fail box on every row; readable in Light and Dark; File > Print shows it on pages.
4. Open Northwind Tests.fbeproj in FutureBasic, build and run. -> A window lists the steps: each entity's list, a record added, read back, changed and deleted, the totals of the sum and count rules; it ends "Done: N passed, 0 failed, N skipped". Results.txt beside the app holds the same.
5. Check the app's own database (run the app). -> Nothing the tests added is in it (Lite: the tests used Test Database.sqlite).
6. In Terminal, in the project's Tests folder: `sh run_tests.sh --only Customer`. -> Only Customer is tested; the script ends without an error.
7. Load the project's Tests folder in the Imagery Testing Harness. -> The suite "Northwind Tests": every entity, then one case per entity; Run all passes.

### G-30 The example DMG (Northwind)
Purpose: A generated app shared with its source and database runs on a Mac that never had the project.
Before: Northwind generated by App Builder and built in FutureBasic.
1. In Terminal, in the repository: `tools/make_example_dmg.sh` (nothing else). -> It names the project, the app and the database it found, and ends with "done", the DMG's path in dist/, its size and checksum; with the site's clone beside the repository, also the command that publishes it.
2. Open the DMG. -> Northwind.app, "Northwind Source", Applications, LICENSE.txt, NOTICE.txt, Read Me First.txt.
3. On another Mac, or another user account on this one, drag Northwind.app to Applications and open it (Open Anyway if macOS asks). -> The app opens with Northwind's records; ~/Library/Application Support/Northwind/ now holds db.sqlite.
4. Change a customer's name, quit, open the app again. -> The change is still there.
5. Copy "Northwind Source" to the Desktop, open its .fbeproj in FutureBasic, build and run. -> It builds with no errors and shows the same records.
6. Quit the app, delete ~/Library/Application Support/Northwind/, open the app. -> The original data again.

### G-32 The Lite apps DMG (Northwind desktop and web)
Purpose: The Lite desktop app and the Lite web app shared in one DMG, each with its source (author, 2026-12-12).
Before: Northwind generated by App Builder (Generate App and Generate Web App, Lite) and both built in FutureBasic.
1. In Terminal, in the repository: `tools/make_example_dmg.sh`. -> It names the app and the web app it found, signs both, and makes dist/Northwind-Lite-Apps-<date>.dmg. (A web app built before its last generation is refused, with what to do; `WEB_APP=no` leaves it out.)
2. Open the DMG. -> Northwind.app, Northwind Web.app, "Northwind Source", "Northwind Web Source", Applications, LICENSE.txt, NOTICE.txt, Read Me First.txt (a part for each app).
3. On another Mac or user account, drag both apps to Applications; open Northwind Web.app (Open Anyway if asked). -> No window: an icon in the menu bar; its Open shows the Northwind pages in the browser at http://127.0.0.1:8090/.
4. Change a customer's name in the web app, Save; open Northwind.app. -> As the Read Me says: the same change (one copy of the data), or the original (a copy each).
5. Open "Northwind Web Source"'s .fbeproj in FutureBasic, build it, double-click its Start.command. -> The browser shows the same pages.
6. `python3 tools/make_site.py ../imagery-fb-site` (or `tools/publish_site.sh`). -> The Northwind example page offers the new DMG and lists both apps.

### G-33 Notes in Lists (long text as a small symbol)
Purpose: A notes column shows a small note symbol, its text in an overlay beside it with Done (author, 2026-12-12).
Before: Northwind (ALS or SQLite) generated again with this App Builder: Generate App and Generate Web App; both built.
1. In App Builder, Employee's attributes. -> Notes: Recommended Text area.
2. Run the desktop app, Employees. -> The List's Notes column shows a small note symbol in each row with a note - no text, no frame, no word; nothing in a row without a note.
3. Click a symbol. -> A popover beside it: "Notes", the whole note (scroll it when long; text can be selected), Done.
4. Click Done (or press Return; or click elsewhere). -> It closes.
5. Double-click the row; change the note in the Row Editor; save. -> The symbol's popover shows the new note.
6. The web app (Start, Open), Employees. -> The same symbol in the Notes column, nothing where there is no note.
7. Click a symbol. -> The row is chosen (the Form shows the employee) and an overlay beside the symbol shows "Notes", the note and Done; scrolling the List keeps it beside its symbol.
8. Done, Escape, or a click elsewhere. -> It closes.
9. Professional, a designed page with an edited grid whose entity has a note: click the faint symbol of a row, type a note, Done, then Save. -> The note is saved with the page.
10. Switch the theme (Dark, Colorful). -> The symbol and the overlay take the theme's colours.

## H. The free modules

### H-01 SQL Generator: the one-file demo
Purpose: The module in its smallest form.
Before: SQL-Generator-Module-<date>.zip from the site (or the files from src/SQLGeneratorExample).
1. Keep the five files together, open "SQL Generator - Smallest Program.fb" in FutureBasic, and run it. -> The NSLog window shows the INSERT it wrote, "3 rows added", the SELECT, its values, and two people: Ada Lovelace and Grace Hopper.

### H-02 SQL Generator: the example app
Purpose: The eighteen examples.
1. Build and run src/SQLGeneratorExample. -> A window lists the eighteen examples.
2. Run All. -> Each example shows its FB code, the SQL it wrote, the values and the result.
3. Look at example 9, "Change every balance, with no filter". -> Refused: an UPDATE without a filter is not written.
4. Reset Database, then run example 10. -> Three people added in one INSERT; example 1 then lists them.
5. Reset Database, then run example 11 (Examples menu). -> Each part written as one list; the SQL ends with "IN ( ?, ? ) AND "p"."balance" > ?" and the values are Email, Phone, 100; four rows: Lena Fischer, Priya Raman, Maria Santos (Phone), Maria Santos (Email).
6. Run example 12. -> The query from JSON: "NOT IN ( ?, ? ) OR "p"."balance" IS NULL", values Okafor and Fischer; Priya Raman, Maria Santos, Tom Becker, by balance, highest first.
7. Run example 13. -> The values shown as 'Personal', 'Elif', 'Demir', 0 - the 0 a number; Elif Demir added; then 1 row changed: balance 64.5, middle name Su.
8. Run example 14. -> The people as a list: "ID","Given Name","Surname","Balance", then a line per person, every value in double quotes.
9. Run example 15. -> Seán O'Brien added from JSON; the filter shown as p.surName = 'O''Brien'; one row: Seán, O'Brien and the note with its quotes as written.
10. Run example 16. -> The note goes in with today's date and time as 2026-12-05 19:30:00 (UTC, the time now); the notes from December 2026 on, newest first.
11. Run example 17. -> 15, -3, 0.5 and 1000 shown as numbers; 04101, 2026-12-05, 14:30:00, 608-555-0199 and '15' as text; two NULLs; then Okafor's balance 125.5; then an INSERT refused: "Refused: text in a list must be in single quotes: Personal, 'Elif'. Nothing was written."
12. Run example 18. -> The Imagery logo shown under the row ("<BLOB, n bytes>"), and "came back byte for byte".
13. Help menu, SQL Generator Example Help. -> The user guide opens.

### H-03 LogicBank for FutureBasic: the story
Purpose: The rules engine, step by step.
1. Build and run src/LogicBankExample. -> The opening page: the heading, the tag-line in italics, short paragraphs, "The rules, in plain words" as bullets, and "What you will see".
2. Next Step, thirteen times. -> Each step shows its FB, "Saved." or "Refused" with the rule's message, and the objects: step 3, 180.00 after the discount; step 4, the order is 450.00; step 6 refused (1,080.00 would pass the 1,000.00 limit); step 7 refused; step 8 the order ships and leaves the balance; step 9 the earlier order keeps its 10 %; step 10 a new order at 20 %, 160.00; steps 11 and 12 refused; step 13 the new order and its item deleted.
3. Start Again, then Run the Whole Story. -> The same thirteen steps, all at once.
4. Help (?). -> The user guide, with the rules diagram.

### H-04 Web Toolkit for FutureBasic: the Orders example
Purpose: A web app in FutureBasic, behind nginx.
Before: nginx installed (brew install nginx).
1. Build and run src/WebToolkitExample. -> Its window says it is serving.
2. In that folder: nginx -c "$PWD/nginx.conf" -p "$PWD", then open http://127.0.0.1:8088/ -> The Orders page: customers, their orders and items.
3. Add items until a customer's balance would pass the credit limit. -> The page shows the rule's message; nothing changes.
4. Ship Today on an order. -> The customer's balance comes down, without a reload.
5. Change an item, then switch tabs. -> The item is saved on its own.
6. Open the page in a second browser. -> Both show the same data.
7. Make a save the rules refuse (step 3), then change it so the rules allow it, and save again. -> The second save goes through; the app keeps running (a crash here was fixed on 2026-11-28).
8. Reload the page. -> The same data; the page comes back where it was.
9. Add a customer and an order with an item, quit the app (its Dock icon, Quit), run it again and reload the page. -> The customer, the order and its item are still there, with their totals (the records are in SQLite: ~/Library/Application Support/Orders Web Toolkit Example/Orders.sqlite).
10. Data menu, Start Over with the Sample Data..., Start Over; reload the page. -> The three sample customers and two orders, as at the very first start; what you added is gone. Cancel instead leaves everything as it was.

### H-04a Web Toolkit for FutureBasic: the app template, from scratch
Purpose: Anyone can start a web app from the template, following its README alone (the 0.9 release pass).
Before: nginx installed (brew install nginx); no other nginx started from that folder; follow src/WebToolkit/Template/README.md as you go - each step here is one there.
1. In Finder, duplicate src/WebToolkit/Template and name the copy My Web App, on the Desktop. -> A folder with Web App.fbeproj, Pages.incl, nginx.conf, fastcgi_params and the toolkit's files.
2. Open My Web App/Web App.fbeproj in FutureBasic and run it. -> The Build Log ends without errors; a window titled My Web App: "Serving nginx on 127.0.0.1:9010 - the site: http://127.0.0.1:8088/"; two seconds later "0 requests answered, 0 sessions open".
3. In Terminal: cd ~/Desktop/"My Web App" then nginx -c "$PWD/nginx.conf" -p "$PWD" -> It prints nothing.
4. Click Open in Browser in the app's window. -> The browser shows the heading My Web App, a line of text, a card with Your name (Jane Outerbridge) and Greet, and a Theme drop-down.
5. Click Greet. -> "Hello, Jane Outerbridge - from FutureBasic." in a green band; the page does not reload; the app's window counts the requests and 1 session.
6. Clear the name and press Return. -> "Type your name first." in an amber band; the field has the focus.
7. Choose each theme: Dark, Colourful, Base, Light, As the system. -> The page's colours change at once.
8. Open the same address in a second browser (or a private window). -> A second, separate greeting; the app's window counts 2 sessions.
9. Close the app's window, then click Greet in the browser. -> It still answers (the app keeps serving without its window).
10. Quit the app (its Dock icon, Quit), then click Greet. -> A red band: "The server did not answer. Check the connection and try again." Reload: 502 Bad Gateway (nginx is running, the app is not).
11. In Pages.incl, change the heading in BuildPage to "Hello from my app", run the app again and reload the browser. -> The new heading.
12. Stop nginx: nginx -s stop -c "$PWD/nginx.conf" -p "$PWD" -> The browser can no longer reach the page.
13. Start nginx a second time without stopping it first. -> "bind() ... failed (48: Address already in use)", as the README's table says; stop it and start again.

### H-05 The Layout Tool
Purpose: Laying out a web page in a XIB file.
1. Open src/WebToolkit/Layout Tool/Layout Tool.html in Safari, and open CustomerPanel.webxib. -> The panel is shown as the web page will lay it out.
2. Move a field, change a label, save. -> The .webxib file is updated; the example page shows the change after a restart.
3. Save a layout as .xib from the Layout Tool and open it in Xcode. -> Interface Builder opens it without complaint and shows the same controls in the same places.

### H-06 Record Files for FutureBasic
Purpose: Record files with B-tree indexes, timed against SQLite.
1. Build and run src/RecordFilesExample, choose 10,000 customers, Run. -> A table of nine steps with times for the record files and for SQLite.
2. Read step 2 and step 9. -> Step 2: "0 indexes rebuilt". Step 9: "every index sound, one entry per record; every note's blocks accounted for".
3. Read step 6. -> Items removed and added; Items.records did not grow (the freed slots were reused).
4. Read step 7. -> The notes of 10,000 orders read; the record files' characters equal SQLite's; no "did not read back" warning below the table.
5. Read step 8. -> About 1,000 notes revised; Orders.memo grew by little or nothing (a revised note's old blocks are used again).
6. Read the end of the page. -> "Order 1's note: n characters, in m blocks of Orders.memo", then the whole note - longer than 255 characters.
7. Run again, and Force Quit the app while it runs. Start it and Run once more. -> The run completes; step 9 is sound.
8. Show the Files. -> The Finder shows the record files, Orders.memo, the index files and Comparison.sqlite.
9. Optional, in Terminal: python3 tools/record_files_reference.py --memo "<the folder>/Orders.memo" "<the folder>/Orders.records". -> "sound", and the first order's note.

### H-07 The Orders example on a phone, in Safari
Purpose: Web Toolkit pages fit an iPhone and an iPad, and the On the phone card works in a browser.
Before: The Orders example running behind nginx on the Mac (H-04); an iPhone on the same network, or Safari's Develop > Enter Responsive Design Mode.
1. Open the page on the iPhone (or at an iPhone's size). -> One column; nothing wider than the screen; buttons and fields are finger-sized; tapping a field does not zoom the page.
2. Look at the customers' table. -> Each row is a card: every value beside its column's title.
3. Open it at an iPad's size. -> The table keeps its columns.
4. On the phone card, Where am I? (in Responsive Design Mode on the Mac, or over HTTPS on an iPhone: Safari allows location only on a secure page) -> Safari asks to use the location; allow it. -> "You are at ..." with the latitude, longitude and accuracy.
5. Take a Photo, take or choose one. -> "Photo received: ... pixels, ... KB" (at most 1280 pixels on its long side).
6. Scan a Code. -> "Only in the app" (the scanner is in the iPhone app only).

### H-08 The iOS shell on an iPhone
Purpose: The Swift shell shows the FB app and gives it the phone.
Before: H-07; Xcode; the Orders example reachable over HTTPS (a tunnel is enough). Follow src/iOSShell/README.md to make the Xcode project.
1. Build and run on the iPhone. -> The Orders page fills the screen, clear of the notch and the home bar.
2. Where am I? -> iOS asks once (the Info.plist sentence); then the location as in H-07.
3. Take a Photo. -> The camera opens; the photo's size is shown.
4. Scan a Code, point it at a QR code. -> "Scanned: <the code's text> (...)".
5. Tap a link to another site (if the page has one). -> It opens in Safari, not in the app.
6. Turn on Airplane Mode and pull down to reload. -> "<name> cannot reach its server", with Retry; Retry after Airplane Mode is off loads the page.

### H-09 Collection View for FutureBasic: tiles from one XIB
Purpose: A grid of tiles in an NSCollectionView, the tile designed once in a XIB (TileItem.xib), a copy for each record.
Before: Nothing else; the example uses made-up records.
1. Open src/CollectionViewExample/CollectionViewExample.fbeproj in FutureBasic and build. -> The Build Log ends without errors; a window with thirteen tiles, three across, read from Sample Records.json.
2. Look at the tiles. -> Each has its own icon, name, two lines of detail, a date and an author; no tile shows another's. The first, App Builder, shows the ib logo: its picture came in the JSON as base64; the others show SF Symbols.
3. Click a tile. -> A ring in the accent colour; the status line says "Picked: <name> (tile n)".
4. Double-click a tile. -> "Opened: <name> ...".
5. Click 2, then 4, in the switch at the top right. -> Two, then four tiles across, filling the width.
6. Make the window wider and narrower, then scroll. -> The tiles keep their columns, grow and shrink with the window, and scroll; nothing overlaps.
7. Switch the Mac to dark mode. -> The tiles and their text follow.

### H-10 Responsive Window: a XIB window that follows its size
Purpose: The single-file example for the FB list: a window laid out in Window.xib - a white tile titled Customer holding an Address group and a Contact Information group (each a read-only heading over its fields), and a Save button - each view's mask doing the layout.
Before: Nothing else.
1. Open src/ResponsiveWindowExample/Responsive Window.fb in FutureBasic and run it (no project). -> The Build Log ends without errors or warnings; a window titled "Responsive Window": "Customer" (larger, bold) above a white tile; in it "Address" over Street; City, State (a popup), Postcode on one row; Country; then "Contact Information" over Phone and Email; Save at the bottom right, under the tile.
2. Open the State popup. -> Two-letter codes (US states, DC, Canadian provinces and territories).
3. Click "Address". -> Nothing happens: it is a read-only label.
4. Click Save; then press Return. -> A dialog each time: "You clicked Save", "Button tag 20".
5. Make the window wider, then narrower. -> The tile widens and narrows, keeping the same margin to the window's left and right edges; Street, City, Country, Phone and Email widen and narrow, their labels staying at the left; State and Postcode keep their size and stay at the right end of the City row; "Customer" stays at the top left; Save stays at the bottom right.
6. Make the window taller, then shorter. -> The tile grows and shrinks, keeping the same space above (its title) and below (Save); the groups stay at its top; Save stays at the bottom right.
7. Make the window as small as it goes. -> It stops at its minimum size (560 x 450) with nothing overlapping.
8. Switch the Mac to dark mode. -> The tile turns dark grey; the text follows.

## I. Checks without a Mac

### I-01 The repository's tests
Purpose: Every check that runs without a Mac.
Before: A Linux or Mac computer with Python 3.
1. In the repository folder: tools/run_tests.sh -> The last line is "run_tests: all passed".
2. On a Mac: python3 tools/make_logic_test.py <db.sqlite> ~/Desktop/LogicTest, then build and run Logic Test.fbeproj -> All 70 rule scenarios pass, in FutureBasic.
