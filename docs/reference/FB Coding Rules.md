# FB Coding Rules

Rules for every FutureBasic file in this repo **and every file the generator
writes** (`<project>.fb`, `Model Tags.incl`, the copied runtime). They target
FB 7.1.x. Each rule cites where it comes from, and each was learned from a
real build failure or the current reference.

Check them with:

```bash
python3 tools/fblint.py --headers ../FutureBasic_Documentation/Toolboxes/Headers src
python3 tools/fblint.py ~/Library/Application\ Support/Api_Logic_Client/workspace/<project>     # a generated project
```

## Functions

1. **A function that returns a value declares its type.**
   `local fn Name( x as long ) as CFStringRef` or `CFStringRef local fn Name( x as long )`.
   Returning a value (`end fn = x`, `exit fn = x`, `return x`) from an untyped
   function is a translator error since FB 7.1.4; untyped functions are `void`,
   and FB no longer adds an implicit `long` / `return 0`.
   *Source: reference `fn_userfunction.html`; release notes 7.1.4.*
2. **A function that returns nothing is `void local fn`** (preferred) or untyped.
   Its result can't be used in an expression ("function is procedure with no return value").
3. **Define before use.** A function must be defined (or prototyped with
   `def fn`) above its first call; in a project, `data.fbproj` order is the source order.
   *Source: `fn_userfunction.html`, `def_fn_prototype.html`.*

## Comments

4. **Comments are `//`, `/* */`, `///` or `rem` — never `'`.**
   `'` comments were deprecated in FB 7.0.25 and the current translator reads
   `'` as a character literal ("Unknown variable … ''").
   *Source: `rem.html`; release notes 7.0.25.*
5. **No `'~'1` divider/bookmark lines.** Dropped in FB 7.0.24. The FB editor
   converts them when it opens a file, so they only fail in files that were
   never opened in the editor — exactly what generated and freshly pulled files are.

## Projects vs single-file programs

6. **`#build` only works in single-file programs** (`.fb`/`.bas`). In a project,
   put compiler options (e.g. `-lsqlite3`) in Build Settings.
7. **Single-file programs bundle resources with `include resources "File.xib"`**
   and other source with `include "File.incl"` (paths relative to the including file).
   *Source: `include.html`.*
8. **A project's Build Settings must name an SDK the Mac has** (`Settings2.plist`: `BaseSDK`,
   `Architecture`, `MinDeployment`). With `BaseSDK` 13.1 on a Mac whose Xcode has only the 26.2
   SDK, FutureBasic 7.0.38 *crashed* while building instead of reporting an error. Keep our
   project settings like a project the FB editor creates today: `src/CleanApp` is that reference
   (Apple Silicon, SDK 26.2, macOS 15.0, no precompiled header). When Xcode moves on, create a
   new project in the FB editor and copy its values.
   *Source: the author's build, 2026-11-24; `src/CleanApp/CleanApp.fbeproj/Settings2.plist`.*
9. **FutureBasic's own headers are included from source, never listed in the project.**
   `include "NSLog.incl"` / `include "Tlbx XML.incl"` at the top of the first source file (as FB's
   examples do) makes FB find them in its Headers folder. Listed as project items in `data.fbproj`,
   FB looks for the files beside the project; with no such file, FutureBasic 7.0.38's translator
   *crashes* (reads a null text). A fresh clone has no such files, so it crashed at every commit.
   `fblint` reports any project item that is not beside the project.
   *Source: the author's builds of a fresh clone, 2026-11-24; FB Examples (`include "NSLog.incl"`).*

## Toolbox calls

7a. **FutureBasic and FB's Cocoa toolbox first; Objective-C or C only for what the toolbox does not offer** (author,
    2026-12-05: "we need to use FutureBASIC and the toolbox calls to Cocoa before writing any Objective-C or C code").
    Look in `Toolboxes/Headers` (`CocoaUI/View.incl`'s events: `_viewDrawRect`, `_viewMouseDown` / `Dragged` / `Up`,
    `_viewMenuForEvent`, the dragging events; `BezierPath.incl`; `TableView.incl` ...) before writing a
    `BeginCFunction` block; when one is still needed, its header comment names the gap it fills. Existing blocks are
    ported as they are touched (`BACKLOG.md`).
