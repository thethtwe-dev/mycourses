# မိတ်ဆက်နဲ့ Setup

## Database ဆိုတာ ဘာလဲ?

**Database** ဆိုတာ program တစ်ခုက ဘေးကင်းစွာ သိမ်း၊ ရှာ၊ ပြင်နိုင်တဲ့ စနစ်တကျ စုစည်းထားတဲ့ data အစုအဝေးပါ — user အများကြီး တပြိုင်နက် သုံးနေရင်တောင်ပါ။

Data ကို text ဒါမှမဟုတ် JSON file ထဲမှာ သိမ်းလို့ *ရပါတယ်*၊ ဒါပေမဲ့ ဒါတွေအတွက် code ကို ကိုယ်တိုင် ရေးရပါလိမ့်မယ်:

- Record သန်းနဲ့ချီထဲက မြန်မြန် ရှာခြင်း
- User နှစ်ယောက်က တစ်ယောက်ရဲ့ ပြောင်းလဲမှုကို နောက်တစ်ယောက်က ထပ်ရေးမသွားအောင် တားခြင်း
- မီးပျက်သွားတဲ့အခါ တစ်ဝက်တစ်ပျက် သိမ်းထားတဲ့ data မဖြစ်အောင် ရှောင်ခြင်း
- "Order တိုင်းက တကယ်ရှိတဲ့ customer နဲ့ သက်ဆိုင်ရမယ်" လို စည်းမျဉ်းတွေကို ကျင့်သုံးခြင်း

SQLite၊ PostgreSQL ဒါမှမဟုတ် MySQL လို **database management system** (DBMS) က အဲဒါတွေ အားလုံးကို ကိုယ့်အစား လုပ်ပေးပါတယ်။

## Relational database များ

Database အများစုက **relational** ပါ: data တွေက **row** တွေနဲ့ **column** တွေနဲ့ ဖွဲ့စည်းထားတဲ့ **table** တွေထဲမှာ ရှိပါတယ်၊ စည်းမျဉ်းတင်းကျပ်တဲ့ spreadsheet တွေလိုပါပဲ။

`customers` table:

| id | name | email | city | joined_on |
|---|---|---|---|---|
| 1 | Aung Aung | aung@example.com | Yangon | 2024-01-15 |
| 2 | Su Su | su@example.com | Mandalay | 2024-02-03 |
| 3 | Kyaw Zin | kyaw@example.com | Yangon | 2024-03-22 |

- **Row** တစ်ခုချင်းက customer တစ်ယောက်ပါ (*record* တစ်ခု)။
- **Column** တစ်ခုချင်းက ပုံသေ **type** (text၊ integer၊ date...) ရှိတဲ့ property တစ်ခုပါ။
- **Primary key** (`id`) က row တစ်ခုချင်းကို တစ်မူထူးခြားစွာ ခွဲခြားပေးပါတယ်။

Table တွေကို key တွေကနေ **ဆက်စပ်** ထားပါတယ်: `orders` table က `customers` ထဲက row တစ်ခုကို ညွှန်တဲ့ `customer_id` ကို သိမ်းထားပါတယ်။

::: info SQL နဲ့ NoSQL
"NoSQL" database တွေ (MongoDB, Redis, DynamoDB...) က data ကို document၊ key-value အတွဲ ဒါမှမဟုတ် graph အနေနဲ့ သိမ်းပါတယ်။ သီးသန့် လိုအပ်ချက်တွေအတွက် ကောင်းပေမဲ့ application အများစုအတွက် default ရွေးချယ်မှုက relational database ပါ — SQL ကျွမ်းကျင်မှုက data warehouse နဲ့ analytics tool တွေမှာလည်း အသုံးဝင်ပါတယ်။
:::

## SQLite ကို setup လုပ်ခြင်း

ဒီထဲက **တစ်ခု** ကို ရွေးပါ:

### ရွေးချယ်မှု ၁: Browser ထဲမှာ (install မလို)

