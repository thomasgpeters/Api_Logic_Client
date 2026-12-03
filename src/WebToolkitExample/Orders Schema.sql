-- Orders Schema.sql - the Orders example's database (Web Toolkit for FutureBasic)
--
-- The one place the tables are written down: the app runs this once, when it makes its database
-- (Orders Database.incl), and tools/check_orders_schema.py checks it against Model.json, which the data runtime reads.
-- Balance, UnshippedOrders, Amount, AmountTotal and ItemCount are kept by the rules (Rules.incl), never typed: they
-- start at 0. No NOT NULL: a value left out is the rules' to refuse, with their message, not SQLite's.
-- MIT License. Copyright (c) 2026 Imagery Business Systems, LLC.

CREATE TABLE IF NOT EXISTS "Customer" (
    "Id"              INTEGER PRIMARY KEY AUTOINCREMENT,
    "Name"            TEXT,
    "CreditLimit"     REAL DEFAULT 0,
    "Discount"        REAL DEFAULT 0,
    "Balance"         REAL DEFAULT 0,
    "UnshippedOrders" INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS "Order" (
    "Id"          INTEGER PRIMARY KEY AUTOINCREMENT,
    "CustomerId"  INTEGER REFERENCES "Customer" ( "Id" ),
    "ShippedDate" TEXT,
    "Discount"    REAL,
    "AmountTotal" REAL DEFAULT 0,
    "ItemCount"   INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS "Item" (
    "Id"        INTEGER PRIMARY KEY AUTOINCREMENT,
    "OrderId"   INTEGER REFERENCES "Order" ( "Id" ),
    "Product"   TEXT,
    "Quantity"  REAL,
    "UnitPrice" REAL,
    "Amount"    REAL DEFAULT 0
);
