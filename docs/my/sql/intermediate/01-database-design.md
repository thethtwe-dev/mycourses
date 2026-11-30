# Database ဒီဇိုင်းနဲ့ Normalization

Query ကောင်းတွေက **schema** (table တွေရဲ့ ဒီဇိုင်း) ကောင်းကနေ စပါတယ်။ Schema ညံ့ရင် query တိုင်းကို ခက်စေပြီး မှားတဲ့ data တွေ ခိုးဝင်လာနိုင်ပါတယ်။

## လိုအပ်ချက်ကနေ table ဆီ

လိုအပ်ချက်တွေကို ဖတ်ပြီး ဒါတွေကို ရှာပါ:

- **နာမ်** → table (entity): *customer, product, order*
- **Property** → column: *customer မှာ နာမည်နဲ့ email ရှိတယ်*
- **ဆက်ဆံရေး** → foreign key: *customer က order တွေ မှာတယ်*

## ဆက်ဆံရေးများ

### One-to-many (1 : N) — အအဖြစ်များဆုံး

Customer တစ်ယောက်မှာ order အများကြီး ရှိပြီး order တစ်ခုချင်းက customer တစ်ယောက်နဲ့ပဲ သက်ဆိုင်ပါတယ်။ Foreign key ကို **"အများ"** ဘက်မှာ ထားပါ:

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

Order တစ်ခုမှာ product အများကြီး ရှိပြီး product တစ်ခုက order အများကြီးမှာ ပေါ်ပါတယ်။ Foreign key နှစ်ခုပါတဲ့ **junction table** လိုပါတယ်:

```
orders ──< order_items >── products
```

`order_items(order_id, product_id, quantity, unit_price)` — `(order_id, product_id)` အတွဲက သူ့ primary key ပါ။ *ဆက်ဆံရေး ကိုယ်တိုင်* နဲ့ ဆိုင်တဲ့ data (အရေအတွက်၊ အဲဒီအချိန်က ဈေးနှုန်း) တွေက ဒီမှာ ရှိပါတယ်။

### One-to-one (1 : 1)

ရှားပါတယ်။ ဥပမာ `users` နဲ့ `user_profiles` — ရှားရှားပါးပါး လိုတဲ့ ဒါမှမဟုတ် အရေးကြီးတဲ့ column တွေကို သီးခြား table ခွဲထားဖို့ သုံးပါတယ်။ Foreign key ကို `UNIQUE` (ဒါမှမဟုတ် primary key) လည်း ဖြစ်အောင် လုပ်ပါ။

## Key များ

| Key | အဓိပ္ပာယ် |
|---|---|
| **Primary key** | Row တစ်ခုကို တစ်မူထူးခြားစွာ ခွဲခြားပေးတယ်။ ဘယ်တော့မှ NULL မဖြစ်၊ ဘယ်တော့မှ မပြောင်း။ |
| **Foreign key** | တခြား table ရဲ့ primary key ကို ရည်ညွှန်းတဲ့ column |
| **Natural key** | လက်တွေ့ကမ္ဘာက unique value (email, ISBN, မှတ်ပုံတင်နံပါတ်) |
| **Surrogate key** | အဓိပ္ပာယ်မရှိတဲ့ ထုတ်ပေးထားတဲ့ id (`1, 2, 3...` ဒါမှမဟုတ် UUID) |

::: tip Surrogate primary key ကို ပိုရွေးပါ
Natural key တွေက ပြောင်းတတ်ပါတယ် (လူတွေ email ပြောင်းတယ်၊ ISBN format ပြောင်းခဲ့တယ်)။ ထုတ်ပေးထားတဲ့ `id` ကို primary key အဖြစ် သုံးပြီး natural key ပေါ်မှာ `UNIQUE` constraint ထားပါ။
:::

## Normalization

**Normalization** ဆိုတာ အချက်အလက် တစ်ခုချင်းကို **နေရာ တစ်ခုတည်း** မှာပဲ သိမ်းအောင် table တွေကို စီစဉ်တာပါ။ ဒါက **anomaly** တွေကို ရှောင်ပေးပါတယ် — ပြင်ခြင်း၊ ထည့်ခြင်း ဒါမှမဟုတ် ဖျက်ခြင်းက data ကို မညီညွတ်အောင် ဖြစ်စေတဲ့ အခြေအနေတွေပါ။

