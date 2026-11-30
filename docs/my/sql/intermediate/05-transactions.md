# Transaction များ

Order တစ်ခု မှာတာက ပြောင်းလဲမှု အများကြီး ပါပါတယ်: order ဆောက်၊ item တွေ ထည့်ပြီး stock ကို လျှော့ရပါတယ်။ အဆင့် ၂ ပြီးမှ server crash ဖြစ်သွားရင် ဘာဖြစ်မလဲ? Stock ကို ဘယ်တော့မှ မလျှော့ရသေးတဲ့ order တစ်ခု ဖြစ်နေပါလိမ့်မယ်။

**Transaction** က statement တွေကို **ယူနစ် တစ်ခုတည်းအဖြစ်** အောင်မြင် ဒါမှမဟုတ် ကျရှုံးအောင် အုပ်စုဖွဲ့ပေးပါတယ်။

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

`ROLLBACK` က `BEGIN` ကတည်းက အားလုံးကို ပြန်ဖျက်ပါတယ်:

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

ဘာမှ မပျောက်ပါဘူး။ `BEGIN` မပါရင် statement တစ်ခုချင်းက ချက်ချင်း commit လုပ်တဲ့ ကိုယ်ပိုင် transaction ဖြစ်ပါတယ် (**autocommit**)။

## ACID

Transaction တွေက အာမခံချက် လေးခု ပေးပါတယ်:

| | Property | အဓိပ္ပာယ် |
|---|---|---|
| **A** | Atomicity | အားလုံး ဒါမှမဟုတ် ဘာမှမ — ဘယ်တော့မှ တစ်ဝက်တစ်ပျက် မဖြစ် |
| **C** | Consistency | Constraint တွေ (key, CHECK) က အရင်နဲ့ ပြီးနောက် မှန်နေဆဲ |
| **I** | Isolation | တပြိုင်နက် run နေတဲ့ transaction တွေက တစ်ခုနဲ့တစ်ခုရဲ့ မပြီးသေးတဲ့ အလုပ်ကို မမြင် |
| **D** | Durability | Commit လုပ်ပြီးတာနဲ့ crash နဲ့ မီးပျက်တာကို ခံနိုင်တယ် |

## Fail ဖြစ်တဲ့ transaction

Transaction ထဲမှာ constraint error ဖြစ်ရင် rollback လုပ်သင့်ပါတယ်၊ ဒါမှ အရင် statement တွေလည်း ပြန်ပျက်မှာပါ။ Application code မှာ ဒီလို ပုံစံ ဖြစ်ပါတယ်:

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

## Savepoint များ — တစ်စိတ်တစ်ပိုင်း rollback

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

## Concurrency ပြဿနာများ

User အများကြီး တပြိုင်နက် အလုပ်လုပ်တဲ့အခါ transaction တွေက တစ်ခုနဲ့တစ်ခု အနှောင့်အယှက် ဖြစ်နိုင်ပါတယ်။ ဂန္ထဝင် ပြဿနာများ:

| ပြဿနာ | ဘာဖြစ်လဲ |
|---|---|
| **Dirty read** | တခြား transaction ရဲ့ **commit မလုပ်ရသေးတဲ့** ပြောင်းလဲမှု (rollback ဖြစ်နိုင်တာ) ကို ဖတ်မိခြင်း |
| **Non-repeatable read** | Transaction တစ်ခုထဲမှာ row တစ်ခုတည်းကို နှစ်ခါဖတ်ပြီး value မတူတာ ရခြင်း |
| **Phantom read** | Query တစ်ခုတည်းကို နှစ်ခါ run ပြီး ဒုတိယအကြိမ်မှာ **row အသစ်** တွေ ရခြင်း |
| **Lost update** | Transaction နှစ်ခုက value တစ်ခုကို ဖတ်ပြီး နှစ်ခုလုံး ပြင်ကာ တစ်ခုက နောက်တစ်ခုကို ထပ်ရေးသွားခြင်း |

### Lost update

လူနှစ်ယောက်က နောက်ဆုံး wireless mouse ကို တပြိုင်နက် ဝယ်ကြပါတယ်:

```
Transaction A                         Transaction B
SELECT stock → 1
                                      SELECT stock → 1
UPDATE stock = 1 - 1 = 0
                                      UPDATE stock = 1 - 1 = 0
COMMIT                                COMMIT
        → two mice sold, but stock only went down by one 😱
```

ပြင်နည်းများ:

1. **တွက်ချက်မှုကို database ထဲမှာ atomic ဖြစ်အောင်၊ guard နဲ့ လုပ်ပါ:**

   ```sql
   UPDATE products SET stock = stock - 1 WHERE id = 9 AND stock >= 1;
   -- then check how many rows changed: 0 means "sold out"
   ```

