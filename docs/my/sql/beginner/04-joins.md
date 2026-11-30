# JOIN များ

Data ကို table တွေမှာ ခွဲထားတာက အချက်အလက် တစ်ခုချင်းကို **တစ်ခါပဲ** သိမ်းဖို့ပါ (customer ရဲ့ email က order တိုင်းမှာ မဟုတ်ဘဲ `customers` ထဲမှာပဲ ရှိပါတယ်)။ **JOIN** က query ထဲမှာ အပိုင်းအစတွေကို ပြန်ပေါင်းပေးပါတယ်။

## INNER JOIN

"Order တစ်ခုချင်းကို customer နာမည်နဲ့ ပြပါ":

```sql
SELECT orders.id, customers.name, orders.ordered_on, orders.status
FROM orders
JOIN customers ON customers.id = orders.customer_id
ORDER BY orders.id
LIMIT 5;
```
<!-- result -->
| id | name | ordered_on | status |
|---|---|---|---|
| 1 | Aung Aung | 2025-01-05 | shipped |
| 2 | Su Su | 2025-01-09 | shipped |
| 3 | Aung Aung | 2025-02-14 | paid |
| 4 | Kyaw Zin | 2025-02-20 | shipped |
| 5 | Hla Hla | 2025-03-02 | cancelled |
<!-- /result -->

`orders` ထဲက row တိုင်းအတွက် database က `id` က `orders.customer_id` နဲ့ ကိုက်တဲ့ `customers` row ကို ရှာပြီး ပေါင်းပါတယ်။ `JOIN` က `INNER JOIN` ရဲ့ အတိုကောက်ပါ။

### Table alias များ

Table နာမည် ရှည်ရှည်တွေက ပင်ပန်းစေပါတယ်။ Table တစ်ခုချင်းကို alias တိုတို ပေးပါ:

```sql
SELECT o.id, c.name, o.status
FROM orders AS o
JOIN customers AS c ON c.id = o.customer_id
WHERE c.city = 'Yangon';
```
<!-- result -->
| id | name | status |
|---|---|---|
| 1 | Aung Aung | shipped |
| 3 | Aung Aung | paid |
| 4 | Kyaw Zin | shipped |
| 8 | Kyaw Zin | pending |
| 9 | Aung Aung | shipped |
| 10 | Thida | paid |
<!-- /result -->

(Table တွေအတွက် `AS` က မဖြစ်မနေ မလိုပါဘူး: `FROM orders o` ကလည်း ရပါတယ်။)

## Table အများကြီးကို join လုပ်ခြင်း

Order တစ်ခုချင်းရဲ့ line တိုင်းအတွက် product နာမည် — ဒါက table ၃ ခုပါ:

```sql
SELECT o.id        AS order_id,
       c.name      AS customer,
       p.name      AS product,
       i.quantity,
       i.quantity * i.unit_price AS line_total
FROM orders o
JOIN customers   c ON c.id = o.customer_id
JOIN order_items i ON i.order_id = o.id
JOIN products    p ON p.id = i.product_id
WHERE o.id IN (1, 6)
ORDER BY o.id, line_total DESC;
```
<!-- result -->
| order_id | customer | product | quantity | line_total |
|---|---|---|---|---|
| 1 | Aung Aung | Green Tea | 3 | 4500 |
| 1 | Aung Aung | Potato Chips | 2 | 2400 |
| 6 | Su Su | Mango Juice | 4 | 8000 |
| 6 | Su Su | Green Tea | 5 | 7500 |
| 6 | Su Su | Tea Leaf Salad Mix | 2 | 7000 |
<!-- /result -->

`order_items` က **junction table** ပါ: **many-to-many** ဆက်ဆံရေး ရှိတဲ့ `orders` နဲ့ `products` ကို ချိတ်ပေးပါတယ် (order တစ်ခုမှာ product အများကြီး၊ product တစ်ခုက order အများကြီးမှာ ပေါ်ပါတယ်)။

## JOIN ကို GROUP BY နဲ့ ပေါင်းခြင်း

ဖျက်သိမ်းထားတဲ့ order တွေကို ထည့်မတွက်ဘဲ category တစ်ခုချင်းရဲ့ ဝင်ငွေ:

```sql
SELECT cat.name AS category,
       SUM(i.quantity * i.unit_price) AS revenue
FROM order_items i
JOIN orders     o   ON o.id = i.order_id
JOIN products   p   ON p.id = i.product_id
JOIN categories cat ON cat.id = p.category_id
WHERE o.status <> 'cancelled'
GROUP BY cat.name
ORDER BY revenue DESC;
```
<!-- result -->
| category | revenue |
|---|---|
| Books | 106000 |
| Drinks | 64000 |
| Electronics | 55500 |
| Snacks | 23700 |
<!-- /result -->

