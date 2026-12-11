# Web App, Professional edition: the milestone posts (FB list and LinkedIn)

Image to attach: `Web App Invoice Page.png` (2000 x 1830) - the generated web app's Invoice page, top to bottom: two
screenshots of the same page merged where they overlap (the header from the first, the footer from the second).

Before posting: the Professional edition is not on sale yet (the site shows *Coming Soon* until payments work), so
both posts say "coming". The Lite edition and its web app are available now.

---

## 1. FutureBasic list

Subject: App Builder: the Professional web app - a designed page, in the browser, all FB

Hi all,

A milestone I wanted to share. The picture is a web page that App Builder for FutureBasic generated, and every line
of the program behind it is FutureBasic: built in FB, run as a Mac app, answering the browser through the Web Toolkit
for FutureBasic.

It is the Invoice page I designed in App Builder's page designer, on the Northwind database behind an API Logic Server:

- the invoice in a form of two columns, with a record navigator ("Invoice 1 of 830");
- the customer and the employee chosen by name, not by number - and an employee shows their title beside the name
  ("Buchanan - Sales Manager");
- the invoice's lines below it in a grid you type in: Add Row and Delete Row, a product typed by its name, and a small
  arrow on each line that opens that product's page (Back returns to the invoice as you left it);
- Save sends the invoice and every changed, added or deleted line together, in one transaction, through the server's
  business rules. Amount Total and Order Detail Count are not typed by anyone: the rules compute them, and a save a
  rule refuses is not written, with its message on the page;
- sign-in with the server's users, a theme menu (light, dark, colourful), and a page that follows the window down to a
  phone's width.

None of it was written by hand. App Builder reads the model, I compose the page from its entities, and Generate Web App
writes the FB project. I build it in FB, double-click Start.command, and the browser opens on it - no web server to
install while you develop. The code it writes is plain, commented FB, with the places meant for your own code marked CUSTOMIZE.

The Lite edition (free) already generates a web app: a page per table, SQLite, and the rules run by LogicBank for
FutureBasic in your app. The Professional edition, with the page designer and API Logic Server, is coming; I am
testing it on more of Northwind's tables and relationships now.

As always, I'd like to hear what you would want on a page like this.

Lite (free): https://thomasgpeters.github.io/imagery-fb-site/app-builder/lite.html
Professional: https://thomasgpeters.github.io/imagery-fb-site/app-builder/professional.html
The Web Toolkit (MIT): https://thomasgpeters.github.io/imagery-fb-site/web-toolkit/

Thomas Peters
Imagery Business Systems, LLC

---

## 2. LinkedIn

**A milestone for App Builder for FutureBasic: designed pages, on the web**

The screen in the picture was generated, not written. App Builder for FutureBasic read the Northwind model from an API
Logic Server project, I composed an Invoice page from its entities in the page designer, and App Builder wrote the web
app: a FutureBasic program that answers the browser itself.

What the page does:

- The invoice in a two-column form with a record navigator, its customer and employee chosen by name (an employee with
  their title).
- Its lines in an editable grid: add, delete, type a product by name, open the product's page from the line.
- One Save for the whole page: the invoice and its lines in a single transaction, through the business rules on the
  server. The totals are computed by the rules, and a change a rule refuses is never written.
- Sign-in, light and dark themes, and a layout that follows the window to a phone.

The same project also generates the native Mac app. The model is the source of truth; the code is generated, readable
and yours to extend.

The Lite edition, with its web app, is free today. The Professional edition, with the page designer and API Logic
Server, is coming.

App Builder for FutureBasic: https://thomasgpeters.github.io/imagery-fb-site/app-builder/professional.html
FutureBasic (free, from Brilor Software): https://www.brilorsoftware.com/fb/pages/downloads.html

#FutureBasic #macOS #WebDevelopment #LowCode #RapidApplicationDevelopment #APILogicServer #ImageryBusinessSystems
