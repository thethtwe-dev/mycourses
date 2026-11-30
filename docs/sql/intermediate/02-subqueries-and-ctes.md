# Subqueries & CTEs

A **subquery** is a query inside another query. A **CTE** (Common Table Expression) gives a subquery a name, so complex queries read top to bottom like small steps.

## Scalar subquery — returns one value

"Products more expensive than the average":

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

The inner query runs first and returns a single number (19,020), which the outer query uses.

## Subquery with IN — returns a list

"Customers who have at least one shipped order":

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

## EXISTS — "is there at least one matching row?"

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

This is a **correlated subquery**: it refers to `c.id` from the outer query, so conceptually it runs once per customer. `EXISTS` stops at the first match, which makes it efficient.

::: warning NOT IN and NULL
`WHERE id NOT IN (SELECT x FROM t)` returns **no rows at all** if the subquery contains a NULL. Prefer `NOT EXISTS` for "has no matching rows".
:::

## Subquery in FROM (derived table)

Treat a query's result as a temporary table:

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

## Correlated subquery in SELECT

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

## CTEs with WITH

The same logic, but named and readable. Each step can use the ones before it:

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

::: tip When to use a CTE
Whenever a query has more than one "step". It's much easier to read, debug (run each CTE on its own) and review. In modern PostgreSQL and SQLite, CTEs are usually as fast as subqueries.
:::

## Recursive CTEs — walking a hierarchy

A recursive CTE has two parts joined by `UNION ALL`:

1. An **anchor** query — the starting rows.
2. A **recursive** query that refers to the CTE itself — repeated until it returns no new rows.

"Show the whole org chart, with each person's level and reporting chain":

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

Recursive CTEs also generate sequences — useful for filling gaps in reports (e.g. days with zero sales):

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

(In PostgreSQL, `generate_series('2025-01-01'::date, '2025-06-01', '1 month')` does the sequence part.)

## UNION, INTERSECT, EXCEPT

Combine the results of two queries with the same columns:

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

## Exercises

1. Find the product(s) with the highest price, using a subquery (no `LIMIT`).
2. List products that have never been ordered at all, using `NOT EXISTS`.
3. Using a CTE, find the order with the largest total and show the customer's name.
4. Using a recursive CTE, list everyone who reports (directly or indirectly) to **Ma Ei**.

## Solutions

::: details Solution 1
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
Unlike `ORDER BY price DESC LIMIT 1`, this returns **all** products tied for the top price.
:::

::: details Solution 2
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
Every product appears in at least one order — the keyboard was in order 5, even though it was cancelled.
:::

::: details Solution 3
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

::: details Solution 4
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
