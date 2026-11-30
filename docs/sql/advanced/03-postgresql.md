# PostgreSQL in Practice

SQLite is perfect for learning, mobile apps, small sites and tests. For a web application with many users writing at the same time, the most popular choice is **PostgreSQL** ("Postgres") — free, open source, extremely reliable, and packed with features.

| | SQLite | PostgreSQL |
|---|---|---|
| Runs as | A library inside your app; one file | A separate server process |
| Concurrent writers | One at a time | Many |
| Types | Flexible | Strict, with many rich types |
| Users & permissions | None (file permissions) | Roles, grants, row-level security |
| Best for | Embedded, local, tests, small sites | Multi-user web apps and services |

All queries on this page were run on PostgreSQL 16 with the [shop.sql](/sql/shop.sql) database loaded.

## Running PostgreSQL with Docker

The easiest way to get the same Postgres version on every machine:

```bash
docker run --name shop-db -d \
  -e POSTGRES_USER=shop -e POSTGRES_PASSWORD=secret -e POSTGRES_DB=shop \
  -p 5432:5432 postgres:16

# load the sample data
docker exec -i shop-db psql -U shop -d shop < shop.sql

# open an interactive shell
docker exec -it shop-db psql -U shop -d shop
```

Your apps connect with a URL like `postgres://shop:secret@localhost:5432/shop`.

