# Lessons learned: the subtle ones

The author, 2026-11-29: "please capture these subtle issues, so we can get better at this process."

Each entry: **what the author saw → why → what guards it now**. Read this before handing FB code over, and add to it
whenever a Build Log, a crash or a wrong result surprises us. The coding rules themselves are in
`docs/reference/FB Coding Rules.md`; this page is about how we got caught, so the next one is caught sooner.

## Before every hand-over (the checklist the entries below add up to)

1. `tools/run_tests.sh` passes **before** the commit, and the commit is chained to it (`run_tests.sh && git commit`):
   never commit after a failed run.
2. A new `.incl` is added to `data.fbproj` in the right place (before its first caller) - and the hand-over says so,
   because the FB editor may still write its old list back (entry 1).
3. C in a `BeginCFunction` block cannot be compiled here. Keep it small, prefer FB's own statements, and say plainly
   that it is unbuilt.
4. Anything FB's manual does not show working (a construct, a toolbox call's behaviour) gets a single-file test in
   `src/MacTests/` before code depends on it.
5. What a page or a document promises matches what is built (Available / In testing / In development / Planned).
6. The instruction to the author is two steps: quit FutureBasic (Command-Q), then `tools/update.sh`.
7. The hand-over ends with the latest commit's id. `tools/update.sh` prints the commit it reached; if it is not that
   id, a pull request is still to be merged (entry 21).

## The build