## LEFT JOIN — ကိုက်တာ မရှိတဲ့ row တွေကို ထိန်းထားခြင်း

Inner join က ဘက် **နှစ်ဖက်လုံး** မှာ ကိုက်တာ ရှိတဲ့ row တွေကိုပဲ ထားပါတယ်။ Nay Lin က ဘာမှ မမှာရသေးတာမို့ inner join မှာ ပျောက်သွားပါတယ်။ **LEFT JOIN** က **ဘယ် table ရဲ့ row တိုင်း** ကို ထိန်းထားပြီး ကိုက်တာ မရှိရင် ညာဘက်ကို NULL နဲ့ ဖြည့်ပါတယ်:

```sql
SELECT c.name, COUNT(o.id) AS orders
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
GROUP BY c.id, c.name
ORDER BY orders DESC, c.name;
```
<!-- result -->
| name | orders |
|---|---|
| Aung Aung | 3 |
| Su Su | 3 |
| Kyaw Zin | 2 |
| Hla Hla | 1 |
| Mya Mya | 1 |
| Thida | 1 |
| Zaw Min | 1 |
| Nay Lin | 0 |
<!-- /result -->

::: tip COUNT(*) မဟုတ်ဘဲ COUNT(o.id)
Nay Lin အတွက် join ထားတဲ့ row မှာ `o.id = NULL` ပါ။ `COUNT(*)` က အဲဒီ row ကို 1 လို့ ရေတွက်ပါလိမ့်မယ်၊ `COUNT(o.id)` ကတော့ 0 လို့ မှန်မှန်ကန်ကန် ရေတွက်ပါတယ်။
:::

### ကိုက်တာ မရှိတဲ့ row တွေကို ရှာခြင်း (anti-join)

"ဘယ် customer တွေက ဘယ်တော့မှ မမှာဖူးသေးလဲ?" — LEFT JOIN လုပ်ပြီး ညာဘက် NULL ဖြစ်နေတဲ့ row တွေကိုပဲ ထားပါ:

```sql
SELECT c.name
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
WHERE o.id IS NULL;
```
<!-- result -->
| name |
|---|
| Nay Lin |
<!-- /result -->

### Join အမျိုးအစားတွေရဲ့ ပုံ

```
       customers          orders
      ┌─────────┐       ┌─────────┐
      │    ┌────┼───────┼────┐    │
      │    │  INNER JOIN│    │    │
      │    └────┼───────┼────┘    │
      └─────────┘       └─────────┘
 LEFT JOIN  = all customers + matching orders
 RIGHT JOIN = all orders + matching customers (rarely used — swap the tables instead)
 FULL JOIN  = everything from both sides
```

::: warning LEFT JOIN မှာ WHERE နဲ့ ON
**ညာ** table ပေါ်က condition ကို `WHERE` ထဲ ထည့်ရင် NULL row တွေကို ဖယ်ပစ်ပြီး LEFT JOIN ကို INNER JOIN အဖြစ် ဘာမှမပြောဘဲ ပြောင်းသွားစေပါတယ်။ အဲဒီလို condition တွေကို `ON` ထဲမှာ ထည့်ပါ:

```sql
-- customers and their SHIPPED orders, keeping customers with none
SELECT c.name, COUNT(o.id) AS shipped_orders
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id AND o.status = 'shipped'
GROUP BY c.id, c.name;
```
:::

## Self join

Table တစ်ခုကို **ကိုယ့်ကိုယ်ကို** join လုပ်ခြင်း။ ဝန်ထမ်းတစ်ယောက်ချင်းမှာ နောက်ဝန်ထမ်းတစ်ယောက်ကို ညွှန်တဲ့ `manager_id` ရှိပါတယ်:

```sql
SELECT e.name  AS employee,
       e.title,
       m.name  AS manager
FROM employees e
LEFT JOIN employees m ON m.id = e.manager_id
ORDER BY e.id;
```
<!-- result -->
| employee | title | manager |
|---|---|---|
| Daw Khin | CEO | *NULL* |
| U Tun | Head of Sales | Daw Khin |
| Ma Ei | Head of Engineering | Daw Khin |
| Ko Phyo | Sales Rep | U Tun |
| Ma Nwe | Sales Rep | U Tun |
| Ko Htet | Backend Developer | Ma Ei |
| Ma Yu | Frontend Developer | Ma Ei |
| Ko Min | Junior Developer | Ko Htet |
<!-- /result -->

CEO မှာ manager မရှိတာမို့ LEFT JOIN က သူ့ကို NULL manager နဲ့ ထိန်းထားပါတယ်။

## CROSS JOIN

