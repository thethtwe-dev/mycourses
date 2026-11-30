# Databases & SQL

Almost every application stores data in a **database** — users, orders, messages, scores. **SQL** (Structured Query Language) is the language used to ask databases questions and change their data. It's been around since the 1970s and is still one of the most in-demand skills for developers, data analysts and anyone who works with data.

In this course you'll learn to:

- Query data: filter, sort, group, join and summarise it
- Design tables that keep data correct and easy to change
- Make queries fast with indexes, and safe with transactions
- Use databases from **Python** and **Go**, and run **PostgreSQL** like a professional

## Which database?

The examples use **SQLite** — a complete SQL database in a single file, with nothing to install on a server. It's built into Python, every phone and every web browser. Almost everything you learn works the same way in PostgreSQL, MySQL and SQL Server; differences are pointed out as we go, and the Advanced level moves to **PostgreSQL**.

## The sample database

Most lessons use a small online shop. Download it here: **[shop.sql](/sql/shop.sql)**

```
customers ──< orders ──< order_items >── products >── categories

employees (each employee has a manager, who is also an employee)
```

`──<` means "one to many": one customer has many orders, one order has many items.

## Requirements

None! SQL is a good first language. Knowing a little Python or Go helps in the Advanced level.

## Course outline

### 🌱 Beginner

1. [Introduction & Setup](./beginner/01-introduction)
2. [SELECT: Filtering & Sorting](./beginner/02-select-and-filter)
3. [Aggregates & GROUP BY](./beginner/03-aggregates-and-group-by)
4. [JOINs](./beginner/04-joins)
5. [Creating & Changing Data](./beginner/05-creating-and-changing-data)

### 🌿 Intermediate

1. [Database Design & Normalization](./intermediate/01-database-design)
2. [Subqueries & CTEs](./intermediate/02-subqueries-and-ctes)
3. [Window Functions](./intermediate/03-window-functions)
4. [Indexes & Performance](./intermediate/04-indexes-and-performance)
5. [Transactions](./intermediate/05-transactions)

### 🌳 Advanced

1. [SQL from Python](./advanced/01-sql-from-python)
2. [SQL from Go](./advanced/02-sql-from-go)
3. [PostgreSQL in Practice](./advanced/03-postgresql)
4. [Project: Design a Blog Database](./advanced/04-project-blog-database)

👉 [Start the first lesson](./beginner/01-introduction)
