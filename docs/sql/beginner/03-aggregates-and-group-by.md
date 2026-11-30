# Aggregates & GROUP BY

So far each result row came from one table row. **Aggregate functions** combine many rows into one value.

## Aggregate functions

| Function | Returns |
|---|---|
| `COUNT(*)` | number of rows |
| `COUNT(column)` | number of **non-NULL** values in the column |
| `SUM(x)` | total |
| `AVG(x)` | average |
| `MIN(x)`, `MAX(x)` | smallest / largest |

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

`COUNT(city)` skips the NULL city; `COUNT(DISTINCT city)` counts unique values.

## GROUP BY — one result per group

"How many customers are in each city?"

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

`GROUP BY city` puts rows with the same city into a group; aggregates are then calculated **per group**. NULL forms its own group.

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

### Revenue per order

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

### Grouping by several columns

```sql
SELECT category_id, stock > 0 AS in_stock, COUNT(*) AS products
FROM products
GROUP BY category_id, in_stock
ORDER BY category_id;
```

::: warning The GROUP BY rule
Every column in `SELECT` must either be **in the GROUP BY** or **inside an aggregate**. This is an error in PostgreSQL:

```sql
SELECT city, name, COUNT(*) FROM customers GROUP BY city;   -- which name?!
```

SQLite allows it and picks an arbitrary name — a common source of bugs. Don't rely on it.
:::

## HAVING — filter groups

`WHERE` filters **rows before** grouping. `HAVING` filters **groups after** aggregation.

"Which customers placed more than one order?"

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

Both together — "Among non-cancelled orders, which customers spent over 30,000?":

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

(That query combines two tables. The next lesson explains **JOIN**, the proper way to do this.)

## Full order of execution

```
FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT
```

## Conditional aggregation

Count different things in one pass with `CASE` (or `FILTER` in newer SQLite/PostgreSQL):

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

## Exercises

1. How many products are in each category? Show `category_id` and the count.
2. What is the average price of products in each category, rounded to whole kyat? Show only categories where the average is above 5,000.
3. How many orders are there for each status?
4. For each product, how many units were sold in total (using `order_items`)? Show the top 3.
5. How many customers joined in each year? (Hint: `SUBSTR(joined_on, 1, 4)` gives the year in SQLite; in PostgreSQL use `EXTRACT(YEAR FROM joined_on)`.)

## Solutions

::: details Solution 1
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

::: details Solution 2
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

::: details Solution 3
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

::: details Solution 4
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

::: details Solution 5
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
