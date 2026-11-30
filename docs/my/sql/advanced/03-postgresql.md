# PostgreSQL လက်တွေ့

SQLite က သင်ယူဖို့၊ mobile app၊ site သေးသေးလေးတွေနဲ့ test တွေအတွက် အကောင်းဆုံးပါ။ User အများကြီး တပြိုင်နက် ရေးနေတဲ့ web application အတွက်တော့ လူကြိုက်အများဆုံး ရွေးချယ်မှုက **PostgreSQL** ("Postgres") ပါ — အခမဲ့၊ open source၊ အလွန် ယုံကြည်စိတ်ချရပြီး feature တွေ အပြည့်ပါ။

| | SQLite | PostgreSQL |
|---|---|---|
| Run ပုံ | App ထဲက library တစ်ခု၊ file တစ်ခု | သီးခြား server process |
| တပြိုင်နက် ရေးသူ | တစ်ကြိမ်မှာ တစ်ယောက် | အများကြီး |
| Type များ | ပြောင်းလွယ်ပြင်လွယ် | တင်းကျပ်၊ ကြွယ်ဝတဲ့ type အများကြီး |
| User နဲ့ permission | မရှိ (file permission) | Role၊ grant၊ row-level security |
| အသင့်တော်ဆုံး | Embedded၊ local၊ test၊ site သေး | User အများကြီးသုံးတဲ့ web app နဲ့ service |

ဒီစာမျက်နှာက query အားလုံးကို [shop.sql](/sql/shop.sql) database ထည့်ထားတဲ့ PostgreSQL 16 ပေါ်မှာ run ခဲ့တာပါ။

## Docker နဲ့ PostgreSQL run ခြင်း

စက်တိုင်းမှာ Postgres version တူတူ ရဖို့ အလွယ်ဆုံး နည်းလမ်း:

```bash
docker run --name shop-db -d \
  -e POSTGRES_USER=shop -e POSTGRES_PASSWORD=secret -e POSTGRES_DB=shop \
  -p 5432:5432 postgres:16

# load the sample data
docker exec -i shop-db psql -U shop -d shop < shop.sql

# open an interactive shell
docker exec -it shop-db psql -U shop -d shop
```

App တွေက `postgres://shop:secret@localhost:5432/shop` လို URL နဲ့ ချိတ်ပါတယ်။

