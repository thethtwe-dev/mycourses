# Index နဲ့ Performance

Product ၁၀ ခုဆိုရင် query တိုင်း ချက်ချင်းပါ။ ၁၀ သန်းဆိုရင်တော့ query တစ်ခုတည်းက database က **index** ကို သုံးနိုင်မနိုင်ပေါ် မူတည်ပြီး စက္ကန့်အတော်ကြာ — ဒါမှမဟုတ် millisecond အနည်းငယ် — ကြာနိုင်ပါတယ်။

## Index ဆိုတာ ဘာလဲ?

စာအုပ်တစ်အုပ်ရဲ့ နောက်ဆုံးက အညွှန်း (index) ကို စဉ်းစားကြည့်ပါ။ "binary search" ကို ရှာဖို့ စာမျက်နှာတိုင်း မဖတ်ဘဲ အက္ခရာစဉ်အလိုက် ရှာပြီး စာမျက်နှာ 214 ကို တန်းသွားပါတယ်။

Index မရှိရင် database က **full table scan** လုပ်ပါတယ်: row တိုင်းကို ဖတ်ပြီး condition ကို စစ်ပါတယ် — O(n)။ Column ပေါ်မှာ index ရှိရင် **B-tree** (DSA course ထဲက BST လို balanced search tree ပါပဲ၊ ဒါပေမဲ့ node တစ်ခုမှာ child အများကြီး) ကို ရှာပါတယ် — O(log n)။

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

Row ၁၀ သန်းမှာ B-tree က ဘယ် value ကိုမဆို ရှာဖို့ level ~၄ ဆင့်ပဲ လိုပါတယ်။

## Index ဆောက်ခြင်း

```sql
CREATE INDEX idx_orders_customer_id ON orders (customer_id);
```

Primary key တွေနဲ့ `UNIQUE` column တွေက index ကို အလိုအလျောက် ရပါတယ်။ SQLite ဒါမှမဟုတ် PostgreSQL မှာ **foreign key တွေကတော့ မရပါဘူး** — အဲဒါတွေပေါ်မှာ အမြဲ join လုပ်နေတာမို့ ကိုယ်တိုင် index လုပ်ပါ။

<!-- check: skip -->
```sql
CREATE INDEX idx_order_items_product_id ON order_items (product_id);
CREATE INDEX idx_products_category_id   ON products (category_id);
```

## EXPLAIN — database ကို သူ့အစီအစဉ် မေးကြည့်ခြင်း

```sql
EXPLAIN QUERY PLAN
SELECT * FROM customers WHERE city = 'Yangon';
```
<!-- result -->
| id | parent | notused | detail |
|---|---|---|---|
| 2 | 0 | 216 | SCAN customers |
<!-- /result -->

`detail` column ကို ကြည့်ပါ: `SCAN customers` = full table scan။ Index ထည့်ပြီး ထပ်မေးကြည့်ပါ:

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

`SEARCH ... USING INDEX` = index ကို သုံးတယ်။ 🎉

PostgreSQL မှာ `EXPLAIN ANALYZE` ကို သုံးပါ — query ကို run ပြီး အဆင့်တစ်ခုချင်းရဲ့ တကယ့်အချိန်ကို ပြပါတယ်:

<!-- check: skip -->
```sql
EXPLAIN ANALYZE SELECT * FROM customers WHERE city = 'Yangon';
--  Index Scan using idx_customers_city on customers  (cost=0.29..8.31 rows=1 width=64)
--                                                    (actual time=0.021..0.023 rows=3 loops=1)
--  Execution Time: 0.045 ms
```

## Composite index များ

Index တစ်ခုက **column အများကြီး** ကို လွှမ်းခြုံနိုင်ပါတယ်။ အစဉ်က အရေးကြီးပါတယ် — ပထမ column နဲ့ စီပြီး အဲဒီအတွင်းမှာ ဒုတိယ column နဲ့ စီပါတယ် (ဖုန်းစာအုပ်လိုပါပဲ: မျိုးရိုးနာမည်၊ ပြီးမှ ရှေ့နာမည်)။

```sql
CREATE INDEX idx_orders_customer_date ON orders (customer_id, ordered_on);
```

ဒီ index တစ်ခုက ဒါတွေကို ကူညီပါတယ်:

- `WHERE customer_id = 1` ✅ (ပထမ column ကို သုံးတယ်)
- `WHERE customer_id = 1 AND ordered_on >= '2025-03-01'` ✅
- `WHERE customer_id = 1 ORDER BY ordered_on` ✅ (စီပြီးသား — sort အဆင့် အပို မလို)
- `WHERE ordered_on >= '2025-03-01'` ❌ — ပထမ column ကို ကျော်လို့ မရဘူး (**leftmost prefix rule**)

```sql
EXPLAIN QUERY PLAN
SELECT id, ordered_on FROM orders WHERE customer_id = 1 ORDER BY ordered_on;
```
<!-- result -->
| id | parent | notused | detail |
|---|---|---|---|
| 3 | 0 | 54 | SEARCH orders USING COVERING INDEX idx_orders_customer_date (customer_id=?) |
<!-- /result -->

**COVERING INDEX** ဆိုတာ query လိုတဲ့ column တိုင်းက index ထဲမှာ ရှိနေတာမို့ table ကိုယ်တိုင်ကို လုံးဝ မထိရတော့ပါဘူး — ဖြစ်နိုင်သမျှ အမြန်ဆုံး plan ပါ။