### ဒီဇိုင်း ညံ့တဲ့ table တစ်ခု

`orders_flat`:

| order_id | customer | customer_email | products | total |
|---|---|---|---|---|
| 1 | Aung | aung@ex.com | Tea, Chips | 6900 |
| 3 | Aung | aung@ex.com | Mouse, Cable×2 | 31000 |
| 2 | Su | su@ex.com | Python book, Coffee | 34500 |

ပြဿနာများ:

- **Update anomaly:** Aung က email ပြောင်းရင် row အများကြီးကို ပြင်ရပြီး တစ်ခု လွတ်သွားရင် data က ကိုယ့်ကိုယ်ကို ဆန့်ကျင်နေပါလိမ့်မယ်။
- **Insert anomaly:** customer အသစ်တစ်ယောက်ကို order မမှာမချင်း သိမ်းလို့ မရဘူး။
- **Delete anomaly:** Su ရဲ့ တစ်ခုတည်းသော order ကို ဖျက်ရင် Su အကြောင်း သိထားသမျှ အားလုံးလည်း ပျက်သွားတယ်။
- `products` က cell တစ်ခုထဲမှာ list တစ်ခုကို ထည့်ထားတယ် → "Tea ဘယ်နှခု ရောင်းခဲ့လဲ?" လို့ အလွယ်တကူ မေးလို့ မရဘူး။

### First Normal Form (1NF): cell တစ်ခုမှာ value တစ်ခု

Column တစ်ခုမှာ list ဒါမှမဟုတ် ထပ်နေတဲ့ အုပ်စု မရှိရပါ။ `products` ကို product တစ်ခုကို row တစ်ခုစီ ခွဲပါ → ဒါက `order_items` table ဆီ ဦးတည်ပါတယ်။

### Second Normal Form (2NF): key တစ်ခုလုံးပေါ် မှီခိုပါ

Composite key ပါတဲ့ table မှာ column တိုင်းက key **တစ်ခုလုံး** ပေါ် မှီခိုရပါမယ်။ `order_items(order_id, product_id, quantity, product_name)` မှာ `product_name` က `product_id` ပေါ်မှာပဲ မှီခိုပါတယ် → `products` ဆီ ရွှေ့ပါ။

### Third Normal Form (3NF): key ကလွဲလို့ ဘာမှ မမှီခိုပါနဲ့

ဘယ် column မှ key မဟုတ်တဲ့ တခြား column ပေါ် မမှီခိုသင့်ပါဘူး။ `orders(id, customer_id, customer_email)` မှာ email က order ပေါ် မဟုတ်ဘဲ `customer_id` ပေါ် မှီခိုပါတယ် → `customers` ဆီ ရွှေ့ပါ။

> အသုံးများတဲ့ အနှစ်ချုပ်: column တိုင်းက **key ပေါ်၊ key တစ်ခုလုံးပေါ်၊ key တစ်ခုတည်းပေါ်ပဲ** မှီခိုရမယ်။

ရလဒ်က ကျွန်တော်တို့ ဆိုင် schema အတိအကျ ပါပဲ:

```
customers(id, name, email, city, joined_on)
orders(id, customer_id → customers, ordered_on, status)
order_items(order_id → orders, product_id → products, quantity, unit_price)
products(id, name, category_id → categories, price, stock)
categories(id, name)
```

### `unit_price` က ထပ်နေတာလား?

`order_items.unit_price` က `products.price` ရဲ့ copy လို ထင်ရပေမဲ့ အချက်အလက် တစ်ခုတည်း မဟုတ်ပါဘူး။ သူက **order မှာတဲ့ အချိန်က ဈေးနှုန်း** ကို မှတ်တမ်းတင်ပါတယ်။ နောက်ပိုင်း product ဈေးပြောင်းတဲ့အခါ order အဟောင်းတွေ မပြောင်းရပါဘူး။ ဒါက ရည်ရွယ်ချက်ရှိရှိ လုပ်ထားတဲ့ မှန်ကန်တဲ့ ဒီဇိုင်းပါ။

## Denormalization

တခါတလေ အမြန်နှုန်းအတွက် data ကို **ရည်ရွယ်ချက်ရှိရှိ** ထပ်သိမ်းပါတယ် — ဥပမာ `order_items` ကို တစ်ခါတိုင်း မပေါင်းဘဲ `orders.total` ကို သိမ်းထားတာ ဒါမှမဟုတ် post တွေမှာ `comment_count` ထားတာမျိုးပါ။ ဒါတွေ ဖြစ်ရင် အဆင်ပြေပါတယ်:

