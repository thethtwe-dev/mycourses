# Window Function များ

`GROUP BY` က row အများကြီးကို တစ်ခုတည်းအဖြစ် ချုံ့ပါတယ်။ **Window function** တွေကတော့ row အုပ်စုတစ်ခုကို ဖြတ်ပြီး တွက်ပေမဲ့ **row တိုင်းကို ထိန်းထားပါတယ်**။ ဒီလို မေးခွန်းတွေကို ဖြေပေးပါတယ်:

- "Category တစ်ခုချင်းအတွင်း product တွေကို ဈေးနှုန်းအလိုက် အဆင့်သတ်မှတ်ပါ"
- "ရက်အလိုက် ဝင်ငွေရဲ့ running total"
- "Order တစ်ခုချင်းက customer ရဲ့ အရင် order နဲ့ ဘယ်လို ကွာလဲ?"

## အခြေခံ ပုံစံ

<!-- check: skip -->
```sql
function(...) OVER (PARTITION BY ... ORDER BY ...)
```

- `PARTITION BY` — row တွေကို အုပ်စုတွေ ခွဲပါတယ် (GROUP BY လိုပဲ၊ ဒါပေမဲ့ row တွေကို မချုံ့ပါဘူး)။ မဖြစ်မနေ မလိုပါ။
- `ORDER BY` — partition တစ်ခုချင်းအတွင်း အစဉ်။ အဆင့်သတ်မှတ်ခြင်းနဲ့ running total တွေအတွက် လိုပါတယ်။

## Window အဖြစ် aggregate

Product တစ်ခုချင်းကို သူ့ category ရဲ့ ပျမ်းမျှဈေးနှုန်း ဘေးမှာ ပြပါ:

```sql
SELECT name,
       category_id,
       price,
       ROUND(AVG(price) OVER (PARTITION BY category_id)) AS category_avg,
       price - ROUND(AVG(price) OVER (PARTITION BY category_id)) AS diff
FROM products
ORDER BY category_id, price;
```
<!-- result -->
| name | category_id | price | category_avg | diff |
|---|---|---|---|---|
| Green Tea | 1 | 1500 | 4333.0 | -2833.0 |
| Mango Juice | 1 | 2000 | 4333.0 | -2333.0 |
| Coffee Beans 250g | 1 | 9500 | 4333.0 | 5167.0 |
| Potato Chips | 2 | 1200 | 2350.0 | -1150.0 |
| Tea Leaf Salad Mix | 2 | 3500 | 2350.0 | 1150.0 |
| Learn Python (book) | 3 | 25000 | 26500.0 | -1500.0 |
| Learn Go (book) | 3 | 28000 | 26500.0 | 1500.0 |
| USB-C Cable | 4 | 6500 | 39833.0 | -33333.0 |
| Wireless Mouse | 4 | 18000 | 39833.0 | -21833.0 |
| Mechanical Keyboard | 4 | 95000 | 39833.0 | 55167.0 |
<!-- /result -->

`GROUP BY` နဲ့ဆိုရင် row ၄ ခုပဲ (category တစ်ခုကို တစ်ခု) ရပါလိမ့်မယ်။ Window version က product ၁၀ ခုလုံးကို ထိန်းထားပါတယ်။

## အဆင့်သတ်မှတ်ခြင်း: ROW_NUMBER, RANK, DENSE_RANK

```sql
SELECT name,
       price,
       ROW_NUMBER() OVER (ORDER BY price DESC) AS row_num,
       RANK()       OVER (ORDER BY price DESC) AS rnk,
       DENSE_RANK() OVER (ORDER BY price DESC) AS dense
FROM (SELECT name, price FROM products UNION ALL SELECT 'Learn Rust (book)', 28000)
ORDER BY price DESC
LIMIT 5;
```
<!-- result -->
| name | price | row_num | rnk | dense |
|---|---|---|---|---|
| Mechanical Keyboard | 95000 | 1 | 1 | 1 |
| Learn Go (book) | 28000 | 2 | 2 | 2 |
| Learn Rust (book) | 28000 | 3 | 2 | 2 |
| Learn Python (book) | 25000 | 4 | 4 | 3 |
| Wireless Mouse | 18000 | 5 | 5 | 4 |
<!-- /result -->

| Function | တူနေတာတွေ ရတာ... | တူပြီးနောက် အဆင့် |
|---|---|---|
| `ROW_NUMBER()` | မတူတဲ့ ကိန်း (စိတ်ကြိုက် အစဉ်) | ဆက်သွား: 1, 2, 3 |
| `RANK()` | ကိန်းတူ | ကျော်: 1, 2, 2, **4** |
| `DENSE_RANK()` | ကိန်းတူ | ကွက်လပ် မရှိ: 1, 2, 2, **3** |

### အုပ်စုတစ်ခုချင်းရဲ့ ထိပ်ဆုံး N ခု

