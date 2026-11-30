# Python ကနေ SQL သုံးခြင်း

Application တွေက database နဲ့ **driver** library ကနေတဆင့် ဆက်သွယ်ပါတယ်။ Python ရဲ့ built-in `sqlite3` module က standard **DB-API** (PEP 249) ကို လိုက်နာတာမို့ PostgreSQL (`psycopg`) ဒါမှမဟုတ် MySQL အတွက် code က အတူတူနီးပါး ဖြစ်ပါတယ်။

## ချိတ်ဆက်ခြင်းနဲ့ query လုပ်ခြင်း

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

| Method | ပြန်ပေးတာ |
|---|---|
| `cur.fetchone()` | နောက် row တစ်ခု၊ ဒါမှမဟုတ် `None` |
| `cur.fetchall()` | ကျန်နေတဲ့ row အားလုံးရဲ့ list |
| `cur.fetchmany(100)` | နောက် row ၁၀၀ — ရလဒ်ကြီးတွေအတွက် ကောင်းတယ် |
| `for row in cur` | row တွေကို တစ်ခုချင်း (memory သက်သာ) |

## Row တွေကို dictionary အဖြစ်

Tuple တွေက ကျိုးလွယ်ပါတယ် (`row[2]` — အဲဒါ ဘယ် column လဲ?)။ `sqlite3.Row` ကို သုံးပါ:

```python
conn.row_factory = sqlite3.Row

row = conn.execute("SELECT id, name, price FROM products WHERE id = 1").fetchone()
print(row["name"], row["price"])   # Green Tea 1500
print(dict(row))                   # {'id': 1, 'name': 'Green Tea', 'price': 1500}
```

## Parameter များ — f-string နဲ့ SQL ကို ဘယ်တော့မှ မဆောက်ပါနဲ့

::: danger SQL injection
```python
name = input("Search: ")
conn.execute(f"SELECT * FROM products WHERE name = '{name}'")   # ❌ NEVER
```
တစ်ယောက်ယောက်က `x' OR '1'='1` လို့ ရိုက်ရင် query က `... WHERE name = 'x' OR '1'='1'` ဖြစ်သွားပြီး **row တိုင်း** ကို ပြန်ပေးပါတယ်။ `'; DROP TABLE products; --` နဲ့ဆိုရင် data ကို ဖျက်ဆီးနိုင်ပါတယ်။ ဒါက web ပေါ်မှာ အဖြစ်အများဆုံး security bug တွေထဲက တစ်ခုပါ။
:::

Value တွေကို **parameter** အဖြစ် အမြဲ ပေးပါ။ Driver က သူတို့ကို SQL နဲ့ သီးခြား ပို့တာမို့ code အဖြစ် ဘယ်တော့မှ မဖတ်နိုင်ပါဘူး:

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

::: info Placeholder ပုံစံများ
`sqlite3` က `?` ဒါမှမဟုတ် `:name` ကို သုံးပါတယ်။ `psycopg` (PostgreSQL) က `%s` ဒါမှမဟုတ် `%(name)s` ကို သုံးပါတယ်။ အယူအဆ တူပြီး သင်္ကေတ ကွဲပါတယ်။
:::

Parameter တွေက **value** တွေအတွက်ပဲ အလုပ်လုပ်ပါတယ် — table ဒါမှမဟုတ် column နာမည်တွေအတွက် မဟုတ်ပါဘူး။ Column နာမည်က user input ကနေ လာရင် ("sort by" option လိုမျိုး) ခွင့်ပြုစာရင်း (allow-list) နဲ့ စစ်ပါ:

```python
SORTABLE = {"name", "price"}

def list_products(conn, sort_by="name"):
    if sort_by not in SORTABLE:
        raise ValueError(f"cannot sort by {sort_by!r}")
    return conn.execute(f"SELECT name, price FROM products ORDER BY {sort_by}").fetchall()
```

## Data ရေးခြင်းနဲ့ transaction များ

