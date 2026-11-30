# SQL from Python

Applications talk to databases through a **driver** library. Python's built-in `sqlite3` module follows the standard **DB-API** (PEP 249), so code for PostgreSQL (`psycopg`) or MySQL looks almost the same.

## Connecting and querying

```python
import sqlite3

conn = sqlite3.connect("shop.db")          # creates the file if it doesn't exist
conn.execute("PRAGMA foreign_keys = ON")   # SQLite: turn on foreign key checks

conn.executescript("""
    CREATE TABLE IF NOT EXISTS products (
        id    INTEGER PRIMARY KEY,
        name  TEXT    NOT NULL,
        price INTEGER NOT NULL CHECK (price >= 0)
    );
    DELETE FROM products;
    INSERT INTO products (name, price) VALUES
        ('Green Tea', 1500), ('Coffee Beans', 9500), ('Mango Juice', 2000);
""")

cur = conn.execute("SELECT id, name, price FROM products ORDER BY price")
for row in cur:
    print(row)            # (1, 'Green Tea', 1500) ...

print(conn.execute("SELECT COUNT(*) FROM products").fetchone()[0])   # 3
```

| Method | Returns |
|---|---|
| `cur.fetchone()` | the next row, or `None` |
| `cur.fetchall()` | a list of all remaining rows |
| `cur.fetchmany(100)` | the next 100 rows — good for large results |
| `for row in cur` | rows one by one (memory-friendly) |

## Rows as dictionaries

Tuples are fragile (`row[2]` — which column was that?). Use `sqlite3.Row`:

```python
conn.row_factory = sqlite3.Row

row = conn.execute("SELECT id, name, price FROM products WHERE id = 1").fetchone()
print(row["name"], row["price"])   # Green Tea 1500
print(dict(row))                   # {'id': 1, 'name': 'Green Tea', 'price': 1500}
```

## Parameters — never build SQL with f-strings

::: danger SQL injection
```python
name = input("Search: ")
conn.execute(f"SELECT * FROM products WHERE name = '{name}'")   # ❌ NEVER
```
If someone types `x' OR '1'='1`, the query becomes `... WHERE name = 'x' OR '1'='1'` and returns **every row**. With `'; DROP TABLE products; --` it could destroy data. This is one of the most common security bugs on the web.
:::

Always pass values as **parameters**. The driver sends them separately from the SQL, so they can never be interpreted as code:

```python
name = "x' OR '1'='1"

rows = conn.execute("SELECT * FROM products WHERE name = ?", (name,)).fetchall()
print(rows)    # [] — the whole string is treated as a name, safely

# named parameters
conn.execute(
    "SELECT * FROM products WHERE price BETWEEN :low AND :high",
    {"low": 1000, "high": 5000},
).fetchall()
```

::: info Placeholder styles
`sqlite3` uses `?` or `:name`. `psycopg` (PostgreSQL) uses `%s` or `%(name)s`. Same idea, different symbols.
:::

Parameters work for **values** only — not table or column names. If a column name comes from user input (e.g. a "sort by" option), check it against an allow-list:

```python
SORTABLE = {"name", "price"}

def list_products(conn, sort_by="name"):
    if sort_by not in SORTABLE:
        raise ValueError(f"cannot sort by {sort_by!r}")
    return conn.execute(f"SELECT name, price FROM products ORDER BY {sort_by}").fetchall()
```

## Writing data and transactions

By default, `sqlite3` opens a transaction before `INSERT`/`UPDATE`/`DELETE`, and you must `commit()`. The easiest way is `with conn:` — it **commits** if the block succeeds and **rolls back** if an exception is raised:

```python
with conn:
    cur = conn.execute(
        "INSERT INTO products (name, price) VALUES (?, ?)", ("Potato Chips", 1200)
    )
    print("new id:", cur.lastrowid)

try:
    with conn:
        conn.execute("INSERT INTO products (name, price) VALUES (?, ?)", ("Cake", 3000))
        conn.execute("INSERT INTO products (name, price) VALUES (?, ?)", ("Bad", -1))  # CHECK fails
except sqlite3.IntegrityError as e:
    print("rolled back:", e)

names = [r["name"] for r in conn.execute("SELECT name FROM products")]
assert "Cake" not in names        # the whole block was undone
```

### Many rows at once

```python
new_products = [("Lemon Tea", 1800), ("Iced Coffee", 3200), ("Milk Tea", 2200)]
with conn:
    conn.executemany("INSERT INTO products (name, price) VALUES (?, ?)", new_products)
```

`executemany` is much faster than calling `execute` in a loop.

### rowcount — did anything change?

```python
with conn:
    cur = conn.execute("UPDATE products SET price = price + 100 WHERE price < ?", (2000,))
print(cur.rowcount, "rows updated")
```

