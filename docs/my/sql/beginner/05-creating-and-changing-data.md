# Data ဆောက်ခြင်းနဲ့ ပြင်ခြင်း

အခုထိ data ကို **ဖတ်** ရုံပဲ လုပ်ခဲ့ပါတယ်။ ဒီသင်ခန်းစာမှာ table တွေ ဆောက်ခြင်းနဲ့ သူတို့ရဲ့ content ကို ပြောင်းခြင်းကို သင်ပါမယ်။

| အမျိုးအစား | Statement များ |
|---|---|
| **DDL** — Data Definition Language | `CREATE`, `ALTER`, `DROP` — ဖွဲ့စည်းပုံ |
| **DML** — Data Manipulation Language | `INSERT`, `UPDATE`, `DELETE` — row များ |

## CREATE TABLE

```sql
CREATE TABLE students (
    id         INTEGER PRIMARY KEY,
    name       TEXT    NOT NULL,
    email      TEXT    NOT NULL UNIQUE,
    grade      INTEGER CHECK (grade BETWEEN 1 AND 12),
    enrolled   DATE    NOT NULL DEFAULT CURRENT_DATE,
    is_active  BOOLEAN NOT NULL DEFAULT TRUE
);
```

### အသုံးများတဲ့ data type များ

| Type | ဘာအတွက်လဲ | PostgreSQL မှာ ညီမျှတာ |
|---|---|---|
| `INTEGER` | ကိန်းပြည့် | `INTEGER`, `BIGINT` |
| `REAL` | Floating-point ကိန်း | `DOUBLE PRECISION` |
| `NUMERIC(10,2)` | အတိအကျ ဒဿမ (ငွေ) | `NUMERIC(10,2)` |
| `TEXT` | String | `TEXT`, `VARCHAR(n)` |
| `DATE`, `TIMESTAMP` | ရက်စွဲနဲ့ အချိန် | `DATE`, `TIMESTAMPTZ` |
| `BOOLEAN` | true / false | `BOOLEAN` |

::: info SQLite က type တွေမှာ ပြောင်းလွယ်ပြင်လွယ် ရှိပါတယ်
`STRICT` table မဆောက်ရင် SQLite က ဘယ် column ထဲမှာမဆို ဘယ် value ကိုမဆို သိမ်းပါတယ်။ PostgreSQL ကတော့ type တွေကို တင်းတင်းကျပ်ကျပ် ကျင့်သုံးပါတယ်။ Type တွေကို ကျင့်သုံးတယ်လို့ ယူဆပြီး schema ကို ရေးပါ — ကိုယ့်ရည်ရွယ်ချက်ကို မှတ်တမ်းတင်ပေးပါတယ်။
:::

### Constraint တွေက data ကို ကာကွယ်ပါတယ်

| Constraint | စည်းမျဉ်း |
|---|---|
| `PRIMARY KEY` | Row တစ်ခုချင်းအတွက် တစ်မူထူးခြားတဲ့ identifier၊ ဘယ်တော့မှ NULL မဖြစ် |
| `NOT NULL` | Value မဖြစ်မနေ လိုတယ် |
| `UNIQUE` | Row နှစ်ခုမှာ value တူ မရှိရ |
| `CHECK (...)` | Row တိုင်း ကိုက်ညီရမယ့် condition |
| `DEFAULT x` | Value မပေးရင် သုံးမယ့် value |
| `REFERENCES t(col)` | **Foreign key**: value က တခြား table မှာ ရှိရမယ် |

Constraint တွေက နောက်ဆုံး ခံစစ်ပါ: application code မှာ bug ရှိနေရင်တောင် database က မကောင်းတဲ့ data ကို ငြင်းပယ်ပါတယ်။

## INSERT

```sql
INSERT INTO students (name, email, grade)
VALUES ('Aung Aung', 'aung@school.edu', 10);

-- several rows at once
INSERT INTO students (name, email, grade) VALUES
    ('Su Su',    'su@school.edu',   11),
    ('Kyaw Zin', 'kyaw@school.edu', 9);

SELECT id, name, grade, is_active FROM students;
```
<!-- result -->
| id | name | grade | is_active |
|---|---|---|---|
| 1 | Aung Aung | 10 | 1 |
| 2 | Su Su | 11 | 1 |
| 3 | Kyaw Zin | 9 | 1 |
<!-- /result -->

`id` ကို အလိုအလျောက် ဖြည့်ပေးပါတယ် — SQLite မှာ `INTEGER PRIMARY KEY` က နောက်ကိန်းကို ရပါတယ်။ SQLite မှာ တကယ့် boolean type မရှိတာမို့ `TRUE` ကို `1` လို့ ပြပါတယ်။ (PostgreSQL မှာ `id INTEGER GENERATED ALWAYS AS IDENTITY` ဒါမှမဟုတ် `SERIAL` ကို သုံးပါ။)

