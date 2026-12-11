# Licensing: the licence in App Builder

Status: built here (2026-11-26); not yet built on a Mac. The License Server's side is not built. Design:
`docs/design/Licensing Design.md`.

## What it does

- **A licence is checked offline:** `src/AppBuilder/Licence.incl`.
  - A licence is `<payload>.<signature>`. The payload is base64url JSON. The signature is ECDSA P-256 / SHA-256
    (ANSI X9.62) of the payload's text.
  - App Builder checks it with the public key in `LICENCE_PUBLIC_KEY`, through the Security framework:
    `SecKeyCreateWithData`, `SecKeyVerifySignature`, `kSecKeyAlgorithmECDSASignatureMessageX962SHA256`.
  - It then checks the product (`app_builder_fb`) and the expiry date.
  - A licence is kept in the Keychain (service `App Builder for FutureBasic`, account `licence`).
  - `LicenceAllows( _licenceFeature… )` answers from the payload's feature bits:

    | Edition | Bits | Features |
    |---|---|---|
    | Lite | `0x0003` | core, AI |
    | Professional | `0x07FF` | Lite's, plus ALS projects, the Professional runtime, rules exchange, integration, authorization, governance, genai-logic, the web target (bit 9), the PDF Designer (bit 10); every Professional feature (author, 2026-12-11) |
- **The Licence page and menu** (author, 2026-11-28: simple, few menus, as little resistance as possible to getting a
  licence): `src/AppBuilder/Licence Window.incl`.
  - **Since 2026-11-28 (author): Lite needs no licence** - `LicenceAllows` always allows Lite's features
    (`_licenceLiteFeatures`); nothing is asked at launch. **Help → Upgrade to Professional…** ("Your Licence…" once
    Professional) opens the Licence page, the one place Professional is described ("the marketing screen"). Professional's
    menu items and the New Project page's API Logic Server button are hidden until a Professional licence is entered
    (`LicenceUpdateMenus`, `MenuItemSetHidden`); a hidden item's shortcut gets a beep. The developer's commands are hidden
    unless `STUDIO_DEBUG_MENU`. What follows below the Lite-licence lines is the earlier design.
  - The App Builder menu, after About: **Licence…** only (before 2026-11-28).
  - The **Licence page** is a page of the Studio's window (across its width; crumb *Projects / Licence*), information
    and buttons, built in Cocoa (`LicencePageBuild`: a raised card, a grid of rows, what the licence includes with a
    tick or a lock, the buttons). Never the key.
  - Without a licence: one sentence and one large **Get the Free Lite Edition** (the License Server's App Builder
    page; the licence comes by email). When the clipboard holds a licence that verifies (`LicenceOnClipboard`), the
    main button is **Use the Licence on the Clipboard** - one click. **Enter Licence…** opens a small dialog
    (`LicenceAskForKey`, an NSAlert with a field) with the clipboard's licence filled in.
  - With a licence: licensed to, account, edition, licence number, issued, valid until, what it includes;
    **Upgrade to Professional…** (Lite), **Renew…** (the account page, which also manages the licence online),
    Enter Licence….
  - At launch, without a valid licence, the page opens. Removing a licence is no longer a menu command.
- **The gates:** `fn LicenceGate( feature, what )`:
  - New Professional Project… (menu and the New Lite Project view's button), Open API Logic Server Metadata…:
    ALS projects;
  - Import / Export Rules: rules exchange;
  - Generate App / XIBs / XIB / Binding (menu and toolbar): core, so nothing is generated without a licence.

  A locked command stays in its menu with "(Professional)" after its title. Choosing it explains, and offers the
  upgrade; without a licence, its first button is Get the Free Lite Edition (one click to the License Server), its second
  the Licence page. `Edition.incl`'s `EditionProfessionalAvailable` is the licence's
  Professional runtime bit.
- **The License Server's pages:** `LICENCE_SERVER` + `/appbuilder`, `/appbuilder/upgrade?lic=…`, `/account`. The
  address is **https://license.imagery-business-systems.com** (author, 2026-11-28). The server routes `/<slug>` to a
  product's page: `/appbuilder` works once App Builder is in its catalog with that slug; `/appbuilder/upgrade` and
  `/account` are not built there yet (they fall back to the product list) - its backlog has them.

## The keys

**The production key (2026-12-07).** `Licence.incl` carries the production public key; its private half was made on the
author's Mac (`tools/licence_reference.py --new-key`, outside the repository) and signs every real licence (`--issue ... --key`)
until the License Server holds it. A licence signed with the TEST key is refused by the Studio; the Mac test
(`src/MacTests/Licence Verify Test.fb`) keeps the TEST key for its cases.

`tools/licence_test_keys/TEST-ONLY-private.pem` is a TEST key, public in this repository. A licence signed with it
proves nothing. `LICENCE_PUBLIC_KEY` holds its public half until the License Server makes the production key pair; its
private key never leaves the server.

## Verification

- `tools/licence_reference.py --test` (in `run_tests.sh`) runs 10 cases:
  - valid Lite and Professional licences;
  - the last day, and the day after (expired);
  - edited, another licence's signature, another key, another product;
  - not a licence; pasted with spaces and new lines.
- `src/MacTests/Licence Verify Test.fb` is written by `--mac-test`. It carries `Licence.incl`'s verify part unchanged
  (`--mac-test-check`, in `run_tests.sh`) and the same 10 cases.
- **On a Mac (to do):** the test program says PASS for each case.
- **In the app (to do):**
  - no licence: the window opens at launch; Generate asks for a licence;
  - a Lite licence (`--issue lite`): ALS projects say Professional; Generate works;
  - an Professional licence: everything opens;
  - Remove, then relaunch;
  - the Keychain item is in Keychain Access.

## Not yet

- The `appbuilderfb://` URL scheme and the `.fblicence` document type (the licence arrives by link or file).
- The edition in the About box.
- The License Server: the product, signing, the pages (its own repository).

## Build fix (2026-11-27)

The author's first build of the Studio with the licence stopped at `include "Tlbx Security.incl"` (error 1234). That FB
header is dated 2026-05-05 and is not in the author's FutureBasic. `src/AppBuilder/Licence Security.incl` now declares the
calls `Licence.incl` uses, at its own top (first in a file of its own, `Licence Security.incl`; moved into `Licence.incl` the same day, because the editor, with the project already open, did not see the new file):
- the framework: `include library "Security"`;
- SecKey: `SecKeyCreateWithData`, `SecKeyVerifySignature` and the ES256 constants;
- SecItem: `SecItemCopyMatching`, `SecItemAdd`, `SecItemDelete` and the Keychain keys.

The Mac licence test carries the same declarations
(`tools/licence_reference.py --mac-test`).

