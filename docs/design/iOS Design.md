# iOS Design: FutureBasic apps on the iPhone and iPad

Status: design (author, 2026-11-29). Nothing is built; see BACKLOG → iOS.

The author, 2026-11-29: "Brian says that FutureBASIC is not designed to do iOS applications. I'm wondering if you can
transform an application written in FutureBASIC into an iOS application with nib files ... It needs a different
runtime and event model, but since it's translating it to C, I'm not sure if it could be done."

## The short answer

FutureBasic cannot build an iOS app, and translating an FB app into one is the wrong route. The right routes are a
hybrid app (a native Swift shell around the FB Web Toolkit app on a server, with the phone's camera, location and the
rest through a bridge), and a second target for App Builder that generates a native iPhone app from the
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

## Route 1: the hybrid app (author, 2026-11-29)

The author: "We have to utilize the hybrid technologies so that there's a app shell that could be written in Swift or
C++ ... I don't want to use Wt for this, but we do want to use a shell that can support utilizing the iOS services such
as the camera and location services ... inside there will be the Web Toolkit FutureBASIC application that'll be hosted
on a server ... either the Lite edition, because the Web Toolkit is going to be free and open source, or the
Professional edition."

A small native app, the **shell**, is what the App Store distributes and the phone installs. Inside it, a web view
shows the FB Web Toolkit app served from a Mac. A **bridge** lets the FB app's pages use the phone: the camera, the
location, barcodes, Face ID, notifications. The FB app stays one FB program, on the server, for phones, tablets and
desktop browsers at once.

**Hybrid means the wrapper** (author, 2026-11-29): a native iPhone app around the FutureBasic web app. It is not a mix
of Lite and Professional; the wrapper is the same whichever edition runs on the server, and the two diagrams show it
with each. One wrapper serves the iPhone and the iPad (one universal app), and it always asks for the mobile pages: an
iPad's web view would otherwise ask for the desktop site, as Safari on an iPad does, where desktop mode is the person's
own switch, not something the app delivers (author, 2026-11-29).

![The hybrid iPhone app, with the Lite edition](Hybrid%20Lite.svg)

![The hybrid iPhone app, with the Professional edition](Hybrid%20Professional.svg)

For a first conversation (the FB team, a post), `Hybrid Simple.svg` has five boxes. The diagrams are drawn by
`tools/make_hybrid_svg.py` (edit the script, not the SVGs).

### The shell (Swift)

- **Swift and SwiftUI**, with Apple's `WKWebView`. Every iOS service is a Swift (or Objective-C) framework, so a
  shell in C++ would still need Swift or Objective-C around each one; Swift is the shortest path and what Xcode's
  templates and Apple's documentation use. Not Wt: Wt renders on its server, and the FB Web Toolkit already does that
  job.
- **One shell, configured, not one per app.** `Shell.json` in the Xcode project names the app, its icon and colours,
  the server's address, the hosts it may load, and the services it may use. A new app is a copy of the template with
  its own `Shell.json` and icon (App Builder can write both later).
- **What it does itself:** a launch screen; the page to show when the server cannot be reached (Retry); links to other
  sites open in Safari, never inside the shell; the session kept in the Keychain (Professional: Face ID unlocks a
  stored sign-in); pull to refresh; the iPad's split view and rotation.
