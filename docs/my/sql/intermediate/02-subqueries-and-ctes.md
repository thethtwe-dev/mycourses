# Subquery နဲ့ CTE များ

**Subquery** ဆိုတာ query တစ်ခုထဲက query တစ်ခုပါ။ **CTE** (Common Table Expression) က subquery ကို နာမည်ပေးတာမို့ ရှုပ်ထွေးတဲ့ query တွေကို အဆင့်သေးသေးလေးတွေလို အပေါ်ကနေ အောက်ကို ဖတ်လို့ရပါတယ်။

## Scalar subquery — value တစ်ခု ပြန်ပေးတယ်

"ပျမ်းမျှထက် ဈေးကြီးတဲ့ product များ":

```sql
SELECT name, price
FROM products
WHERE price > (SELECT AVG(price) FROM products)
ORDER BY price DESC;
```
<!-- result -->
| name | price |
|---|---|
| Mechanical Keyboard | 95000 |
| Learn Go (book) | 28000 |
| Learn Python (book) | 25000 |
<!-- /result -->

အတွင်း query က အရင် run ပြီး ကိန်းတစ်ခုတည်း (19,020) ကို ပြန်ပေးကာ အပြင် query က အဲဒါကို သုံးပါတယ်။

## IN ပါတဲ့ subquery — list ပြန်ပေးတယ်

"ပို့ပြီးသား order အနည်းဆုံး တစ်ခု ရှိတဲ့ customer များ":

```sql
SELECT name
FROM customers
WHERE id IN (SELECT customer_id FROM orders WHERE status = 'shipped');
```
<!-- result -->
| name |
|---|
| Aung Aung |
| Su Su |
| Kyaw Zin |
<!-- /result -->

## EXISTS — "ကိုက်တဲ့ row အနည်းဆုံး တစ်ခု ရှိလား?"

```sql
SELECT c.name
FROM customers c
WHERE NOT EXISTS (
    SELECT 1 FROM orders o WHERE o.customer_id = c.id
);
```
<!-- result -->
| name |
|---|
| Nay Lin |
<!-- /result -->

ဒါက **correlated subquery** ပါ: အပြင် query က `c.id` ကို ရည်ညွှန်းတာမို့ သဘောတရားအရ customer တစ်ယောက်ကို တစ်ခါ run ပါတယ်။ `EXISTS` က ပထမဆုံး ကိုက်တာ တွေ့တာနဲ့ ရပ်တာမို့ ထိရောက်ပါတယ်။

::: warning NOT IN နဲ့ NULL
Subquery ထဲမှာ NULL ပါရင် `WHERE id NOT IN (SELECT x FROM t)` က **row လုံးဝ** မပြန်ပေးပါဘူး။ "ကိုက်တဲ့ row မရှိဘူး" အတွက် `NOT EXISTS` ကို ပိုသုံးပါ။
:::

## FROM ထဲက subquery (derived table)

Query ရဲ့ ရလဒ်ကို ယာယီ table တစ်ခုလို သဘောထားပါ:

```sql
SELECT ROUND(AVG(order_total)) AS average_order
FROM (
    SELECT order_id, SUM(quantity * unit_price) AS order_total
    FROM order_items
    GROUP BY order_id
) AS totals;
```
<!-- result -->
| average_order |
|---|
| 28683.0 |
<!-- /result -->

## SELECT ထဲက correlated subquery

```sql
SELECT c.name,
       (SELECT MAX(o.ordered_on) FROM orders o WHERE o.customer_id = c.id) AS last_order
FROM customers c
ORDER BY last_order DESC;
```
<!-- result -->
| name | last_order |
|---|---|
| Su Su | 2025-06-11 |
| Zaw Min | 2025-06-03 |
| Thida | 2025-05-21 |
| Aung Aung | 2025-05-07 |
| Kyaw Zin | 2025-04-18 |
| Mya Mya | 2025-04-01 |
| Hla Hla | 2025-03-02 |
| Nay Lin | *NULL* |
<!-- /result -->

---

## WITH နဲ့ CTE များ

Logic တူတူပဲ၊ ဒါပေမဲ့ နာမည်ပေးထားပြီး ဖတ်လို့ရပါတယ်။ အဆင့်တိုင်းက သူ့ရှေ့က အဆင့်တွေကို သုံးနိုင်ပါတယ်:

