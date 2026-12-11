# Distribution: signed downloads and the Mac App Store

The author, 2026-12-11: "let's build the DMG once more... then we need to figure out how to get it into the AppStore,
and get it signed as well."

Two channels, in this order:

1. **The DMG, signed with Imagery's Developer ID and notarized by Apple** - the download on the site. macOS opens it
   with no warning. `tools/make_dmg.sh` already does it; it needs the certificate and a notary profile (below).
2. **The Mac App Store** - a second channel, later. It needs changes to App Builder (below), the largest being that
   Professional must be sold through Apple's in-app purchase, not our licence key.

## 1. The signed, notarized DMG

What `make_dmg.sh` does with `SIGN_ID` and `NOTARY_PROFILE` set: signs the app with the hardened runtime and a secure
timestamp (`codesign --options runtime --timestamp`), makes the DMG, signs it, sends it to Apple
(`xcrun notarytool submit --wait`) and staples the ticket to it (`xcrun stapler staple`). The DMG's Read Me then says
the app opens with no question.

**Once, on the Mac** (the Apple Developer Program membership must be the company's, Imagery Business Systems, LLC; a
Developer ID certificate can be made only by the team's Account Holder):

1. Xcode > Settings > Accounts: sign in with the developer Apple Account, choose the team, Manage Certificates, +,
   **Developer ID Application**. Its name: `security find-identity -v -p codesigning` lists
   `Developer ID Application: Imagery Business Systems, LLC (TEAMID)`.
2. An app-specific password for the Apple Account (account.apple.com, Sign-In and Security, App-Specific Passwords).
3. Keep the notary credentials in the Keychain under a profile name (`xcrun notarytool store-credentials --help` shows
   the options of the installed version):
   `xcrun notarytool store-credentials imagery-notary --apple-id <Apple Account> --team-id <TEAMID>`
   (it asks for the app-specific password; nothing is written into the repository).

**Each release:** build Studio for FB in FutureBasic, then
`SIGN_ID="Developer ID Application: Imagery Business Systems, LLC (TEAMID)" NOTARY_PROFILE=imagery-notary tools/make_dmg.sh`.
Check the result: `spctl --assess --type open --context context:primary-signature -v <dmg>` and
`xcrun stapler validate <dmg>`.

Notes:
- The ticket is stapled to the DMG. The app copied out of it is notarized too (Apple checks it online the first time);
  stapling the app itself as well would need a second submission (backlog).
- The hardened runtime: App Builder loads only the system's frameworks and launches one program, `/usr/bin/git`
  (Open ALS Project, Git); nothing in it is known to need a runtime exception. If the notarized app fails where the ad hoc one did not,
  that is the first suspect (the notary log: `xcrun notarytool log <submission id> --keychain-profile imagery-notary`).

## 2. The Mac App Store

From Apple's App Review Guidelines (https://developer.apple.com/app-store/review/guidelines/, read 2026-12-11),
section 2.4.5, Mac App Store apps:

- (i) "They must be appropriately sandboxed ..."
- (ii) "They must be packaged and submitted using technologies provided in Xcode; no third-party installers allowed."
- (iii) "... nor spawn processes that continue to run without consent after a user has quit the app."
- (iv) "They may not download or install standalone apps, kexts, additional code, or resources to add functionality or
  significantly change the app from what we see during the review process."
- (vi) "They may not present a license screen at launch, require license keys, or implement their own copy
  protection."
- (vii) "They must use the Mac App Store to distribute updates; other update mechanisms are not allowed."

And 2.5.2: "Apps should be self-contained in their bundles, and may not read or write data outside the designated
container area ..."; 3.1.1: features are unlocked with in-app purchase, not licence keys; 3.1.3(b) lets an app honour
what was bought on our site only when the same items are also sold as in-app purchases in the app (3.1.1 and 3.1.3 were
read as a summary of the page, not word for word: read them again before deciding).

What that means for App Builder:

| Area | Today | For the Mac App Store |
|---|---|---|
| Professional | a signed licence key from our site (`Licence.incl`) | an in-app purchase (StoreKit; FB's toolbox has it: `Tlbx StoreKit.incl`); our licence key only beside it (3.1.3(b)), and no licence screen at launch |
| Sandbox | none | the App Sandbox entitlement; the workspace in the app's container, or a folder the user chooses, kept across launches with a security-scoped bookmark (FB: `CocoaUI/URL.incl`); the database and ALS project the user picks, likewise |
| Folders from earlier versions | moved from `~/Library/Application Support/...` on first launch | not readable from the sandbox: a first-launch "choose your old workspace" step, or none |
| Open ALS Project, Git | runs `/usr/bin/git` | to check: whether a sandboxed app may run it (it inherits the sandbox), or a clone through the network instead |
| Rules as sentences (Claude) | HTTPS to Anthropic, the key in the Keychain | the outgoing-network entitlement |
| Generated `Start.command` / `Stop.command` | written executable | to check: files a sandboxed app writes may be quarantined, so a script it writes may ask before it runs |
| Generate | writes FB source for the user to build in FutureBasic | not code App Builder runs (2.4.5 (iv), 2.5.2) - say so in the review notes |
| Packaging | FB builds the app; `make_dmg.sh` | signed with an Apple Distribution certificate, the sandbox entitlements, packaged as an installer package and uploaded with Apple's tools (Xcode, Transporter): to try with an FB-built app |
| Updates | the site | the Mac App Store only |

The App Sandbox and notarization pages on developer.apple.com could not be read here (they load with JavaScript);
the rows marked "to check" are tried on the Mac before any of this is built.

**Proposal:** ship the notarized DMG now (Lite free, Professional by licence key). Then, as its own project, an App
Store build of Lite only - free, no purchase - to learn the sandbox and the submission with the least at stake;
Professional in the store only once StoreKit is in place. The decisions are the author's (BACKLOG, Distribution).