8. **Verify every toolbox name and signature in `Toolboxes/Headers`** of
   FutureBasic_Documentation, not from memory. Statement syntax (`tableview`,
   `nibview`, `button`, `alert` …) is in each header's opening comment.
9. **Cast CF types where a header takes `ObjectRef`**, e.g.
   `fn ObjectClassName( (ObjectRef)dta )` — otherwise clang warns
   "incompatible pointer types … to parameter of type 'id'".
10. **`View…` functions take a view tag, never a window tag.** For a window's
    content view use `_windowContentViewTag` (it refers to the current output
    window). Passing `_window` fails at run time: "Invalid tag. Control 1 does
    not exist in window 1. (ViewSetAutoresizesSubviews)".
    *Source: `CocoaUI/Window.incl`.*
9a. **Cast what a lookup hands back into a mutable variable:** `DictionaryObjectForKey`, `ArrayObjectAtIndex`,
    `ArrayFirstObject` / `ArrayLastObject` and the Kept fns return a plain `CFTypeRef`; assigned to a
    `CFMutableArrayRef`, `CFMutableDictionaryRef` or `CFMutableStringRef`, clang warns "discards qualifiers". Write
    `list = (CFMutableArrayRef)fn DictionaryObjectForKey( d, @"key" )`. `fblint` reports the uncast assignment.
    *Source: the author's Build Log, 2026-12-02 (four warnings in Rules Model / Rules Page).*
11. **`alert` button titles are an array:** `@[@"Delete", @"Cancel"]`.
12. **Don't use `end` to quit a Cocoa app** — it calls `exit(0)` without cleanup.
    *Source: `end.html`.*

## Data access

13. **`sqlite3_open` creates an empty database when the file is missing** and
    still returns OK. Create the schema first (or check the tables exist),
    otherwise every query fails to prepare and the statement is NULL.
14. **Keep queries and schema in step.** A column a query selects but the table
    lacks fails the whole prepare ("no such column"). Upgrade existing
    databases with `ALTER TABLE … ADD COLUMN …` (it fails harmlessly once the
    column exists).
15. **Log the reason when a prepare fails:**
    `NSLog( @"statement is NULL: %@\nSQL: %@", fn SQL3ErrorMsg( db ), sql )`.
16. **Numbers arrive as NSNumber, nulls as NSNull** (SQLite REAL/INTEGER columns,
    ALS JSON). Show them with `ControlSetObjectValue`; `ControlSetStringValue`
    expects a string.

18. **SQL is parameterized.** Build statements as dictionaries and generate SQL
    with `?` placeholders (Test_Xib_View's `DataObject*.incl`: Select / Insert /
    Update / Delete builders); bind values in placeholder order with one binder
    (`SQLBindValues`). Text binds with length `-1` (SQLite counts UTF-8 bytes);
    `IS NULL` filters have no placeholder. UPDATE and DELETE without a filter are refused.

## Language details that bite

19. **`local mode` before a `local fn`** makes the `dim`s that follow local to that
    function and hides globals inside it; executable statements placed between
    `local` and `local fn` never run. *Source: `local.html`.*
20. **A CF dictionary cannot hold NULL** (`CFDictionaryAddValue( d, key, NULL )`
    crashes with CFType callbacks) — pass `@""` or leave the key out.

21. **Never name a variable or parameter after an FB keyword.** `record`, `text`,
    `resources`, `date`, `time`, `mode`, `window`, `button`, `line` are keywords
    (`Toolboxes/Headers/Key Words`, 350 of them); as names they fail with "Bad factor
    in expression" or "Bad name" wherever FB parses them. Use `aRecord`, `textValue`,
    `resourceDict`.
22. **`for x in` needs an array variable.** `for word in fn Split(…)` and
    `for key in @[ … ]` fail ("Arithmetic variable expected"); assign the array first. A cast is an expression too:
    `for link in (CFArrayRef)links` fails the same way (2026-12-11) - `CFArrayRef linkList = (CFArrayRef)links`, then
    `for link in linkList`. `fblint` reports each.
23. **Toolbox overloads: use the active declaration.** Headers keep planned
    signatures inside `#if 0` blocks (e.g. `ERROR_PARAM` versions with `@err`);
    only the `#else` branch is compiled. `FileManagerRemoveItemAtURL( url )` and
    `FileManagerCopyItemAtURL( src, dst )` take no error parameter today.
