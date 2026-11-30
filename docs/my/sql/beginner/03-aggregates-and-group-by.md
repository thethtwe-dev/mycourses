# Aggregate နဲ့ GROUP BY

အခုထိ ရလဒ် row တစ်ခုချင်းက table row တစ်ခုကနေ လာခဲ့ပါတယ်။ **Aggregate function** တွေက row အများကြီးကို value တစ်ခုတည်းအဖြစ် ပေါင်းပေးပါတယ်။

## Aggregate function များ

| Function | ပြန်ပေးတာ |
|---|---|
| `COUNT(*)` | row အရေအတွက် |
| `COUNT(column)` | column ထဲက **NULL မဟုတ်တဲ့** value အရေအတွက် |
| `SUM(x)` | စုစုပေါင်း |
| `AVG(x)` | ပျမ်းမျှ |
| `MIN(x)`, `MAX(x)` | အငယ်ဆုံး / အကြီးဆုံး |

```sql
SELECT COUNT(*)              AS products,
       MIN(price)            AS cheapest,
       MAX(price)            AS most_expensive,
       ROUND(AVG(price))     AS average_price,
       SUM(price * stock)    AS stock_value
FROM products;
```
<!-- result -->
| products | cheapest | most_expensive | average_price | stock_value |
|---|---|---|---|---|
| 10 | 1200 | 95000 | 19020.0 | 2785000 |
<!-- /result -->

```sql
SELECT COUNT(*) AS customers, COUNT(city) AS with_city, COUNT(DISTINCT city) AS cities
FROM customers;
```
<!-- result -->
| customers | with_city | cities |
|---|---|---|
| 8 | 7 | 4 |
<!-- /result -->

`COUNT(city)` က NULL city ကို ကျော်ပါတယ်၊ `COUNT(DISTINCT city)` က မထပ်တဲ့ value တွေကို ရေတွက်ပါတယ်။

## GROUP BY — အုပ်စုတစ်ခုကို ရလဒ်တစ်ခု

"မြို့တစ်မြို့ချင်းမှာ customer ဘယ်နှယောက် ရှိလဲ?"

```sql
SELECT city, COUNT(*) AS customers
FROM customers
GROUP BY city
ORDER BY customers DESC;
```
<!-- result -->
| city | customers |
|---|---|
| Yangon | 3 |
| Mandalay | 2 |
| Naypyitaw | 1 |
| Bago | 1 |
| *NULL* | 1 |
<!-- /result -->

`GROUP BY city` က မြို့တူတဲ့ row တွေကို အုပ်စုတစ်ခုထဲ ထည့်ပြီး aggregate တွေကို **အုပ်စုအလိုက်** တွက်ပါတယ်။ NULL က ကိုယ်ပိုင် အုပ်စု ဖြစ်ပါတယ်။

```
customers                         GROUP BY city            result
┌──────────┬──────────┐          ┌───────────┐
│ Aung     │ Yangon   │──┐       │ Yangon    │ 3 rows ──▶ Yangon     3
│ Kyaw     │ Yangon   │──┼──────▶│           │
│ Thida    │ Yangon   │──┘       ├───────────┤
│ Su       │ Mandalay │──┬──────▶│ Mandalay  │ 2 rows ──▶ Mandalay   2
│ Mya      │ Mandalay │──┘       └───────────┘
│ ...      │          │
```

### Order တစ်ခုချင်းရဲ့ ဝင်ငွေ

```sql
SELECT order_id,
       SUM(quantity * unit_price) AS total,
       SUM(quantity)              AS items
FROM order_items
GROUP BY order_id
ORDER BY total DESC
LIMIT 5;
```
<!-- result -->
| order_id | total | items |
|---|---|---|
| 5 | 95000 | 1 |
| 7 | 53000 | 2 |
| 2 | 34500 | 2 |
| 3 | 31000 | 3 |
| 4 | 28000 | 1 |
<!-- /result -->

### Column အများကြီးနဲ့ အုပ်စုဖွဲ့ခြင်း

```sql
SELECT category_id, stock > 0 AS in_stock, COUNT(*) AS products
FROM products
GROUP BY category_id, in_stock
ORDER BY category_id;
```

::: warning GROUP BY စည်းမျဉ်း
`SELECT` ထဲက column တိုင်းက **GROUP BY ထဲမှာ** ရှိရမယ် ဒါမှမဟုတ် **aggregate ထဲမှာ** ရှိရမယ်။ ဒါက PostgreSQL မှာ error ပါ:

```sql
SELECT city, name, COUNT(*) FROM customers GROUP BY city;   -- which name?!
```

SQLite ကတော့ ခွင့်ပြုပြီး နာမည်တစ်ခုကို စိတ်ကြိုက် ရွေးပေးပါတယ် — bug တွေရဲ့ အဖြစ်များတဲ့ အရင်းအမြစ်ပါ။ အဲဒါကို အားမကိုးပါနဲ့။
:::

## HAVING — အုပ်စုတွေကို filter လုပ်ခြင်း

`WHERE` က အုပ်စုမဖွဲ့ခင် **row တွေကို** filter လုပ်ပါတယ်။ `HAVING` က aggregate လုပ်ပြီးမှ **အုပ်စုတွေကို** filter လုပ်ပါတယ်။

"Order တစ်ခုထက်ပို မှာခဲ့တဲ့ customer တွေက ဘယ်သူတွေလဲ?"

