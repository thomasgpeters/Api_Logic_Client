# iOS Design: FutureBasic apps on the iPhone and iPad

Status: design (author, 2026-11-29). Nothing is built; see BACKLOG → iOS.

The author, 2026-11-29: "Brian says that FutureBASIC is not designed to do iOS applications. I'm wondering if you can
transform an application written in FutureBASIC into an iOS application with nib files ... It needs a different
runtime and event model, but since it's translating it to C, I'm not sure if it could be done."

## The short answer

FutureBasic cannot build an iOS app, and translating an FB app into one is the wrong route. The right routes are the
web (today, with the Web Toolkit), and a second target for App Builder that generates a native iPhone app from the
same model and the same rules. A third route, FB's logic compiled for iOS under a Swift interface, is an open question
only the FB team can settle.

## Why FutureBasic does not reach iOS

FB translates FB source to C and Objective-C and compiles it with clang against the macOS SDK. Its runtime (the
`window`, `menu`, `button`, `nibview` statements, `HandleEvents`, `on dialog`, the tag functions, the toolbox
wrappers for AppKit) is built on AppKit. iOS uses UIKit instead:

| Mac (AppKit, what FB uses) | iPhone (UIKit) |
|---|---|
| windows, many at once; a menu bar | one screen at a time, view controllers, navigation and tab bars; no menus |
| `NSTableView` (cell or view based, columns) | `UITableView` / `UICollectionView` (one column of cells) |
| mouse events, `on dialog` with control tags | touches, gestures, target-action, delegates |
| the app runs until quit | the system suspends and ends apps; state is saved and restored |
| `NSWindow` XIBs: `NSView`, `NSTextField`, `NSPopUpButton` | iOS XIBs or storyboards: `UIView`, `UILabel`, `UITextField`, `UIPickerView` |

A Mac XIB does not load on iOS; the class names, the control set and the layout rules differ. FB's event model has no
equivalent of view controllers and the app lifecycle. Porting the runtime means writing a second one, for UIKit: that
is the FB team's work and their decision, since the translator and the runtime are theirs (and their toolbox files may
not be copied: `CLAUDE.md`, Licensing).

## What does carry over

An app App Builder generates has three layers, and only one of them is tied to AppKit:

| Layer | Built on | iOS |
|---|---|---|
| The model: entities, attributes, keys, relationships (`Model.json`, `Design.json`, `Pages.json`) | data | carries over unchanged |
| The rules (`Rules.json`, their sentences) and the data runtime (SQLite, the DataObject builder, LogicBank for FutureBasic) | SQLite, CoreFoundation, Foundation | the frameworks exist on iOS; the FB code does not run there |
| The screens and events (XIBs, App Shell, bindings) | AppKit, FB's runtime | rebuilt for UIKit |

The model and the rules are what matter, and they are data, not FB. That is the book's thesis (the model is the
source of truth, the code is disposable, `Domain-Driven-Design-Book` §20.4), and it is what makes route 2 work.

## Route 1: the web, today

The Web Toolkit (`design/Web Toolkit Design.md`) already serves FB apps to browsers behind nginx. An iPhone opens one
in Safari, and *Add to Home Screen* makes it look like an app (its own icon, full screen, no address bar).

- **What it takes:** pages that fit a phone (one column under a breakpoint, controls large enough to touch); a web
  app manifest and icons; checking each widget on an iPhone (the date fields, the tables, the dialogs).
- **What it gives:** every FB web app on every phone, with no App Store, no Apple Developer membership and no new
  runtime. The Mac (or a hosted Mac) is the server.
- **What it does not give:** working offline, the App Store, the phone's own features beyond what Safari allows.

## Route 2: App Builder generates an iPhone app

App Builder already generates a Mac app from a model. An **iOS target** generates a second app from the same project:

- **Language and interface:** Swift and SwiftUI (Apple's current way, the shortest code to generate, light and dark
  mode for free). UIKit with generated XIBs is possible (App Builder's XIB generator already writes Mac XIBs), but
  SwiftUI is plainer to generate and to read; the choice is open (below).
- **Screens:** from the same `Design.json` and `Pages.json`: each entity's List as a list with search, its Form as a
  form, a lookup as a picker, related lists as navigation. The page designer's pages become the app's tabs.
- **Rules:** generated as Swift from the same rules. This is where the neutral expression language
  (`design/AI Assistant Design.md`) pays: one rule written once, generated as FutureBasic, as Python for API Logic
  Server and as Swift. The FB bodies the Rules page writes today do not translate; the neutral expressions will.
- **Data:**
  - *Lite (on the phone):* the app's own SQLite, with the rules running in it (a Swift port of LogicBank for
    FutureBasic's engine, held to the same reference and scenarios: `tools/logic_reference.py`).
  - *Professional (a client):* the phone talks to API Logic Server over JSON:API and the rules run on the server,
    as the Mac's Professional app does. The fit is best here: no engine to port, one set of rules for every client,
    the server's sign-in and security.
- **The project:** an Xcode project (`FBapp-iOS/`), generated beside the FB one, built in Xcode, not in FutureBasic.
  The generated code is ours; nothing of FB's goes into it.
- **The Studio:** Generate > Generate iOS App, an edition decision (below). App Builder stays an FB app on the Mac.

What this is not: a translation of the developer's own FB code. Code the developer wrote by hand in the Mac app
(`Rules.incl`, `EventHandlers.incl`, their own windows) does not come along; it is rewritten in Swift, or kept as rules
on the server.

## Route 3: FB's logic compiled for iOS (a question for the FB team)

FB writes its translation to disk before clang compiles it (a Build Log names `_1_Studio_for_FB.m`). If the
translation of a logic-only module (the SQL Generator, LogicBank for FutureBasic, with no windows) compiles with the
iOS SDK, it could be linked into an iOS app as a static library under a Swift interface.

Unknowns, each a question for Brian and Bernie (or Raul and Ken):
- whether the translated code depends on FB's runtime library, built for macOS only;
- whether the toolbox wrappers it calls (CFString, CFArray, SQLite) compile for iOS as they are;
- whether FB's licence lets the translated code and any runtime part it needs ship inside an iOS app.

An experiment, on the Mac, before the conversation: build `src/LogicBankExample` in FB, take the translated `.m` files
from its build folder, and compile them with `xcrun -sdk iphonesimulator clang -c -fobjc-arc`. The errors say what
the translation needs. Nothing of it is committed or shipped.

Even with a yes, route 3 gives the logic only; the screens are still rebuilt (route 2 or by hand).

## Recommendation

1. **Now:** route 1. Make the Web Toolkit's pages fit a phone, and the Orders example its first test on an iPhone.
2. **Next, after the neutral expression language:** route 2, Professional first (the phone as an API Logic Server
   client), then Lite (the engine ported to Swift).
3. **Meanwhile:** route 3 as a conversation with the FB team, with the experiment's result in hand.

## Decisions for the author

- Swift and SwiftUI, or UIKit with generated XIBs.
- Which edition generates iOS apps (Professional only, or a third, Mobile).
- iPhone only, or iPhone and iPad (the iPad can show the List and the Form side by side, as the Mac does).
- Publishing: the App Store needs the Apple Developer Program (parked: BACKLOG → Licensing, 4c); TestFlight for testers.