1. **"Unknown function ... PagesShow" though the file was there** (2026-11-29). The FB editor keeps a project's file
   list in memory and writes it back into `data.fbproj` (and `Window.plist`) when it saves. Pull while FB has the
   project open, and its old list overwrites the new one: files added since drop out of the build. Seen twice
   (`Generate Progress.incl`, 2026-11-27; the page designer's files). **Guard:** `tools/update.sh` refuses while FB
   runs and restores the project files; the author quits FB before every pull. **Seen a third time (2026-11-30**, after
   merging pull request #51: 60 errors, every unknown name in `Rules Model.incl`, `Rules Page.incl`, `Project
   Tiles.incl`, `Settings Window.incl`; main's list was right). `update.sh`'s count (at least 40 entries) let four
   missing files through, so it now checks that every `.incl` and `.glbl` in `src/AppBuilder` is listed, and names
   the missing ones.
2. **clang "expected ':'" in code that looked right** (2026-11-29). FB's translator drops a colon that starts a line -
   inside C blocks too. A `? :` written over three lines reached clang without its colons. The same shape was in the
   runtime's theme handler, so every generated app would have failed. **Guard:** `fblint` reports any line starting
   with `:`; write `if` / `else`.
3. **"Unexpected character after statement" at line 372** (2026-11-27). A file was committed with LF line endings; FB
   needs CR. The commit was made although the test run had failed. **Guard:** commits are chained to a passing
   `run_tests.sh` (which lints line endings).
4. **"call to undeclared function" for a C function** (2026-11-27). FB compiles in several chunks; a C function defined
   in one is unknown in the next. **Guard:** declare it in `BeginCDeclaration`, define it in `BeginCFunction`;
   `fblint` reports a definition with no declaration.
5. **A variable named after an FB keyword** (`mode`, `index`, `text`, `resources`, ...): the translator misreads the
   line. **Guard:** `fblint` reports keywords used as names (it caught `resources` in the page designer).
   `handle` is FB's `Handle` type and is not in the headers' Key Words list (2026-12-05, `PagesCanvasMouseDown`:
   "Unexpected token before name", then six follow-on errors); `fblint` now adds it, as it does `width`.
5a. **`for x in` a `#define`d array** (2026-12-05, `ALSProjectReadSecurity`): "Arithmetic variable expected", then
   "'next' unknown". The `#define` is pasted in as an expression. **Guard:** assign it to a `CFArrayRef` local first;
   `fblint` reports `for ... in NAME` with an upper-case name.
5b. **Latin-1 characters in a string literal** (`·` U+00B7, `©` U+00A9, `é`, `ö`): "String literal contains unsupported
   character(s). Please use unicode ( i.e. '\u00nn' )" (a warning, 2026-12-05). `…`, `“`, `→` and other characters
   beyond U+00FF compile as they are. **Guard:** write them `\u00B7`, `\u00A9`; `fblint` reports any in U+0080-U+00FF.
6. **A header newer than the author's FB** (`Tlbx Security.incl`, 2026-11-26): "Missing or invalid source file".
   **Guard:** check a `Tlbx` header's date; declare the few calls ourselves.
7. **clang "unused variable 'r'" in `Windows.incl`** (2026-12-05). The controls `BuildSubViews` made and placed from
   the page's top moved into `ProjectDetailView.xib`; the `CGRect r` that held the page's bounds stayed declared. FB
   passes the declaration to clang, which warns. **Guard:** `fblint` reports a local declared in a fn (without a
   value) and never used again; when code moves into a XIB, check what it leaves behind.
8. **"Translation aborted - line length limit exceeded" in `App Generator.incl` line 578** (2026-12-06). FB's
   translator stops at a source line over 2000 characters. The generator appended a whole generated block (five
   functions, 4163 characters) in one `MutableStringAppendString( s, @"..." )`, written from a multi-line string with
   its line breaks as `\n`. Nothing here measured line length. **Guard:** `fblint` reports any line over 2000
   characters, in our sources and in the generated `App Pages.incl` (`check_app_pages.py` lints it); the generator
   appends one generated line per statement.
9. **"Bad factor in expression ... 'gAppPartShown'" in the generated `App Associations.incl`** (2026-12-06). The
   association code moved out of `App Pages.incl` into its own file, built before it; one of the globals it uses,
   `gAppPartShown`, stayed declared in `App Pages.incl`'s globals - after its first use. `fblint` lints each file on its
   own, so it saw nothing. **Guard:** a generated file declares every global it uses, or uses only those of a file
   built before it; `check_app_pages.py` fails when `App Associations.incl` uses a global `App Pages.incl` declares.
   When code moves to a new file, move its globals with it.
10. **ibtool: "PagesView.xib could not be opened. Multiple elements have the IDs "pv-txt" and "pv-txt-cel"", then "Copying
   Resources ... encountered a failure"** (2026-12-08). The Add Text... button, added to the Pages view with the page
   texts, was given the ids `pv-txt` / `pv-txt-cel` - already the Pages list cell's text field and its cell. A XIB's ids
   are unique per document; ibtool refuses the whole file and FB's build stops at the resource copy. The layout check
   parsed the XIB with Python, which does not care. **Guard:** `check_xib_layout.py` reports an id used twice in any
   XIB under `src/`; a new element's id is named after it (`pv-addtxt`), never after a neighbour.
11. **A part's List said "2 rows" and showed none** (2026-12-08). The pager (24 points) and footers were added inside a
   List's card, but the card's least height stayed 120 from before them; under a tall Form, the title, footer, headings
   and pager took the whole card. **Guard:** `_shellListMinHeight` in `App Shell.incl` is checked against the sum of
   what a List card holds (`check_app_pages.py`); a page too tall for the window grows the window (`ShellFitPage`).
   When something is added inside a card, add its height to that card's least.
12. **"Comma expected; too few items in line 745 of App Shell.incl"** (2026-12-10). `CGFloat h = fn
   WindowContentRectForFrameRect( _shellWindow, frame ).size.height`: FB cannot read a field straight off a fn's result
   (it can off a variable). fblint saw nothing. **Guard:** `fblint` reports `fn X( ... ).field`, the call's parentheses
   matched however deeply its arguments nest (FB Coding Rules 30); put the result in a
   variable (`CGRect r = fn X( ... )`, then `r.size.height`).
13. **"Arithmetic variable expected in line 551 of App Generator.incl: for link in (CFArrayRef)links"** (2026-12-11).
   A `for ... in` over a cast; FB takes only an array variable there. fblint knew `fn ...` and `@[ ... ]` after `in`, not
   a cast, so the PD-1 links code passed here and stopped the Studio's build. **Guard:** the cast goes into a
   `CFArrayRef` local first; `fblint` now reports `for x in (Type)y` (Coding Rules 22).

13b. **"Unknown variable ... in line 63 of Edition.incl: = EDITION_LITE"** (2026-12-11), and nine warnings "Returned value
   of EditionOfProject () is always 0". Two new fns were inserted after an `end fn` that was matched as text without
   the rest of its line: `end fn = EDITION_LITE` became `end fn`, then the new fns, then a stray `= EDITION_LITE`. The
   linter passed it; nothing here builds FB. **Guard:** `fblint` now reports a typed fn whose closing `end fn` gives no
   value, and a line that starts with `=` or an operator (the rest of a split statement). An edit's anchor ends at the
   end of a line, never in the middle of one; read the lines around every insertion before handing over.

## Run time

6z. **"Control 700000 does not exist in window 2 (ViewSetHidden)"** (2026-12-10, a designed page after one with no
   tiles). A lookup that made an entry for any page it was asked about registered pages with no tiles, and the hide loop
   then hid tiles that were never made; the tiles' tag range also overlapped the card footers' (both from 700000).
   **Guard:** a read never creates state; hide only views that were made; every tag range (`base + offset`) is checked
   apart from the others in `tools/check_app_pages.py` - add a new range there when one is added.
6a. **Views made in code landed at the card's bottom; the tabs did not switch** (2026-12-05, New Professional Project).
   A view added to a XIB card after the page is laid out gets no autoresizing from the XIB size: its frame is taken
   in the card as it is now, grown with the window. And a transparent view (a drop zone) added after a control sits
   over it and takes its clicks. And Cocoa shares the growth among a view's flexible margins **in proportion to their
   sizes**, not evenly, so views meant to stay together drift apart. **Guard:** nest the page in its XIB - card >
   white card > controls, a subclassed view as `ViewSC` with `identifier="<tag>"` (FB reads the identifier as its
   tag), views that stay together in one container - and set only colours in code (`StudioBoxAround`). Views made in
   code and placed by hand are the last resort.
6b. **The tab group took eight rounds of screenshots** (2026-12-05, New Professional Project; the author: "take a
   note and review the work you did with the tab group and xibs so that you can do better ... build the tab groups in
   the nib"). What went wrong, in order: (1) I ruled out `NSTabView` on an assumption - that FB cannot reach controls
   in a tab that is not showing - and never checked FB's own examples; FB's *Tabless TabView* example (`FB Examples/
   Views and Controls/TabView/TablessTabView`) has a tabless `NSTabView` in its XIB (`type="noTabsNoBorder"`,
   `identifier="100"` its tag), one `tabViewItem` per tab, and fills the table in the hidden tab by its tag at launch;
   (2) so I built the tabs as a segmented control plus a list of controls hidden and shown one by one in code
   (`OpenALSShowTab`), and the drop zone, the tabs and the cards as views made in code and placed by hand; (3) every
   round fixed a symptom of that (views at the card's bottom, a transparent view over the tabs, an icon drifting from
   its label, tabs half on grey and half on white) instead of the structure; (4) I chose sizes the author had not
   asked for (the card kept its XIB height; the author: "we're not using the whole window"). **Guard - next time:**
   - Look in FB's examples for the control first (`docs/reference/FB Documentation Map.md`), and test an assumption
     against one before designing around it.
   - Build a tab group in the nib: a segmented control (the tabs, above the white tile) over a tabless `NSTabView`
     (`noTabsNoBorder`) whose items each hold that tab's controls in their own view, nested in the white tile;
     switching is one `TabViewSelectItemAtIndex( tabViewTag, index )`, nothing hidden control by control. Controls
     in a hidden tab are reached with FB's own functions; our `StudioFindView` (Cocoa's `viewWithTag:` in the window)
     does not see them.
   - Lay the whole page out in the XIB first - page card, tiles, tab view, controls, each with its mask (buttons
     float right, fields scale, the logo floats left, the card uses the whole window) - and run
     `tools/check_xib_layout.py`; code sets colours, fills lists and selects tabs.
   - Ask for the author's layout rules before the first build, not after the screenshots.
6c. **A box drawn in the XIB never followed the window** (2026-12-05, found writing the Interface Builder steps for
   the Responsive Window example). The boxes our scripts added (the White Tile; the Studio's page cards and tiles in
   ProjectSettingsView, ProjectDetailView, ProjectCreateView) had `translatesAutoresizingMaskIntoConstraints="NO"`
   but not `fixedFrame="YES"`. In a XIB that uses Auto Layout, that pair is how Xcode writes *Layout: Autoresizing
   Mask*; with only the first, the view has neither constraints nor a mask at run time, and keeps the size it was
   drawn at - its subviews follow it, so nothing grows. **Guard:** every view with a mask carries both attributes
   (copy what Xcode writes); `tools/check_xib_layout.py` reports one without `fixedFrame`.
7. **The splitter moved the white cards, not the List and the Form** (2026-11-28). A part loaded with `nibview` is
   the nib's own `NSView`, whose tag FB keeps in its own records; Cocoa's `viewWithTag:` never finds it. **Guard:**
   find FB's views through FB (`fn WindowViewWithTag( window, tag )`) and hand them to the C; Cocoa's lookup only
   for views made in Cocoa or FB controls with real tags. The same for a page FB makes with `view` (2026-12-05: the Licence page
   opened blank; its contents went to what `StudioFindView` returned).
8. **"View does not exist ... tag 40100"** (2026-11-27). FB's tag functions look only in the current output window,
   which is not always the app's window when an event arrives. **Guard:** set the output window first
   (`WindowSetOutput`), or find the view across windows.
8a. **"Control 102 does not exist in window 90" on opening Settings** (2026-12-06, a generated app). The `window`
   statement makes the new window FB's output window, and it stays so: the app's Category form, read by tag a moment
   later, was looked for in the Settings window. **Guard:** a window opened over the app's window hands output back
   as soon as it is built (`fn AppOutputWindow` before, `AppSetOutputWindow` after), and reaches its own controls
   between `AppSettingsOutputBegin` / `End` (App Settings Database / Server.incl, App Sign In.incl). The same code
   had one `end fn` too many (App Settings Server.incl) - `fblint` now reports an `end fn` with no fn open.
   **Again the same day, "window 91"** (the Sign In window, a Professional app): the hand-back at open was not enough -
   a server's answer arrived while Sign In was FB's output window and the page read its field. **Guard, at the source:**
   every answer of the data layer reaches the pages with the app's window as the output window (`AppDataAnswer` in
   App Data Lite / Professional.incl, `gAppDataOutputWindow` set by App Shell.incl), the window before put back after.
   Any code that runs later (a network answer, a timer) and reads controls by tag sets the output window first.
   **And a third time, still "window 91":** not an answer at all - typing in Sign In's User field. App Toolbar.incl
   watches `NSControlTextDidChangeNotification` from every window, and its handler asks the pages whether the Form has
   a change (`AppPageFormRecord`: every field read by tag) while Sign In is the output window. **Guard:** look for
   every path into tag reads, not only the one in the report - notifications (`object:nil`), `on dialog` for other
   windows' events, timers, answers. The generated `AppPageFormRecord` and `AppPagesDoDialog` now run between
   `AppOutputBegin` / `AppOutputEnd` (App Data Lite / Professional.incl), as `AppDataAnswer` does.
8b. **A crash in `ObjectIsKindOfClass` right after a server answered** (2026-12-06, the Studio's running-server
   Create: `ServerLoginNext`, EXC_BREAKPOINT, pointer authentication trap). The URL session's handler parsed the JSON
   on the network's thread and handed it to the main thread in `dispatchmain`; nothing kept it, so it was freed
   before the main thread read it. **Guard:** in a handler, keep what the main thread will read in globals with the
   module's Kept fn (`LicenceKept`, `DataKept`) before `dispatchmain`, and read only those globals inside it (as
   `RulesAIHandler` does). Fixed in `API Interface.incl` and in the runtime's `App Data Professional.incl`, which
   had the same hand-off.
