# Introduction & Setup

## What is a database?

A **database** is an organised collection of data that a program can store, search and update safely — even when many users use it at the same time.

You *could* keep data in a text or JSON file, but then you must write code yourself to:

- find records quickly among millions
- stop two users from overwriting each other's changes
- avoid half-saved data when the power goes out
- enforce rules like "every order must belong to a real customer"

A **database management system** (DBMS) such as SQLite, PostgreSQL or MySQL does all of that for you.

## Relational databases

Most databases are **relational**: data lives in **tables** made of **rows** and **columns**, like spreadsheets with strict rules.

`customers` table:

| id | name | email | city | joined_on |
|---|---|---|---|---|
| 1 | Aung Aung | aung@example.com | Yangon | 2024-01-15 |
| 2 | Su Su | su@example.com | Mandalay | 2024-02-03 |
| 3 | Kyaw Zin | kyaw@example.com | Yangon | 2024-03-22 |

- Each **row** is one customer (a *record*).
- Each **column** is one property, with a fixed **type** (text, integer, date...).
- The **primary key** (`id`) uniquely identifies each row.

Tables are **related** through keys: an `orders` table stores a `customer_id`, which points to a row in `customers`.

::: info SQL vs NoSQL
"NoSQL" databases (MongoDB, Redis, DynamoDB...) store data as documents, key-value pairs or graphs. They're great for specific needs, but relational databases are the default choice for most applications — and SQL skills transfer to data warehouses and analytics tools too.
:::

## Setting up SQLite

Pick **one** of these:

### Option 1: In the browser (no install)

Open [sqliteonline.com](https://sqliteonline.com) or [sqlime.org](https://sqlime.org), then paste the contents of **[shop.sql](/sql/shop.sql)** and run it.

### Option 2: DB Browser for SQLite (desktop app)

Install [DB Browser for SQLite](https://sqlitebrowser.org), create a new database, and use **File → Import → Database from SQL file** with `shop.sql`.

### Option 3: The command line

SQLite comes with macOS and most Linux systems. On Windows, download it from [sqlite.org/download](https://sqlite.org/download.html).

```bash
sqlite3 shop.db < shop.sql     # create shop.db from the script
sqlite3 shop.db                # open it
```

Inside the `sqlite3` shell:

```
sqlite> .tables                -- list tables
sqlite> .schema customers      -- show how a table was created
sqlite> .mode box              -- pretty table output
sqlite> .quit
```

## Your first query

```sql
SELECT * FROM customers;
```
<!-- result -->
| id | name | email | city | joined_on |
|---|---|---|---|---|
| 1 | Aung Aung | aung@example.com | Yangon | 2024-01-15 |
| 2 | Su Su | su@example.com | Mandalay | 2024-02-03 |
| 3 | Kyaw Zin | kyaw@example.com | Yangon | 2024-03-22 |
| 4 | Hla Hla | hla@example.com | Naypyitaw | 2024-05-10 |
| 5 | Mya Mya | mya@example.com | Mandalay | 2024-07-01 |
| 6 | Zaw Min | zaw@example.com | *NULL* | 2024-08-19 |
| 7 | Thida | thida@example.com | Yangon | 2024-11-05 |
| 8 | Nay Lin | naylin@example.com | Bago | 2025-01-12 |
<!-- /result -->

- `SELECT` — "give me..."
- `*` — "...all columns..."
- `FROM customers` — "...from the customers table"
- `;` ends the statement

Notice Zaw Min's `city` is **NULL** — it means "unknown / no value", which is different from an empty string.

Choose specific columns:

```sql
SELECT name, city FROM customers;
```

## SQL style

- Keywords are case-insensitive: `select` = `SELECT`. Writing keywords in UPPERCASE is a common convention that makes queries easier to read.
- Table and column names are usually `snake_case`.
- Whitespace and new lines don't matter — split long queries over several lines.
- Comments start with `--` (one line) or `/* ... */` (several lines).

```sql
-- all the products and their prices
SELECT name, price
FROM products;
```

## The tables in our shop

| Table | What it stores |
|---|---|
| `customers` | People who buy things |
| `categories` | Product groups: Drinks, Snacks, Books, Electronics |
| `products` | What we sell, with `price` (MMK) and `stock` |
| `orders` | One row per order: who ordered, when, and its `status` |
| `order_items` | Which products are in each order, how many, and at what price |
| `employees` | Staff, each with a `manager_id` pointing to another employee |

## Exercises

1. Show all columns of the `products` table.
2. Show only the `name` and `title` of every employee.
3. Show the `id`, `customer_id` and `status` of every order.

## Solutions

::: details Solution 1
```sql
SELECT * FROM products;
```
:::

::: details Solution 2
```sql
SELECT name, title FROM employees;
```
:::

::: details Solution 3
```sql
SELECT id, customer_id, status FROM orders;
```
:::
