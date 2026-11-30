# SQL from Go

Go's standard library includes `database/sql`, a common interface for all SQL databases. You add a **driver** for the database you use:

| Database | Driver | Import |
|---|---|---|
| SQLite (pure Go, no C compiler needed) | `modernc.org/sqlite` | `_ "modernc.org/sqlite"` |
| PostgreSQL | `github.com/jackc/pgx/v5` | `_ "github.com/jackc/pgx/v5/stdlib"` |
| MySQL | `github.com/go-sql-driver/mysql` | `_ "github.com/go-sql-driver/mysql"` |

The `_` import registers the driver; you then only use `database/sql` in your code — so switching databases is mostly a one-line change.

```bash
go mod init shop
go get modernc.org/sqlite
```

## Opening a database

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

::: info `*sql.DB` is a connection pool
Create **one** `*sql.DB` when your program starts and share it everywhere. It's safe for concurrent use and manages connections for you. Don't open and close it per request.
:::

## Creating tables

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

Always use the `...Context` versions (`ExecContext`, `QueryContext`, `QueryRowContext`), so queries are cancelled when a request is cancelled or times out.

## Inserting — with parameters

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

::: danger Never use fmt.Sprintf to build SQL
`fmt.Sprintf("... WHERE name = '%s'", name)` is vulnerable to **SQL injection**. Always pass values as extra arguments. Placeholders are `?` for SQLite/MySQL and `$1, $2, ...` for PostgreSQL.
:::

## Querying one row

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

`Scan` copies the columns, in order, into the variables you pass pointers to.

## Querying many rows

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

The three things people forget: `defer rows.Close()`, checking the `Scan` error, and checking `rows.Err()` at the end.

## NULL values

A plain `string` can't hold NULL — scanning a NULL into it returns an error. Use `sql.NullString`, `sql.NullInt64`, etc., or a pointer:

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

## Transactions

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

The `defer tx.Rollback()` pattern guarantees that **any** early `return err` leaves the database untouched.

## Pool settings

```go
func configurePool(db *sql.DB) {
    db.SetMaxOpenConns(25)                 // at most 25 connections to the database
    db.SetMaxIdleConns(25)                 // keep them ready for reuse
    db.SetConnMaxLifetime(5 * time.Minute) // recycle old connections
}
```

(For SQLite, which allows only one writer at a time, `db.SetMaxOpenConns(1)` avoids "database is locked" errors under heavy writes.)

## PostgreSQL differences

<!-- check: skip -->
```go
import _ "github.com/jackc/pgx/v5/stdlib"

db, err := sql.Open("pgx", "postgres://shop:secret@localhost:5432/shop?sslmode=disable")

// placeholders are $1, $2, ...
row := db.QueryRowContext(ctx, "SELECT name FROM products WHERE id = $1", id)
```

## Tools that write the boilerplate

- **sqlc** — you write SQL queries in `.sql` files; it generates type-safe Go functions. Very popular, and you keep full control of the SQL.
- **sqlx** — adds `StructScan` and named parameters on top of `database/sql`.
- **GORM** — a full ORM, similar to Django ORM or SQLAlchemy.

## Exercises

1. Write `countProducts(ctx, db) (int, error)`.
2. Write `searchProducts(ctx, db, text string) ([]Product, error)` that finds products whose name contains `text` (case-insensitive). Where does the `%` go?
3. Write `updatePrice(ctx, db, id int64, price int) error` that returns `ErrNotFound` when no product has that id.

## Solutions

::: details Solution 1
```go
func countProducts(ctx context.Context, db *sql.DB) (int, error) {
    var n int
    err := db.QueryRowContext(ctx, "SELECT COUNT(*) FROM products").Scan(&n)
    return n, err
}
```
:::

::: details Solution 2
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

::: details Solution 3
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
