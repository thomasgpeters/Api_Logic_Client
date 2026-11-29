# Imagery Shell: a FutureBasic web app on the iPhone and iPad

A small native app (Swift, SwiftUI) that shows a FutureBasic Web Toolkit app and gives it the phone: location,
camera, barcode scanning, Face ID, the share sheet, haptics. The FB app runs on your Mac server; this shell is what
the iPhone installs. Design: `docs/design/iOS Design.md` (route 1, the hybrid app).

**You write FutureBasic, not Swift.** Nothing in `Sources/` is specific to an app. An app is this template with its
own `Shell.json` and icon. On the FB side, a button asks for a service and your FB function gets the answer:

```
fn WebNativeButton( session, @"page", @"whereBtn", @"Where am I?", @"secondary", @"location" )
fn WebOn( session, @"whereBtn", @"captured", @fn WhereCaptured )     // the answer: WebNativeDouble( eventValue, @"latitude" )
fn WebOn( session, @"whereBtn", @"failed", @fn WhereFailed )         // why not: the event's value
```

The same page works in Safari too: location and photos come from the browser there, and the other services answer
"failed" with "Only in the app".

Status: **written, not yet built** (there is no Swift compiler where it was written). The first build in Xcode is
its first test; expect to fix a line or two.

## Files

| File | What |
|---|---|
| `Shell.json` | the app's name, its server (HTTPS), the hosts it may load, the services it may use, its colour |
| `Sources/ShellApp.swift` | the app: one screen |
| `Sources/ShellConfig.swift` | reads `Shell.json` |
| `Sources/ShellView.swift` | the web view; links to other sites open in Safari; pull to reload; a page of its own when the server cannot be reached |
| `Sources/NativeBridge.swift` | the bridge: hears only its own server's pages, only the services `Shell.json` lists; answers through `ImageryNative.done` |
| `Sources/LocationService.swift` | `location`: latitude, longitude, accuracy |
| `Sources/PhotoService.swift` | `photo`: JPEG, at most 1280 pixels on its long side (one event carries at most 1 MB) |
| `Sources/ScanService.swift` | `scan`: a barcode or QR code (VisionKit; iOS 16 and later) |
| `Sources/DeviceServices.swift` | `faceid`, `share`, `haptic` |

## Making the Xcode project (once)

1. Xcode, **File > New > Project…**, iOS, **App**. Product Name: your app's name. Interface: **SwiftUI**. Language:
   **Swift**. Uncheck tests. Save it outside this repository (it is your app, not the template).
2. Delete the two Swift files Xcode made (`<Name>App.swift`, `ContentView.swift`): Move to Trash.
3. Drag the files in `Sources/` and `Shell.json` into the project's folder in Xcode. Choose **Copy items if
   needed**, and tick your app's target.
4. The target's **General** tab: Minimum Deployments **iOS 16.0** (the scanner needs it). Supported destinations:
   iPhone and iPad: one app for both. On an iPad the shell asks for the mobile pages, never the desktop site
   (`ShellView.swift`, `preferredContentMode = .mobile`); the iPad's larger screen still gets columns side by side.
5. The target's **Info** tab, add these keys (each is the sentence iOS shows when it asks the person):

   | Key | Example |
   |---|---|
   | Privacy - Camera Usage Description (`NSCameraUsageDescription`) | Take photos and scan codes for your orders. |
   | Privacy - Location When In Use Usage Description (`NSLocationWhenInUseUsageDescription`) | Record where a delivery was made. |
   | Privacy - Face ID Usage Description (`NSFaceIDUsageDescription`) | Confirm it is you before you sign in. |
   | Privacy - Photo Library Usage Description (`NSPhotoLibraryUsageDescription`) | Choose a photo when there is no camera. |

   Leave out the ones for services your `Shell.json` does not list.
6. Edit `Shell.json`: your server's HTTPS address and host. The server must be HTTPS with a real certificate
   (`docs/design/Web Toolkit Design.md`, Hosting); iOS refuses plain HTTP.
7. **Assets.xcassets > AppIcon**: your 1024 x 1024 icon.
8. **Signing & Capabilities**: your team (a free Apple ID runs it on your own iPhone for a week; the Apple Developer
   Program is needed for TestFlight and the App Store).
9. Choose your iPhone or a simulator, **Run**.

To try it before your server has HTTPS, run the FB app on your Mac and point `Shell.json` at it through a tunnel
that gives an HTTPS address (Cloudflare Tunnel, for instance).

## What the shell does not do

- It holds no data and no rules: those are the FB app's (Lite) or API Logic Server's (Professional).
- It runs no code from the page other than answering the bridge. It loads only its own server.
- Push notifications and Face ID to unlock a saved sign-in are the next steps (BACKLOG, iOS).

MIT License. Copyright (c) 2026 Imagery Business Systems, LLC. See `LICENSE`.
