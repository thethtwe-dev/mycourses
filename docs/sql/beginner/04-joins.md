# JOINs

Data is split across tables so that each fact is stored **once** (a customer's email lives only in `customers`, not in every order). A **JOIN** puts the pieces back together in a query.

## INNER JOIN

"Show each order with the customer's name":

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

For every row in `orders`, the database finds the `customers` row whose `id` matches `orders.customer_id` and combines them. `JOIN` is short for `INNER JOIN`.

### Table aliases

Long table names get tiring. Give each table a short alias:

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

(`AS` is optional for tables: `FROM orders o` works too.)

## Joining many tables

A product name for each line of each order — that's 3 tables:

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

`order_items` is a **junction table**: it connects `orders` and `products`, which have a **many-to-many** relationship (an order has many products; a product appears in many orders).

## Combining JOIN with GROUP BY

Revenue per category, ignoring cancelled orders:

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

## LEFT JOIN — keep rows with no match

An inner join only keeps rows that have a match on **both** sides. Nay Lin hasn't ordered anything, so she disappears from an inner join. A **LEFT JOIN** keeps **every row of the left table**, filling the right side with NULL when there's no match:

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

::: tip COUNT(o.id), not COUNT(*)
For Nay Lin, the joined row has `o.id = NULL`. `COUNT(*)` would count that row as 1; `COUNT(o.id)` correctly counts 0.
:::

### Finding rows with no match (anti-join)

"Which customers have never ordered?" — LEFT JOIN, then keep only the rows where the right side is NULL:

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

### A diagram of join types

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

::: warning WHERE vs ON with LEFT JOIN
A condition on the **right** table in `WHERE` removes the NULL rows and silently turns your LEFT JOIN into an INNER JOIN. Put such conditions in `ON` instead:

```sql
-- customers and their SHIPPED orders, keeping customers with none
SELECT c.name, COUNT(o.id) AS shipped_orders
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id AND o.status = 'shipped'
GROUP BY c.id, c.name;
```
:::

## Self join

A table joined to **itself**. Each employee has a `manager_id` pointing to another employee:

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

The CEO has no manager, so the LEFT JOIN keeps her with a NULL manager.

## CROSS JOIN

Every row combined with every row — rarely what you want, but useful to generate combinations:

```sql
SELECT c.name AS category, s.size
FROM categories c
CROSS JOIN (SELECT 'S' AS size UNION ALL SELECT 'M' UNION ALL SELECT 'L') s
LIMIT 6;
```

::: danger Forgetting the ON condition
`FROM orders, customers` without a join condition is a cross join: 12 orders × 8 customers = 96 rows of nonsense. With big tables it can be millions of rows.
:::

## Exercises

1. List every product with its category name.
2. Show all items of order 9 with product name, quantity and unit price.
3. For each customer, show the total amount they've spent on **shipped** orders. Include customers who spent nothing (show 0).
4. Which products have never been ordered in a non-cancelled order?
5. List each manager and how many people report directly to them.

## Solutions

::: details Solution 1
```sql
SELECT p.name AS product, c.name AS category
FROM products p
JOIN categories c ON c.id = p.category_id
ORDER BY c.name, p.name;
```
:::

::: details Solution 2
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

Notice the coffee beans cost 9,000 in this order but 9,500 today — that's why `order_items` keeps its own `unit_price`.
:::

::: details Solution 3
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

::: details Solution 4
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

The keyboard was only in a cancelled order.
:::

::: details Solution 5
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