8c. **"No pages are being added to the canvas"** (2026-12-06, the Studio's Pages view). The page showed in the Pages
   list, never on the canvas: the list was Objective-C with its own copy of the pages, the canvas FB, reading them
   back through C calls and redrawn only when the Objective-C remembered to call it; and the canvas was rebuilt with
   the same tags each time the view opened. **Guard:** one state, kept in one place (`Page Designer State.incl`),
   changed only through its fns, which post one notification that every view observes; views loaded once from a XIB,
   never remade with the same tags; FB and its toolbox, not a second language holding state. An observer reads its tags
   with its own window as FB's output window (entry 8a): the notification can come while a sheet is the output window.
8d. **"It's not showing in the canvas when I used the Add Page button"** (2026-12-06, the Studio's Pages view, after
   8c's fix). The page reached the list, the canvas never drew again: `PagesCanvasRefresh` began with
   `StudioFindView( _pagesCanvas )`, Cocoa's `viewWithTag:`, and the canvas, a `ViewSC` in a XIB, has its number as an
   `identifier`, not a `tag` - FB reads the identifier as its tag, Cocoa does not. So it found nothing and returned
   before every redraw; the right-click menu was never attached either. The list, a table with a real `tag`, was found.
   **Guard:** a view whose XIB element has `identifier="<n>"` and no `tag` is looked up with FB's `ViewWithTag` (in the
   right output window), never with `StudioFindView`; check with
   `grep -n 'identifier="[0-9]' src/AppBuilder/*.xib` against the tags passed to `StudioFindView`.
9. **A crash a little while after a click** (2026-11-27 `AppPageChooseRow`; 2026-11-28 `WebTableRefresh`). Replacing
   an object in a dictionary - also behind a setter such as `WebSetRows` - frees the old one; a variable still
   pointing at it reads freed memory. **Guard:** read what you need first, or copy (`ArrayWithArray`,
   `MutableDictionaryWithDictionary`), before the replace.
10. **A crash at Generate App in `LicenceFeaturesOf`** (2026-11-27). A global does not keep its value alive.
    **Guard:** the module's Kept fn (`LicenceKept`, `DataKept`, `WebKept`); `fblint` reports an object global set from
    a function and not kept.
11. **The theme menu did nothing once it was in the toolbar** (2026-11-28). The popup's choice no longer reached the
    app's `DoDialog` there (the exact reason not confirmed on a Mac). **Guard:** a control moved into the toolbar
    gets its own Cocoa target; test toolbar controls on the Mac.
12. **The info button's popover never opened** (2026-11-25). Radio buttons' tags overlapped the info buttons' tags.
    **Guard:** each kind of generated tag has its own range (radio buttons from 100000; a page part's from 10000,
    `Page Designer Design.md`); a new kind gets a range before it gets code.

12a. **A tile's icon, date and pencil in the neighbouring tile** (2026-11-30, the Welcome page's tiles). The parts were
   placed on the scrolling page beside the panels, not inside them: when the window widened after the first layout,
   the panels stretched (proportional masks) but the icons and dates kept their first places, and the pencils moved by
   the whole change. **Guard:** a card's parts are subviews of the card (`BoxContentView`, frames from the card's
   corner); only the card itself is placed on the page.