24. **FB source listed as a resource is compiled.** A `.incl` in a project's
    `resources` lines is translated as part of the app — and a `begin globals …
    end globals` in it ends the implicit global scope, so every later global becomes
    "unknown". Bundle such files as a folder (`resources "../Runtime"`).
25. **A parameter or local must not reuse a global's name.** A local fails with
    "Redefined variable", a parameter with "Redefined parameter" (FB 7.0.38:
    `local fn ALSProjectKeepCopy( projectName as CFStringRef )` - `projectName` is a Studio
    global, `My Globals.glbl`). A function *named* like a global is accepted. fblint checks both.
26. **The headers can be newer than the FutureBasic that builds.** FutureBasic_Documentation's
    headers list functions the author's FB does not have yet ("Unknown variable, command or
    Toolbox name"): `TextViewAppendAttributedString` (a "Convenience" function in `TextView.incl`) -
    append to `fn TextViewTextStorage( tag )` with `MutableAttributedStringAppendAttributedString`
    instead. fblint keeps each one found by a Build Log in `NEWER_THAN_FB`, with its way round.
27. **Every `NSLog` is gated on `isLoggingOn`** (author, 2026-11-26): `if ( isLoggingOn ) then NSLog( ... )`,
    errors included, in hand-written code and in everything the generator emits. `isLoggingOn` is `NO` by default and
    belongs to the app: declared in its own globals file (generated apps: `App Globals.glbl`, a template written once;
    App Builder: `My Globals.glbl`; the examples: their `.glbl`), so the developer turns logging on in one place.
    Modules (the SQL Generator, LogicBank for FutureBasic, the runtime) use it but never declare it. fblint reports an
    ungated `NSLog`; single-file `.fb` tests, whose output is their log, are exempt.

- **Mutable variables from getters need a cast.** `fn DictionaryObjectForKey` and
  `fn ArrayObjectAtIndex` return `CFTypeRef` (`const void *`); assigning one to a
  `CFMutableArrayRef` / `CFMutableDictionaryRef` variable makes clang warn "discards
  qualifiers". Cast — `list = (CFMutableArrayRef)fn DictionaryObjectForKey( d, @"k" )` —
  or declare the variable `CFArrayRef` when it is only read.
- **`-lsqlite3` in Compiler Options** is passed to every compile step too; add
  `-Wno-unused-command-line-argument` to the same field (as Test_Xib_View does) or each
  source file warns "'linker' input unused".

- **Counts are unsigned: `for i = 0 to (long)fn ArrayCount( x ) - 1`.** `ArrayCount`,
  `DictionaryCount`, `StringLength` return `NSUInteger`; for an empty `x`, `0 - 1` wraps to a huge
  number and the loop runs, reading item 0 of an empty array (the generated app's first run,
  2026-11-24: `index 0 beyond bounds for empty array` in `DataExecute`). Cast to `long` first.
  `fblint` reports the uncast form.
- **Use the CF type names** (`CFStringRef`, `CFDictionaryRef`, `CFMutableArrayRef`, `CFURLRef`,
  `CFDataRef`, `CFNumberRef`, …). FutureBasic 7.1.6 calls them deprecated in favour of `StringRef`,
  `DictionaryRef`, … (a warning in the editor: "'CFStringRef' deprecated, use 'StringRef'"), but
  FutureBasic 7.0.38 does not know the newer names ("Unknown variable type … URLRef", 2026-11-24);
  the CF names build in both. **Decision (author, 2026-12-06): keep the CF names** - the free
  modules are built by FB list members who may be on an older FB; the warnings are harmless.
  `fblint` reports the newer names. Prefer the Cocoa wrapper *functions* still: `DictionaryObjectForKey`, `MutableArrayAddObject`, … over `CFDictionaryGetValue`,
  `CFArrayAppendValue`, …; `CFRelease` only what a `CF…Create` call returned.
- **`ObjectRef` parameters need a cast** (`fn ObjectIsEqual( (ObjectRef)a, (ObjectRef)b )`): a CF
  value passed uncast makes clang warn. fblint reads the parameter types from the headers and
  reports every uncast argument.
