# Creating & Changing Data

So far we've only **read** data. This lesson covers creating tables and changing their contents.

| Category | Statements |
|---|---|
| **DDL** — Data Definition Language | `CREATE`, `ALTER`, `DROP` — the structure |
| **DML** — Data Manipulation Language | `INSERT`, `UPDATE`, `DELETE` — the rows |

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

### Common data types

| Type | For | PostgreSQL equivalent |
|---|---|---|
| `INTEGER` | Whole numbers | `INTEGER`, `BIGINT` |
| `REAL` | Floating-point numbers | `DOUBLE PRECISION` |
| `NUMERIC(10,2)` | Exact decimals (money) | `NUMERIC(10,2)` |
| `TEXT` | Strings | `TEXT`, `VARCHAR(n)` |
| `DATE`, `TIMESTAMP` | Dates and times | `DATE`, `TIMESTAMPTZ` |
| `BOOLEAN` | true / false | `BOOLEAN` |

::: info SQLite is flexible about types
SQLite stores any value in any column unless you create a `STRICT` table. PostgreSQL enforces types strictly. Write your schema as if types were enforced — it documents your intent.
:::

### Constraints protect your data

| Constraint | Rule |
|---|---|
| `PRIMARY KEY` | Unique identifier for each row; never NULL |
| `NOT NULL` | A value is required |
| `UNIQUE` | No two rows may have the same value |
| `CHECK (...)` | A condition every row must satisfy |
| `DEFAULT x` | Value used when none is given |
| `REFERENCES t(col)` | **Foreign key**: the value must exist in another table |

Constraints are your last line of defence: even if application code has a bug, the database refuses bad data.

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

`id` was filled in automatically — an `INTEGER PRIMARY KEY` gets the next number in SQLite. SQLite has no real boolean type, so `TRUE` is shown as `1`. (In PostgreSQL use `id INTEGER GENERATED ALWAYS AS IDENTITY` or `SERIAL`.)

::: tip Always list the columns
`INSERT INTO students VALUES (...)` depends on the column order and breaks when someone adds a column. Name the columns.
:::

A constraint violation is rejected:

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

::: danger Always write the WHERE first
`UPDATE students SET grade = 1;` changes **every row**. A good habit: write and run the `SELECT ... WHERE ...` first, check the rows, then turn it into an `UPDATE`.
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

`DELETE FROM students;` with no `WHERE` deletes everything. Many apps use **soft deletes** instead — set `is_active = FALSE` or a `deleted_at` timestamp, so data can be recovered.

## Upsert: insert or update

"Insert this row; if the email already exists, update it instead":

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

`excluded` refers to the row you tried to insert. This syntax works in both SQLite and PostgreSQL.

## RETURNING

Get back the rows you inserted, updated or deleted — no second query needed (SQLite 3.35+, PostgreSQL):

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

Notice Hla got id **3** — the id Kyaw had before we deleted him. SQLite gives the *current maximum + 1*, so deleted ids can be reused. If ids must never be reused (e.g. they appear in URLs or invoices), use `INTEGER PRIMARY KEY AUTOINCREMENT` in SQLite, or an identity column in PostgreSQL.

## Foreign keys in action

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

`ON DELETE CASCADE` means: when a student is deleted, their memberships are deleted automatically. Other options are `RESTRICT` (refuse the delete) and `SET NULL`.

::: warning SQLite foreign keys
Run `PRAGMA foreign_keys = ON;` on **every connection** in SQLite, or foreign keys are silently ignored. PostgreSQL always enforces them.
:::

## ALTER and DROP

```sql
ALTER TABLE students ADD COLUMN phone TEXT;
ALTER TABLE students RENAME COLUMN phone TO phone_number;

DROP TABLE IF EXISTS old_reports;   -- deletes the table and all its data!
```

## Exercises

1. Create a table `books` with: `id` (primary key), `title` (required), `author` (required), `isbn` (unique), `pages` (must be positive), `available` (default true).
2. Insert three books in one statement.
3. Mark one book as not available, then show only available books.
4. Try to insert a book with `pages = 0`. What happens?
5. Insert a book with an ISBN that already exists, but update its title instead (upsert).

## Solutions

::: details Solution 1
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

::: details Solution 2
```sql
INSERT INTO books (title, author, isbn, pages) VALUES
    ('Clean Code',               'Robert C. Martin', '978-0132350884', 464),
    ('The Pragmatic Programmer', 'Hunt & Thomas',    '978-0135957059', 352),
    ('Designing Data-Intensive Applications', 'Martin Kleppmann', '978-1449373320', 616);
```
:::

::: details Solution 3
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

::: details Solution 4
<!-- check: error -->
```sql
INSERT INTO books (title, author, pages) VALUES ('Empty', 'Nobody', 0);
-- Error: CHECK constraint failed: pages > 0
```
The whole insert is rejected; nothing is saved.
:::

::: details Solution 5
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