12b. **Repeating views are a collection view's job, not one `nibview` per copy** (2026-11-30, the author: "the tiles
   are built from a xib, and then loaded ... using nibview"; then "we need to learn how Apple does that with repeating
   views"). A XIB loaded once per tile brings the same tags into the window every time, and FB finds a control by its
   tag window-wide: the copies clash. Apple's way: an NSCollectionView (a grid) or a view-based NSTableView (rows) with
   the item designed once in a XIB; the view makes a copy per record, reuses copies while scrolling, lays them out and
   keeps the selection; each copy reaches its parts through its item (bindings to `representedObject`, or the item's
   outlets), never through window tags. FB wraps NSCollectionView (`Tlbx CollectionView.incl`, 2019) but not its data
   source, and documents it nowhere (no example, no manual page). **Guard:** a repeating view is a collection view or a
   table; its data source is the small Objective-C class in `src/CollectionViewExample/Collection View.incl` (shared on
   the FB list); `docs/reference/XIB Reference.md` -> *Repeating views*.

12c. **Return in a field pressed the window's default button** (2026-11-30, a tile's description: "I hit enter ... and
   the app fired the default button event"). A button's key equivalent is offered the key before the field being
   edited, so Return went to Create Project (its key equivalent in `WelcomeView.xib`). **Guard:** while a field on a
   page with a Return button is edited in place, take the button's key equivalent away (`ButtonSetKeyEquivalent( tag,
   @"" )`) and give it back when editing ends.

12d. **Every generated app slow to show a list** (2026-11-30: "the record lookup is too slow now ... when the results are
   being retrieved when user selects one of the Entities in the navigation bar"). Since 2026-11-27 each list built a
   tile for every record (up to 400) beside the grid, hidden, every time a list arrived - a page opened, a save, each
   search keystroke - and every later lookup by tag searched the window past those thousands of views. **Guard:** what
   is not on screen is not built: the tiles are made when they are shown (`Record Tiles.incl` keeps the records and
   marks them stale); a repeating view is a collection view, which makes only what is visible (12b).

12e. **No right-click menu, on the list or the tiles** (2026-12-03: "not seeing the context menu on the list, nor the
   card ... a right-click is usually interpreted as a Ctrl-Click"). The Studio's main program built the window and its
   views (`BuildSubViews`, which attaches the menus with `ResponderSetMenu`) before the menus (`BuildMenu`): a menu
   attached before it exists is silently nothing, and the launch's `StudioUpdateCommands` set up no items either.
   **Guard:** menus first, then windows (as FB's own `ViewContextualMenu.fb` and our generated apps do). And a
   right-click on a Mac is also a Control-click (a left click with Control held): code that watches right-clicks
   watches both.

12f. **Help › Your Licence… did nothing** (2026-12-05, macOS 15.8 on an M4: "it doesn't open a window"). macOS adds items
   of its own to the top of the Help menu once the app runs ("Send ... Feedback to Apple" and two separators), and the
   item number FB passes to `DoMenu` is the item's place in the menu: Your Licence… (4) arrived as 6 and matched no
   case; App Builder Help and Show Workspace were moved the same way. The other menus get no such items. Found with
   two temporary alerts on the Mac: the Help menu as AppKit holds it, and what `DoMenu` received. **Guard:** every Help
   item carries its number as its tag (`MenuItemSetTag( _mHelp, _iX, _iX )` when it is made); `DoMenu` reads
   `fn MenuItemTag( _mHelp, itemID )`; a later change to a Help item finds it by its tag (`StudioHelpItem`). Never
   rely on an item's place in a menu macOS also fills (Help; the application menu).

**An associated part empty, its Dropdowns empty, the driver full** (2026-12-06, MyNW on an ALS with security on). The
page asked for its lookups, its records and its associated part's records before the app had a token: all four were
refused ("Sign in first"). After the sign-in AppDataDone asked again only for the driver's records. Nothing showed an
error, and the code read correctly. The app's own log (isLoggingOn: each request, response and answer) found it in one
run. **Guard:** after a sign-in the page asks for everything again (`AppPageRequestLookups`, `AppDataList`,
`AppPartsRequest`); `check_app_pages.py` checks it in every edition. When a run disagrees with the code, ask for the
log before reading the code again.

**"cannot take the address of an rvalue of type 'BOOL'"** (2026-12-08, the Studio's build: Derived Attributes.incl and XIB
Generator.incl). `MutableDictionarySetObjectForKey( field, @YES, @"derived" )`: FB translates a bare `@YES` as `&YES`;
inside a literal (`@{ @"a":@YES }`) it is fine. **Guard:** `fn NumberWithBool( YES )`; `fblint` reports `@YES` / `@NO`
outside a literal.

**"Bad factor in expression ... 'fabs'"** (2026-12-10, the author's build of MyNW: Display Formats.incl). C's math library
is not FB: `fabs( n )` in FB code stops the translator, and fblint (which checks toolbox names, not C's) let it through;
App Tests.incl had three more, the FlightPlanner sample's rules one `fabs` and four `fmod`. **Guard:** FB's own `abs` (integer or floating point); C's only inside a
`BeginCFunction`. `fblint` now reports `fabs`, `fmin`, `fmax`, `fmod` and the like outside C.

**The same record in two layouts, saved as two records** (2026-12-08, found by reading the Save before the author met it:
an Invoice header and footer, the Order twice on one page). Each editable Form was its own operation: the footer an
update of the record the header had just updated - a second call, refused on the server for its stale S_CheckSum - and
on a new record the footer had no key, so its fields were dropped. And the drop proposed no link for the same entity
under a Detail, so the footer showed the first record of all, not the header's. **Guard:** one record, one operation
(`PageEditsMergeForm`); a part with no link shows every record, so check what the drop proposes for each display.

## Checking what can be checked here

13. **GNUstep cannot check modern Objective-C**: its runtime has no `@[...]`, `@{...}` or `dict[key]`, so compiling
    our Cocoa against it gives only noise. The first real check is the author's build. **Guard:** keep C small; say it
    is unbuilt; expect the first Build Log to find something.
14. **What the manual leaves open is a question, not an assumption.** `def fn ... using` with a value back, `kCFNull`
    without an include, FB's functions across windows: `src/MacTests/Fn Pointer Test.fb` and `FB Wrappers Test.fb`
    answer them before the runtime's C is rewritten in FB.

15. **A script's background server outlived Stop** (2026-12-11, Start.command, caught by the check here). In
    `( cd "$RUN" && nohup python3 server.py & echo $! > .pid )` the `&` puts the whole `cd && nohup ...` list in the
    background, so `$!` is a subshell's process, not the server's: Stop killed the subshell and the server ran on.
    **Guard:** `cd "$RUN" || exit 1;` on its own, then `nohup ... &`; the check asserts the server's port is free
    after Stop.
16. **GNU `xargs` runs its command with no input; macOS's does not** (2026-12-11). `find ... | xargs -0 ls -dt` with
    nothing found listed the current folder on Linux, so Start "found" an app. **Guard:** scripts for the Mac use a
    `while read` loop, not `xargs`, and are run here too (`check_web_app.py`), where GNU's behaviour shows such slips.
17. **`curl` to 127.0.0.1 through a proxy** (2026-12-11): a proxy in the environment made a local server look down.
    **Guard:** `--noproxy 127.0.0.1,localhost` in the scripts' checks for a local address.

## Releases and the site

15. **The TEST licence key is a back door.** Its private half is in this repository, so a release that trusts it lets
    anyone sign a Professional licence. **Guard:** `tools/make_dmg.sh` refuses a release with it (`--test` only).
16. **The site promised what was not built** (2026-11-28): "you write rules as plain sentences, and App Builder checks
    them" while the Rules page was Planned; registration buttons for an unreleased app; a link to an address that did
    not answer yet. **Guard:** planned things in the future tense or marked; `APP_BUILDER_RELEASED`; links to what is
    live.
16a. **A runtime fix reaches an app only through Generate App and a build** (2026-12-04): the Northwind DMG was made
    from an app built today from source generated on 26 November, without the new database code, so the downloaded
    app found no data. Pulling the repository changes `src/Runtime`, not the projects. **Guard:**
    `tools/make_example_dmg.sh` refuses when a runtime file in the generated source differs from `src/Runtime`, or
    when a generated file is newer than the built program.
16b. **FB's translated runtime published in the site's example zips** (2026-12-11): a site build on the Mac zipped each
    example folder as it was, with FB's `build_temp_<Project>/` (`_0_TranslatedRuntime.a`: FB-team code, no
    redistribution licence) and the built `.app`; Responsive Window's zip went from 13 KB to 6 MB, and the merge put it
    on the site. A build here, where nothing is compiled, never shows it. **Guard:** `make_site.py` leaves out
    `.gitignore`'s build output (`SKIP_PATTERNS`); `check_site.py` zips a folder holding it and expects only the source.

## The author's Mac

17. **Ports already taken** (2026-11-28): Apache on 8080, PHP-FPM on 9000 - common with Homebrew PHP. Our FastCGI
    programs moved to 9010; nginx runs from its own folder so its default site (8080) is never loaded. **Guard:** check
    `lsof -nP -iTCP -sTCP:LISTEN` before assuming a port is free.
18. **Homebrew paths differ** (`/opt/homebrew` on Apple silicon, `/usr/local` on Intel). **Guard:** `$(brew --prefix)`.

## Working here

19. **Edit scripts that match text must fail loudly.** Every scripted edit asserts its anchor first; several times an
    anchor did not match (indentation, a `·` written as a character, not an escape) and the assertion stopped the
    script before half a change was written.
20. **Search case-insensitively before saying "none left"** (the Enterprise rename): `grep -i`.
22. **A build that "succeeded" but compiled only `_1_Studio_for_FB.m`** (2026-11-29). The project's `data.fbproj` had
    been emptied on the Mac after the update (the FB editor again), so FB built the main program alone - no error, no
    resources. **Guard:** `tools/update.sh` counts the project's files and refuses to go on with too few; open the
    project by double-clicking the `.fbeproj` in Finder and look at its file list before building; a Build Log that
    compiles one or two parts built nothing.
23. **"Quoted string expected" in a comment** (2026-11-29, the generated app). Inside a C block, FB's translator wants
    double quotes in pairs on every line - comments included. A quotation of the author that ran over two lines of a
    C comment stopped the translation. (In `//` comments and file headers, outside C, it does not matter.) **Guard:**
    `fblint` reports an unpaired double quote in a C block; keep quotations on one line there, or paraphrase.
