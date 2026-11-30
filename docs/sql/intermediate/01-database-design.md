# Database Design & Normalization

Good queries start with a good **schema** (the design of your tables). A bad schema makes every query harder and lets wrong data sneak in.

## From requirements to tables

Read the requirements and look for:

- **Nouns** → tables (entities): *customer, product, order*
- **Properties** → columns: *a customer has a name and an email*
- **Relationships** → foreign keys: *a customer places orders*

## Relationships

### One-to-many (1 : N) — the most common

One customer has many orders; each order belongs to one customer. Put the foreign key on the **"many"** side:

```
customers                orders
┌────┬───────┐          ┌────┬─────────────┬──────────┐
│ id │ name  │◀──┐      │ id │ customer_id │ status   │
├────┼───────┤   └──────┤  1 │      1      │ shipped  │
│  1 │ Aung  │          │  3 │      1      │ paid     │
│  2 │ Su    │◀─────────┤  2 │      2      │ shipped  │
└────┴───────┘          └────┴─────────────┴──────────┘
```

### Many-to-many (N : M)

An order has many products; a product appears in many orders. You need a **junction table** with two foreign keys:

```
orders ──< order_items >── products
```

`order_items(order_id, product_id, quantity, unit_price)` — and the pair `(order_id, product_id)` is its primary key. Data about the *relationship itself* (quantity, price at the time) lives here.

### One-to-one (1 : 1)

Rare. For example, `users` and `user_profiles`, used to split rarely-needed or sensitive columns into a separate table. Make the foreign key also `UNIQUE` (or the primary key).

## Keys

| Key | Meaning |
|---|---|
| **Primary key** | Uniquely identifies a row. Never NULL, never changes. |
| **Foreign key** | A column that references another table's primary key |
| **Natural key** | A real-world unique value (email, ISBN, national ID) |
| **Surrogate key** | A meaningless generated id (`1, 2, 3...` or a UUID) |

::: tip Prefer surrogate primary keys
Natural keys change (people change emails; ISBN formats changed). Use a generated `id` as the primary key, and put a `UNIQUE` constraint on the natural key.
:::

## Normalization

**Normalization** means organising tables so each fact is stored in **exactly one place**. This avoids **anomalies** — situations where updating, inserting or deleting causes inconsistent data.

### A badly designed table

`orders_flat`:

| order_id | customer | customer_email | products | total |
|---|---|---|---|---|
| 1 | Aung | aung@ex.com | Tea, Chips | 6900 |
| 3 | Aung | aung@ex.com | Mouse, Cable×2 | 31000 |
| 2 | Su | su@ex.com | Python book, Coffee | 34500 |

Problems:

- **Update anomaly:** Aung changes email → you must update many rows, and if you miss one the data contradicts itself.
- **Insert anomaly:** you can't store a new customer until they place an order.
- **Delete anomaly:** deleting Su's only order also deletes everything we know about Su.
- `products` holds a list in one cell → you can't easily ask "how many Teas did we sell?"

### First Normal Form (1NF): one value per cell

No lists or repeating groups in a column. Split `products` into one row per product → this leads to the `order_items` table.

### Second Normal Form (2NF): depend on the whole key

In a table with a composite key, every column must depend on **all** of it. In `order_items(order_id, product_id, quantity, product_name)`, `product_name` depends only on `product_id` → move it to `products`.

### Third Normal Form (3NF): depend on nothing but the key

No column should depend on another non-key column. In `orders(id, customer_id, customer_email)`, the email depends on `customer_id`, not on the order → move it to `customers`.

> A common summary: every column must depend on **the key, the whole key, and nothing but the key**.

The result is exactly our shop schema:

```
customers(id, name, email, city, joined_on)
orders(id, customer_id → customers, ordered_on, status)
order_items(order_id → orders, product_id → products, quantity, unit_price)
products(id, name, category_id → categories, price, stock)
categories(id, name)
```

### Is `unit_price` duplicated?

`order_items.unit_price` looks like a copy of `products.price` — but it isn't the same fact. It records **the price at the time of the order**. When the product price changes later, old orders must not change. This is a deliberate, correct design.

## Denormalization

Sometimes you **intentionally** duplicate data for speed — e.g. storing `orders.total` instead of summing `order_items` every time, or keeping a `comment_count` on posts. That's fine when:

- reads massively outnumber writes,
- you measured that the normalized query is too slow,
- and you have a reliable way (transaction, trigger) to keep the copy in sync.

**Normalize first; denormalize only with a reason.**

## Naming conventions

- Table names: plural `snake_case` (`order_items`) — or singular; just be consistent
- Primary key: `id`; foreign keys: `<table_singular>_id` (`customer_id`)
- Timestamps: `created_at`, `updated_at`; dates: `..._on`; booleans: `is_...`, `has_...`

## Exercises

1. A school wants to store **students**, **courses** and **teachers**. Each course has one teacher; students enrol in many courses and get a grade per course. Design the tables (names, columns, keys).
2. What's wrong with this table, and how would you fix it? `employees(id, name, department_name, department_phone)`
3. A blog stores `posts(id, title, tags)` where `tags` is `"go,sql,web"`. Which normal form does it break? Redesign it.
4. Write the `CREATE TABLE` statements for your answer to exercise 1.

## Solutions

::: details Solution 1
```
teachers(id PK, name, email UNIQUE)
courses(id PK, title, teacher_id FK → teachers)              -- 1 teacher : N courses
students(id PK, name, email UNIQUE)
enrollments(student_id FK → students,
            course_id  FK → courses,
            grade,
            PRIMARY KEY (student_id, course_id))             -- N : M junction table
```
The grade belongs to the **enrolment** (a student's result in one course), so it lives in the junction table.
:::

::: details Solution 2
`department_phone` depends on `department_name`, not on the employee → it breaks **3NF**. If a department's phone changes, every employee row must be updated.

```
departments(id PK, name UNIQUE, phone)
employees(id PK, name, department_id FK → departments)
```
:::

::: details Solution 3
It breaks **1NF** (a list in one cell). You can't index or join on individual tags, and renaming a tag means string-editing every post.

```
posts(id PK, title, body)
tags(id PK, name UNIQUE)
post_tags(post_id FK → posts, tag_id FK → tags, PRIMARY KEY (post_id, tag_id))
```
:::

::: details Solution 4
```sql
CREATE TABLE teachers (
    id    INTEGER PRIMARY KEY,
    name  TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
);

CREATE TABLE courses (
    id         INTEGER PRIMARY KEY,
    title      TEXT NOT NULL,
    teacher_id INTEGER NOT NULL REFERENCES teachers(id)
);

CREATE TABLE students (
    id    INTEGER PRIMARY KEY,
    name  TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
);

CREATE TABLE enrollments (
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    course_id  INTEGER NOT NULL REFERENCES courses(id),
    grade      TEXT CHECK (grade IN ('A', 'B', 'C', 'D', 'F')),
    PRIMARY KEY (student_id, course_id)
);
```
:::