::: tip Column တွေကို အမြဲ ရေးပါ
`INSERT INTO students VALUES (...)` က column အစဉ်ပေါ် မှီခိုနေပြီး တစ်ယောက်ယောက်က column အသစ် ထည့်လိုက်ရင် ပျက်သွားပါတယ်။ Column နာမည်တွေကို ရေးပါ။
:::

Constraint ချိုးဖောက်မှုကို ငြင်းပယ်ပါတယ်:

<!-- check: error -->
```sql
INSERT INTO students (name, email, grade) VALUES ('Copy', 'su@school.edu', 5);
-- Error: UNIQUE constraint failed: students.email
```

<!-- check: error -->
```sql
INSERT INTO students (name, email, grade) VALUES ('Too Old', 'old@school.edu', 15);
-- Error: CHECK constraint failed: grade BETWEEN 1 AND 12
```

## UPDATE

```sql
UPDATE students
SET grade = grade + 1
WHERE grade < 12;

SELECT name, grade FROM students;
```
<!-- result -->
| name | grade |
|---|---|
| Aung Aung | 11 |
| Su Su | 12 |
| Kyaw Zin | 10 |
<!-- /result -->

::: danger WHERE ကို အမြဲ အရင်ရေးပါ
`UPDATE students SET grade = 1;` က **row အားလုံး** ကို ပြောင်းပါတယ်။ ကောင်းတဲ့ အလေ့အကျင့်: `SELECT ... WHERE ...` ကို အရင်ရေးပြီး run ကာ row တွေကို စစ်ပြီးမှ `UPDATE` အဖြစ် ပြောင်းပါ။
:::

## DELETE

```sql
DELETE FROM students WHERE email = 'kyaw@school.edu';

SELECT COUNT(*) AS students_left FROM students;
```
<!-- result -->
| students_left |
|---|
| 2 |
<!-- /result -->

`WHERE` မပါတဲ့ `DELETE FROM students;` က အားလုံးကို ဖျက်ပါတယ်။ App အများကြီးက အဲဒီအစား **soft delete** ကို သုံးပါတယ် — `is_active = FALSE` ဒါမှမဟုတ် `deleted_at` timestamp ထားတာမို့ data ကို ပြန်ယူလို့ ရပါတယ်။

## Upsert: ထည့် ဒါမှမဟုတ် ပြင်

"ဒီ row ကို ထည့်ပါ၊ email ရှိပြီးသားဆိုရင် အဲဒီအစား ပြင်ပါ":

```sql
INSERT INTO students (name, email, grade)
VALUES ('Su Su Hlaing', 'su@school.edu', 12)
ON CONFLICT (email) DO UPDATE SET
    name  = excluded.name,
    grade = excluded.grade;

SELECT name, email, grade FROM students;
```
<!-- result -->
| name | email | grade |
|---|---|---|
| Aung Aung | aung@school.edu | 11 |
| Su Su Hlaing | su@school.edu | 12 |
<!-- /result -->

`excluded` က ထည့်ဖို့ ကြိုးစားခဲ့တဲ့ row ကို ရည်ညွှန်းပါတယ်။ ဒီရေးနည်းက SQLite နဲ့ PostgreSQL နှစ်ခုလုံးမှာ အလုပ်လုပ်ပါတယ်။

## RETURNING

ထည့်၊ ပြင် ဒါမှမဟုတ် ဖျက်လိုက်တဲ့ row တွေကို ပြန်ရပါတယ် — ဒုတိယ query မလိုပါဘူး (SQLite 3.35+, PostgreSQL):

```sql
INSERT INTO students (name, email, grade)
VALUES ('Hla Hla', 'hla@school.edu', 8)
RETURNING id, name;
```
<!-- result -->
| id | name |
|---|---|
| 3 | Hla Hla |
<!-- /result -->

Hla က id **3** ကို ရသွားတာ သတိပြုပါ — Kyaw ကို မဖျက်ခင်က သူ့ id ပါ။ SQLite က *လက်ရှိ အများဆုံး + 1* ကို ပေးတာမို့ ဖျက်ထားတဲ့ id တွေကို ပြန်သုံးနိုင်ပါတယ်။ id တွေကို ဘယ်တော့မှ ပြန်မသုံးရဘူးဆိုရင် (ဥပမာ URL ဒါမှမဟုတ် ငွေတောင်းခံလွှာ မှာ ပေါ်ရင်) SQLite မှာ `INTEGER PRIMARY KEY AUTOINCREMENT` ဒါမှမဟုတ် PostgreSQL မှာ identity column ကို သုံးပါ။

## Foreign key တွေ လက်တွေ့ အလုပ်လုပ်ပုံ