## A small repository class

Keep SQL in one place instead of scattering it across your app:

```python
from dataclasses import dataclass

@dataclass
class Product:
    id: int
    name: str
    price: int

class ProductRepository:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def get(self, product_id: int) -> Product | None:
        row = self.conn.execute(
            "SELECT id, name, price FROM products WHERE id = ?", (product_id,)
        ).fetchone()
        return Product(**dict(row)) if row else None

    def search(self, text: str) -> list[Product]:
        rows = self.conn.execute(
            "SELECT id, name, price FROM products WHERE name LIKE ? ORDER BY name",
            (f"%{text}%",),               # the % goes in the VALUE, not in the SQL
        )
        return [Product(**dict(r)) for r in rows]

    def add(self, name: str, price: int) -> Product:
        with self.conn:
            cur = self.conn.execute(
                "INSERT INTO products (name, price) VALUES (?, ?) RETURNING id, name, price",
                (name, price),
            )
            return Product(**dict(cur.fetchone()))

repo = ProductRepository(conn)
print(repo.search("tea"))
print(repo.add("Jasmine Tea", 1700))
```

Because the repository receives the connection, tests can pass an in-memory database: `sqlite3.connect(":memory:")`.

## PostgreSQL with psycopg

```bash
pip install "psycopg[binary]"
```

<!-- check: skip -->
```python
import psycopg

with psycopg.connect("postgresql://shop:secret@localhost:5432/shop") as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT name, price FROM products WHERE price < %s", (5000,))
        for name, price in cur:
            print(name, price)
    conn.commit()
```

## ORMs

An **ORM** (Object-Relational Mapper) such as **SQLAlchemy** or the **Django ORM** lets you work with classes instead of writing SQL:

<!-- check: skip -->
```python
# SQLAlchemy 2.0 style
stmt = select(Product).where(Product.price < 5000).order_by(Product.name)
for product in session.scalars(stmt):
    print(product.name)
```

ORMs save time for everyday CRUD and handle parameters for you. But they still generate SQL — knowing SQL is what lets you spot slow queries, N+1 problems and design good schemas. Many teams use an ORM for simple things and raw SQL for complex reports.

## Exercises

1. Write `create_customer(conn, name, email)` that inserts a customer and returns the new id. Make it raise a friendly `ValueError` if the email already exists.
2. Write `top_products(conn, limit)` that returns the most expensive products as a list of dicts. Make sure `limit` is passed as a parameter.
3. Write `transfer_stock(conn, from_id, to_id, qty)` that moves stock between two products in one transaction and refuses if the source doesn't have enough.

## Solutions

::: details Solution 1
```python
import sqlite3

def create_customer(conn, name, email):
    try:
        with conn:
            cur = conn.execute(
                "INSERT INTO customers (name, email) VALUES (?, ?)", (name, email)
            )
            return cur.lastrowid
    except sqlite3.IntegrityError:
        raise ValueError(f"A customer with email {email!r} already exists") from None

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE)")
assert create_customer(db, "Su", "su@example.com") == 1
try:
    create_customer(db, "Su again", "su@example.com")
    raise AssertionError("should have failed")
except ValueError as e:
    print(e)
```
:::

::: details Solution 2
```python
def top_products(conn, limit=3):
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT name, price FROM products ORDER BY price DESC LIMIT ?", (limit,)
    )
    return [dict(r) for r in rows]

result = top_products(conn, 2)
assert len(result) == 2 and result[0]["price"] >= result[1]["price"]
print(result)
```
:::

::: details Solution 3
```python
def transfer_stock(conn, from_id, to_id, qty):
    with conn:   # one transaction: both updates or neither
        cur = conn.execute(
            "UPDATE stock SET qty = qty - ? WHERE product_id = ? AND qty >= ?",
            (qty, from_id, qty),
        )
        if cur.rowcount == 0:
            raise ValueError("not enough stock")   # exception → automatic ROLLBACK
        conn.execute("UPDATE stock SET qty = qty + ? WHERE product_id = ?", (qty, to_id))

db = sqlite3.connect(":memory:")
db.executescript("""
    CREATE TABLE stock (product_id INTEGER PRIMARY KEY, qty INTEGER NOT NULL);
    INSERT INTO stock VALUES (1, 10), (2, 0);
""")
transfer_stock(db, 1, 2, 4)
assert db.execute("SELECT qty FROM stock ORDER BY product_id").fetchall() == [(6,), (4,)]
try:
    transfer_stock(db, 1, 2, 100)
except ValueError:
    pass
assert db.execute("SELECT qty FROM stock ORDER BY product_id").fetchall() == [(6,), (4,)]
```
:::