- **Cocoa collections refuse NULL.** `MutableDictionarySetObjectForKey( d, NULL, k )` raises
  an exception — guard optional values, or store `NSNull` for SQL NULL.

- **Code that updates one window from a menu command sets that window as FB's output window first** (2026-11-28, a
  crash on Licence...): a command can open another window and leave it current, and FB's tag functions (`ViewIsHidden`,
  `TableViewSelectedRow`, `MenuItem...` on views) then look there. Note `window( _windowOutput )`, call
  `WindowSetOutput( _window )`, do the work, and put the old one back (`StudioUpdateCommands` does this).
- **Replacing an object in a dictionary (or an array) frees the old one when nothing else holds it** (2026-11-27,
  a crash in `AppPageChooseRow`): `old = fn DictionaryObjectForKey( d, key )`, then `MutableDictionarySetObjectForKey(
  d, new, key )` leaves `old` pointing at freed memory. Copy it first (`old = fn ArrayWithArray( old )`, autoreleased:
  alive for the rest of the event), or keep it with the module's Kept fn if it must outlive the event.
  It hides behind setter functions too (2026-11-28, a crash in the Web Toolkit's `WebTableRefresh`): a record taken from
  a table's rows (`WebSelectedRecord`) is freed by `WebSetRows` on that table. Read what you need from it - its key
  values - before the setter runs.

- **A view loaded with `nibview` is found through FB, not Cocoa** (2026-11-28, the splitter): it is the nib's own
  `NSView`, whose tag FB keeps in its own records, so Cocoa's `viewWithTag:` never finds it. Hand such views to C
  from FB (`fn WindowViewWithTag( window, tag )`).
- **In a C block, double quotes in pairs on every line - comments too** (2026-11-29: "Quoted string expected" on a C
  comment that quoted the author over two lines). Keep a quotation on one line there. `fblint` reports it.
- **No line may start with a colon, even in C** (2026-11-29, the Studio's build: clang "expected ':'"): FB's translator
  treats a leading `:` as a statement separator and drops it, also inside `BeginCFunction` blocks. A `? :` written over
  several lines loses its colons. Keep the expression on one line, or write `if` / `else`. `fblint` reports it.
28. **A Help menu item is found by its tag, not its place** (2026-12-05). macOS adds its own items to the top of the
    Help menu while the app runs, and the item number FB passes to the menu handler is the item's place in the menu, so
    a Help command arrives as another number. Give each Help item its number as its tag when it is made
    (`MenuItemSetTag( _mHelp, _iX, _iX )`), switch on `fn MenuItemTag( _mHelp, itemID )` in the handler, and find the
    item by `fn MenuIndexOfItemWithTag( _mHelp, _iX )` to change it later (LESSONS 12f).
29. **Strings are NSString objects, never Pascal strings** (author, 2026-12-05: "we do not want to use Pascal strings
    because of the limit of 255 characters"). Every string literal has the `@`: `@"Elif"`, not `"Elif"`; a list of
    values is an array of them, `@[ @"Hello", @"there" ]`. Variables and parameters are `CFStringRef` (or
    `CFMutableStringRef`), never `Str255` / `Str63` / `Str31` / `Str15`, and there are no `$` names (`a$`, `left$`,
    `mid$`, `str$`): use the `String...` functions (`fn StringSubstringWithRange`, `fn StringWithFormat`,
    `fn StringIntegerValue`, ...). An NSString has no length limit (a base64 image is thousands of characters).
    Where FB itself needs a Pascal string: the mode of `open` (`open "R", ...`), a field of a fixed-size record
    (`begin record` ... `end record`, written to a file as bytes; convert to and from CFStringRef at the record's
    edge), and the file name of `include` / `library`. Anywhere else the line says why: `// a Pascal string: <why>`.
    `fblint` reports a literal without `@`, a `Str` type outside a record, and a `$` name.

30. **No member read straight off a fn's result** (2026-12-10). `fn WindowContentRectForFrameRect( w, frame ).size.height`
    stops the translator: "Comma expected; too few items in line". Assign the result to a local, then read the local:
    `CGRect contentFrame = fn WindowContentRectForFrameRect( w, frame )`, `contentFrame.size.height`. `fblint` reports it.

- **`@YES` / `@NO` only inside a literal** (`@{ @"a":@YES }`, `@[ @NO ]`). Passed on its own to a function
  (`MutableDictionarySetObjectForKey( d, @YES, @"key" )`) FB writes `&YES`, and clang stops: "cannot take the address of
  an rvalue of type 'BOOL'" (2026-12-08). Write `fn NumberWithBool( YES )`. `fblint` reports it.

## Deprecated — don't write these

| Don't | Use | Since |
|---|---|---|
| `globals "file"` | `include` / project file order | 7.0.32 |
| `proc "Name"` | `@fn Name` | 7.0.34 |
| `defint`/`defsng`/`defdbl`/`deflong`/`defstr` letter ranges | declared types | 7.0.33 |
| `index$` arrays | CFArray / `mda` | 7.0.32 |
| `TextLabelWithTag`, `TextLabelExists` | `TextFieldWithTag`, `TextFieldExists` | 7.0.35 |
| `CFArrayRef`, `CFDictionaryRef`, … in CocoaUI calls | `ArrayRef`, `DictionaryRef`, … (both work for now) | 7.1.5 |

## Files

17. **FB source uses CR line endings**; XIB and JSON use LF. The generator
    converts its FB output to CR (`AppWriteSource`).

## Style (2026-11-27)

The FutureBasic editor indents the code and colours it as it shows it, so these rules are for what stays in the file:
how it reads to someone who opens it in another editor (VS Code, GitHub, a diff). They hold for hand-written and
generated code alike, and `fblint` reports each one ("style: ...").

- **A header in every file:** a comment at the top naming the file and saying what it holds -
  `/* *   Name.incl - what it is ... */`. Files shared publicly (the runtime, the free modules, the examples) add the
  Imagery banner and the licence line. Generated files may start with a `//` line instead.
- **Spaces inside the parentheses of a call and of a condition:** `fn ControlSetStringValue( tag, text )`,
  `if ( isLoggingOn ) then`, `while ( i < n )`; none before the parenthesis: `fn Name( a )`, not `fn Name (a)`.
  An empty call stays `fn Name()`; a cast stays `(long)fn ArrayCount( x )`.
- **No tabs:** spaces only. Lines that line up (constants, `case _x : ...`, declarations) are lined up with spaces.
- **A space after `//`**, and no trailing spaces.
- **No commented-out code:** delete it; git keeps it. Comments that show an example (`// Name = Column(...)`) stay.
- **Names:** functions in PascalCase with their file's prefix (`Shell...`, `Record...`, `AppPage...`); globals start
  with `g`; constants with `_` (`_shellNavWidth`); locals in camelCase. Not checked by `fblint`; followed throughout.
- **Two blank lines between functions; a comment above each that is not obvious from its name**, saying what it is
  for, in plain words.
- Not checked: `cln` lines and `BeginCFunction` blocks (Objective-C / C, written as Apple's code is), the FB editor's
  own CleanApp project, and FutureBasic's `Tlbx` files (the FB team's code).

## Headers newer than the author's FutureBasic (2026-11-27)

FutureBasic_Documentation's `Toolboxes/Headers` can be newer than the FutureBasic on the author's Mac. `Tlbx Security.incl`
(dated 2026-05-05 in the documentation) is missing from the author's install, and including it stopped the Studio's
build with "Missing or invalid source file ... (error 1234 for Tlbx Security.incl)".
- **Check the date** at the top of a `Tlbx ... .incl` header before including it. Headers dated 2026 may not be in the
  author's FutureBasic.
- **For a framework the author's FutureBasic may lack,** declare the few calls needed in a file of our own:
  - `include library "<Framework>"`;
  - a `BeginCDeclaration` with the framework's `#import`;
  - `system` constants and `toolbox fn` declarations, written from Apple's headers.

  Example: the "Security declarations" at the top of `src/AppBuilder/Licence.incl`. Put such declarations in a file the project already lists: an editor with the project open does not see a newly added project file (2026-11-27). Never also include FB's own header for the same framework: the
  declarations would clash.
- **No `#define` for a type the imported header defines** (`#define SecKeyRef as ptr` beside `#import
  <Security/Security.h>`). FB emits its own C `typedef` for it, and clang stops: "typedef redefinition with different
  types". Use the plain type (`ptr`, `CFStringRef`) in the declarations and the code (2026-11-27).
- **`NSLog` needs `include "NSLog.incl"`,** and a name from a `Tlbx` header FB's own examples include by hand
  (`Tlbx CFDateFormatter.incl`'s `CFDateFormatterRef`, `Tlbx MapKit.incl` ...) needs that header. The SQL Generator's
  files include `NSLog.incl` themselves, so an app without them (the LogicBank and Web Toolkit examples, the web
  template) includes it in its globals. `fblint` reports a name from an opt-in header the project never includes
  (2026-11-27: the Web Toolkit example stopped at 44 "Unknown statement 'NSLog'" errors).
- **Our file names never start with `Tlbx`** (author, 2026-11-27). `Tlbx ...` is FutureBasic's name for a toolbox: a header
  that wraps a C or Objective-C library or framework for FB. Our own files are named for what they do (`Licence.incl`,
  `SQLite Access.incl`). A real toolbox of ours, an FB wrapper over a C library such as nlohmann/json, could carry the prefix.
- **A C function FB calls is declared in `BeginCDeclaration` and defined in `BeginCFunction`** (2026-11-27: "call to
  undeclared function 'StudioFindView'"). FB compiles a project in several chunks; only the declarations (the shared
  header) reach them all. Put the prototype in a `BeginCDeclaration` block, the body in `BeginCFunction`, then the
  `toolbox` line, as FB's reference shows. `fblint` reports a `toolbox` C function with no declaration.
- **FB's `ViewWithTag` looks only in its current output window** (2026-11-27: "View does not exist ... tag: 40100", a
  generated app's info button, clicked). When an event arrives, that is not always the app's window. Find a view by tag
  with `ShellFindView` (runtime, `App Shell.incl`) or `StudioFindView` (App Builder, `Branding.incl`): Cocoa's
  `viewWithTag:` across the app's windows, controls inside XIB parts included.
- **A box in a XIB has no tag FB can find** (2026-11-27, the Studio's cards: "View does not exist ... tag: 110"). NSBox
  is not a control; a tag set on it in Interface Builder never reaches it. Find the box from a control inside it that
  has a tag, walking up its superviews (`StudioCardAround`, Branding.incl).
- **A record is not declared with a global record as its value** (2026-11-27, the Studio's heading): FB translated
  `CGRect r = gStudioHeadingFrame` as `CGRect r = &gStudioHeadingFrame`, a clang error. Keep the global's parts as
  numbers (`CGFloat gStudioHeadingLeft`), or read the value where it lives (`fn ViewFrame`). `fblint` reports it.
- **A global does not keep its value alive** (2026-11-27: the Studio crashed in `LicenceFeaturesOf` on Generate App).
  - FB's `CFDictionaryRef`, `CFStringRef` and the other CF types are plain pointers, so a global does not retain what it
    is given.
  - A value made for the moment is freed when the event ends: a parsed JSON object, a formatted string, a number, text
    read from a file, a value taken out of such an object. The global then points at freed memory, and the next read
    crashes.
  - Keep such values with a "kept" function: it retains the new value and releases the old one. The modules have
    `LicenceKept` (the Studio), `DataKept` (the data runtime and LogicBank for FutureBasic) and `WebKept` (the Web
    Toolkit).
  - Values made with `fn MutableDictionaryNew` / `fn MutableArrayNew` are freed the same way: LogicBankExample crashed in
    `DataMemoryCopyAll` (2026-11-27), its in-memory database made with `fn MutableDictionaryNew` and kept in a global.
  - **First ask whether it needs to be a global** (author, 2026-11-27). A value used inside one function is a local
    (the Studio's old scratch globals - `resourceList`, `projectFolderURL`, `keyEnumerator` and the rest - are locals now).
    A global is for what a later event reads: the selected entity, the page's record, the rules, the theme.
  - `fblint` reports a global of an object type set from a `fn` and not kept. A line that is right as it is says why:
    `// within one event` (filled and emptied in one call chain, such as the rules engine's commit queue) or
    `// kept by <who>` (the model dictionary holds it). A file can say it once: `// kept by ShellKeepTheme (App Shell.incl): gTheme*`.
  - The theme's colours are kept by the runtime (`ShellKeepTheme`, when the window is built), so `Theme.incl` stays plain.

