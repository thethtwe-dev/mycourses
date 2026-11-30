# Project: Design a Blog Database

Let's design a database from scratch for a small blogging platform, then write the queries its pages need. This uses everything from the course: design, constraints, joins, aggregates, CTEs, window functions and indexes.

## Requirements

1. **Users** sign up with a unique username and email.
2. Users write **posts**. A post has a title, a URL slug (unique), a body, and is either a draft or published (with a publish time).
3. Readers write **comments** on posts. A comment can be a **reply** to another comment.
4. Posts have **tags** (a post has many tags; a tag is on many posts).
5. Users can **like** a post once.

## Step 1: Entities and relationships

```
users ──< posts ──< comments ──┐
  │         │          ▲       │  (a comment may reply to another comment)
  │         │          └───────┘
  │         ├──< post_tags >── tags
  │         │
  └──< likes >┘   (users like posts: many-to-many)
```

## Step 2: The schema

```sql
PRAGMA foreign_keys = ON;

CREATE TABLE users (
    id         INTEGER PRIMARY KEY,
    username   TEXT NOT NULL UNIQUE CHECK (length(username) BETWEEN 3 AND 30),
    email      TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE posts (
    id           INTEGER PRIMARY KEY,
    author_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title        TEXT    NOT NULL,
    slug         TEXT    NOT NULL UNIQUE,
    body         TEXT    NOT NULL,
    status       TEXT    NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'published')),
    published_at TEXT,
    -- a published post must have a publish time; a draft must not
    CHECK ((status = 'published') = (published_at IS NOT NULL))
);

CREATE TABLE comments (
    id         INTEGER PRIMARY KEY,
    post_id    INTEGER NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
    author_id  INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    parent_id  INTEGER REFERENCES comments(id) ON DELETE CASCADE,   -- NULL = top-level
    body       TEXT    NOT NULL,
    created_at TEXT    NOT NULL
);

CREATE TABLE tags (
    id   INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE post_tags (
    post_id INTEGER NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
    tag_id  INTEGER NOT NULL REFERENCES tags(id)  ON DELETE CASCADE,
    PRIMARY KEY (post_id, tag_id)
);

CREATE TABLE likes (
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    post_id    INTEGER NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
    created_at TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, post_id)          -- one like per user per post
);

-- indexes for the foreign keys we filter and join on
CREATE INDEX idx_posts_author      ON posts (author_id);
CREATE INDEX idx_posts_published   ON posts (status, published_at);
CREATE INDEX idx_comments_post     ON comments (post_id, created_at);
CREATE INDEX idx_post_tags_tag     ON post_tags (tag_id);
CREATE INDEX idx_likes_post        ON likes (post_id);
```

Design decisions worth noticing:

- The `CHECK` on `posts` ties `status` and `published_at` together, so impossible combinations can't be stored.
- `likes` uses `(user_id, post_id)` as its primary key — the database itself enforces "like once".
- `ON DELETE CASCADE`: deleting a user removes their posts, comments and likes.
- Indexes follow the queries: `(status, published_at)` serves "latest published posts".

## Step 3: Sample data

```sql
INSERT INTO users (id, username, email) VALUES
    (1, 'thet',  'thet@example.com'),
    (2, 'susu',  'su@example.com'),
    (3, 'kyaw',  'kyaw@example.com'),
    (4, 'mya',   'mya@example.com');

INSERT INTO posts (id, author_id, title, slug, body, status, published_at) VALUES
    (1, 1, 'Why I love Go',          'why-i-love-go',   'Simple, fast...',       'published', '2025-03-01 09:00'),
    (2, 1, 'SQL window functions',   'sql-windows',     'ROW_NUMBER and...',     'published', '2025-03-15 10:30'),
    (3, 2, 'Python tips for beginners','python-tips',   'Use f-strings...',      'published', '2025-04-02 08:00'),
    (4, 2, 'My draft about Rust',    'rust-draft',      'Work in progress',      'draft',      NULL),
    (5, 3, 'Learning DSA in 30 days','dsa-30-days',     'Day 1: Big-O...',       'published', '2025-04-20 19:00');

INSERT INTO tags (id, name) VALUES (1, 'go'), (2, 'sql'), (3, 'python'), (4, 'beginner'), (5, 'dsa');

INSERT INTO post_tags (post_id, tag_id) VALUES
    (1, 1), (2, 2), (3, 3), (3, 4), (5, 5), (5, 4), (1, 4);

INSERT INTO comments (id, post_id, author_id, parent_id, body, created_at) VALUES
    (1, 1, 2, NULL, 'Great post!',                         '2025-03-01 10:00'),
    (2, 1, 1, 1,    'Thanks Su!',                          '2025-03-01 10:15'),
    (3, 1, 3, 1,    'Agreed, goroutines are amazing.',     '2025-03-01 11:00'),
    (4, 2, 4, NULL, 'Finally understood RANK vs DENSE_RANK','2025-03-16 08:00'),
    (5, 3, 1, NULL, 'Nice tips',                           '2025-04-02 12:00'),
    (6, 5, 2, NULL, 'Following along!',                    '2025-04-21 07:30'),
    (7, 5, 3, 6,    'Welcome aboard',                      '2025-04-21 08:00');

INSERT INTO likes (user_id, post_id) VALUES
    (2, 1), (3, 1), (4, 1), (1, 3), (3, 3), (4, 2), (1, 5), (2, 5), (4, 5);
```

