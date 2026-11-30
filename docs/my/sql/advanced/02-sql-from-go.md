# Go ကနေ SQL သုံးခြင်း

Go ရဲ့ standard library မှာ SQL database အားလုံးအတွက် ဘုံ interface ဖြစ်တဲ့ `database/sql` ပါပါတယ်။ သုံးမယ့် database အတွက် **driver** တစ်ခု ထည့်ပါ:

| Database | Driver | Import |
|---|---|---|
| SQLite (pure Go၊ C compiler မလို) | `modernc.org/sqlite` | `_ "modernc.org/sqlite"` |
| PostgreSQL | `github.com/jackc/pgx/v5` | `_ "github.com/jackc/pgx/v5/stdlib"` |
| MySQL | `github.com/go-sql-driver/mysql` | `_ "github.com/go-sql-driver/mysql"` |

`_` import က driver ကို register လုပ်ပေးပြီး code ထဲမှာ `database/sql` ကိုပဲ သုံးပါတယ် — ဒါကြောင့် database ပြောင်းတာက များသောအားဖြင့် စာကြောင်းတစ်ကြောင်း ပြောင်းရုံပါပဲ။

```bash
go mod init shop
go get modernc.org/sqlite
```

## Database ဖွင့်ခြင်း

<!-- check: skip -->
```go
package main

import (
    "database/sql"
    "log"

    _ "modernc.org/sqlite"
)

func main() {
    db, err := sql.Open("sqlite", "shop.db?_pragma=foreign_keys(1)")
    if err != nil {
        log.Fatal(err)
    }
    defer db.Close()

    if err := db.Ping(); err != nil { // sql.Open doesn't connect — Ping does
        log.Fatal(err)
    }
}
```

::: info `*sql.DB` က connection pool ပါ
Program စတဲ့အခါ `*sql.DB` **တစ်ခု** ဆောက်ပြီး နေရာတိုင်းမှာ မျှသုံးပါ။ တပြိုင်နက် သုံးဖို့ ဘေးကင်းပြီး connection တွေကို ကိုယ့်အစား စီမံပေးပါတယ်။ Request တစ်ခုချင်းအတွက် ဖွင့်ပြီး မပိတ်ပါနဲ့။
:::

## Table ဆောက်ခြင်း

```go
func migrate(ctx context.Context, db *sql.DB) error {
    _, err := db.ExecContext(ctx, `
        CREATE TABLE IF NOT EXISTS products (
            id    INTEGER PRIMARY KEY,
            name  TEXT    NOT NULL,
            price INTEGER NOT NULL CHECK (price >= 0),
            stock INTEGER NOT NULL DEFAULT 0
        )`)
    return err
}
```

`...Context` version တွေ (`ExecContext`, `QueryContext`, `QueryRowContext`) ကို အမြဲ သုံးပါ၊ ဒါမှ request ကို cancel လုပ်တဲ့အခါ ဒါမှမဟုတ် timeout ဖြစ်တဲ့အခါ query တွေ cancel ဖြစ်မှာပါ။

## ထည့်ခြင်း — parameter တွေနဲ့

```go
func addProduct(ctx context.Context, db *sql.DB, name string, price int) (int64, error) {
    res, err := db.ExecContext(ctx,
        "INSERT INTO products (name, price) VALUES (?, ?)", name, price)
    if err != nil {
        return 0, fmt.Errorf("add product %q: %w", name, err)
    }
    return res.LastInsertId()
}
```

::: danger SQL ဆောက်ဖို့ fmt.Sprintf ကို ဘယ်တော့မှ မသုံးပါနဲ့
`fmt.Sprintf("... WHERE name = '%s'", name)` က **SQL injection** ခံရနိုင်ပါတယ်။ Value တွေကို argument အပိုအဖြစ် အမြဲ ပေးပါ။ Placeholder တွေက SQLite/MySQL မှာ `?` ဖြစ်ပြီး PostgreSQL မှာ `$1, $2, ...` ပါ။
:::

