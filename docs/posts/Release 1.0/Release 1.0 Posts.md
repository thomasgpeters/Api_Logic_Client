# App Builder for FutureBasic 1.0: posts beyond the FutureBasic list

Drafts for the author to post; nothing here has been posted. One section per channel, each written for that audience.
Every claim matches the site's editions page (labels Available / In testing / Planned) and `docs/RELEASE_NOTES.md`;
re-check both before posting. Links use the site's current address (`SITE_URL` in `tools/make_site.py`); change them
when fb.imagery-business-systems.com points to the site.

Images: `docs/posts/LinkedIn Lite.png` (the card, 1200 x 627), `docs/brief/mac-app.png` (a generated app),
`docs/brief/orders-web.png` (a web app). A 60-second screen recording (a database in, Generate App, the app running)
would help every channel more than any text; it is the one thing missing.

The point for readers outside the FutureBasic list: **you don't need to know FutureBasic to start.** It is a free
BASIC for macOS that compiles to native Cocoa apps; App Builder writes the code, and the code is plain and commented.

---

## Hacker News (Show HN)

Title (80 characters at most):

> Show HN: App Builder – a native Mac app from a SQLite database, with business rules

Text:

> I've been building a generator that turns a SQLite database into a complete native macOS app: a list and a form for
> every table, related records picked by name, paging, light and dark mode, and declarative business rules (sums,
> counts, formulas, constraints) enforced on every save.
>
> It writes FutureBasic, a free BASIC for macOS that compiles to native Cocoa apps through clang. The output is a
> project you open and build yourself: XIB files for the screens and plain, commented source. There's no runtime
> server and nothing hidden; the app is yours to change.
>
> The rules engine is a clean-room take on LogicBank (the rules engine behind API Logic Server): you declare
> "Customer.Balance = sum of Order.AmountTotal where not shipped" once, and every insert, update and delete keeps it
> true, in one transaction.
>
> The Lite edition is free (no account). It's a 1.0, so I'd like to hear where it breaks. A Professional edition (pages
> composed from several tables, and three tiers through API Logic Server with sign-in) is in testing.
>
> Download and the feature list: https://thomasgpeters.github.io/imagery-fb-site/app-builder/lite.html
> An app it built, with source: https://thomasgpeters.github.io/imagery-fb-site/examples/northwind/

Be there for the first two hours to answer questions. Likely questions, with honest answers:
- *Why FutureBasic?* It compiles to native Cocoa, it's free, and its code reads easily; the generator's output is meant
  to be read and changed.
- *Why not SwiftUI?* (Answer from the author's own view.)
- *Notarized?* Not yet: Open Anyway once.
- *Windows / Linux?* The desktop app is macOS only; Generate Web App serves the same project to any browser (in testing).

---

## Reddit

**r/macapps** (tool posts are welcome when they're free; check the rules for a "Developer" flair):

Title: *[Free] App Builder 1.0: turn a SQLite database into a native Mac app (source included)*

> App Builder reads a SQLite database and writes a complete native Mac app for it: a list and a form per table, search,
> paging, related records by name, dates and money formatted, light and dark mode, and business rules that run on every
> save. It writes the source (FutureBasic, a free BASIC for macOS), so you build the app yourself and can change
> anything. The Lite edition is free, no account. First time it opens: Privacy & Security > Open Anyway (not
> notarized yet).
> Link: https://thomasgpeters.github.io/imagery-fb-site/app-builder/lite.html

**r/sqlite**:

Title: *I made a tool that turns a SQLite file into a native Mac app, with declarative rules (sums, counts, constraints)*

> Lead with the rules: show a three-line rule and what it keeps true (a customer's balance, an order's total). The
> engine is a clean-room take on LogicBank. Then the link.

---

## LinkedIn

Images: `docs/posts/LinkedIn Lite.png`, then `docs/brief/mac-app.png`.

> **App Builder for FutureBasic 1.0 is out**
>
> Point it at a SQLite database and it writes a complete, native Mac app: the windows and forms, lists a page at a
> time, related records by name, dates and money in the Mac's own style, and the business rules, enforced on every save.
> All in plain FutureBasic you can read, change and keep.
>
> New in 1.0: an action bar on every page, paging, formatted values, computed fields kept read-only, and two things
> in testing: Generate Web App (the same project in a browser) and generated tests for every table and rule.
>
> The Lite edition is free, with no registration:
> https://thomasgpeters.github.io/imagery-fb-site/app-builder/lite.html
>
> The Professional edition (pages designed from several tables, API Logic Server, many users) is in testing.
>
> #macOS #MacDev #SQLite #LowCode #RapidApplicationDevelopment #FutureBasic #APILogicServer

---

## API Logic Server community

Where: the ApiLogicServer GitHub Discussions, or a note to Val Huber first (the backlog already has "offer LogicBank
for FutureBasic back to Val Huber's project", waiting on the author). A note to Val first is the better order.

> LogicBank for FutureBasic is a clean-room implementation of LogicBank's rule types (sum, count, formula, copy,
> constraint, parent check, events) for native Mac apps written in FutureBasic, MIT licensed. App Builder 1.0 uses it in
> every app it generates from a SQLite database. Its Professional edition (in testing) generates Mac apps and web apps
> that work through an API Logic Server project's JSON:API, with ALS's own login, and reads the project's
> `declare_logic.py` so the app knows which fields the rules compute.
> Lite: https://thomasgpeters.github.io/imagery-fb-site/app-builder/lite.html
> The module: https://thomasgpeters.github.io/imagery-fb-site/logicbank/

---

## A longer article (dev.to, Medium, or the Imagery site)

Title: *From a SQLite file to a native Mac app, with its business rules, in one step*

Outline (about 1,200 words, screenshots at each step):
1. The problem: a database, and the same forms, lists and rules written again for every app.
2. Open App Builder, choose the database: what it reads (tables, keys, relationships).
3. The entity definitions: titles, controls, formats (Currency, Date), the order of fields.
4. A rule in one line, and what it keeps true.
5. Generate App, then open the project in FutureBasic and build: the app running, light and dark.
6. Generate Web App: the same project in a browser (in testing).
7. The tests it writes.
8. What's free, what Professional adds, what's next.

---

## Other places to consider

- Product Hunt: needs the screen recording and a gallery of 3 to 5 images; launch on a weekday, early Pacific time.
- MacRumors forums (Mac Programming): the r/macapps text.
- The Xojo and FileMaker communities: only where their rules allow tool announcements; lead with "native Mac apps from
  a database", not with comparisons.
- The Imagery company material (the imagery-business-systems repository): the App Builder fact sheet, labelled
  Available / In testing / Planned as the site is. That repository is outside this session's GitHub access; a brief
  for a session there is below.

Brief for a session in imagery-business-systems:
> App Builder for FutureBasic 1.0 (Lite) released, December 2026. Update its fact sheet under
> `docs/products/` from Api_Logic_Client's `docs/RELEASE_NOTES.md` and the site's editions page; Lite is Available
> (free, DMG); Professional is In testing (not on sale). Keep the labels as the editions page has them.