ဂန္ထဝင် ပြဿနာ: "**category တစ်ခုချင်းထဲက** ဈေးအကြီးဆုံး product"။ Category တစ်ခုချင်းအတွင်း အဆင့်သတ်မှတ်ပြီး အဆင့် 1 ကို ထားပါ:

```sql
WITH ranked AS (
    SELECT p.name, c.name AS category, p.price,
           ROW_NUMBER() OVER (PARTITION BY p.category_id ORDER BY p.price DESC) AS rn
    FROM products p
    JOIN categories c ON c.id = p.category_id
)
SELECT category, name, price
FROM ranked
WHERE rn = 1
ORDER BY price DESC;
```
<!-- result -->
| category | name | price |
|---|---|---|
| Electronics | Mechanical Keyboard | 95000 |
| Books | Learn Go (book) | 28000 |
| Drinks | Coffee Beans 250g | 9500 |
| Snacks | Tea Leaf Salad Mix | 3500 |
<!-- /result -->

Window function ကို `WHERE` ထဲမှာ တိုက်ရိုက် ထည့်လို့ မရပါဘူး (window တွေကို `WHERE` ပြီးမှ တွက်လို့ပါ)၊ ဒါကြောင့် CTE ဒါမှမဟုတ် subquery နဲ့ အုပ်ပါ။

## Running total များ

```sql
WITH daily AS (
    SELECT o.ordered_on, SUM(i.quantity * i.unit_price) AS revenue
    FROM orders o
    JOIN order_items i ON i.order_id = o.id
    WHERE o.status <> 'cancelled'
    GROUP BY o.ordered_on
)
SELECT ordered_on,
       revenue,
       SUM(revenue) OVER (ORDER BY ordered_on) AS running_total
FROM daily
ORDER BY ordered_on;
```
<!-- result -->
| ordered_on | revenue | running_total |
|---|---|---|
| 2025-01-05 | 6900 | 6900 |
| 2025-01-09 | 34500 | 41400 |
| 2025-02-14 | 31000 | 72400 |
| 2025-02-20 | 28000 | 100400 |
| 2025-03-15 | 22500 | 122900 |
| 2025-04-01 | 53000 | 175900 |
| 2025-04-18 | 7200 | 183100 |
| 2025-05-07 | 21000 | 204100 |
| 2025-05-21 | 22000 | 226100 |
| 2025-06-03 | 3500 | 229600 |
| 2025-06-11 | 19600 | 249200 |
<!-- /result -->

Window မှာ `ORDER BY` ပါရင် aggregate တွေက **စုစည်းတဲ့ (cumulative)** ပုံစံ ဖြစ်သွားပါတယ်: row တစ်ခုချင်းက အစကနေ လက်ရှိ row အထိ အားလုံးကို ပေါင်းပါတယ်။

### Frame များ: moving average

**Frame** နဲ့ window ထဲမှာ ဘယ် row တွေ ပါမလဲ အတိအကျ ထိန်းချုပ်ပါ:

```sql
SELECT id, ordered_on,
       COUNT(*) OVER (ORDER BY ordered_on
                      ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS last_3
FROM orders
LIMIT 4;
```

`ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` = "ဒီ row နဲ့ သူ့ရှေ့က ၂ ခု" — ကာလ ၃ ခု moving average ရဲ့ အခြေခံပါ။

## LAG နဲ့ LEAD — ရှေ့နဲ့ နောက် row များ

"Customer တစ်ယောက်ချင်းရဲ့ order တွေကြား ရက်အရေအတွက်":

```sql
SELECT customer_id,
       id AS order_id,
       ordered_on,
       LAG(ordered_on) OVER (PARTITION BY customer_id ORDER BY ordered_on) AS previous_order,
       julianday(ordered_on)
         - julianday(LAG(ordered_on) OVER (PARTITION BY customer_id ORDER BY ordered_on)) AS days_since
FROM orders
WHERE customer_id IN (1, 2)
ORDER BY customer_id, ordered_on;
```
<!-- result -->
| customer_id | order_id | ordered_on | previous_order | days_since |
|---|---|---|---|---|
| 1 | 1 | 2025-01-05 | *NULL* | *NULL* |
| 1 | 3 | 2025-02-14 | 2025-01-05 | 40.0 |
| 1 | 9 | 2025-05-07 | 2025-02-14 | 82.0 |
| 2 | 2 | 2025-01-09 | *NULL* | *NULL* |
| 2 | 6 | 2025-03-15 | 2025-01-09 | 65.0 |
| 2 | 12 | 2025-06-11 | 2025-03-15 | 88.0 |
<!-- /result -->

`LAG(x)` က partition ရဲ့ ရှေ့ row မှာရှိတဲ့ `x` ရဲ့ value ပါ (ပထမ row အတွက် NULL)။ `LEAD(x)` က နောက် row ကို ကြည့်ပါတယ်။ (`julianday` က SQLite မှာ ရက်စွဲတွေ နုတ်တဲ့ နည်းလမ်းပါ၊ PostgreSQL မှာ ရက်စွဲတွေကို တိုက်ရိုက် နုတ်လို့ ရပါတယ်။)