- **Licence:** the shell template open source (MIT), as the Web Toolkit is (author's decision, below).

### The bridge

```
page -> shell   window.webkit.messageHandlers.imagery.postMessage( { id: 7, service: "scan", args: {} } )
shell -> page   ImageryNative.done( 7, { ok: true, value: { text: "ABC-123", kind: "VNBarcodeSymbologyQR" } } )
                ImageryNative.done( 7, { ok: false, error: "The user did not allow the camera." } )
```

Built 2026-11-29 (`features/WEB_TOOLKIT_FEATURE.md`, The phone):
- The page side is in **web.js** itself (`ImageryNative`: `request`, `done`, `inShell`), so no new file is served.
  Outside the shell it uses what the browser has: `navigator.geolocation`; a file input with `capture` for a photo,
  decoded in memory (`createImageBitmap`: the page's Content-Security-Policy refuses `blob:` images); `navigator.share`;
  `navigator.vibrate`; the rest answer "Only in the app".
- The shell (`src/iOSShell`) answers only its own server's main frame (HTTPS, `WKScriptMessage.frameInfo`), and only
  the services `Shell.json` lists.
- What reaches the FB app: the button's **captured** event with the answer as JSON text (a photo as base64 JPEG, at
  most 1280 pixels, under the 1 MB an event may carry), or **failed** with the reason. The FB developer writes no
  JavaScript and no Swift: `WebNativeButton` and `WebNativeText` / `WebNativeDouble` / `WebNativePhoto` are FB, in
  `Web Widgets.incl` (no C).

| Service | iOS | The user is asked (Info.plist) | In a plain browser |
|---|---|---|---|
| camera, photos | AVFoundation, PhotosUI | `NSCameraUsageDescription`, `NSPhotoLibraryUsageDescription` | file input with `capture` |
| location | CoreLocation | `NSLocationWhenInUseUsageDescription` | `navigator.geolocation` |
| barcodes, QR codes | VisionKit | (the camera's) | none |
| Face ID, Touch ID | LocalAuthentication | `NSFaceIDUsageDescription` | none |
| notifications | UserNotifications, APNs | asked at first use | none (web push later) |
| share, files | the share sheet, Files | | download |
| haptics | UIFeedbackGenerator | | none |
| contacts, calendar | Contacts, EventKit | `NSContactsUsageDescription`, ... | none |

### The server: Lite and Professional

- **Lite** (every part free and open source): the FB Web Toolkit app holds the data and the rules itself: Web
  Binding, LogicBank for FutureBasic, Data Records and the SQL Generator, over one SQLite file on the server Mac. The
  rules are the project's `Rules.json`, as in the Lite Mac app. It suits tens of users on one Mac; SQLite writes one
  at a time.
- **Professional** (licensed): the FB app holds no data. Its data layer is App Data Professional and the SQL
  Generator's JSON:API side; API Logic Server enforces the rules (`declare_logic.py`, exported from the same
  `Rules.json`), signs users in (JWT, roles) and stores in PostgreSQL. The FB app keeps each user's token in their
  session. As users grow, more web-tier Macs go behind nginx. Push notifications start from a server event and reach
  the shell through APNs.
- Both: nginx in front (HTTPS, static files, rate limits), the FB app on FastCGI (`design/Web Toolkit Design.md`,
  Hosting).

### Swift on the server: an alternative, not the plan

Swift also runs on servers: **Vapor** (the best known) and **Hummingbird** (lighter) are its web frameworks. A Swift
server could replace the FB Web Toolkit app in the middle tier, with one language from shell to server, and it runs
on Linux, where hosting is cheap; FutureBasic needs a Mac (the author, 2026-11-29). It is not the plan, because the point is FutureBasic apps on the phone, written by FB developers in FB: the Web Toolkit, its
widgets and LogicBank for FutureBasic are what they know and what App Builder generates. Vapor stays on the list for a
developer who wants an all-Swift stack, and as the language of route 2's generated code.

### Risks

- **The App Store's minimum functionality** (App Review Guideline 4.2): an app that is only a website in a frame can be
  refused. The native services, the offline page, notifications and an app's own navigation are what make the shell
  more than a frame; until an app has them, TestFlight, a custom app (Apple Business Manager) or *Add to Home Screen*
  are the ways to ship.
- **Offline:** the FB app runs on the server, so the phone needs the network. Saving work offline is a later step
  (the page keeps a draft, sent when the network returns); in the backlog for the Professional hybrid app (author,
  2026-12-10), after the mobile storyboard.
- **Server hosting:** a Mac that is always on, with HTTPS (`design/Web Toolkit Design.md` -> Hosting).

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

1. **Now:** route 1, the hybrid app. Built 2026-11-29: pages that fit a phone and an iPad; the bridge in web.js and
   `WebNativeButton`; the Swift shell template (`src/iOSShell`, not yet built in Xcode); the Orders example's
   On the phone card. Next: the shell built and tried on an iPhone, then Professional's sign-in and notifications.
2. **Next, after the neutral expression language:** route 2, Professional first (the phone as an API Logic Server
   client), then Lite (the engine ported to Swift).
3. **Meanwhile:** route 3 as a conversation with the FB team, with the experiment's result in hand.

## Decisions for the author

- The shell: Swift and SwiftUI (proposed), open source like the Web Toolkit.
- Route 2's generated apps: Swift and SwiftUI, or UIKit with generated XIBs.
- Which edition generates iOS apps (Professional only, or a third, Mobile).
- iPhone only, or iPhone and iPad (the iPad can show the List and the Form side by side, as the Mac does).
- Publishing: the App Store needs the Apple Developer Program (parked: BACKLOG → Licensing, 4c); TestFlight for testers.