2. ဆုံးဖြတ်နေတုန်း **row ကို lock လုပ်ပါ** (PostgreSQL/MySQL): `SELECT stock FROM products WHERE id = 9 FOR UPDATE;` — တခြား transaction တွေက ကိုယ် commit မလုပ်မချင်း စောင့်ရပါတယ်။

3. **Optimistic locking:** `version` column တစ်ခု ထားပြီး `WHERE id = 9 AND version = 7` နဲ့ update လုပ်ပါ။ Row 0 ခု ပြောင်းရင် တခြားသူက အရင်ရောက်သွားပြီ — ပြန်ကြိုးစားပါ။

## Isolation level များ

SQL standard က level လေးခု သတ်မှတ်ထားပါတယ်။ Isolation ပိုအားကောင်းလေ = anomaly နည်းလေ၊ ဒါပေမဲ့ စောင့်ရတာ ဒါမှမဟုတ် ပြန်ကြိုးစားရတာ ပိုများလေ ပါ။

| Level | Dirty read | Non-repeatable | Phantom |
|---|---|---|---|
| Read Uncommitted | ဖြစ်နိုင် | ဖြစ်နိုင် | ဖြစ်နိုင် |
| Read Committed *(PostgreSQL default)* | — | ဖြစ်နိုင် | ဖြစ်နိုင် |
| Repeatable Read | — | — | ဖြစ်နိုင်* |
| Serializable | — | — | — |

\*PostgreSQL ရဲ့ Repeatable Read က phantom ကိုပါ တားပါတယ်။ SQLite ကတော့ အမြဲ **Serializable** လို အလုပ်လုပ်ပါတယ် — တစ်ကြိမ်မှာ ရေးသူ တစ်ယောက်ကိုပဲ ခွင့်ပြုပါတယ်။

<!-- check: skip -->
```sql
-- PostgreSQL
BEGIN ISOLATION LEVEL SERIALIZABLE;
...
COMMIT;   -- may fail with a "could not serialize" error → your code should retry
```

## လက်တွေ့ စည်းမျဉ်းများ

- Transaction တွေကို **တိုတို** ထားပါ — transaction ထဲမှာ user input ဒါမှမဟုတ် နှေးတဲ့ API call ကို ဘယ်တော့မှ မစောင့်ပါနဲ့။
- Error တွေကို **rollback** နဲ့ အမြဲ ကိုင်တွယ်ပါ (library အများစုက Python မှာ `with db:` ဒါမှမဟုတ် Go မှာ `defer tx.Rollback()` နဲ့ ကိုယ့်အစား လုပ်ပေးပါတယ်)။
- ဖြစ်နိုင်ရင် stock စစ်တာနဲ့ balance စစ်တာတွေကို `UPDATE ... WHERE` **ထဲမှာ** ထည့်ပါ။

## လေ့ကျင့်ခန်းများ

1. Product 1 ကနေ product 3 ကို stock ၂ ခု ရွှေ့တဲ့ transaction တစ်ခု ရေးပါ (ဂိုဒေါင်နေရာ တစ်ခုတည်းမှာ ရှိတယ်လို့ ယူဆပါ)။ ပြီးရင် stock တွေကို စစ်ပါ။
2. Transaction တစ်ခု စပြီး ဖျက်သိမ်းထားတဲ့ order အားလုံးနဲ့ သူတို့ item တွေကို ဖျက်ကာ အရေအတွက်ကို ကြည့်ပြီး rollback လုပ်ပါ။ ဘာမှ မပြောင်းကြောင်း အတည်ပြုပါ။
3. Stock လုံလောက်မှ **သာ** product 4 ကို ၃၀ ခု ရောင်းတဲ့ `UPDATE` တစ်ခုတည်း ရေးပါ။ ၁၅၀ ခုနဲ့ နှစ်ခါ run ပါ — ဒုတိယအကြိမ်မှာ ဘာဖြစ်လဲ?

## အဖြေများ

::: details အဖြေ ၁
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

::: details အဖြေ ၂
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

::: details အဖြေ ၃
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

ဒုတိယ `UPDATE` က ဘယ် row နဲ့မှ မကိုက်တာမို့ stock က ဘယ်တော့မှ အနုတ် မဖြစ်ပါဘူး။ Customer ကို ကုန်သွားပြီလို့ ပြောဖို့ application က "သက်ရောက်ခဲ့တဲ့ row" အရေအတွက် (Python မှာ `cursor.rowcount`၊ Go မှာ `result.RowsAffected()`) ကို စစ်ပါတယ်။
:::
