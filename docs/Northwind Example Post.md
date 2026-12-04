# Post to the FutureBasic list: the Northwind example app

A draft for the author to send (author, 2026-12-04: "post a note to the list about this free app with open source with
a link to download it"). Send it once the DMG is on the site and the link opens. The site's address while its own name
is not set up: https://thomasgpeters.github.io/imagery-fb-site/examples/northwind/

---

**Subject:** Free FB app with source: Northwind (customers, orders, products) on SQLite

Hi all,

I've put a free FutureBasic app on my site, with its full source, for anyone who wants to see how a database app in FB
can be put together: Northwind, the classic sample database of customers, orders, products, suppliers and employees,
as a native Mac app.

Download (one DMG): https://thomasgpeters.github.io/imagery-fb-site/examples/northwind/

In the DMG:
- **Northwind.app**, built and ready to run. Drag it to Applications. The first time, macOS may ask you to allow it
  (System Settings > Privacy & Security > Open Anyway).
- **Northwind Source**, the FB project. Open the .fbeproj in FutureBasic 7.1 or later and build it.
- **The Northwind database** (SQLite), inside the app and beside the source. The app copies it to Application Support
  the first time, so you can add and change records freely.

What you'll find in the source:
- a window with a navigation bar, and a list and a form for every table, laid out in XIB files;
- related records picked from a list (an order's customer, a product's supplier), their details a click away;
- SQLite through the SQL Generator, and the business rules through LogicBank for FutureBasic, both free modules on the
  same site;
- light and dark mode with no extra code.

It's MIT licensed, so take any part of it for your own apps. None of FutureBasic's own files are in it; you build it
with your own FB.

I didn't write this app by hand: App Builder for FutureBasic, a tool I'm building, generated it from the database. App
Builder isn't released yet, and this is the first app I've shared from it. I'd like to know what you think, and what
breaks.

Thomas Peters
Imagery Business Systems, LLC