Row တိုင်းကို row တိုင်းနဲ့ ပေါင်းခြင်း — လိုချင်တာ ရှားပေမဲ့ ပေါင်းစပ်မှုတွေ ထုတ်ဖို့ အသုံးဝင်ပါတယ်:

```sql
SELECT c.name AS category, s.size
FROM categories c
CROSS JOIN (SELECT 'S' AS size UNION ALL SELECT 'M' UNION ALL SELECT 'L') s
LIMIT 6;
```

::: danger ON condition မေ့ခြင်း
Join condition မပါတဲ့ `FROM orders, customers` က cross join ပါ: order ၁၂ ခု × customer ၈ ယောက် = အဓိပ္ပာယ်မရှိတဲ့ row ၉၆ ခု။ Table ကြီးတွေမှာ row သန်းနဲ့ချီ ဖြစ်နိုင်ပါတယ်။
:::

## လေ့ကျင့်ခန်းများ

1. Product တိုင်းကို သူ့ category နာမည်နဲ့ စာရင်းပြုစုပါ။
2. Order 9 ရဲ့ item အားလုံးကို product နာမည်၊ အရေအတွက်နဲ့ တစ်ခုချင်းဈေးနဲ့ ပြပါ။
3. Customer တစ်ယောက်ချင်းအတွက် **ပို့ပြီးသား (shipped)** order တွေမှာ သုံးခဲ့တဲ့ စုစုပေါင်း ပမာဏကို ပြပါ။ ဘာမှ မသုံးခဲ့တဲ့ customer တွေကိုပါ ထည့်ပါ (0 ပြပါ)။
4. ဖျက်သိမ်းမထားတဲ့ order ထဲမှာ ဘယ်တော့မှ မမှာခံရဖူးတဲ့ product တွေက ဘာတွေလဲ?
5. Manager တစ်ယောက်ချင်းနဲ့ သူ့ဆီ တိုက်ရိုက် အစီရင်ခံတဲ့ လူအရေအတွက်ကို စာရင်းပြုစုပါ။

## အဖြေများ

::: details အဖြေ ၁
```sql
SELECT p.name AS product, c.name AS category
FROM products p
JOIN categories c ON c.id = p.category_id
ORDER BY c.name, p.name;
```
:::

::: details အဖြေ ၂
```sql
SELECT p.name, i.quantity, i.unit_price
FROM order_items i
JOIN products p ON p.id = i.product_id
WHERE i.order_id = 9;
```
<!-- result -->
| name | quantity | unit_price |
|---|---|---|
| Green Tea | 2 | 1500 |
| Coffee Beans 250g | 2 | 9000 |
<!-- /result -->

ဒီ order မှာ ကော်ဖီစေ့က ၉,၀၀၀ ကျပ်ပေမဲ့ ဒီနေ့ ၉,၅၀၀ ဖြစ်နေတာ သတိပြုပါ — ဒါကြောင့် `order_items` က ကိုယ်ပိုင် `unit_price` ကို သိမ်းထားတာပါ။
:::

::: details အဖြေ ၃
```sql
SELECT c.name,
       COALESCE(SUM(i.quantity * i.unit_price), 0) AS spent
FROM customers c
LEFT JOIN orders o      ON o.customer_id = c.id AND o.status = 'shipped'
LEFT JOIN order_items i ON i.order_id = o.id
GROUP BY c.id, c.name
ORDER BY spent DESC;
```
<!-- result -->
| name | spent |
|---|---|
| Su Su | 57000 |
| Kyaw Zin | 28000 |
| Aung Aung | 27900 |
| Hla Hla | 0 |
| Mya Mya | 0 |
| Zaw Min | 0 |
| Thida | 0 |
| Nay Lin | 0 |
<!-- /result -->
:::

::: details အဖြေ ၄
```sql
SELECT p.name
FROM products p
LEFT JOIN order_items i ON i.product_id = p.id
LEFT JOIN orders o      ON o.id = i.order_id AND o.status <> 'cancelled'
GROUP BY p.id, p.name
HAVING COUNT(o.id) = 0;
```
<!-- result -->
| name |
|---|
| Mechanical Keyboard |
<!-- /result -->

Keyboard က ဖျက်သိမ်းထားတဲ့ order ထဲမှာပဲ ပါခဲ့ပါတယ်။
:::

::: details အဖြေ ၅
```sql
SELECT m.name AS manager, COUNT(e.id) AS direct_reports
FROM employees m
JOIN employees e ON e.manager_id = m.id
GROUP BY m.id, m.name
ORDER BY direct_reports DESC;
```
<!-- result -->
| manager | direct_reports |
|---|---|
| Daw Khin | 2 |
| U Tun | 2 |
| Ma Ei | 2 |
| Ko Htet | 1 |
<!-- /result -->
:::