::: tip Docker မပါဘဲ
macOS: [Postgres.app](https://postgresapp.com)။ Windows: [postgresql.org](https://www.postgresql.org/download/) က installer။ ဒါမှမဟုတ် Neon ဒါမှမဟုတ် Supabase က အခမဲ့ hosted database။
:::

## psql အခြေခံများ

```
\l              list databases            \c shop      connect to "shop"
\dt             list tables               \d products  describe a table
\di             list indexes              \x           expanded (vertical) output
\timing         show query times          \q           quit
```

## ပိုကောင်းတဲ့ data type များ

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

| Type | ဘာအတွက် သုံးလဲ |
|---|---|
| `GENERATED ALWAYS AS IDENTITY` | အလိုအလျောက် တိုးတဲ့ id (`SERIAL` ရဲ့ ခေတ်မီ အစားထိုး) |
| `UUID` | Row ဘယ်နှခု ရှိလဲ မပေါ်ဘဲ public မှာ ပြလို့ရတဲ့ id |
| `NUMERIC(p, s)` | ငွေနဲ့ အတိအကျ ဖြစ်ရမယ့် အရာအားလုံး |
| `TIMESTAMPTZ` | အချိန်အမှတ်များ — `TIMESTAMP` အစား ဒါကို အမြဲ သုံးပါ |
| `TEXT[]` | List သေးသေးလေးများ |
| `JSONB` | ပြောင်းလွယ်ပြင်လွယ်ရှိတဲ့ semi-structured data |

::: warning Time zone များ
`TIMESTAMPTZ` က အချိန်အတိအကျ တစ်ခုကို (အတွင်းပိုင်းမှာ UTC နဲ့) သိမ်းပြီး ပြတဲ့အခါ session ရဲ့ time zone ကို ပြောင်းပေးပါတယ်။ `TIMESTAMP` (time zone မပါ) က zone မပါတဲ့ နာရီပေါ်က အချိန်ကို သိမ်းပါတယ် — server တွေနဲ့ user တွေ နေရာမတူတဲ့အခါ bug တွေရဲ့ အဖြစ်များတဲ့ အရင်းအမြစ်ပါ။
:::

## Array များ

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

JSON ထဲမှာ value တစ်ခု ပါတဲ့ row တွေကို ရှာပြီး **GIN** index နဲ့ မြန်အောင် လုပ်ပါ:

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

::: tip JSONB က table တွေကို အစားမထိုးပါ
Filter၊ join ဒါမှမဟုတ် validate လုပ်တဲ့ data တွေအတွက် column အစစ်တွေကို သုံးပါ။ JSONB က optional attribute အပိုတွေ၊ setting တွေ ဒါမှမဟုတ် ပြင်ပ API တွေက data တွေအတွက် ကောင်းပါတယ်။
:::

## အသုံးဝင်တဲ့ Postgres feature များ

### RETURNING နဲ့ ON CONFLICT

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

### ILIKE — စာလုံးအကြီးအသေး မခွဲတဲ့ LIKE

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

### DISTINCT ON — အုပ်စုတစ်ခုကို ပထမ row တစ်ခု

"Customer တစ်ယောက်ချင်းရဲ့ နောက်ဆုံး order" ကို query တိုတိုလေး တစ်ခုတည်းနဲ့:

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

### generate_series — အပိုင်းအခြားတွေ ဆောက်ခြင်း

Order မရှိတဲ့ လတွေပါ ပါဝင်တဲ့ လစဉ် order အရေအတွက်:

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

### ရက်စွဲနဲ့ အချိန် function များ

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

Plan **နဲ့** အဆင့်တစ်ခုချင်းမှာ ကုန်ခဲ့တဲ့ တကယ့်အချိန်ကို ပြပါတယ် — query နှေးတဲ့အခါ ပထမဆုံး သုံးရမယ့် tool ပါ။ Table ကြီးတွေပေါ်က `Seq Scan` (index ပျောက်နေလား?) နဲ့ ခန့်မှန်းထားတဲ့ row အရေအတွက်နဲ့ တကယ့် အရေအတွက်ကြား ကွာခြားချက် ကြီးတာတွေ (statistics ကို refresh လုပ်ဖို့ `ANALYZE` ကို run ပါ) ကို ရှာပါ။

## User နဲ့ permission များ

Application ကို superuser အနေနဲ့ ဘယ်တော့မှ မချိတ်ခိုင်းပါနဲ့။ လိုတာကိုပဲ ပေးပါ:

<!-- check: postgres -->
```sql
CREATE ROLE shop_app LOGIN PASSWORD 'change-me';
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA public TO shop_app;
REVOKE DELETE ON ALL TABLES IN SCHEMA public FROM shop_app;   -- e.g. this app never deletes
DROP OWNED BY shop_app;
DROP ROLE shop_app;
```

## Backup များ

```bash
pg_dump -U shop -d shop -F c -f shop.backup      # back up (compressed custom format)
pg_restore -U shop -d shop_copy shop.backup      # restore into another database
```

Restore လုပ်တာကို ပုံမှန် စမ်းပါ — ဘယ်တော့မှ restore မလုပ်ဖူးတဲ့ backup က မျှော်လင့်ချက် သက်သက်ပါပဲ။

## Migration များ

တကယ့် project မှာ schema က အချိန်နဲ့အမျှ ပြောင်းပါတယ်: table အသစ်၊ column အသစ်၊ index အသစ်။ **Migration** ဆိုတာ အစဉ်လိုက် apply လုပ်ပြီး table တစ်ခုထဲမှာ မှတ်တမ်းတင်ထားတဲ့ နံပါတ်တပ်ထားတဲ့ SQL file တွေပါ၊ ဒါမှ environment တိုင်း (ကိုယ့် laptop၊ CI၊ production) မှာ schema တူမှာပါ:

```
migrations/
├── 0001_create_customers.up.sql
├── 0001_create_customers.down.sql
├── 0002_add_city_to_customers.up.sql
└── 0002_add_city_to_customers.down.sql
```

လူကြိုက်များတဲ့ tool များ: **golang-migrate** နဲ့ **goose** (Go)၊ **Alembic** (Python/SQLAlchemy)၊ **Django migrations**၊ **Flyway** (ဘယ် language မဆို)။

::: tip Live database ပေါ်မှာ ဘေးကင်းတဲ့ migration များ
- Nullable column ထည့်တာက ချက်ချင်းပါ၊ `NOT NULL` column ထည့်ရင် default လိုပါတယ်။
- PostgreSQL မှာ `CREATE INDEX CONCURRENTLY` က ရေးတာကို lock မလုပ်ဘဲ index ဆောက်ပါတယ်။
- နာမည်ပြောင်းတာကို အဆင့်ဆင့် လုပ်ပါ: column အသစ် ထည့် → နှစ်ခုလုံးကို ရေး → data ပြန်ဖြည့် → ဖတ်တာကို ပြောင်း → အဟောင်းကို ဖယ်။
:::

## လေ့ကျင့်ခန်းများ

1. Product တွေကို ဈေးနှုန်းနဲ့ `'cheap'` / `'normal'` / `'premium'` ဖြစ်တဲ့ `price_band` နဲ့ စာရင်းပြုစုပြီး PostgreSQL ရဲ့ `NUMERIC` division ကိုသုံးကာ ဈေးနှုန်းကို ဒဿမ ၂ နေရာနဲ့ USD (1 USD = 4500 MMK) နဲ့ ပြတဲ့ query ရေးပါ။
2. `DISTINCT ON` ကိုသုံးပြီး category တစ်ခုချင်းထဲက ဈေးအကြီးဆုံး product ကို ပြပါ။
3. `products` ထဲကို JSONB column `attributes` ထည့်ပြီး ကော်ဖီအတွက် `{"caffeine": true}` ကို သိမ်းပါ။ ပြီးရင် caffeine ပါတဲ့ product အားလုံးကို ရှာပါ။

## အဖြေများ

::: details အဖြေ ၁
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

::: details အဖြေ ၂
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

::: details အဖြေ ၃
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