## တခြား အသုံးဝင်တဲ့ window function များ

| Function | ပြန်ပေးတာ |
|---|---|
| `FIRST_VALUE(x)`, `LAST_VALUE(x)` | window ထဲက ပထမ/နောက်ဆုံး value |
| `NTILE(n)` | row တွေကို bucket n ခု ခွဲတယ် (quartile: `NTILE(4)`) |
| `PERCENT_RANK()`, `CUME_DIST()` | ဆွေမျိုးတော် နေရာ၊ 0 ကနေ 1 |

## လေ့ကျင့်ခန်းများ

1. Order တစ်ခုချင်းရဲ့ စုစုပေါင်းနဲ့ အဲဒါက customer ကိုယ်တိုင်ရဲ့ သုံးစွဲမှု ဘယ်နှရာခိုင်နှုန်း ဖြစ်လဲ ပြပါ။
2. `ROW_NUMBER` ကိုသုံးပြီး customer တစ်ယောက်ချင်းရဲ့ **ပထမဆုံး** order (id နဲ့ ရက်စွဲ) ကို ရှာပါ။
3. ဝန်ထမ်းတွေကို လစာနဲ့ **သူတို့ manager ရဲ့ အဖွဲ့အတွင်း** လစာအလိုက် အဆင့်ကို ပြပါ။
4. `NTILE(3)` နဲ့ product တွေကို ဈေးနှုန်း အုပ်စု ၃ ခု ခွဲပါ။

## အဖြေများ

::: details အဖြေ ၁
```sql
WITH totals AS (
    SELECT o.id, o.customer_id, SUM(i.quantity * i.unit_price) AS total
    FROM orders o JOIN order_items i ON i.order_id = o.id
    GROUP BY o.id, o.customer_id
)
SELECT customer_id, id AS order_id, total,
       ROUND(100.0 * total / SUM(total) OVER (PARTITION BY customer_id), 1) AS pct_of_customer
FROM totals
ORDER BY customer_id, id
LIMIT 6;
```
<!-- result -->
| customer_id | order_id | total | pct_of_customer |
|---|---|---|---|
| 1 | 1 | 6900 | 11.7 |
| 1 | 3 | 31000 | 52.6 |
| 1 | 9 | 21000 | 35.7 |
| 2 | 2 | 34500 | 45.0 |
| 2 | 6 | 22500 | 29.4 |
| 2 | 12 | 19600 | 25.6 |
<!-- /result -->
:::

::: details အဖြေ ၂
```sql
WITH ordered AS (
    SELECT customer_id, id, ordered_on,
           ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY ordered_on) AS n
    FROM orders
)
SELECT customer_id, id AS first_order, ordered_on
FROM ordered
WHERE n = 1;
```
<!-- result -->
| customer_id | first_order | ordered_on |
|---|---|---|
| 1 | 1 | 2025-01-05 |
| 2 | 2 | 2025-01-09 |
| 3 | 4 | 2025-02-20 |
| 4 | 5 | 2025-03-02 |
| 5 | 7 | 2025-04-01 |
| 6 | 11 | 2025-06-03 |
| 7 | 10 | 2025-05-21 |
<!-- /result -->
:::

::: details အဖြေ ၃
```sql
SELECT name, manager_id, salary,
       RANK() OVER (PARTITION BY manager_id ORDER BY salary DESC) AS rank_in_team
FROM employees
WHERE manager_id IS NOT NULL
ORDER BY manager_id, rank_in_team;
```
<!-- result -->
| name | manager_id | salary | rank_in_team |
|---|---|---|---|
| Ma Ei | 1 | 2800000 | 1 |
| U Tun | 1 | 2500000 | 2 |
| Ma Nwe | 2 | 950000 | 1 |
| Ko Phyo | 2 | 900000 | 2 |
| Ko Htet | 3 | 1600000 | 1 |
| Ma Yu | 3 | 1500000 | 2 |
| Ko Min | 6 | 800000 | 1 |
<!-- /result -->
:::

::: details အဖြေ ၄
```sql
SELECT name, price, NTILE(3) OVER (ORDER BY price) AS price_group
FROM products;
```
<!-- result -->
| name | price | price_group |
|---|---|---|
| Potato Chips | 1200 | 1 |
| Green Tea | 1500 | 1 |
| Mango Juice | 2000 | 1 |
| Tea Leaf Salad Mix | 3500 | 1 |
| USB-C Cable | 6500 | 2 |
| Coffee Beans 250g | 9500 | 2 |
| Wireless Mouse | 18000 | 2 |
| Learn Python (book) | 25000 | 3 |
| Learn Go (book) | 28000 | 3 |
| Mechanical Keyboard | 95000 | 3 |
<!-- /result -->
:::