## Step 4: The queries behind each page

### Home page: latest published posts with author, comment and like counts

```sql
SELECT p.title,
       u.username AS author,
       p.published_at,
       (SELECT COUNT(*) FROM comments c WHERE c.post_id = p.id) AS comments,
       (SELECT COUNT(*) FROM likes l    WHERE l.post_id = p.id) AS likes
FROM posts p
JOIN users u ON u.id = p.author_id
WHERE p.status = 'published'
ORDER BY p.published_at DESC
LIMIT 10;
```
<!-- result -->
| title | author | published_at | comments | likes |
|---|---|---|---|---|
| Learning DSA in 30 days | kyaw | 2025-04-20 19:00 | 2 | 3 |
| Python tips for beginners | susu | 2025-04-02 08:00 | 1 | 2 |
| SQL window functions | thet | 2025-03-15 10:30 | 1 | 1 |
| Why I love Go | thet | 2025-03-01 09:00 | 3 | 3 |
<!-- /result -->

Why subqueries instead of joining both `comments` and `likes`? Joining two one-to-many tables at once multiplies rows (3 comments × 3 likes = 9 rows per post), and the counts come out wrong. Counting each in its own subquery (or CTE) avoids that trap.

### Tag page: published posts tagged "beginner"

```sql
SELECT p.title, p.slug
FROM posts p
JOIN post_tags pt ON pt.post_id = p.id
JOIN tags t       ON t.id = pt.tag_id
WHERE t.name = 'beginner' AND p.status = 'published'
ORDER BY p.published_at DESC;
```
<!-- result -->
| title | slug |
|---|---|
| Learning DSA in 30 days | dsa-30-days |
| Python tips for beginners | python-tips |
| Why I love Go | why-i-love-go |
<!-- /result -->

### Post page: comments as a thread

A recursive CTE walks from top-level comments down through replies, building a sort path so replies appear under their parent:

```sql
WITH RECURSIVE thread AS (
    SELECT id, author_id, body, 0 AS depth, printf('%05d', id) AS path
    FROM comments
    WHERE post_id = 1 AND parent_id IS NULL

    UNION ALL

    SELECT c.id, c.author_id, c.body, t.depth + 1, t.path || '.' || printf('%05d', c.id)
    FROM comments c
    JOIN thread t ON c.parent_id = t.id
)
SELECT substr('↳ ↳ ↳ ↳ ↳ ', 1, depth * 2) || u.username || ': ' || t.body AS comment
FROM thread t
JOIN users u ON u.id = t.author_id
ORDER BY path;
```
<!-- result -->
| comment |
|---|
| susu: Great post! |
| ↳ thet: Thanks Su! |
| ↳ kyaw: Agreed, goroutines are amazing. |
<!-- /result -->

### Tag cloud: how many published posts per tag

```sql
SELECT t.name, COUNT(p.id) AS posts
FROM tags t
LEFT JOIN post_tags pt ON pt.tag_id = t.id
LEFT JOIN posts p      ON p.id = pt.post_id AND p.status = 'published'
GROUP BY t.id, t.name
ORDER BY posts DESC, t.name;
```
<!-- result -->
| name | posts |
|---|---|
| beginner | 3 |
| dsa | 1 |
| go | 1 |
| python | 1 |
| sql | 1 |
<!-- /result -->

### Author dashboard: stats per author

