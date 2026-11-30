# Designing Endpoints

An API is a user interface for developers. Good design means they can **guess** how it works — and rarely need the docs.

## Naming resources

- **Plural nouns** for collections: `/products`, `/orders`, `/users`
- **IDs** for single items: `/products/42`
- **lowercase, hyphenated** words: `/order-items`, not `/orderItems` or `/Order_Items`
- **No verbs**, no file extensions: `/products`, not `/getProducts.json`

## Nesting: show relationships

```
GET /users/7/orders              orders of user 7
GET /orders/1001/items           items of order 1001
```

Keep nesting **one level deep**. Instead of `/users/7/orders/1001/items/3`, the order item can be reached as `/order-items/3` or `/orders/1001/items/3`. Deep URLs are hard to read and force clients to know every parent ID.

## Actions that aren't CRUD

Some operations don't map neatly to create/read/update/delete: cancelling an order, sending an invoice, resetting a password. Two common approaches:

```
POST /orders/1001/cancel            a "sub-resource" action — simple and clear
PATCH /orders/1001  {"status": "cancelled"}   treat it as a state change
```

Use the action style when the operation has side effects or rules beyond changing a field (refunds, emails, stock).

## Filtering, sorting and searching

Use **query parameters** on the collection:

```
GET /products?category=drinks&in_stock=true
GET /products?min_price=1000&max_price=5000
GET /products?sort=price            ascending
GET /products?sort=-price           descending (the "-" prefix)
GET /products?sort=-rating,price    by rating desc, then price
GET /products?q=tea                 full-text search
GET /products?fields=id,name,price  only some fields (smaller responses)
```

::: warning Whitelist sort and filter fields
Never put a `sort` value straight into SQL (`ORDER BY {sort}`) — that's SQL injection. Check it against a list of allowed fields first (see the [SQL from Python](/sql/advanced/01-sql-from-python) lesson).
:::

## Pagination

Never return an unlimited list — one day the table has a million rows. Two common styles:

### Offset pagination

```
GET /products?limit=20&offset=40        items 41–60
```

```json
{ "data": [...], "total": 1834, "limit": 20, "offset": 40 }
```

✅ Simple; clients can jump to any page.
❌ Slow for large offsets (the database still walks over the skipped rows), and items shift if rows are added while paging.

### Cursor (keyset) pagination

```
GET /products?limit=20
GET /products?limit=20&cursor=eyJpZCI6NjB9
```

```json
{ "data": [...], "next_cursor": "eyJpZCI6ODB9" }
```

The cursor encodes "where the last page ended" (e.g. the last id). The server runs `WHERE id > 80 ORDER BY id LIMIT 20` — fast at any depth, and stable when new rows arrive. Used by Twitter, Stripe and most large APIs.

```python
import base64
import json

def encode_cursor(last_id: int) -> str:
    return base64.urlsafe_b64encode(json.dumps({"id": last_id}).encode()).decode()

def decode_cursor(cursor: str) -> int:
    return json.loads(base64.urlsafe_b64decode(cursor.encode()))["id"]

ITEMS = [{"id": i, "name": f"item {i}"} for i in range(1, 51)]

def list_items(limit=20, cursor=None):
    after = decode_cursor(cursor) if cursor else 0
    page = [it for it in ITEMS if it["id"] > after][:limit]
    next_cursor = encode_cursor(page[-1]["id"]) if len(page) == limit else None
    return {"data": page, "next_cursor": next_cursor}

page1 = list_items()
page2 = list_items(cursor=page1["next_cursor"])
page3 = list_items(cursor=page2["next_cursor"])
assert [p["id"] for p in page2["data"]][:2] == [21, 22]
assert len(page3["data"]) == 10 and page3["next_cursor"] is None
print(page1["next_cursor"])    # eyJpZCI6IDIwfQ==
```

The cursor is **opaque** to clients — they just send it back — so you can change what's inside later.

## PUT vs PATCH

```
PUT   /users/7   {"name": "Su Su", "email": "su@ex.com", "city": "Mandalay"}
      → replaces the WHOLE user; a missing field means "set it to empty/default"

PATCH /users/7   {"city": "Yangon"}
      → changes ONLY the fields you send
```

Most APIs need `PATCH` far more often than `PUT`. With PATCH, distinguish **"field not sent"** (leave it alone) from **`null`** (clear it).

## Bulk operations

Creating 500 items with 500 requests is slow. Offer a batch endpoint when clients need it:

```
POST /products/batch
{"items": [{...}, {...}]}
→ 207 Multi-Status or 200 with a per-item result list
```

## Consistency checklist

- Same naming style for all fields (`created_at` everywhere — not `createdAt` in one place and `creation_date` in another)
- Same pagination, sorting and error format on every collection
- Timestamps in ISO 8601 UTC
- Every resource has an `id` and the same set of standard fields (`created_at`, `updated_at`)

## Exercises

1. Design endpoints for a **food delivery** API: restaurants, their menus, customer orders, and an action to mark an order as delivered.
2. Write the query string to get page 3 of "drinks" sorted by newest first, 25 per page, using offset pagination.
3. Why does offset pagination show a duplicate item if a new item is inserted at the top while a user is paging? How do cursors avoid this?
4. Extend `list_items` to support an optional `name_contains` filter that works together with the cursor.

## Solutions

::: details Solution 1
```
GET    /restaurants?city=yangon&q=noodle
GET    /restaurants/{id}
GET    /restaurants/{id}/menu-items
POST   /orders                         {"restaurant_id": ..., "items": [...]}
GET    /orders/{id}
GET    /users/{id}/orders
POST   /orders/{id}/deliver            (action: sets status, notifies the customer)
```
:::

::: details Solution 2
```
GET /products?category=drinks&sort=-created_at&limit=25&offset=50
```
Page 3 with 25 per page skips the first 50 items.
:::

::: details Solution 3
Page 1 showed items 1–20 (newest first). A new item is inserted at the top, so every item moves down one place: the old item 20 is now at position 21 — and `offset=20` returns it again on page 2. A cursor says "items **older than** the one with id X", which doesn't depend on positions, so inserts don't shift anything.
:::

::: details Solution 4
```python
def list_items_filtered(limit=20, cursor=None, name_contains=None):
    after = decode_cursor(cursor) if cursor else 0
    matching = (it for it in ITEMS
                if it["id"] > after and (name_contains is None or name_contains in it["name"]))
    page = []
    for it in matching:
        page.append(it)
        if len(page) == limit:
            break
    next_cursor = encode_cursor(page[-1]["id"]) if len(page) == limit else None
    return {"data": page, "next_cursor": next_cursor}

p1 = list_items_filtered(limit=3, name_contains="item 1")
assert [x["id"] for x in p1["data"]] == [1, 10, 11]
p2 = list_items_filtered(limit=3, cursor=p1["next_cursor"], name_contains="item 1")
assert [x["id"] for x in p2["data"]] == [12, 13, 14]
```
:::