24. **Read a Build Log's compile list before concluding.** FB builds incrementally: a build that compiles one part
    and links has reused the rest; it is not a build of nothing. (Lesson 22 was written too quickly; the real problem
    that time was a crash at launch.) **Guard:** when the app does not run, start it from Terminal
    (`.../Contents/MacOS/<App>`) or read the crash report before guessing.
21. **The same Build Log after a merge** (2026-11-29). The pull request had been merged before the fix was pushed, so
    `main` did not have it. **Guard:** the hand-over names the latest commit; `tools/update.sh` prints the commit it
    reached; they must match.
25. **One flush for a batch, not one per row** (2026-12-07, `imagery/save-all`). The first version flushed after each
    operation: LogicBank then judged a new order made Ready before its lines existed ("Empty Order"). **Guard:** build
    every row of a Save with autoflush off, refer to a new parent through the relationship, flush once, then commit
    (`tools/check_save_all.py`: a Ready order with new lines in one Save).
26. **Look in ALS's own samples before building on ALS** (2026-12-07). The author: "there may be a demo in
    ApiLogicServer called B2B endpoint". It is there (`ServicesEndPoint/OrderB2B`, `RowDictMapper`: a message's rows
    added to the session, the rules at the commit) - the same mechanism as our endpoint, found after it was built.
    **Guard:** before an ALS extension, search the installed `api_logic_server_cli/prototypes/` (nw, basic_demo) for
    the idea, and say in the feature doc what the sample does and what ours adds.