```sql
WITH order_totals AS (
    SELECT o.id, o.customer_id, SUM(i.quantity * i.unit_price) AS total
    FROM orders o
    JOIN order_items i ON i.order_id = o.id
    WHERE o.status <> 'cancelled'
    GROUP BY o.id, o.customer_id
),
customer_totals AS (
    SELECT customer_id, COUNT(*) AS orders, SUM(total) AS spent
    FROM order_totals
    GROUP BY customer_id
)
SELECT c.name, ct.orders, ct.spent,
       ROUND(ct.spent * 1.0 / ct.orders) AS avg_order
FROM customer_totals ct
JOIN customers c ON c.id = ct.customer_id
ORDER BY ct.spent DESC;
```
<!-- result -->
| name | orders | spent | avg_order |
|---|---|---|---|
| Su Su | 3 | 76600 | 25533.0 |
| Aung Aung | 3 | 58900 | 19633.0 |
| Mya Mya | 1 | 53000 | 53000.0 |
| Kyaw Zin | 2 | 35200 | 17600.0 |
| Thida | 1 | 22000 | 22000.0 |
| Zaw Min | 1 | 3500 | 3500.0 |
<!-- /result -->

::: tip CTE ကို ဘယ်အချိန် သုံးမလဲ
Query တစ်ခုမှာ "အဆင့်" တစ်ခုထက် ပိုရှိတဲ့အခါတိုင်းပါ။ ဖတ်ရ၊ debug လုပ်ရ (CTE တစ်ခုချင်းကို သီးခြား run ကြည့်လို့ရ) နဲ့ review လုပ်ရ အများကြီး ပိုလွယ်ပါတယ်။ ခေတ်မီ PostgreSQL နဲ့ SQLite မှာ CTE တွေက များသောအားဖြင့် subquery တွေလောက် မြန်ပါတယ်။
:::

## Recursive CTE များ — hierarchy ကို လျှောက်ခြင်း

Recursive CTE မှာ `UNION ALL` နဲ့ ဆက်ထားတဲ့ အပိုင်း နှစ်ခု ရှိပါတယ်:

1. **Anchor** query — စတင်တဲ့ row တွေ။
2. CTE ကိုယ်တိုင်ကို ရည်ညွှန်းတဲ့ **recursive** query — row အသစ် မထွက်တော့တဲ့အထိ ထပ်ခါထပ်ခါ run ပါတယ်။

"Org chart တစ်ခုလုံးကို လူတစ်ယောက်ချင်းရဲ့ level နဲ့ အစီရင်ခံ ကွင်းဆက်နဲ့ ပြပါ":

```sql
WITH RECURSIVE org AS (
    -- anchor: the CEO
    SELECT id, name, title, 0 AS level, name AS chain
    FROM employees
    WHERE manager_id IS NULL

    UNION ALL

    -- recursive step: people whose manager is already in org
    SELECT e.id, e.name, e.title, org.level + 1, org.chain || ' → ' || e.name
    FROM employees e
    JOIN org ON e.manager_id = org.id
)
SELECT level, name, title, chain
FROM org
ORDER BY chain;
```
<!-- result -->
| level | name | title | chain |
|---|---|---|---|
| 0 | Daw Khin | CEO | Daw Khin |
| 1 | Ma Ei | Head of Engineering | Daw Khin → Ma Ei |
| 2 | Ko Htet | Backend Developer | Daw Khin → Ma Ei → Ko Htet |
| 3 | Ko Min | Junior Developer | Daw Khin → Ma Ei → Ko Htet → Ko Min |
| 2 | Ma Yu | Frontend Developer | Daw Khin → Ma Ei → Ma Yu |
| 1 | U Tun | Head of Sales | Daw Khin → U Tun |
| 2 | Ko Phyo | Sales Rep | Daw Khin → U Tun → Ko Phyo |
| 2 | Ma Nwe | Sales Rep | Daw Khin → U Tun → Ma Nwe |
<!-- /result -->

Recursive CTE တွေက sequence တွေကိုလည်း ထုတ်ပေးပါတယ် — report တွေမှာ ကွက်လပ်တွေ ဖြည့်ဖို့ အသုံးဝင်ပါတယ် (ဥပမာ ရောင်းအား သုည ဖြစ်တဲ့ ရက်များ):

