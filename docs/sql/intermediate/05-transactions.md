# Transactions

Placing an order means several changes: create the order, add its items, and reduce the stock. What if the server crashes after step 2? You'd have an order whose stock was never reduced.

A **transaction** groups statements so they succeed or fail **as one unit**.

## BEGIN, COMMIT, ROLLBACK

```sql
BEGIN;

INSERT INTO orders (id, customer_id, ordered_on, status) VALUES (13, 8, '2025-06-20', 'paid');
INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES (13, 9, 1, 18000);
UPDATE products SET stock = stock - 1 WHERE id = 9;

COMMIT;     -- make all three changes permanent together

SELECT stock FROM products WHERE id = 9;
```
<!-- result -->
| stock |
|---|
| 24 |
<!-- /result -->

`ROLLBACK` undoes everything since `BEGIN`:

```sql
BEGIN;
DELETE FROM order_items;            -- oops!
SELECT COUNT(*) AS items_inside_transaction FROM order_items;
ROLLBACK;

SELECT COUNT(*) AS items_after_rollback FROM order_items;
```
<!-- result -->
| items_after_rollback |
|---|
| 23 |
<!-- /result -->

Nothing was lost. Without `BEGIN`, each statement is its own transaction that commits immediately (**autocommit**).

## ACID

Transactions give four guarantees:

| | Property | Meaning |
|---|---|---|
| **A** | Atomicity | All or nothing — never half-done |
| **C** | Consistency | Constraints (keys, CHECKs) hold before and after |
| **I** | Isolation | Concurrent transactions don't see each other's unfinished work |
| **D** | Durability | Once committed, it survives crashes and power loss |

## A failing transaction

A constraint error inside a transaction should lead to a rollback, so earlier statements are undone too. In application code it looks like this:

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
    CREATE TABLE accounts (id INTEGER PRIMARY KEY, owner TEXT, balance INTEGER CHECK (balance >= 0));
    INSERT INTO accounts VALUES (1, 'Su', 100), (2, 'Aung', 50);
""")

def transfer(db, src, dst, amount):
    try:
        with db:      # BEGIN … COMMIT, or ROLLBACK if an exception happens
            db.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (amount, dst))
            db.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (amount, src))
    except sqlite3.IntegrityError as e:
        print("transfer failed:", e)

transfer(db, 1, 2, 500)       # Su only has 100 → CHECK fails on the 2nd update
print(db.execute("SELECT owner, balance FROM accounts").fetchall())
# [('Su', 100), ('Aung', 50)]  ← Aung did NOT keep the +500 from the 1st update
```

## Savepoints — partial rollback

```sql
BEGIN;
UPDATE products SET price = price + 100 WHERE category_id = 1;
SAVEPOINT before_snacks;
UPDATE products SET price = 0 WHERE category_id = 2;      -- mistake
ROLLBACK TO before_snacks;                                -- undo only since the savepoint
COMMIT;

SELECT name, price FROM products WHERE category_id IN (1, 2);
```
<!-- result -->
| name | price |
|---|---|
| Green Tea | 1600 |
| Coffee Beans 250g | 9600 |
| Mango Juice | 2100 |
| Potato Chips | 1200 |
| Tea Leaf Salad Mix | 3500 |
<!-- /result -->

## Concurrency problems

When many users work at the same time, transactions can interfere. The classic problems:

| Problem | What happens |
|---|---|
| **Dirty read** | Reading another transaction's **uncommitted** change (which might be rolled back) |
| **Non-repeatable read** | Reading the same row twice in one transaction and getting different values |
| **Phantom read** | Running the same query twice and getting **new rows** the second time |
| **Lost update** | Two transactions read a value, both change it, and one overwrites the other |

### The lost update

Two people buy the last wireless mouse at the same time:

```
Transaction A                         Transaction B
SELECT stock → 1
                                      SELECT stock → 1
UPDATE stock = 1 - 1 = 0
                                      UPDATE stock = 1 - 1 = 0
COMMIT                                COMMIT
        → two mice sold, but stock only went down by one 😱
```

Fixes:

1. **Do the math in the database, atomically, with a guard:**

   ```sql
   UPDATE products SET stock = stock - 1 WHERE id = 9 AND stock >= 1;
   -- then check how many rows changed: 0 means "sold out"
   ```

2. **Lock the row** while you decide (PostgreSQL/MySQL): `SELECT stock FROM products WHERE id = 9 FOR UPDATE;` — other transactions wait until you commit.

3. **Optimistic locking:** keep a `version` column and update with `WHERE id = 9 AND version = 7`. If 0 rows changed, someone else got there first — retry.

## Isolation levels

The SQL standard defines four levels. Stronger isolation = fewer anomalies but more waiting or retries.

| Level | Dirty read | Non-repeatable | Phantom |
|---|---|---|---|
| Read Uncommitted | possible | possible | possible |
| Read Committed *(PostgreSQL default)* | — | possible | possible |
| Repeatable Read | — | — | possible* |
| Serializable | — | — | — |

\*PostgreSQL's Repeatable Read also prevents phantoms. SQLite always behaves as **Serializable** — it allows only one writer at a time.

<!-- check: skip -->
```sql
-- PostgreSQL
BEGIN ISOLATION LEVEL SERIALIZABLE;
...
COMMIT;   -- may fail with a "could not serialize" error → your code should retry
```

## Practical rules

- Keep transactions **short** — never wait for user input or a slow API call inside one.
- Always handle errors with **rollback** (most libraries do it for you with `with db:` in Python or `defer tx.Rollback()` in Go).
- Put stock checks and balance checks **inside** the `UPDATE ... WHERE` when possible.

## Exercises

1. Write a transaction that moves 2 units of stock from product 1 to product 3 (pretend they're in the same warehouse slot). Check the stocks afterwards.
2. Start a transaction, delete all cancelled orders and their items, look at the count, then roll back. Confirm nothing changed.
3. Write a single `UPDATE` that sells 30 units of product 4 **only if** there are enough in stock. Run it twice with 150 units — what happens the second time?

## Solutions

::: details Solution 1
```sql
BEGIN;
UPDATE products SET stock = stock - 2 WHERE id = 1;
UPDATE products SET stock = stock + 2 WHERE id = 3;
COMMIT;

SELECT id, name, stock FROM products WHERE id IN (1, 3);
```
<!-- result -->
| id | name | stock |
|---|---|---|
| 1 | Green Tea | 118 |
| 3 | Mango Juice | 77 |
<!-- /result -->
:::

::: details Solution 2
```sql
BEGIN;
DELETE FROM order_items WHERE order_id IN (SELECT id FROM orders WHERE status = 'cancelled');
DELETE FROM orders WHERE status = 'cancelled';
SELECT COUNT(*) FROM orders;      -- one fewer
ROLLBACK;

SELECT COUNT(*) AS orders FROM orders;
```
<!-- result -->
| orders |
|---|
| 13 |
<!-- /result -->
:::

::: details Solution 3
```sql
UPDATE products SET stock = stock - 150 WHERE id = 4 AND stock >= 150;   -- 200 → 50
UPDATE products SET stock = stock - 150 WHERE id = 4 AND stock >= 150;   -- 0 rows changed

SELECT stock FROM products WHERE id = 4;
```
<!-- result -->
| stock |
|---|
| 50 |
<!-- /result -->

The second `UPDATE` matches no rows, so stock never goes negative. Your application checks the "rows affected" count (`cursor.rowcount` in Python, `result.RowsAffected()` in Go) to tell the customer it's sold out.
:::