```sql
SELECT customer_id, COUNT(*) AS orders
FROM orders
GROUP BY customer_id
HAVING COUNT(*) > 1
ORDER BY orders DESC;
```
<!-- result -->
| customer_id | orders |
|---|---|
| 2 | 3 |
| 1 | 3 |
| 3 | 2 |
<!-- /result -->

နှစ်ခုလုံး တွဲသုံးခြင်း — "ဖျက်သိမ်းမထားတဲ့ order တွေထဲမှာ ၃၀,၀၀၀ ထက်ပို သုံးခဲ့တဲ့ customer တွေက ဘယ်သူတွေလဲ?":

```sql
SELECT o.customer_id,
       SUM(i.quantity * i.unit_price) AS spent
FROM orders o, order_items i
WHERE i.order_id = o.id
  AND o.status <> 'cancelled'          -- rows: before grouping
GROUP BY o.customer_id
HAVING SUM(i.quantity * i.unit_price) > 30000   -- groups: after grouping
ORDER BY spent DESC;
```
<!-- result -->
| customer_id | spent |
|---|---|
| 2 | 76600 |
| 1 | 58900 |
| 5 | 53000 |
| 3 | 35200 |
<!-- /result -->

(ဒီ query က table နှစ်ခုကို ပေါင်းထားပါတယ်။ ဒါကို လုပ်တဲ့ မှန်ကန်တဲ့ နည်းလမ်းဖြစ်တဲ့ **JOIN** ကို နောက်သင်ခန်းစာမှာ ရှင်းပြပါမယ်။)

## Run တဲ့ အစဉ် အပြည့်အစုံ

```
FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT
```

## Condition ပါတဲ့ aggregation

`CASE` (ဒါမှမဟုတ် SQLite/PostgreSQL အသစ်တွေမှာ `FILTER`) နဲ့ မတူတဲ့ အရာတွေကို တစ်ပတ်တည်းနဲ့ ရေတွက်ပါ:

```sql
SELECT COUNT(*)                                          AS all_orders,
       SUM(CASE WHEN status = 'shipped' THEN 1 ELSE 0 END) AS shipped,
       COUNT(*) FILTER (WHERE status = 'pending')          AS pending
FROM orders;
```
<!-- result -->
| all_orders | shipped | pending |
|---|---|---|
| 12 | 5 | 2 |
<!-- /result -->

## လေ့ကျင့်ခန်းများ

1. Category တစ်ခုချင်းမှာ product ဘယ်နှခု ရှိလဲ? `category_id` နဲ့ အရေအတွက်ကို ပြပါ။
2. Category တစ်ခုချင်းထဲက product တွေရဲ့ ပျမ်းမျှဈေးနှုန်းက ကျပ်အပြည့်အထိ round လုပ်ရင် ဘယ်လောက်လဲ? ပျမ်းမျှ ၅,၀၀၀ ထက် ကျော်တဲ့ category တွေကိုပဲ ပြပါ။
3. Status တစ်ခုချင်းအတွက် order ဘယ်နှခု ရှိလဲ?
4. Product တစ်ခုချင်းအတွက် စုစုပေါင်း ဘယ်နှခု ရောင်းခဲ့လဲ (`order_items` ကို သုံးပါ)? ထိပ်ဆုံး ၃ ခုကို ပြပါ။
5. နှစ်တစ်နှစ်ချင်းမှာ customer ဘယ်နှယောက် ဝင်ခဲ့လဲ? (အရိပ်အမြွက်: SQLite မှာ `SUBSTR(joined_on, 1, 4)` က နှစ်ကို ပေးပါတယ်၊ PostgreSQL မှာ `EXTRACT(YEAR FROM joined_on)` ကို သုံးပါ။)

## အဖြေများ

::: details အဖြေ ၁
```sql
SELECT category_id, COUNT(*) AS products
FROM products
GROUP BY category_id;
```
<!-- result -->
| category_id | products |
|---|---|
| 1 | 3 |
| 2 | 2 |
| 3 | 2 |
| 4 | 3 |
<!-- /result -->
:::

::: details အဖြေ ၂
```sql
SELECT category_id, ROUND(AVG(price)) AS avg_price
FROM products
GROUP BY category_id
HAVING AVG(price) > 5000;
```
<!-- result -->
| category_id | avg_price |
|---|---|
| 3 | 26500.0 |
| 4 | 39833.0 |
<!-- /result -->
:::

::: details အဖြေ ၃
```sql
SELECT status, COUNT(*) AS orders
FROM orders
GROUP BY status
ORDER BY orders DESC;
```
<!-- result -->
| status | orders |
|---|---|
| shipped | 5 |
| paid | 4 |
| pending | 2 |
| cancelled | 1 |
<!-- /result -->
:::

::: details အဖြေ ၄
```sql
SELECT product_id, SUM(quantity) AS units_sold
FROM order_items
GROUP BY product_id
ORDER BY units_sold DESC
LIMIT 3;
```
<!-- result -->
| product_id | units_sold |
|---|---|
| 4 | 11 |
| 1 | 10 |
| 3 | 6 |
<!-- /result -->
:::

::: details အဖြေ ၅
```sql
SELECT SUBSTR(joined_on, 1, 4) AS year, COUNT(*) AS customers
FROM customers
GROUP BY year
ORDER BY year;
```
<!-- result -->
| year | customers |
|---|---|
| 2024 | 7 |
| 2025 | 1 |
<!-- /result -->
:::