27. **"Redefined variable ... BOOL yes"** (2026-12-08, Page Parts.incl, the Studio would not translate). FB names are
    not case-sensitive: a local `yes` is FB's constant `YES`. fblint's keyword list (the headers' *Key Words*) has no
    constants, so it passed. **Guard:** fblint also refuses `yes`, `no`, `true`, `false`, `null`, `nil` as names.
28. **"Unknown function ... AppPageRefresh"** (2026-12-08, the generated App Pages.incl). A new branch of AppDataDone
    called AppPageRefresh, generated further down the same file: FB needs definition before use, and fblint only
    checked that a function exists somewhere. **Guard:** fblint reports a local fn called above its definition in the
    same file (no `def fn` prototype before the call); `check_app_pages.py` runs it on the generated files.
29. **"Could not launch "MyNW.app" at this path"** (2026-12-11, the generated web app, Run in the FB editor). The build
    succeeded; FB builds `<project>.app/Contents/MacOS/<project>`, but the copied `Info.plist` template named the
    executable `WebApp`, so macOS found no program to launch. **Guard:** Generate Web App sets `CFBundleExecutable` to
    the project's name every time (`WebGenNameInfoPlist`); `check_web_app.py` checks it, and that the template names
    its own project's executable. A copied Info.plist always follows the project it lands in.
30. **A crash in `objc_autoreleasePoolPop`, the web page unstyled** (2026-12-11, the Professional web app, ALS running
    or stopped). The Build Log had warned: "'__bridge_retained' casts have no effect when not using ARC". FB compiles
    Objective-C without ARC; the cast retained nothing, so `CFAutorelease` released an autoreleased dictionary twice,
    and the run loop's pool crashed right after the page's HTML went out. A compiler warning in our C is a bug until
    shown otherwise. **Guard:** `fblint` reports `__bridge_retained` / `__bridge_transfer`; keep an object with
    `CFBridgingRetain` (a real retain) and release it once; return what is already autoreleased with `__bridge`.
31. **"-[__NSArrayM intValue]: unrecognized selector", in `WebCommonAttributes`** (2026-12-11, the Professional web app,
    the first page with a table). One property name meant two things: a table keeps its column list under `columns`,
    and the web Form's layout (2 or 3 columns) put its count under the same name; the common attributes read
    `columns` as a number on every widget, so the table's array was sent `intValue`. **Guard:** a property read as a
    number is read only for the widget kind that sets it (`WebCommonAttributes`: containers); `check_web_app.py`
    checks it. Before giving a widget a new property, grep the toolkit for the name.
32. **"Constant can't be redefined in line 410 of Model Tags.incl: productSupplierId"** (2026-12-11, a Professional
    desktop app). Names made by running words together can meet: the Product page's Supplier part ("ProductSupplier")
    and its field Id spelled the Product entity's own constant for SupplierId. **Guard:** a part's field constants keep
    an underscore between part and field (`_productSupplier_Id`), and `XibTagsUnique` writes any name met twice (FB
    names ignore case) as a comment, so a clash cannot stop a build. When code builds a name from two names, ask what
    else the same letters could come from.
33. **Not all dates had the date picker; an empty date came back as today** (2026-12-12, the Invoice page, Northwind
    from ALS). The column's SQL type was VARCHAR for OrderDate and ShippedDate, so the type said "text". And a date
    picker always holds a date: shown over NULL it displayed today, and Save wrote today back (an unshipped order
    "shipped"). **Guard:** the name is read when the type says text (`TypeMapTextHoldsDate`); a control that cannot
    be empty remembers what it showed for empty and gives NULL back unless the user changed it
    (`BindingDateLeftEmpty`). Ask of every control: what does it show for NULL, and what does Save send back?
34. **A Professional app with a Map crashed at launch in `RecordMapMake`, `-[NSView addSubview:]`** (2026-12-12, the
    first desktop Map run on a Mac; EXC_BAD_ACCESS at 0x155cc0 = 1400000, the map's tag). FB's tags run "1 through
    1000000" (the nibview page); the maps' tags started at 1400000, FB did not find the map by that tag and used the
    number as a view's address. **Guard:** new tag ranges stay under 1000000 (`_recordMapTagBase` = 980000); a view made
    by a statement is checked (`MKMapViewExists`) before it is used. The tiles (1100000) then crashed the Lite app the same way
    (`RecordTilesBuild`); they and the part navigators (50000000) moved under the limit, and `tools/check_tag_limits.py`
    fails on any new tag constant over it (row links, set in Cocoa only, are allowed).
