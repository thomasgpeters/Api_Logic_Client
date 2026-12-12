# LinkedIn campaign - App Builder for FutureBasic: start with your data

Three posts, a few days apart (author, 2026-12-12): "We really need to start a campaign on LinkedIn ... a series of 3
interesting posts about App Builder" - "Want to build applications, and AI is just creating snippets? Try App Builder
for FutureBasic and build complete business applications based on your own data in minutes, not days or weeks" - "We
need to target a new demographic. The FB list is one thing, but those users are diehard FB users" - "We can use the
digital document swirl line drawing videos we have" - "help people just getting started with Application development
... a comprehensive language with deep roots into Apple's Cocoa Libraries. Use Cocoa to build anything you can
imagine. Dont start with an empty page; start with your own data, your own spread sheets and have a working App in
minutes."

**Audience:** people new to building software - small-business owners, analysts who live in spreadsheets, students,
Mac users who have tried AI coding assistants. Not the FB list: no FB jargon, FutureBasic introduced as a language.

**Video:** attach one of the line-drawing videos (the documents swirling into a digital form) natively to each post;
LinkedIn plays an uploaded video in the feed, a link does not. Suggested order: post 1 the paper-to-digital animation
(`Paper_to_Digital_Animation.mp4`, the site's home page), posts 2 and 3 the others in the set. A screenshot as the
second item works where a post allows several (`docs/posts/MyNW Invoice Page.png`, `docs/brief/mac-app.png`).

**Honest about what ships** (checked 2026-12-12):
- Lite is a free download; Professional is coming soon (the site says so until payments work). The posts say the same.
- App Builder reads a **SQLite database** (Lite) or an API Logic Server project (Professional). It does **not** read a
  spreadsheet yet. A spreadsheet saved as CSV becomes a SQLite table in one command with the `sqlite3` tool every Mac
  has; post 3 says so. A spreadsheet import in App Builder itself is in the backlog - change post 3 when it ships.
- "Minutes": App Builder writes the app in seconds; building it in FutureBasic takes a minute or two. "Minutes" holds
  for a database that is ready; say "minutes" for the app, not for preparing the data.
- Left out on purpose: rules written as sentences with AI (built, not yet tried on a Mac).

Links:
- App Builder: https://thomasgpeters.github.io/imagery-fb-site/app-builder/index.html
- FutureBasic (free, from Brilor Software): https://www.brilorsoftware.com/fb/pages/downloads.html

Change the App Builder link to fb.imagery-business-systems.com once that name points at the site.

---

## Post 1 - Don't start with an empty page

AI will happily write you a function. Then another. Then you are left stitching snippets together, wondering why the
window doesn't open.

A business application is not a snippet. It is windows, lists and forms, the data behind them, and the rules that
keep that data right - all working together.

So start somewhere else: with your data.

App Builder for FutureBasic reads your database and writes the whole Mac app for it:
- a list and a form for every table
- the navigation, search, new, save and delete
- the code that connects the screens to your data
- a business rules engine, so totals and checks stay correct

Generate. Build. Run. A working native Mac app in minutes, not weeks.

And it is yours. Every line is plain FutureBasic you can read, change and keep. No subscription runtime, no black box.

The Lite edition is free. Download it, and the Northwind example beside it (the app App Builder made, its source and
its database), then try it on your own data.

[App Builder link]

#AppDevelopment #macOS #NoCode #LowCode #SmallBusiness #FutureBasic #BuildInPublic

---

## Post 2 - Cocoa, without the climb

Every Mac app you admire is built on Cocoa, Apple's own application frameworks. Windows, tables, maps, PDFs,
animation, the date picker, dark mode - it is all there.

The usual way in is Swift or Objective-C, Xcode, and a long climb before your first useful screen.

FutureBasic is another way in. It is a complete programming language with deep roots in Cocoa: readable statements,
real native windows, and the whole of Cocoa underneath when you want it. It is free, and it has been building Mac
software for decades.

App Builder for FutureBasic gives you the first useful screen on day one. Point it at your data, and it writes a
complete app in FutureBasic - screens, data, rules. Then you learn by changing something that already works:
a field here, a colour there, a new button that does exactly what your business needs.

Start from a working app. Grow it into anything you can imagine.

Free: FutureBasic, and App Builder's Lite edition.

[App Builder link]
[FutureBasic link]

#LearnToCode #macOS #Cocoa #AppDevelopment #Programming #FutureBasic #Students

---

## Post 3 - Your spreadsheet already knows what your app should be

If you run part of a business, you probably have a spreadsheet that has grown too big for its own good. Customers on
one tab, orders on another, a column of notes nobody can read anymore.

That spreadsheet is already the design of an application. Its columns are the fields. Its tabs are the screens.
The lookups between them are the relationships.

Here is the path from there to a real app:
1. Save each tab as CSV and load it into a SQLite database - one command with the sqlite3 tool already on your Mac.
2. Open the database in App Builder for FutureBasic.
3. Generate. App Builder writes a native Mac app: a list and a form for every table, long notes behind a small note
   icon, dates with a date picker, totals kept right by a rules engine.
4. Want it in a browser too? Generate Web App builds the same app for the web, from the same project.

No empty page. No weeks of setup. Your own data, in your own app, in minutes.

The Lite edition is free - try it this week and tell me what you built.

[App Builder link]

#SmallBusiness #Spreadsheets #Productivity #AppDevelopment #macOS #NoCode #FutureBasic