- ဖတ်တာက ရေးတာထက် အဆမတန် များတယ်၊
- normalize လုပ်ထားတဲ့ query က နှေးလွန်းတယ်ဆိုတာ တိုင်းတာထားပြီးပြီ၊
- copy ကို ညီညွတ်အောင် ထိန်းဖို့ ယုံကြည်ရတဲ့ နည်းလမ်း (transaction၊ trigger) ရှိတယ်။

**အရင် normalize လုပ်ပါ၊ အကြောင်းရင်း ရှိမှသာ denormalize လုပ်ပါ။**

## နာမည်ပေး ဓလေ့များ

- Table နာမည်: အများကိန်း `snake_case` (`order_items`) — ဒါမှမဟုတ် အနည်းကိန်း၊ တသမတ်တည်း ဖြစ်ရင် ရပါပြီ
- Primary key: `id`၊ foreign key: `<table_အနည်းကိန်း>_id` (`customer_id`)
- Timestamp: `created_at`, `updated_at`၊ ရက်စွဲ: `..._on`၊ boolean: `is_...`, `has_...`

## လေ့ကျင့်ခန်းများ

1. ကျောင်းတစ်ကျောင်းက **ကျောင်းသား**၊ **course** နဲ့ **ဆရာ** တွေကို သိမ်းချင်ပါတယ်။ Course တစ်ခုမှာ ဆရာ တစ်ယောက်ရှိပြီး ကျောင်းသားတွေက course အများကြီး တက်ကာ course တစ်ခုစီအတွက် အမှတ်ရပါတယ်။ Table တွေကို ဒီဇိုင်းဆွဲပါ (နာမည်၊ column၊ key များ)။
2. ဒီ table မှာ ဘာမှားနေလဲ၊ ဘယ်လို ပြင်မလဲ? `employees(id, name, department_name, department_phone)`
3. Blog တစ်ခုက `tags` ကို `"go,sql,web"` အဖြစ် သိမ်းတဲ့ `posts(id, title, tags)` ကို သုံးပါတယ်။ ဘယ် normal form ကို ချိုးဖောက်လဲ? ပြန်ဒီဇိုင်းဆွဲပါ။
4. လေ့ကျင့်ခန်း ၁ ရဲ့ အဖြေအတွက် `CREATE TABLE` statement တွေ ရေးပါ။

## အဖြေများ

::: details အဖြေ ၁
```
teachers(id PK, name, email UNIQUE)
courses(id PK, title, teacher_id FK → teachers)              -- 1 teacher : N courses
students(id PK, name, email UNIQUE)
enrollments(student_id FK → students,
            course_id  FK → courses,
            grade,
            PRIMARY KEY (student_id, course_id))             -- N : M junction table
```
အမှတ်က **စာရင်းသွင်းမှု** (course တစ်ခုမှာ ကျောင်းသားတစ်ယောက်ရဲ့ ရလဒ်) နဲ့ သက်ဆိုင်တာမို့ junction table ထဲမှာ ရှိပါတယ်။
:::

::: details အဖြေ ၂
`department_phone` က ဝန်ထမ်းပေါ် မဟုတ်ဘဲ `department_name` ပေါ် မှီခိုပါတယ် → **3NF** ကို ချိုးဖောက်ပါတယ်။ Department တစ်ခုရဲ့ ဖုန်းနံပါတ် ပြောင်းရင် ဝန်ထမ်း row တိုင်းကို ပြင်ရပါမယ်။

```
departments(id PK, name UNIQUE, phone)
employees(id PK, name, department_id FK → departments)
```
:::

::: details အဖြေ ၃
**1NF** ကို ချိုးဖောက်ပါတယ် (cell တစ်ခုထဲမှာ list)။ Tag တစ်ခုချင်းပေါ်မှာ index ဒါမှမဟုတ် join လုပ်လို့ မရသလို tag နာမည် ပြောင်းရင် post တိုင်းကို string အနေနဲ့ ပြင်ရပါမယ်။

```
posts(id PK, title, body)
tags(id PK, name UNIQUE)
post_tags(post_id FK → posts, tag_id FK → tags, PRIMARY KEY (post_id, tag_id))
```
:::

::: details အဖြေ ၄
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
