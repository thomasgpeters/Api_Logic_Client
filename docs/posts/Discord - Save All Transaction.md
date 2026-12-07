**App Builder for FutureBasic: saving a whole page as one transaction (Professional) - feedback welcome**

App Builder's page designer builds a page from several entities (an Order, its lines, its Customer). Each part of a page is **editable** or **read-only**. Editable parts are saved together: type over a line's cells, add or delete lines, change the order, and one **Save** sends it all. A double-click opens one line to save on its own.

**Built, tested on ALS 17.5.55 (Northwind):** one generic endpoint, `POST /api/imagery/save-all`, dropped into `api/api_discovery/` once per project. The app sends a list of operations, each naming its entity:
```json
[ {"entity":"Order","op":"upsert","key":{"Id":10248},"attributes":{...},"checksum":"..."},
  {"entity":"OrderDetail","op":"upsert","key":null,"attributes":{"OrderId":{"ref":0,"attribute":"Id"},...}},
  {"entity":"OrderDetail","op":"delete","key":{"Id":77}} ]
```
All goes into one session with one flush and one commit, so LogicBank's rules see the batch as a whole. A refusal rolls everything back. `ref` means the key of a record inserted earlier in the batch. Without the endpoint, the app sends one request at a time.

It's the same idea as ALS's own **OrderB2B** sample (`RowDictMapper`), made generic: any entity, upserts and deletes, S_CheckSum on updates.

**What I found:**
- Flushing per operation let LogicBank judge a Ready order before its lines existed. One flush fixed it.
- Grants are applied in LogicBank's row events, so session writes are checked too. The endpoint checks the JWT itself.
- A Ready order deleted together with its lines is refused by the "Empty Order" commit constraint. Is that intended?
- In the Northwind sample, Order and OrderDetail have no S_CheckSum.

**Questions:**
1. Is there an ALS convention for a batch endpoint, or for referring to a parent created earlier in the same batch?
2. Anything I'm missing about running rules on deletes alongside inserts in one commit?

Thanks!
Thomas
