# Indexes & Performance

With 10 products every query is instant. With 10 million, the same query can take seconds — or milliseconds — depending on whether the database can use an **index**.

## What is an index?

Think of the index at the back of a book. Instead of reading every page to find "binary search", you look it up alphabetically and jump straight to page 214.

Without an index, the database does a **full table scan**: it reads every row and checks the condition — O(n). With an index on the column, it searches a **B-tree** (a balanced search tree, like the BST in the DSA course but with many children per node) — O(log n).

```
               B-tree index on customers(email)
                    ┌─────────────────┐
                    │  hla | su       │
                    └──┬──────┬─────┬─┘
          ┌────────────┘      │     └──────────────┐
   ┌──────┴───────┐   ┌───────┴──────┐    ┌────────┴───────┐
   │ aung | kyaw  │   │ mya | naylin │    │ thida | zaw    │
   └──────────────┘   └──────────────┘    └────────────────┘
          each entry points to the row's location on disk
```

With 10 million rows, a B-tree needs only ~4 levels to find any value.

## Creating an index

```sql
CREATE INDEX idx_orders_customer_id ON orders (customer_id);
```

Primary keys and `UNIQUE` columns get an index automatically. **Foreign keys do not** in SQLite or PostgreSQL — index them yourself, because you join on them constantly.

<!-- check: skip -->
```sql
CREATE INDEX idx_order_items_product_id ON order_items (product_id);
CREATE INDEX idx_products_category_id   ON products (category_id);
```

## EXPLAIN — ask the database for its plan

```sql
EXPLAIN QUERY PLAN
SELECT * FROM customers WHERE city = 'Yangon';
```
<!-- result -->
| id | parent | notused | detail |
|---|---|---|---|
| 2 | 0 | 216 | SCAN customers |
<!-- /result -->

Look at the `detail` column: `SCAN customers` = full table scan. Add an index and ask again:

```sql
CREATE INDEX idx_customers_city ON customers (city);

EXPLAIN QUERY PLAN
SELECT * FROM customers WHERE city = 'Yangon';
```
<!-- result -->
| id | parent | notused | detail |
|---|---|---|---|
| 3 | 0 | 62 | SEARCH customers USING INDEX idx_customers_city (city=?) |
<!-- /result -->

`SEARCH ... USING INDEX` = the index is used. 🎉

In PostgreSQL, use `EXPLAIN ANALYZE` — it runs the query and shows the real time of each step:

<!-- check: skip -->
```sql
EXPLAIN ANALYZE SELECT * FROM customers WHERE city = 'Yangon';
--  Index Scan using idx_customers_city on customers  (cost=0.29..8.31 rows=1 width=64)
--                                                    (actual time=0.021..0.023 rows=3 loops=1)
--  Execution Time: 0.045 ms
```

## Composite indexes

An index can cover **several columns**. Order matters — it's sorted by the first column, then the second within it (like a phone book: last name, then first name).

```sql
CREATE INDEX idx_orders_customer_date ON orders (customer_id, ordered_on);
```

This one index helps:

- `WHERE customer_id = 1` ✅ (uses the first column)
- `WHERE customer_id = 1 AND ordered_on >= '2025-03-01'` ✅
- `WHERE customer_id = 1 ORDER BY ordered_on` ✅ (already sorted — no extra sort step)
- `WHERE ordered_on >= '2025-03-01'` ❌ — can't skip the first column (the **leftmost prefix rule**)

```sql
EXPLAIN QUERY PLAN
SELECT id, ordered_on FROM orders WHERE customer_id = 1 ORDER BY ordered_on;
```
<!-- result -->
| id | parent | notused | detail |
|---|---|---|---|
| 3 | 0 | 54 | SEARCH orders USING COVERING INDEX idx_orders_customer_date (customer_id=?) |
<!-- /result -->

**COVERING INDEX** means every column the query needs is inside the index, so the table itself isn't touched at all — the fastest possible plan.

## Things that prevent index use

| Query | Problem | Better |
|---|---|---|
| `WHERE LOWER(email) = 'su@example.com'` | A function on the column hides it from the index | Store emails lowercase, or create an index on `LOWER(email)` |
| `WHERE name LIKE '%min'` | A leading `%` can't use sorted order | Full-text search |
| `WHERE price + 0 > 1000` | Arithmetic on the column | `WHERE price > 1000` |
| `WHERE status <> 'shipped'` | Matches most rows anyway | (Usually fine to scan) |

## The cost of indexes

Indexes aren't free:

- Every `INSERT`, `UPDATE` and `DELETE` must also update every index on the table.
- They use disk space and memory.

So: **index the columns you filter, join and sort on often** — foreign keys, emails, dates used in reports — not every column. Indexes on columns with only a few distinct values (like a boolean) rarely help.

## Other performance tips

- **Select only the columns you need.** `SELECT *` reads and sends more data, and prevents covering indexes.
- **Avoid the N+1 query problem.** Fetching 100 orders, then running one query per order to get its customer = 101 queries. Use one `JOIN` instead.
- **Paginate with keys, not big offsets.** `OFFSET 100000` still reads and throws away 100,000 rows. "Keyset pagination" is much faster: `WHERE id > :last_seen_id ORDER BY id LIMIT 20`.
- **Measure.** Use `EXPLAIN` on slow queries before guessing.

## Exercises

1. Run `EXPLAIN QUERY PLAN` for `SELECT * FROM order_items WHERE product_id = 2`. Is an index used? Add one and check again.
2. Which single index would best help this query? `SELECT * FROM orders WHERE status = 'paid' AND ordered_on >= '2025-04-01' ORDER BY ordered_on`
3. Rewrite to use keyset pagination: `SELECT * FROM products ORDER BY id LIMIT 3 OFFSET 6`.
4. Why might `CREATE INDEX ... ON customers (email)` be pointless in our schema?

## Solutions

::: details Solution 1
```sql
EXPLAIN QUERY PLAN SELECT * FROM order_items WHERE product_id = 2;
```
<!-- result -->
| id | parent | notused | detail |
|---|---|---|---|
| 2 | 0 | 216 | SCAN order_items |
<!-- /result -->

The primary key is `(order_id, product_id)` — `product_id` is the **second** column, so it can't be used alone (leftmost prefix rule).

```sql
CREATE INDEX idx_order_items_product ON order_items (product_id);
EXPLAIN QUERY PLAN SELECT * FROM order_items WHERE product_id = 2;
```
<!-- result -->
| id | parent | notused | detail |
|---|---|---|---|
| 3 | 0 | 62 | SEARCH order_items USING INDEX idx_order_items_product (product_id=?) |
<!-- /result -->
:::

::: details Solution 2
```sql
CREATE INDEX idx_orders_status_date ON orders (status, ordered_on);
```
Equality column first (`status = ...`), then the range/sort column (`ordered_on`). The index finds all 'paid' rows already sorted by date.
:::

::: details Solution 3
```sql
-- the previous page ended at id 6
SELECT * FROM products WHERE id > 6 ORDER BY id LIMIT 3;
```
<!-- result -->
| id | name | category_id | price | stock |
|---|---|---|---|---|
| 7 | Learn Go (book) | 3 | 28000 | 10 |
| 8 | USB-C Cable | 4 | 6500 | 80 |
| 9 | Wireless Mouse | 4 | 18000 | 25 |
<!-- /result -->
:::

::: details Solution 4
`email` is declared `UNIQUE`, and every `UNIQUE` constraint already creates an index. A second one just slows down writes.
:::