```sql
WITH RECURSIVE months(m) AS (
    SELECT '2024-11'
    UNION ALL
    SELECT strftime('%Y-%m', m || '-01', '+1 month') FROM months WHERE m < '2025-07'
)
SELECT months.m AS month, COUNT(o.id) AS orders
FROM months
LEFT JOIN orders o ON strftime('%Y-%m', o.ordered_on) = months.m
GROUP BY months.m;
```
<!-- result -->
| month | orders |
|---|---|
| 2024-11 | 0 |
| 2024-12 | 0 |
| 2025-01 | 2 |
| 2025-02 | 2 |
| 2025-03 | 2 |
| 2025-04 | 2 |
| 2025-05 | 2 |
| 2025-06 | 2 |
| 2025-07 | 0 |
<!-- /result -->

(PostgreSQL မှာ `generate_series('2025-01-01'::date, '2025-06-01', '1 month')` က sequence အပိုင်းကို လုပ်ပေးပါတယ်။)

## UNION, INTERSECT, EXCEPT

Column တူတဲ့ query နှစ်ခုရဲ့ ရလဒ်တွေကို ပေါင်းပါ:

```sql
SELECT city FROM customers WHERE city IS NOT NULL
UNION                                         -- removes duplicates (UNION ALL keeps them)
SELECT 'Taunggyi'
ORDER BY city;
```

```sql
-- customers who ordered in January AND in June
SELECT customer_id FROM orders WHERE ordered_on LIKE '2025-01%'
INTERSECT
SELECT customer_id FROM orders WHERE ordered_on LIKE '2025-06%';
```
<!-- result -->
| customer_id |
|---|
| 2 |
<!-- /result -->

## လေ့ကျင့်ခန်းများ

1. Subquery ကိုသုံးပြီး (`LIMIT` မသုံးဘဲ) ဈေးအကြီးဆုံး product(s) ကို ရှာပါ။
2. `NOT EXISTS` ကိုသုံးပြီး ဘယ်တော့မှ မမှာခံရဖူးတဲ့ product တွေကို စာရင်းပြုစုပါ။
3. CTE ကိုသုံးပြီး စုစုပေါင်း အများဆုံး order ကို ရှာကာ customer နာမည်ကို ပြပါ။
4. Recursive CTE ကိုသုံးပြီး **Ma Ei** ဆီ (တိုက်ရိုက် ဒါမှမဟုတ် သွယ်ဝိုက်ပြီး) အစီရင်ခံတဲ့ လူအားလုံးကို စာရင်းပြုစုပါ။

## အဖြေများ

::: details အဖြေ ၁
```sql
SELECT name, price
FROM products
WHERE price = (SELECT MAX(price) FROM products);
```
<!-- result -->
| name | price |
|---|---|
| Mechanical Keyboard | 95000 |
<!-- /result -->
`ORDER BY price DESC LIMIT 1` နဲ့ မတူဘဲ ဒါက ထိပ်ဆုံးဈေးနှုန်း တူနေတဲ့ product **အားလုံး** ကို ပြန်ပေးပါတယ်။
:::

::: details အဖြေ ၂
```sql
SELECT p.name
FROM products p
WHERE NOT EXISTS (SELECT 1 FROM order_items i WHERE i.product_id = p.id);
```
<!-- result -->
| name |
|---|
| *(no rows)* |
<!-- /result -->
Product တိုင်းက order အနည်းဆုံး တစ်ခုမှာ ပါပါတယ် — keyboard က ဖျက်သိမ်းခံရပေမဲ့ order 5 ထဲမှာ ပါခဲ့ပါတယ်။
:::

::: details အဖြေ ၃
```sql
WITH totals AS (
    SELECT order_id, SUM(quantity * unit_price) AS total
    FROM order_items
    GROUP BY order_id
)
SELECT o.id, c.name, t.total
FROM totals t
JOIN orders o    ON o.id = t.order_id
JOIN customers c ON c.id = o.customer_id
WHERE t.total = (SELECT MAX(total) FROM totals);
```
<!-- result -->
| id | name | total |
|---|---|---|
| 5 | Hla Hla | 95000 |
<!-- /result -->
:::

::: details အဖြေ ၄
```sql
WITH RECURSIVE team AS (
    SELECT id, name FROM employees WHERE manager_id = (SELECT id FROM employees WHERE name = 'Ma Ei')
    UNION ALL
    SELECT e.id, e.name FROM employees e JOIN team t ON e.manager_id = t.id
)
SELECT name FROM team;
```
<!-- result -->
| name |
|---|
| Ko Htet |
| Ma Yu |
| Ko Min |
<!-- /result -->
:::
