# Window Functions

`GROUP BY` collapses many rows into one. **Window functions** calculate across a group of rows **but keep every row**. They answer questions like:

- "Rank products by price within each category"
- "Running total of revenue by day"
- "How does each order compare to the customer's previous one?"

## The basic shape

<!-- check: skip -->
```sql
function(...) OVER (PARTITION BY ... ORDER BY ...)
```

- `PARTITION BY` — split rows into groups (like GROUP BY, but rows aren't collapsed). Optional.
- `ORDER BY` — order within each partition. Needed for ranking and running totals.

## Aggregate as a window

Show each product next to its category's average price:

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

With `GROUP BY` you'd get only 4 rows (one per category). The window version keeps all 10 products.

## Ranking: ROW_NUMBER, RANK, DENSE_RANK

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

| Function | Ties get... | Next rank after a tie |
|---|---|---|
| `ROW_NUMBER()` | different numbers (arbitrary order) | continues: 1, 2, 3 |
| `RANK()` | the same number | skips: 1, 2, 2, **4** |
| `DENSE_RANK()` | the same number | no gap: 1, 2, 2, **3** |

### Top N per group

A classic: "the most expensive product **in each category**". Rank within each category, then keep rank 1:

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

You can't put a window function directly in `WHERE` (windows are computed after `WHERE`), so wrap it in a CTE or subquery.

## Running totals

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

When a window has `ORDER BY`, aggregates become **cumulative**: each row sums everything from the start up to the current row.

### Frames: moving averages

Control exactly which rows are in the window with a **frame**:

```sql
SELECT id, ordered_on,
       COUNT(*) OVER (ORDER BY ordered_on
                      ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS last_3
FROM orders
LIMIT 4;
```

`ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` = "this row and the 2 before it" — the basis of a 3-period moving average.

## LAG and LEAD — previous and next rows

"Days between each customer's orders":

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

`LAG(x)` is the value of `x` in the previous row of the partition (NULL for the first). `LEAD(x)` looks at the next row. (`julianday` is SQLite's way to subtract dates; in PostgreSQL you can subtract dates directly.)

## Other useful window functions

| Function | Returns |
|---|---|
| `FIRST_VALUE(x)`, `LAST_VALUE(x)` | first/last value in the window |
| `NTILE(n)` | splits rows into n buckets (quartiles: `NTILE(4)`) |
| `PERCENT_RANK()`, `CUME_DIST()` | relative position, 0 to 1 |

## Exercises

1. Show each order's total and that customer's percentage of their own spending it represents.
2. Find each customer's **first** order (id and date), using `ROW_NUMBER`.
3. Show employees with their salary and their rank by salary **within their manager's team**.
4. Split products into 3 price groups with `NTILE(3)`.

## Solutions

::: details Solution 1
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

::: details Solution 2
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

::: details Solution 3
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

::: details Solution 4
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
