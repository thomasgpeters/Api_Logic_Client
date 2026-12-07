**App Builder for FutureBasic: saving a whole page as one transaction (Professional) - feedback welcome**

App Builder's page designer builds a page from several entities (an Order with its OrderDetail lines, for example). Next, a part's rows become editable in the grid: change cells, add or delete rows, or double-click a row to edit it in a dialog. One **Save** sends the header and every changed row.

I want that Save to be **one transaction**, rules included. Today the app sends one JSON:API request per record, so a refusal on the third line leaves the first two saved.

**The plan:** one generic endpoint, installed once per ALS project (copied into `api/`, registered in `customize_api.py`), for every page and every entity. The app sends a list of operations; each one names its entity:
```json
[ {"entity":"Order","op":"upsert","key":{"Id":10248},"attributes":{...}},
  {"entity":"OrderDetail","op":"upsert","key":null,"attributes":{"OrderId":{"ref":0},...}},
  {"entity":"OrderDetail","op":"delete","key":{"Id":77}} ]
```
The endpoint finds each model class by its resource name and writes everything in one SQLAlchemy session with one commit, so LogicBank's rules run in that commit. Any refusal rolls back the whole batch. `{"ref":0}` means "the key of the record operation 0 created", so a new order and its new lines save together. A server without the endpoint falls back to one request after another.

**Where your experience would help:**
1. Is there already something in ALS for this (JSON:API atomic operations, a nested-insert pattern) that I should use instead?
2. Session writes in a custom endpoint: any pitfalls with how LogicBank's rules run?
3. Security: are grants enforced on writes made through the session, or must the endpoint check them?
4. S_CheckSum: how best to check it there, so a row another user saved first is refused?
5. Is there an ALS convention for referring to a parent created earlier in the same batch?

Thanks!
Thomas
