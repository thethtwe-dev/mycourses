# SELECT: Filtering & Sorting

## WHERE — filter rows

```sql
SELECT name, price
FROM products
WHERE price > 10000;
```
<!-- result -->
| name | price |
|---|---|
| Learn Python (book) | 25000 |
| Learn Go (book) | 28000 |
| Wireless Mouse | 18000 |
| Mechanical Keyboard | 95000 |
<!-- /result -->

### Comparison operators

| Operator | Meaning |
|---|---|
| `=` | equal (just one `=`, not `==`) |
| `<>` or `!=` | not equal |
| `<`, `<=`, `>`, `>=` | less / greater |

Text values go in **single quotes**:

```sql
SELECT name, email FROM customers WHERE city = 'Mandalay';
```
<!-- result -->
| name | email |
|---|---|
| Su Su | su@example.com |
| Mya Mya | mya@example.com |
<!-- /result -->

### AND, OR, NOT

```sql
SELECT name, price, stock
FROM products
WHERE price < 5000 AND stock > 100;
```
<!-- result -->
| name | price | stock |
|---|---|---|
| Green Tea | 1500 | 120 |
| Potato Chips | 1200 | 200 |
<!-- /result -->

::: warning AND before OR
`AND` is evaluated before `OR`, just like `×` before `+`. Use parentheses to make your intention clear:

```sql
SELECT name FROM customers
WHERE (city = 'Yangon' OR city = 'Mandalay') AND joined_on >= '2024-06-01';
```
:::

### IN, BETWEEN, LIKE

```sql
-- IN: matches any value in a list
SELECT id, status FROM orders WHERE status IN ('pending', 'paid');

-- BETWEEN: inclusive range
SELECT name, price FROM products WHERE price BETWEEN 2000 AND 10000;

-- LIKE: pattern matching.  % = any characters,  _ = exactly one character
SELECT name FROM products WHERE name LIKE 'Learn%';
```

```sql
SELECT name FROM customers WHERE email LIKE '%@example.com' AND name LIKE '% %';
```
<!-- result -->
| name |
|---|
| Aung Aung |
| Su Su |
| Kyaw Zin |
| Hla Hla |
| Mya Mya |
| Zaw Min |
| Nay Lin |
<!-- /result -->

::: info Case sensitivity
In SQLite, `LIKE` ignores case for English letters. In PostgreSQL, `LIKE` is case-sensitive and `ILIKE` ignores case.
:::

### NULL — the missing value

`NULL` means "unknown". Any comparison with `NULL` gives NULL (not true!), so `= NULL` **never** matches.

```sql
SELECT name FROM customers WHERE city IS NULL;
```
<!-- result -->
| name |
|---|
| Zaw Min |
<!-- /result -->

```sql
SELECT name FROM customers WHERE city = NULL;   -- ❌ always returns nothing
```

Use `IS NULL` and `IS NOT NULL`. To replace NULL with a default value, use `COALESCE`:

```sql
SELECT name, COALESCE(city, 'Unknown') AS city FROM customers;
```

## ORDER BY — sort results

```sql
SELECT name, price
FROM products
ORDER BY price DESC;        -- DESC = high → low, ASC (default) = low → high
```
<!-- result -->
| name | price |
|---|---|
| Mechanical Keyboard | 95000 |
| Learn Go (book) | 28000 |
| Learn Python (book) | 25000 |
| Wireless Mouse | 18000 |
| Coffee Beans 250g | 9500 |
| USB-C Cable | 6500 |
| Tea Leaf Salad Mix | 3500 |
| Mango Juice | 2000 |
| Green Tea | 1500 |
| Potato Chips | 1200 |
<!-- /result -->

Sort by several columns — the second is used when the first is a tie:

```sql
SELECT name, city, joined_on
FROM customers
ORDER BY city, joined_on DESC;
```

## LIMIT and OFFSET — top-N and paging

```sql
-- the 3 most expensive products
SELECT name, price FROM products ORDER BY price DESC LIMIT 3;

-- page 2 with 4 products per page
SELECT name FROM products ORDER BY id LIMIT 4 OFFSET 4;
```

::: tip Always ORDER BY with LIMIT
Without `ORDER BY`, a database may return rows in any order, so "the first 3" is unpredictable.
:::

## DISTINCT — remove duplicates