::: tip Without Docker
macOS: [Postgres.app](https://postgresapp.com). Windows: the installer from [postgresql.org](https://www.postgresql.org/download/). Or a free hosted database from Neon or Supabase.
:::

## psql essentials

```
\l              list databases            \c shop      connect to "shop"
\dt             list tables               \d products  describe a table
\di             list indexes              \x           expanded (vertical) output
\timing         show query times          \q           quit
```

## Better data types

<!-- check: postgres -->
```sql
CREATE TABLE events (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    public_id   UUID        NOT NULL DEFAULT gen_random_uuid(),
    name        TEXT        NOT NULL,
    price       NUMERIC(10, 2) NOT NULL,           -- exact decimals: safe for money
    tags        TEXT[]      NOT NULL DEFAULT '{}', -- an array of text
    details     JSONB       NOT NULL DEFAULT '{}', -- binary JSON, indexable
    starts_at   TIMESTAMPTZ NOT NULL,              -- timestamp WITH time zone
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

INSERT INTO events (name, price, tags, details, starts_at) VALUES
    ('Go Meetup',      0,     '{go,backend}',    '{"venue": "Yangon", "seats": 40}',  '2025-07-05 18:00+06:30'),
    ('SQL Workshop',   15000, '{sql,database}',  '{"venue": "Online", "seats": 200}', '2025-07-12 10:00+06:30'),
    ('Python Day',     25000, '{python,ai}',     '{"venue": "Mandalay"}',             '2025-08-02 09:00+06:30');

SELECT id, name, price, tags FROM events;
```
<!-- result -->
| id | name | price | tags |
|---|---|---|---|
| 1 | Go Meetup | 0.00 | {go,backend} |
| 2 | SQL Workshop | 15000.00 | {sql,database} |
| 3 | Python Day | 25000.00 | {python,ai} |
<!-- /result -->

| Type | Use for |
|---|---|
| `GENERATED ALWAYS AS IDENTITY` | Auto-increment ids (the modern replacement for `SERIAL`) |
| `UUID` | Ids you can show publicly without revealing how many rows exist |
| `NUMERIC(p, s)` | Money and anything that must be exact |
| `TIMESTAMPTZ` | Points in time — always use this instead of `TIMESTAMP` |
| `TEXT[]` | Small lists |
| `JSONB` | Flexible, semi-structured data |

::: warning Time zones
`TIMESTAMPTZ` stores an exact moment (internally in UTC) and converts to the session's time zone when displayed. `TIMESTAMP` (without time zone) stores a wall-clock time with no zone — a common source of bugs when servers and users are in different places.
:::

## Arrays

<!-- check: postgres -->
```sql
SELECT name FROM events WHERE 'sql' = ANY(tags);
```
<!-- result -->
| name |
|---|
| SQL Workshop |
<!-- /result -->

## JSONB

<!-- check: postgres -->
```sql
SELECT name,
       details ->> 'venue'                AS venue,      -- ->> returns text
       (details ->> 'seats')::int         AS seats,      -- ::int casts the type
       details ? 'seats'                  AS has_seats   -- does the key exist?
FROM events
ORDER BY starts_at;
```
<!-- result -->
| name | venue | seats | has_seats |
|---|---|---|---|
| Go Meetup | Yangon | 40 | t |
| SQL Workshop | Online | 200 | t |
| Python Day | Mandalay | *NULL* | f |
<!-- /result -->

Find rows whose JSON contains a value, and make it fast with a **GIN** index:

<!-- check: postgres -->
```sql
CREATE INDEX idx_events_details ON events USING GIN (details);

SELECT name FROM events WHERE details @> '{"venue": "Online"}';
```
<!-- result -->
| name |
|---|
| SQL Workshop |
<!-- /result -->

::: tip JSONB is not a replacement for tables
Use real columns for data you filter, join or validate. JSONB is great for optional extra attributes, settings, or data from external APIs.
:::

## Handy Postgres features

### RETURNING and ON CONFLICT

<!-- check: postgres -->
```sql
INSERT INTO categories (id, name) VALUES (5, 'Stationery'), (1, 'Drinks')
ON CONFLICT (id) DO NOTHING
RETURNING id, name;
```
<!-- result -->
| id | name |
|---|---|
| 5 | Stationery |
<!-- /result -->

### ILIKE — case-insensitive LIKE

<!-- check: postgres -->
```sql
SELECT name FROM products WHERE name ILIKE '%tea%';
```
<!-- result -->
| name |
|---|
| Green Tea |
| Tea Leaf Salad Mix |
<!-- /result -->

### DISTINCT ON — first row per group

"Each customer's most recent order" in one short query:

<!-- check: postgres -->
```sql
SELECT DISTINCT ON (customer_id)
       customer_id, id AS order_id, ordered_on, status
FROM orders
ORDER BY customer_id, ordered_on DESC;
```
<!-- result -->
| customer_id | order_id | ordered_on | status |
|---|---|---|---|
| 1 | 9 | 2025-05-07 | shipped |
| 2 | 12 | 2025-06-11 | paid |
| 3 | 8 | 2025-04-18 | pending |
| 4 | 5 | 2025-03-02 | cancelled |
| 5 | 7 | 2025-04-01 | paid |
| 6 | 11 | 2025-06-03 | pending |
| 7 | 10 | 2025-05-21 | paid |
<!-- /result -->

### generate_series — build ranges

Monthly order counts, including months with no orders:

<!-- check: postgres -->
```sql
SELECT to_char(m, 'YYYY-MM') AS month, COUNT(o.id) AS orders
FROM generate_series('2024-11-01'::date, '2025-07-01'::date, interval '1 month') AS m
LEFT JOIN orders o ON date_trunc('month', o.ordered_on) = m
GROUP BY m
ORDER BY m;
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

### Date and time functions

<!-- check: postgres -->
```sql
SELECT id,
       ordered_on,
       EXTRACT(DOW FROM ordered_on)     AS day_of_week,   -- 0 = Sunday
       to_char(ordered_on, 'Mon DD')    AS pretty,
       CURRENT_DATE - ordered_on        AS days_ago_is_an_integer
FROM orders
WHERE id <= 3;
```

## EXPLAIN ANALYZE

<!-- check: postgres -->
```sql
EXPLAIN ANALYZE
SELECT c.name, SUM(i.quantity * i.unit_price)
FROM customers c
JOIN orders o      ON o.customer_id = c.id
JOIN order_items i ON i.order_id = o.id
GROUP BY c.name;
```

It shows the plan **and** the real time spent in each step — the first tool to reach for when a query is slow. Look for `Seq Scan` on big tables (missing index?) and big differences between estimated and actual row counts (run `ANALYZE` to refresh statistics).

## Users and permissions

Never let your application connect as the superuser. Give it only what it needs:

<!-- check: postgres -->
```sql
CREATE ROLE shop_app LOGIN PASSWORD 'change-me';
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA public TO shop_app;
REVOKE DELETE ON ALL TABLES IN SCHEMA public FROM shop_app;   -- e.g. this app never deletes
DROP OWNED BY shop_app;
DROP ROLE shop_app;
```

## Backups

```bash
pg_dump -U shop -d shop -F c -f shop.backup      # back up (compressed custom format)
pg_restore -U shop -d shop_copy shop.backup      # restore into another database
```

Test your restores regularly — a backup you've never restored is just a hope.

## Migrations

In a real project, the schema changes over time: new tables, new columns, new indexes. **Migrations** are numbered SQL files applied in order and tracked in a table, so every environment (your laptop, CI, production) has the same schema:

```
migrations/
├── 0001_create_customers.up.sql
├── 0001_create_customers.down.sql
├── 0002_add_city_to_customers.up.sql
└── 0002_add_city_to_customers.down.sql
```

Popular tools: **golang-migrate** and **goose** (Go), **Alembic** (Python/SQLAlchemy), **Django migrations**, **Flyway** (any language).

::: tip Safe migrations on a live database
- Adding a nullable column is instant; adding a `NOT NULL` column needs a default.
- In PostgreSQL, `CREATE INDEX CONCURRENTLY` builds an index without locking writes.
- Rename in steps: add the new column → write to both → backfill → switch reads → drop the old one.
:::

## Exercises

1. Write a query that lists products with their price and a `price_band` of `'cheap'` / `'normal'` / `'premium'`, using PostgreSQL's `NUMERIC` division to show the price in USD with 2 decimals (1 USD = 4500 MMK).
2. Using `DISTINCT ON`, show the most expensive product in each category.
3. Add a JSONB column `attributes` to `products` and store `{"caffeine": true}` for the coffee. Then find all products with caffeine.

## Solutions

::: details Solution 1
<!-- check: postgres -->
```sql
SELECT name,
       price,
       ROUND(price / 4500.0, 2) AS usd,
       CASE WHEN price < 2000 THEN 'cheap'
            WHEN price < 20000 THEN 'normal'
            ELSE 'premium' END AS price_band
FROM products
ORDER BY price
LIMIT 4;
```
<!-- result -->
| name | price | usd | price_band |
|---|---|---|---|
| Potato Chips | 1200 | 0.27 | cheap |
| Green Tea | 1500 | 0.33 | cheap |
| Mango Juice | 2000 | 0.44 | normal |
| Tea Leaf Salad Mix | 3500 | 0.78 | normal |
<!-- /result -->
:::

::: details Solution 2
<!-- check: postgres -->
```sql
SELECT DISTINCT ON (category_id) category_id, name, price
FROM products
ORDER BY category_id, price DESC;
```
<!-- result -->
| category_id | name | price |
|---|---|---|
| 1 | Coffee Beans 250g | 9500 |
| 2 | Tea Leaf Salad Mix | 3500 |
| 3 | Learn Go (book) | 28000 |
| 4 | Mechanical Keyboard | 95000 |
<!-- /result -->
:::

::: details Solution 3
<!-- check: postgres -->
```sql
ALTER TABLE products ADD COLUMN attributes JSONB NOT NULL DEFAULT '{}';

UPDATE products SET attributes = '{"caffeine": true}' WHERE name LIKE 'Coffee%';

SELECT name FROM products WHERE attributes @> '{"caffeine": true}';
```
<!-- result -->
| name |
|---|
| Coffee Beans 250g |
<!-- /result -->
:::
