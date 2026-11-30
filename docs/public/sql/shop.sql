-- ─────────────────────────────────────────────────────────────
-- Sample "shop" database for the My Courses SQL course
-- Works in SQLite and PostgreSQL.
--   SQLite:      sqlite3 shop.db < shop.sql
--   PostgreSQL:  psql -d shop -f shop.sql
-- Prices are in Myanmar kyat (MMK), stored as whole numbers.
-- ─────────────────────────────────────────────────────────────

DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS employees;

CREATE TABLE customers (
    id        INTEGER PRIMARY KEY,
    name      TEXT    NOT NULL,
    email     TEXT    NOT NULL UNIQUE,
    city      TEXT,                       -- may be NULL (unknown)
    joined_on DATE    NOT NULL
);

CREATE TABLE categories (
    id   INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE products (
    id          INTEGER PRIMARY KEY,
    name        TEXT    NOT NULL,
    category_id INTEGER NOT NULL REFERENCES categories(id),
    price       INTEGER NOT NULL CHECK (price >= 0),
    stock       INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0)
);

CREATE TABLE orders (
    id          INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    ordered_on  DATE    NOT NULL,
    status      TEXT    NOT NULL DEFAULT 'pending'
                CHECK (status IN ('pending', 'paid', 'shipped', 'cancelled'))
);

CREATE TABLE order_items (
    order_id   INTEGER NOT NULL REFERENCES orders(id),
    product_id INTEGER NOT NULL REFERENCES products(id),
    quantity   INTEGER NOT NULL CHECK (quantity > 0),
    unit_price INTEGER NOT NULL,           -- price at the time of the order
    PRIMARY KEY (order_id, product_id)
);

CREATE TABLE employees (
    id         INTEGER PRIMARY KEY,
    name       TEXT    NOT NULL,
    title      TEXT    NOT NULL,
    manager_id INTEGER REFERENCES employees(id),   -- NULL for the CEO
    salary     INTEGER NOT NULL
);

INSERT INTO customers (id, name, email, city, joined_on) VALUES
    (1, 'Aung Aung',  'aung@example.com',  'Yangon',   '2024-01-15'),
    (2, 'Su Su',      'su@example.com',    'Mandalay', '2024-02-03'),
    (3, 'Kyaw Zin',   'kyaw@example.com',  'Yangon',   '2024-03-22'),
    (4, 'Hla Hla',    'hla@example.com',   'Naypyitaw','2024-05-10'),
    (5, 'Mya Mya',    'mya@example.com',   'Mandalay', '2024-07-01'),
    (6, 'Zaw Min',    'zaw@example.com',   NULL,       '2024-08-19'),
    (7, 'Thida',      'thida@example.com', 'Yangon',   '2024-11-05'),
    (8, 'Nay Lin',    'naylin@example.com','Bago',     '2025-01-12');

INSERT INTO categories (id, name) VALUES
    (1, 'Drinks'), (2, 'Snacks'), (3, 'Books'), (4, 'Electronics');

INSERT INTO products (id, name, category_id, price, stock) VALUES
    (1,  'Green Tea',              1,   1500, 120),
    (2,  'Coffee Beans 250g',      1,   9500,  40),
    (3,  'Mango Juice',            1,   2000,  75),
    (4,  'Potato Chips',           2,   1200, 200),
    (5,  'Tea Leaf Salad Mix',     2,   3500,  60),
    (6,  'Learn Python (book)',    3,  25000,  15),
    (7,  'Learn Go (book)',        3,  28000,  10),
    (8,  'USB-C Cable',            4,   6500,  80),
    (9,  'Wireless Mouse',         4,  18000,  25),
    (10, 'Mechanical Keyboard',    4,  95000,   0);

INSERT INTO orders (id, customer_id, ordered_on, status) VALUES
    (1,  1, '2025-01-05', 'shipped'),
    (2,  2, '2025-01-09', 'shipped'),
    (3,  1, '2025-02-14', 'paid'),
    (4,  3, '2025-02-20', 'shipped'),
    (5,  4, '2025-03-02', 'cancelled'),
    (6,  2, '2025-03-15', 'shipped'),
    (7,  5, '2025-04-01', 'paid'),
    (8,  3, '2025-04-18', 'pending'),
    (9,  1, '2025-05-07', 'shipped'),
    (10, 7, '2025-05-21', 'paid'),
    (11, 6, '2025-06-03', 'pending'),
    (12, 2, '2025-06-11', 'paid');

INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
    (1, 1, 3,  1500), (1, 4, 2,  1200),
    (2, 6, 1, 25000), (2, 2, 1,  9500),
    (3, 9, 1, 18000), (3, 8, 2,  6500),
    (4, 7, 1, 28000),
    (5, 10, 1, 95000),
    (6, 1, 5,  1500), (6, 5, 2,  3500), (6, 3, 4, 2000),
    (7, 6, 1, 25000), (7, 7, 1, 28000),
    (8, 4, 6,  1200),
    (9, 2, 2,  9000), (9, 1, 2,  1500),
    (10, 9, 1, 18000), (10, 3, 2, 2000),
    (11, 5, 1,  3500),
    (12, 8, 1,  6500), (12, 2, 1, 9500), (12, 4, 3, 1200);

INSERT INTO employees (id, name, title, manager_id, salary) VALUES
    (1, 'Daw Khin',   'CEO',                NULL, 5000000),
    (2, 'U Tun',      'Head of Sales',      1,    2500000),
    (3, 'Ma Ei',      'Head of Engineering',1,    2800000),
    (4, 'Ko Phyo',    'Sales Rep',          2,     900000),
    (5, 'Ma Nwe',     'Sales Rep',          2,     950000),
    (6, 'Ko Htet',    'Backend Developer',  3,    1600000),
    (7, 'Ma Yu',      'Frontend Developer', 3,    1500000),
    (8, 'Ko Min',     'Junior Developer',   6,     800000);