[sqliteonline.com](https://sqliteonline.com) ဒါမှမဟုတ် [sqlime.org](https://sqlime.org) ကို ဖွင့်ပြီး **[shop.sql](/sql/shop.sql)** ရဲ့ content ကို paste လုပ်ကာ run ပါ။

### ရွေးချယ်မှု ၂: DB Browser for SQLite (desktop app)

[DB Browser for SQLite](https://sqlitebrowser.org) ကို install လုပ်ပြီး database အသစ်တစ်ခု ဆောက်ကာ `shop.sql` နဲ့ **File → Import → Database from SQL file** ကို သုံးပါ။

### ရွေးချယ်မှု ၃: Command line

SQLite က macOS နဲ့ Linux အများစုမှာ ပါပြီးသားပါ။ Windows မှာတော့ [sqlite.org/download](https://sqlite.org/download.html) ကနေ download လုပ်ပါ။

```bash
sqlite3 shop.db < shop.sql     # create shop.db from the script
sqlite3 shop.db                # open it
```

`sqlite3` shell ထဲမှာ:

```
sqlite> .tables                -- list tables
sqlite> .schema customers      -- show how a table was created
sqlite> .mode box              -- pretty table output
sqlite> .quit
```

## ပထမဆုံး query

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

- `SELECT` — "ပေးပါ..."
- `*` — "...column အားလုံးကို..."
- `FROM customers` — "...customers table ထဲကနေ"
- `;` က statement ကို အဆုံးသတ်ပါတယ်

Zaw Min ရဲ့ `city` က **NULL** ဖြစ်နေတာ သတိပြုပါ — "မသိ / value မရှိ" လို့ ဆိုလိုပြီး string ဗလာနဲ့ မတူပါဘူး။

သီးသန့် column တွေကို ရွေးခြင်း:

```sql
SELECT name, city FROM customers;
```

## SQL ရေးဟန်

- Keyword တွေမှာ စာလုံးအကြီးအသေး မကွဲပါ: `select` = `SELECT`။ Keyword တွေကို စာလုံးအကြီးနဲ့ ရေးတာက query တွေကို ဖတ်ရလွယ်စေတဲ့ အသုံးများတဲ့ ဓလေ့ပါ။
- Table နဲ့ column နာမည်တွေက များသောအားဖြင့် `snake_case` ပါ။
- Space နဲ့ စာကြောင်းအသစ်တွေက အရေးမကြီးပါဘူး — query ရှည်ရှည်တွေကို စာကြောင်းအများကြီး ခွဲရေးပါ။
- Comment တွေက `--` (တစ်ကြောင်း) ဒါမှမဟုတ် `/* ... */` (အများကြီး) နဲ့ စပါတယ်။

```sql
-- all the products and their prices
SELECT name, price
FROM products;
```

## ကျွန်တော်တို့ ဆိုင်ထဲက table များ

| Table | ဘာသိမ်းလဲ |
|---|---|
| `customers` | ပစ္စည်းဝယ်တဲ့ လူတွေ |
| `categories` | Product အုပ်စုများ: Drinks, Snacks, Books, Electronics |
| `products` | ရောင်းတဲ့ပစ္စည်းတွေ၊ `price` (MMK) နဲ့ `stock` ပါ |
| `orders` | Order တစ်ခုကို row တစ်ခု: ဘယ်သူ မှာလဲ၊ ဘယ်တော့လဲ၊ `status` |
| `order_items` | Order တစ်ခုချင်းထဲမှာ ဘယ် product တွေ၊ ဘယ်နှခု၊ ဘယ်ဈေးနဲ့ |
| `employees` | ဝန်ထမ်းတွေ၊ တစ်ယောက်ချင်းမှာ နောက်ဝန်ထမ်းတစ်ယောက်ကို ညွှန်တဲ့ `manager_id` ပါ |

## လေ့ကျင့်ခန်းများ

1. `products` table ရဲ့ column အားလုံးကို ပြပါ။
2. ဝန်ထမ်းတိုင်းရဲ့ `name` နဲ့ `title` ကိုပဲ ပြပါ။
3. Order တိုင်းရဲ့ `id`, `customer_id` နဲ့ `status` ကို ပြပါ။

## အဖြေများ

::: details အဖြေ ၁
```sql
SELECT * FROM products;
```
:::

::: details အဖြေ ၂
```sql
SELECT name, title FROM employees;
```
:::

::: details အဖြေ ၃
```sql
SELECT id, customer_id, status FROM orders;
```
:::