## Row တစ်ခု query လုပ်ခြင်း

```go
type Product struct {
    ID    int64
    Name  string
    Price int
    Stock int
}

var ErrNotFound = errors.New("not found")

func getProduct(ctx context.Context, db *sql.DB, id int64) (Product, error) {
    var p Product
    err := db.QueryRowContext(ctx,
        "SELECT id, name, price, stock FROM products WHERE id = ?", id,
    ).Scan(&p.ID, &p.Name, &p.Price, &p.Stock)

    if errors.Is(err, sql.ErrNoRows) {
        return Product{}, ErrNotFound
    }
    if err != nil {
        return Product{}, fmt.Errorf("get product %d: %w", id, err)
    }
    return p, nil
}
```

`Scan` က column တွေကို အစဉ်အတိုင်း pointer ပေးထားတဲ့ variable တွေထဲ copy ကူးပေးပါတယ်။

## Row အများကြီး query လုပ်ခြင်း

```go
func listProducts(ctx context.Context, db *sql.DB, maxPrice int) ([]Product, error) {
    rows, err := db.QueryContext(ctx,
        "SELECT id, name, price, stock FROM products WHERE price <= ? ORDER BY price", maxPrice)
    if err != nil {
        return nil, err
    }
    defer rows.Close() // ⚠️ always close, or the connection is never returned to the pool

    var products []Product
    for rows.Next() {
        var p Product
        if err := rows.Scan(&p.ID, &p.Name, &p.Price, &p.Stock); err != nil {
            return nil, err
        }
        products = append(products, p)
    }
    return products, rows.Err() // errors that happened during iteration
}
```

လူတွေ မေ့တတ်တဲ့ အရာ သုံးခု: `defer rows.Close()`၊ `Scan` error ကို စစ်ခြင်းနဲ့ အဆုံးမှာ `rows.Err()` ကို စစ်ခြင်း။

## NULL value များ

ရိုးရိုး `string` က NULL ကို မဆံ့နိုင်ပါဘူး — NULL ကို scan လုပ်ရင် error ပြန်ပေးပါတယ်။ `sql.NullString`, `sql.NullInt64` စတာတွေ ဒါမှမဟုတ် pointer ကို သုံးပါ:

```go
func customerCity(ctx context.Context, db *sql.DB, id int64) (string, error) {
    var city sql.NullString
    err := db.QueryRowContext(ctx, "SELECT city FROM customers WHERE id = ?", id).Scan(&city)
    if err != nil {
        return "", err
    }
    if !city.Valid {
        return "Unknown", nil
    }
    return city.String, nil
}
```

## Transaction များ

```go
func placeOrder(ctx context.Context, db *sql.DB, customerID, productID int64, qty int) (err error) {
    tx, err := db.BeginTx(ctx, nil)
    if err != nil {
        return err
    }
    defer tx.Rollback() // does nothing if Commit succeeded; undoes everything otherwise

    res, err := tx.ExecContext(ctx,
        "UPDATE products SET stock = stock - ? WHERE id = ? AND stock >= ?", qty, productID, qty)
    if err != nil {
        return err
    }
    if n, _ := res.RowsAffected(); n == 0 {
        return errors.New("out of stock")
    }

    var orderID int64
    err = tx.QueryRowContext(ctx,
        "INSERT INTO orders (customer_id, ordered_on, status) VALUES (?, DATE('now'), 'paid') RETURNING id",
        customerID).Scan(&orderID)
    if err != nil {
        return err
    }

    _, err = tx.ExecContext(ctx, `
        INSERT INTO order_items (order_id, product_id, quantity, unit_price)
        SELECT ?, id, ?, price FROM products WHERE id = ?`, orderID, qty, productID)
    if err != nil {
        return err
    }

    return tx.Commit()
}
```

`defer tx.Rollback()` pattern က **ဘယ်** `return err` စောစော ထွက်ထွက် database ကို မထိခိုက်ကြောင်း အာမခံပါတယ်။

