# Record Files for FutureBasic: an example

Records of a fixed size in random-access files, the way FutureBasic always could (`begin record`, `open "R"`,
`record`, `read file`, `write file`), found by B-tree indexes in the manner of Btrieve, and timed against SQLite
on the same data.

## Run it

Open `RecordFilesExample.fbeproj` in FutureBasic, build and run. Choose a size and click **Run**. The files go
to `~/Library/Application Support/Record Files Example/`, and **Show the Files** opens the folder.

Each run builds every record, opens the files again, looks up 10,000 customers by number, reads the orders of
10,000 customers, reads every customer in name order, removes 1,000 items and adds as many (the freed slots are
reused, so the file does not grow), reads the notes of 10,000 orders, revises 1,000 of them, and checks every index
and the memo file.

## Long text: no 255-character limit

A record has a fixed size - that is what makes record n one seek away - so a `Str255` field holds at most 255
characters, and a `CFStringRef` field would store a pointer, not the text. Every order here has a note of a
paragraph or more (200 to 1,700 characters). The note lives in `Orders.memo`, beside `Orders.records`; the order
keeps one `long`, where its note starts:

```
gOrder.noteMemo = fn RecordMemoWrite( _orderMemoFile, noteText )      // a CFStringRef of any length
noteText = fn RecordMemoRead( _orderMemoFile, gOrder.noteMemo )
```

To change a note, write the new one, write the order, then free the old one (`OrdersSetNote`): its blocks are used
again by the next note, so the file does not grow. The table shows the time each step took in the
record files and in SQLite.

## The files

| File | What it is |
|---|---|
| `Record File.incl` | the module: record files, in FutureBasic |
| `Record Index.incl` | the module: B-tree index files (C inside the .incl, with FB declarations) |
| `Record Memo.incl` | the module: long text beside a record file, any length (an order's note), in FutureBasic |
| `Orders Records.incl` | Customer, Order and Item as records, with six indexes: what App Builder would generate |
| `Sample Data.incl` | the data, made by formula (the same for both engines) |
| `SQLite Comparison.incl` | the same work in SQLite (`-lsqlite3` is in Build Settings) |
| `Benchmark.incl` | the nine steps and the table of times |

The design and the file formats are in `docs/design/Record Files Design.md` in the repository.

MIT License; see `LICENSE`. Copyright (c) 2026 Imagery Business Systems, LLC.