```sql
WITH post_stats AS (
    SELECT p.author_id,
           COUNT(*) FILTER (WHERE p.status = 'published') AS published,
           COUNT(*) FILTER (WHERE p.status = 'draft')     AS drafts
    FROM posts p
    GROUP BY p.author_id
),
like_stats AS (
    SELECT p.author_id, COUNT(*) AS likes_received
    FROM likes l JOIN posts p ON p.id = l.post_id
    GROUP BY p.author_id
)
SELECT u.username,
       COALESCE(ps.published, 0)      AS published,
       COALESCE(ps.drafts, 0)         AS drafts,
       COALESCE(ls.likes_received, 0) AS likes_received
FROM users u
LEFT JOIN post_stats ps ON ps.author_id = u.id
LEFT JOIN like_stats ls ON ls.author_id = u.id
ORDER BY likes_received DESC;
```
<!-- result -->
| username | published | drafts | likes_received |
|---|---|---|---|
| thet | 2 | 0 | 4 |
| kyaw | 1 | 0 | 3 |
| susu | 1 | 1 | 2 |
| mya | 0 | 0 | 0 |
<!-- /result -->

### "Most liked post of each author"

```sql
WITH ranked AS (
    SELECT u.username, p.title, COUNT(l.user_id) AS likes,
           RANK() OVER (PARTITION BY p.author_id ORDER BY COUNT(l.user_id) DESC) AS rnk
    FROM posts p
    JOIN users u     ON u.id = p.author_id
    LEFT JOIN likes l ON l.post_id = p.id
    WHERE p.status = 'published'
    GROUP BY p.id, u.username, p.title, p.author_id
)
SELECT username, title, likes FROM ranked WHERE rnk = 1 ORDER BY likes DESC;
```
<!-- result -->
| username | title | likes |
|---|---|---|
| thet | Why I love Go | 3 |
| kyaw | Learning DSA in 30 days | 3 |
| susu | Python tips for beginners | 2 |
<!-- /result -->

### Constraints doing their job

<!-- check: error -->
```sql
-- a second like from the same user → rejected by the primary key
INSERT INTO likes (user_id, post_id) VALUES (2, 1);
```

<!-- check: error -->
```sql
-- "published" without a publish time → rejected by the CHECK
INSERT INTO posts (author_id, title, slug, body, status) VALUES (1, 'Oops', 'oops', '...', 'published');
```

## Ideas to extend it

1. **Followers:** a `follows(follower_id, followee_id)` table, and a "feed" query showing posts from people you follow.
2. **Post views:** count page views per day for an author's analytics chart (generate missing days with a recursive CTE).
3. **Full-text search:** SQLite's FTS5 (`CREATE VIRTUAL TABLE posts_fts USING fts5(title, body)`) or PostgreSQL's `tsvector`.
4. **Build the API:** expose these queries with the Go REST API from the Go course, or a Python FastAPI app.

## Exercises

1. Write the query for a user's profile page: their published posts with like counts, newest first.
2. Find posts that have **no comments** yet.
3. Find the user who wrote the most comments, and how many.

## Solutions

::: details Solution 1
```sql
SELECT p.title, p.published_at, COUNT(l.user_id) AS likes
FROM posts p
LEFT JOIN likes l ON l.post_id = p.id
WHERE p.author_id = (SELECT id FROM users WHERE username = 'thet')
  AND p.status = 'published'
GROUP BY p.id, p.title, p.published_at
ORDER BY p.published_at DESC;
```
<!-- result -->
| title | published_at | likes |
|---|---|---|
| SQL window functions | 2025-03-15 10:30 | 1 |
| Why I love Go | 2025-03-01 09:00 | 3 |
<!-- /result -->
:::

::: details Solution 2
```sql
SELECT p.title, p.status
FROM posts p
WHERE NOT EXISTS (SELECT 1 FROM comments c WHERE c.post_id = p.id);
```
<!-- result -->
| title | status |
|---|---|
| My draft about Rust | draft |
<!-- /result -->
:::

::: details Solution 3
```sql
WITH counts AS (
    SELECT u.username, COUNT(*) AS comments
    FROM comments c
    JOIN users u ON u.id = c.author_id
    GROUP BY u.id, u.username
)
SELECT username, comments
FROM counts
WHERE comments = (SELECT MAX(comments) FROM counts);
```
<!-- result -->
| username | comments |
|---|---|
| thet | 2 |
| susu | 2 |
| kyaw | 2 |
<!-- /result -->

It's a three-way tie! `ORDER BY comments DESC LIMIT 1` would have silently picked just one of them. Comparing with `MAX` (or using `RANK()`) returns every winner.
:::

🎉 **Congratulations — you've finished the Databases & SQL course!** You can now design a database, query it efficiently, keep it consistent, and use it from Python and Go.