## Pool setting များ

```go
func configurePool(db *sql.DB) {
    db.SetMaxOpenConns(25)                 // at most 25 connections to the database
    db.SetMaxIdleConns(25)                 // keep them ready for reuse
    db.SetConnMaxLifetime(5 * time.Minute) // recycle old connections
}
```

(တစ်ကြိမ်မှာ ရေးသူ တစ်ယောက်ကိုပဲ ခွင့်ပြုတဲ့ SQLite အတွက် `db.SetMaxOpenConns(1)` က ရေးတာ များတဲ့အခါ "database is locked" error တွေကို ရှောင်ပေးပါတယ်။)

## PostgreSQL ကွာခြားချက်များ

<!-- check: skip -->
```go
import _ "github.com/jackc/pgx/v5/stdlib"

db, err := sql.Open("pgx", "postgres://shop:secret@localhost:5432/shop?sslmode=disable")

// placeholders are $1, $2, ...
row := db.QueryRowContext(ctx, "SELECT name FROM products WHERE id = $1", id)
```

## Boilerplate ကို ရေးပေးတဲ့ tool များ

- **sqlc** — `.sql` file တွေထဲမှာ SQL query တွေ ရေးလိုက်ရင် type-safe Go function တွေ ထုတ်ပေးပါတယ်။ အရမ်း လူကြိုက်များပြီး SQL ကို အပြည့်အဝ ထိန်းချုပ်ထားနိုင်ပါတယ်။
- **sqlx** — `database/sql` ပေါ်မှာ `StructScan` နဲ့ named parameter တွေ ထပ်ထည့်ပေးပါတယ်။
- **GORM** — Django ORM ဒါမှမဟုတ် SQLAlchemy နဲ့ ဆင်တဲ့ ORM အပြည့်အစုံ။

## လေ့ကျင့်ခန်းများ

1. `countProducts(ctx, db) (int, error)` ကို ရေးပါ။
2. နာမည်ထဲမှာ `text` ပါတဲ့ product တွေကို (စာလုံးအကြီးအသေး မခွဲဘဲ) ရှာပေးတဲ့ `searchProducts(ctx, db, text string) ([]Product, error)` ကို ရေးပါ။ `%` က ဘယ်နေရာမှာ သွားရမလဲ?
3. အဲဒီ id နဲ့ product မရှိရင် `ErrNotFound` ပြန်ပေးတဲ့ `updatePrice(ctx, db, id int64, price int) error` ကို ရေးပါ။

## အဖြေများ

::: details အဖြေ ၁
```go
func countProducts(ctx context.Context, db *sql.DB) (int, error) {
    var n int
    err := db.QueryRowContext(ctx, "SELECT COUNT(*) FROM products").Scan(&n)
    return n, err
}
```
:::

::: details အဖြေ ၂
```go
func searchProducts(ctx context.Context, db *sql.DB, text string) ([]Product, error) {
    rows, err := db.QueryContext(ctx,
        "SELECT id, name, price, stock FROM products WHERE LOWER(name) LIKE ? ORDER BY name",
        "%"+strings.ToLower(text)+"%") // the % wildcards are part of the VALUE
    if err != nil {
        return nil, err
    }
    defer rows.Close()

    var out []Product
    for rows.Next() {
        var p Product
        if err := rows.Scan(&p.ID, &p.Name, &p.Price, &p.Stock); err != nil {
            return nil, err
        }
        out = append(out, p)
    }
    return out, rows.Err()
}
```
:::

::: details အဖြေ ၃
```go
func updatePrice(ctx context.Context, db *sql.DB, id int64, price int) error {
    res, err := db.ExecContext(ctx, "UPDATE products SET price = ? WHERE id = ?", price, id)
    if err != nil {
        return err
    }
    n, err := res.RowsAffected()
    if err != nil {
        return err
    }
    if n == 0 {
        return ErrNotFound
    }
    return nil
}
```
:::