```sql
PRAGMA foreign_keys = ON;   -- SQLite only: foreign keys are OFF by default!

CREATE TABLE clubs (
    id   INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE memberships (
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    club_id    INTEGER NOT NULL REFERENCES clubs(id),
    PRIMARY KEY (student_id, club_id)
);

INSERT INTO clubs (id, name) VALUES (1, 'Coding Club');
INSERT INTO memberships (student_id, club_id) VALUES (1, 1);
```

<!-- check: error -->
```sql
-- club 99 doesn't exist → rejected
INSERT INTO memberships (student_id, club_id) VALUES (1, 99);
-- Error: FOREIGN KEY constraint failed
```

`ON DELETE CASCADE` ဆိုတာ: ကျောင်းသားတစ်ယောက်ကို ဖျက်ရင် သူ့အဖွဲ့ဝင်မှုတွေကို အလိုအလျောက် ဖျက်ပေးတယ်။ တခြား ရွေးချယ်စရာတွေက `RESTRICT` (ဖျက်တာကို ငြင်းပယ်) နဲ့ `SET NULL` ပါ။

::: warning SQLite foreign key များ
SQLite မှာ **connection တိုင်း** မှာ `PRAGMA foreign_keys = ON;` ကို run ပါ၊ မဟုတ်ရင် foreign key တွေကို ဘာမှမပြောဘဲ လျစ်လျူရှုပါတယ်။ PostgreSQL ကတော့ အမြဲ ကျင့်သုံးပါတယ်။
:::

## ALTER နဲ့ DROP

```sql
ALTER TABLE students ADD COLUMN phone TEXT;
ALTER TABLE students RENAME COLUMN phone TO phone_number;

DROP TABLE IF EXISTS old_reports;   -- deletes the table and all its data!
```

## လေ့ကျင့်ခန်းများ

1. ဒါတွေပါတဲ့ `books` table တစ်ခု ဆောက်ပါ: `id` (primary key)၊ `title` (မဖြစ်မနေ)၊ `author` (မဖြစ်မနေ)၊ `isbn` (unique)၊ `pages` (အပေါင်း ဖြစ်ရမယ်)၊ `available` (default true)။
2. Statement တစ်ခုတည်းနဲ့ စာအုပ် ၃ အုပ် ထည့်ပါ။
3. စာအုပ်တစ်အုပ်ကို ငှားလို့မရဘူးလို့ မှတ်ပြီး ငှားလို့ရတဲ့ စာအုပ်တွေကိုပဲ ပြပါ။
4. `pages = 0` နဲ့ စာအုပ်တစ်အုပ် ထည့်ကြည့်ပါ။ ဘာဖြစ်လဲ?
5. ISBN ရှိပြီးသား စာအုပ်တစ်အုပ်ကို ထည့်ပါ၊ ဒါပေမဲ့ အဲဒီအစား သူ့ title ကို ပြင်ပါ (upsert)။

## အဖြေများ

::: details အဖြေ ၁
```sql
CREATE TABLE books (
    id        INTEGER PRIMARY KEY,
    title     TEXT    NOT NULL,
    author    TEXT    NOT NULL,
    isbn      TEXT    UNIQUE,
    pages     INTEGER CHECK (pages > 0),
    available BOOLEAN NOT NULL DEFAULT TRUE
);
```
:::

::: details အဖြေ ၂
```sql
INSERT INTO books (title, author, isbn, pages) VALUES
    ('Clean Code',               'Robert C. Martin', '978-0132350884', 464),
    ('The Pragmatic Programmer', 'Hunt & Thomas',    '978-0135957059', 352),
    ('Designing Data-Intensive Applications', 'Martin Kleppmann', '978-1449373320', 616);
```
:::

::: details အဖြေ ၃
```sql
UPDATE books SET available = FALSE WHERE isbn = '978-0132350884';

SELECT title FROM books WHERE available;
```
<!-- result -->
| title |
|---|
| The Pragmatic Programmer |
| Designing Data-Intensive Applications |
<!-- /result -->
:::

::: details အဖြေ ၄
<!-- check: error -->
```sql
INSERT INTO books (title, author, pages) VALUES ('Empty', 'Nobody', 0);
-- Error: CHECK constraint failed: pages > 0
```
Insert တစ်ခုလုံးကို ငြင်းပယ်ပြီး ဘာမှ မသိမ်းပါဘူး။
:::

::: details အဖြေ ၅
```sql
INSERT INTO books (title, author, isbn, pages)
VALUES ('Clean Code (2nd edition)', 'Robert C. Martin', '978-0132350884', 480)
ON CONFLICT (isbn) DO UPDATE SET title = excluded.title, pages = excluded.pages;

SELECT title, pages FROM books WHERE isbn = '978-0132350884';
```
<!-- result -->
| title | pages |
|---|---|
| Clean Code (2nd edition) | 480 |
<!-- /result -->
:::
