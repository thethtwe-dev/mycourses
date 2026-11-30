# Databases & SQL

Application တိုင်းနီးပါးက data တွေကို **database** ထဲမှာ သိမ်းပါတယ် — user၊ order၊ message၊ အမှတ် စတာတွေပါ။ **SQL** (Structured Query Language) ဆိုတာ database ကို မေးခွန်းမေးဖို့နဲ့ data ကို ပြောင်းဖို့ သုံးတဲ့ language ပါ။ ၁၉၇၀ ပြည့်နှစ်တွေကတည်းက ရှိခဲ့ပြီး developer၊ data analyst နဲ့ data နဲ့ အလုပ်လုပ်သူတိုင်းအတွက် ဝယ်လိုအားအများဆုံး ကျွမ်းကျင်မှုတွေထဲက တစ်ခု ဖြစ်နေဆဲပါ။

ဒီ course မှာ သင်ရမှာတွေ:

- Data ကို query လုပ်ခြင်း: filter၊ စီ၊ အုပ်စုဖွဲ့၊ join နဲ့ အနှစ်ချုပ်
- Data မှန်ကန်ပြီး ပြင်ရလွယ်အောင် table တွေ ဒီဇိုင်းဆွဲခြင်း
- Index နဲ့ query တွေကို မြန်အောင်၊ transaction နဲ့ ဘေးကင်းအောင် လုပ်ခြင်း
- **Python** နဲ့ **Go** ကနေ database သုံးခြင်းနဲ့ **PostgreSQL** ကို professional တစ်ယောက်လို run ခြင်း

## ဘယ် database လဲ?

ဥပမာတွေက **SQLite** ကို သုံးပါတယ် — file တစ်ခုတည်းထဲမှာ ပြည့်စုံတဲ့ SQL database ဖြစ်ပြီး server ပေါ်မှာ ဘာမှ install လုပ်စရာ မလိုပါဘူး။ Python၊ ဖုန်းတိုင်းနဲ့ web browser တိုင်းထဲမှာ ပါပြီးသားပါ။ သင်ရမယ့် အရာ အားလုံးနီးပါးက PostgreSQL၊ MySQL နဲ့ SQL Server မှာ အတူတူ အလုပ်လုပ်ပါတယ်။ ကွာခြားချက်တွေကို လမ်းတစ်လျှောက် ထောက်ပြသွားမှာဖြစ်ပြီး အဆင့်မြင့် အဆင့်မှာ **PostgreSQL** ကို ပြောင်းသုံးပါမယ်။

## နမူနာ database

သင်ခန်းစာ အများစုက online ဆိုင်သေးသေးလေး တစ်ခုကို သုံးပါတယ်။ ဒီမှာ download လုပ်ပါ: **[shop.sql](/sql/shop.sql)**

```
customers ──< orders ──< order_items >── products >── categories

employees (each employee has a manager, who is also an employee)
```

`──<` က "တစ်ခုကနေ အများ (one to many)" လို့ ဆိုလိုပါတယ်: customer တစ်ယောက်မှာ order အများကြီး၊ order တစ်ခုမှာ item အများကြီး ရှိပါတယ်။

## လိုအပ်ချက်

ဘာမှ မလိုပါဘူး! SQL က ပထမဆုံး language အဖြစ် ကောင်းပါတယ်။ Python ဒါမှမဟုတ် Go နည်းနည်း သိထားရင် အဆင့်မြင့် အဆင့်မှာ အထောက်အကူ ဖြစ်ပါတယ်။

## Course အကြမ်းဖျင်း

### 🌱 အခြေခံ

1. [မိတ်ဆက်နဲ့ Setup](./beginner/01-introduction)
2. [SELECT: Filter လုပ်ခြင်းနဲ့ စီခြင်း](./beginner/02-select-and-filter)
3. [Aggregate နဲ့ GROUP BY](./beginner/03-aggregates-and-group-by)
4. [JOIN များ](./beginner/04-joins)
5. [Data ဆောက်ခြင်းနဲ့ ပြင်ခြင်း](./beginner/05-creating-and-changing-data)

### 🌿 အလယ်အလတ်

1. [Database ဒီဇိုင်းနဲ့ Normalization](./intermediate/01-database-design)
2. [Subquery နဲ့ CTE များ](./intermediate/02-subqueries-and-ctes)
3. [Window Function များ](./intermediate/03-window-functions)
4. [Index နဲ့ Performance](./intermediate/04-indexes-and-performance)
5. [Transaction များ](./intermediate/05-transactions)

### 🌳 အဆင့်မြင့်

1. [Python ကနေ SQL သုံးခြင်း](./advanced/01-sql-from-python)
2. [Go ကနေ SQL သုံးခြင်း](./advanced/02-sql-from-go)
3. [PostgreSQL လက်တွေ့](./advanced/03-postgresql)
4. [Project: Blog Database ဒီဇိုင်းဆွဲခြင်း](./advanced/04-project-blog-database)

👉 [ပထမဆုံး သင်ခန်းစာ စမယ်](./beginner/01-introduction)
