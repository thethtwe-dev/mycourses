# SELECT: Filter လုပ်ခြင်းနဲ့ စီခြင်း

## WHERE — row တွေကို filter လုပ်ခြင်း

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

### နှိုင်းယှဉ်တဲ့ operator များ

| Operator | အဓိပ္ပာယ် |
|---|---|
| `=` | ညီတယ် (`=` တစ်ခုတည်း၊ `==` မဟုတ်) |
| `<>` ဒါမှမဟုတ် `!=` | မညီဘူး |
| `<`, `<=`, `>`, `>=` | ငယ် / ကြီး |

Text value တွေကို **single quote** ထဲမှာ ရေးပါ:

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

::: warning AND က OR ထက် အရင်
`×` က `+` ထက် အရင် တွက်သလိုပဲ `AND` ကို `OR` ထက် အရင် တွက်ပါတယ်။ ရည်ရွယ်ချက် ရှင်းအောင် ကွင်းတွေ သုံးပါ:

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

::: info စာလုံးအကြီးအသေး
SQLite မှာ `LIKE` က English စာလုံးတွေအတွက် အကြီးအသေး ထည့်မတွက်ပါဘူး။ PostgreSQL မှာတော့ `LIKE` က အကြီးအသေး ကွဲပြီး `ILIKE` က ထည့်မတွက်ပါဘူး။
:::

### NULL — ပျောက်နေတဲ့ value

`NULL` ဆိုတာ "မသိ" ပါ။ `NULL` နဲ့ နှိုင်းယှဉ်တာ မှန်သမျှ NULL (true မဟုတ်!) ကို ပေးတာမို့ `= NULL` က **ဘယ်တော့မှ** မကိုက်ပါဘူး။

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

`IS NULL` နဲ့ `IS NOT NULL` ကို သုံးပါ။ NULL ကို default value နဲ့ အစားထိုးချင်ရင် `COALESCE` ကို သုံးပါ:

```sql
SELECT name, COALESCE(city, 'Unknown') AS city FROM customers;
```

## ORDER BY — ရလဒ်တွေကို စီခြင်း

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

Column အများကြီးနဲ့ စီခြင်း — ပထမ column တူနေမှ ဒုတိယကို သုံးပါတယ်:

```sql
SELECT name, city, joined_on
FROM customers
ORDER BY city, joined_on DESC;
```

## LIMIT နဲ့ OFFSET — top-N နဲ့ စာမျက်နှာ ခွဲခြင်း

```sql
-- the 3 most expensive products
SELECT name, price FROM products ORDER BY price DESC LIMIT 3;

-- page 2 with 4 products per page
SELECT name FROM products ORDER BY id LIMIT 4 OFFSET 4;
```

::: tip LIMIT နဲ့ ORDER BY ကို အမြဲ တွဲသုံးပါ
`ORDER BY` မပါရင် database က row တွေကို ဘယ်အစဉ်နဲ့မဆို ပြန်ပေးနိုင်တာမို့ "ပထမ ၃ ခု" ကို ကြိုမခန့်မှန်းနိုင်ပါဘူး။
:::

## DISTINCT — ထပ်နေတာတွေကို ဖယ်ခြင်း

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

## တွက်ချက်ထားတဲ့ column နဲ့ alias များ

Value အသစ်တွေကို တွက်ထုတ်လို့ ရပါတယ်။ `AS` က column ကို နာမည်ပေးပါတယ်:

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

အသုံးဝင်တဲ့ function များ: `UPPER`, `LOWER`, `LENGTH`, `TRIM`, `SUBSTR`, `ROUND`, `ABS`, `REPLACE` နဲ့ text တွေ ဆက်ဖို့ `||` (`first || ' ' || last`)။

## CASE — query ထဲမှာ if/else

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

## ရေးတဲ့ အစဉ်နဲ့ run တဲ့ အစဉ်

```
written:   SELECT → FROM → WHERE → ORDER BY → LIMIT
executed:  FROM → WHERE → SELECT → ORDER BY → LIMIT
```

ဒါကြောင့် column alias ကို `ORDER BY` မှာ သုံးလို့ရပေမဲ့ `WHERE` မှာ **မရပါဘူး** — `WHERE` run တဲ့အချိန်မှာ alias က မရှိသေးလို့ပါ။

## လေ့ကျင့်ခန်းများ

1. Category 4 (Electronics) ထဲက stock ကုန်နေတဲ့ product တွေကို စာရင်းပြုစုပါ။
2. ၂၀၂၄ မှာ ဝင်ခဲ့တဲ့ customer တွေကို အသစ်ဆုံး အရင်ပြပါ။
3. နာမည်က "M" နဲ့ စတဲ့ ဒါမှမဟုတ် မြို့က Bago ဖြစ်တဲ့ customer တွေကို ရှာပါ။
4. အသက်သာဆုံး product ၅ ခုကို ဈေးနှုန်းနဲ့ ဒဿမ ၂ နေရာ round လုပ်ထားတဲ့ `price_usd` column (1 USD = 4500 MMK လို့ ယူဆပါ) နဲ့ ပြပါ။
5. Order တစ်ခုချင်းရဲ့ id နဲ့ pending ဒါမှမဟုတ် paid order ဆိုရင် `'yes'`၊ မဟုတ်ရင် `'no'` ဖြစ်တဲ့ `is_active` column ကို ပြပါ။

## အဖြေများ

::: details အဖြေ ၁
```sql
SELECT name, stock FROM products WHERE category_id = 4 AND stock = 0;
```
<!-- result -->
| name | stock |
|---|---|
| Mechanical Keyboard | 0 |
<!-- /result -->
:::

::: details အဖြေ ၂
```sql
SELECT name, joined_on
FROM customers
WHERE joined_on BETWEEN '2024-01-01' AND '2024-12-31'
ORDER BY joined_on DESC;
```
SQLite မှာ ရက်စွဲတွေကို `'YYYY-MM-DD'` text အဖြစ် သိမ်းတာမို့ text အနေနဲ့ စီရင်လည်း မှန်ပါတယ်။ `joined_on LIKE '2024%'` ကလည်း ရပါတယ်။
:::

::: details အဖြေ ၃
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

::: details အဖြေ ၄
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

`4500.0` ကို သတိပြုပါ: SQLite နဲ့ PostgreSQL မှာ integer နှစ်ခုကို စားရင် **integer** ရပါတယ် (`1500 / 4500` = 0)။
:::

::: details အဖြေ ၅
```sql
SELECT id,
       CASE WHEN status IN ('pending', 'paid') THEN 'yes' ELSE 'no' END AS is_active
FROM orders;
```
:::