Default အနေနဲ့ `sqlite3` က `INSERT`/`UPDATE`/`DELETE` မတိုင်ခင် transaction ဖွင့်ပြီး ကိုယ်က `commit()` လုပ်ရပါတယ်။ အလွယ်ဆုံးနည်းက `with conn:` ပါ — block အောင်မြင်ရင် **commit** လုပ်ပြီး exception ဖြစ်ရင် **rollback** လုပ်ပါတယ်:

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

### Row အများကြီး တစ်ပြိုင်နက်

```python
new_products = [("Lemon Tea", 1800), ("Iced Coffee", 3200), ("Milk Tea", 2200)]
with conn:
    conn.executemany("INSERT INTO products (name, price) VALUES (?, ?)", new_products)
```

`executemany` က loop ထဲမှာ `execute` ခေါ်တာထက် အများကြီး ပိုမြန်ပါတယ်။

### rowcount — တစ်ခုခု ပြောင်းသွားလား?

```python
with conn:
    cur = conn.execute("UPDATE products SET price = price + 100 WHERE price < ?", (2000,))
print(cur.rowcount, "rows updated")
```

## Repository class သေးသေးလေး တစ်ခု

SQL ကို app တစ်ခုလုံးမှာ ပြန့်ကျဲမနေဘဲ နေရာ တစ်ခုတည်းမှာ ထားပါ:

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

Repository က connection ကို လက်ခံတာမို့ test တွေက in-memory database ကို ပေးလို့ရပါတယ်: `sqlite3.connect(":memory:")`။

## psycopg နဲ့ PostgreSQL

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

## ORM များ

**SQLAlchemy** ဒါမှမဟုတ် **Django ORM** လို **ORM** (Object-Relational Mapper) က SQL ရေးမယ့်အစား class တွေနဲ့ အလုပ်လုပ်ခွင့် ပေးပါတယ်:

<!-- check: skip -->
```python
# SQLAlchemy 2.0 style
stmt = select(Product).where(Product.price < 5000).order_by(Product.name)
for product in session.scalars(stmt):
    print(product.name)
```

ORM တွေက နေ့စဉ် CRUD အတွက် အချိန်ကုန်သက်သာစေပြီး parameter တွေကို ကိုယ့်အစား ကိုင်တွယ်ပေးပါတယ်။ ဒါပေမဲ့ သူတို့က SQL ကို ထုတ်ပေးနေတုန်းပါပဲ — နှေးတဲ့ query၊ N+1 ပြဿနာတွေကို ရှာတွေ့ဖို့နဲ့ schema ကောင်းကောင်း ဒီဇိုင်းဆွဲနိုင်ဖို့ SQL ကို သိထားရပါမယ်။ အဖွဲ့ အများအပြားက ရိုးရှင်းတဲ့ အရာတွေအတွက် ORM ကို သုံးပြီး ရှုပ်ထွေးတဲ့ report တွေအတွက် SQL အစစ်ကို သုံးကြပါတယ်။

## လေ့ကျင့်ခန်းများ

1. Customer တစ်ယောက်ကို ထည့်ပြီး id အသစ်ကို ပြန်ပေးတဲ့ `create_customer(conn, name, email)` ကို ရေးပါ။ Email ရှိပြီးသားဆိုရင် နားလည်လွယ်တဲ့ `ValueError` ထုတ်ပါ။
2. ဈေးအကြီးဆုံး product တွေကို dict list အဖြစ် ပြန်ပေးတဲ့ `top_products(conn, limit)` ကို ရေးပါ။ `limit` ကို parameter အဖြစ် ပေးကြောင်း သေချာပါစေ။
3. Product နှစ်ခုကြား stock ကို transaction တစ်ခုတည်းနဲ့ ရွှေ့ပေးပြီး မူရင်းမှာ မလုံလောက်ရင် ငြင်းပယ်တဲ့ `transfer_stock(conn, from_id, to_id, qty)` ကို ရေးပါ။

## အဖြေများ

::: details အဖြေ ၁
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

::: details အဖြေ ၂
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

::: details အဖြေ ၃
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