## Index သုံးတာကို တားဆီးတဲ့ အရာများ

| Query | ပြဿနာ | ပိုကောင်းတာ |
|---|---|---|
| `WHERE LOWER(email) = 'su@example.com'` | Column ပေါ်က function က index ကနေ ဖုံးကွယ်ထားတယ် | Email တွေကို စာလုံးအသေးနဲ့ သိမ်းပါ၊ ဒါမှမဟုတ် `LOWER(email)` ပေါ်မှာ index ဆောက်ပါ |
| `WHERE name LIKE '%min'` | ရှေ့က `%` က စီထားတဲ့ အစဉ်ကို သုံးလို့ မရ | Full-text search |
| `WHERE price + 0 > 1000` | Column ပေါ်မှာ သင်္ချာတွက်ထားတယ် | `WHERE price > 1000` |
| `WHERE status <> 'shipped'` | ဘယ်လိုပဲ row အများစုနဲ့ ကိုက်တယ် | (များသောအားဖြင့် scan လုပ်တာ အဆင်ပြေ) |

## Index တွေရဲ့ ကုန်ကျစရိတ်

Index တွေက အလကား မဟုတ်ပါဘူး:

- `INSERT`, `UPDATE` နဲ့ `DELETE` တိုင်းက table ပေါ်က index တိုင်းကိုလည်း update လုပ်ရပါတယ်။
- Disk space နဲ့ memory ကို သုံးပါတယ်။

ဒါကြောင့်: column တိုင်းကို မဟုတ်ဘဲ **မကြာခဏ filter၊ join နဲ့ sort လုပ်တဲ့ column တွေကို index လုပ်ပါ** — foreign key၊ email၊ report တွေမှာ သုံးတဲ့ ရက်စွဲ စတာတွေပါ။ မတူတဲ့ value အနည်းငယ်ပဲ ရှိတဲ့ column (boolean လို) ပေါ်က index တွေက အထောက်အကူ ဖြစ်ခဲပါတယ်။

## တခြား performance အကြံများ

- **လိုတဲ့ column တွေကိုပဲ select လုပ်ပါ။** `SELECT *` က data ပိုဖတ်ပြီး ပိုပို့ရကာ covering index ကို တားဆီးပါတယ်။
- **N+1 query ပြဿနာကို ရှောင်ပါ။** Order ၁၀၀ ကို ယူပြီး order တစ်ခုချင်းရဲ့ customer ကို ယူဖို့ query တစ်ခုစီ run ရင် = query ၁၀၁ ခု။ အဲဒီအစား `JOIN` တစ်ခုတည်း သုံးပါ။
- **Offset ကြီးကြီးတွေ မဟုတ်ဘဲ key တွေနဲ့ စာမျက်နှာ ခွဲပါ။** `OFFSET 100000` က row ၁၀၀,၀၀၀ ကို ဖတ်ပြီး လွှင့်ပစ်နေတုန်းပါပဲ။ "Keyset pagination" က အများကြီး ပိုမြန်ပါတယ်: `WHERE id > :last_seen_id ORDER BY id LIMIT 20`။
- **တိုင်းတာပါ။** မှန်းဆမနေခင် နှေးတဲ့ query တွေပေါ်မှာ `EXPLAIN` ကို သုံးပါ။

## လေ့ကျင့်ခန်းများ

1. `SELECT * FROM order_items WHERE product_id = 2` အတွက် `EXPLAIN QUERY PLAN` ကို run ပါ။ Index ကို သုံးလား? Index တစ်ခု ထည့်ပြီး ထပ်စစ်ပါ။
2. ဒီ query ကို အကောင်းဆုံး ကူညီမယ့် index တစ်ခုက ဘာလဲ? `SELECT * FROM orders WHERE status = 'paid' AND ordered_on >= '2025-04-01' ORDER BY ordered_on`
3. Keyset pagination သုံးအောင် ပြန်ရေးပါ: `SELECT * FROM products ORDER BY id LIMIT 3 OFFSET 6`။
4. ကျွန်တော်တို့ schema မှာ `CREATE INDEX ... ON customers (email)` က ဘာကြောင့် အလကား ဖြစ်နိုင်လဲ?

## အဖြေများ

::: details အဖြေ ၁
```sql
EXPLAIN QUERY PLAN SELECT * FROM order_items WHERE product_id = 2;
```
<!-- result -->
| id | parent | notused | detail |
|---|---|---|---|
| 2 | 0 | 216 | SCAN order_items |
<!-- /result -->

Primary key က `(order_id, product_id)` ပါ — `product_id` က **ဒုတိယ** column ဖြစ်လို့ တစ်ခုတည်း သုံးလို့ မရပါဘူး (leftmost prefix rule)။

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

::: details အဖြေ ၂
```sql
CREATE INDEX idx_orders_status_date ON orders (status, ordered_on);
```
ညီမျှခြင်း column (`status = ...`) ကို အရင်၊ ပြီးမှ range/sort column (`ordered_on`)။ Index က 'paid' row အားလုံးကို ရက်စွဲအလိုက် စီပြီးသား ရှာပေးပါတယ်။
:::

::: details အဖြေ ၃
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

::: details အဖြေ ၄
`email` ကို `UNIQUE` လို့ ကြေညာထားပြီး `UNIQUE` constraint တိုင်းက index ကို ဆောက်ပြီးသားပါ။ ဒုတိယ တစ်ခုက ရေးတာကို နှေးစေရုံပါပဲ။
:::