```sql
SELECT DISTINCT city FROM customers ORDER BY city;
```
<!-- result -->
| city |
|---|
| *NULL* |
| Bago |
| Mandalay |
| Naypyitaw |
| Yangon |
<!-- /result -->

## Calculated columns and aliases

You can compute new values. `AS` gives a column a name:

```sql
SELECT name,
       price,
       price * 1.05            AS price_with_tax,
       price * stock           AS stock_value,
       UPPER(name)             AS shouting
FROM products
WHERE category_id = 1;
```
<!-- result -->
| name | price | price_with_tax | stock_value | shouting |
|---|---|---|---|---|
| Green Tea | 1500 | 1575.0 | 180000 | GREEN TEA |
| Coffee Beans 250g | 9500 | 9975.0 | 380000 | COFFEE BEANS 250G |
| Mango Juice | 2000 | 2100.0 | 150000 | MANGO JUICE |
<!-- /result -->

Useful functions: `UPPER`, `LOWER`, `LENGTH`, `TRIM`, `SUBSTR`, `ROUND`, `ABS`, `REPLACE`, and `||` to join text (`first || ' ' || last`).

## CASE — if/else inside a query

```sql
SELECT name,
       price,
       CASE
           WHEN price < 2000  THEN 'cheap'
           WHEN price < 20000 THEN 'normal'
           ELSE 'premium'
       END AS price_band
FROM products
ORDER BY price;
```
<!-- result -->
| name | price | price_band |
|---|---|---|
| Potato Chips | 1200 | cheap |
| Green Tea | 1500 | cheap |
| Mango Juice | 2000 | normal |
| Tea Leaf Salad Mix | 3500 | normal |
| USB-C Cable | 6500 | normal |
| Coffee Beans 250g | 9500 | normal |
| Wireless Mouse | 18000 | normal |
| Learn Python (book) | 25000 | premium |
| Learn Go (book) | 28000 | premium |
| Mechanical Keyboard | 95000 | premium |
<!-- /result -->

## The order you write vs. the order it runs

```
written:   SELECT → FROM → WHERE → ORDER BY → LIMIT
executed:  FROM → WHERE → SELECT → ORDER BY → LIMIT
```

That's why you can use a column alias in `ORDER BY` but **not** in `WHERE` — when `WHERE` runs, the alias doesn't exist yet.

## Exercises

1. List products in category 4 (Electronics) that are out of stock.
2. List customers who joined in 2024, newest first.
3. Find customers whose name starts with "M" or whose city is Bago.
4. Show the 5 cheapest products with their price and a column `price_usd` (assume 1 USD = 4500 MMK), rounded to 2 decimal places.
5. Show each order's id and a column `is_active` that is `'yes'` for pending or paid orders and `'no'` otherwise.

## Solutions

::: details Solution 1
```sql
SELECT name, stock FROM products WHERE category_id = 4 AND stock = 0;
```
<!-- result -->
| name | stock |
|---|---|
| Mechanical Keyboard | 0 |
<!-- /result -->
:::

::: details Solution 2
```sql
SELECT name, joined_on
FROM customers
WHERE joined_on BETWEEN '2024-01-01' AND '2024-12-31'
ORDER BY joined_on DESC;
```
Dates are stored as `'YYYY-MM-DD'` text in SQLite, which sorts correctly as text. `joined_on LIKE '2024%'` also works.
:::

::: details Solution 3
```sql
SELECT name, city FROM customers WHERE name LIKE 'M%' OR city = 'Bago';
```
<!-- result -->
| name | city |
|---|---|
| Mya Mya | Mandalay |
| Nay Lin | Bago |
<!-- /result -->
:::

::: details Solution 4
```sql
SELECT name, price, ROUND(price / 4500.0, 2) AS price_usd
FROM products
ORDER BY price
LIMIT 5;
```
<!-- result -->
| name | price | price_usd |
|---|---|---|
| Potato Chips | 1200 | 0.27 |
| Green Tea | 1500 | 0.33 |
| Mango Juice | 2000 | 0.44 |
| Tea Leaf Salad Mix | 3500 | 0.78 |
| USB-C Cable | 6500 | 1.44 |
<!-- /result -->

Note `4500.0`: dividing two integers gives an **integer** in SQLite and PostgreSQL (`1500 / 4500` = 0).
:::

::: details Solution 5
```sql
SELECT id,
       CASE WHEN status IN ('pending', 'paid') THEN 'yes' ELSE 'no' END AS is_active
FROM orders;
```
:::
