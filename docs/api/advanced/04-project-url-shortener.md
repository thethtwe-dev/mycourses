# Project: URL Shortener API

Let's build a complete, tested API: a **URL shortener** like bit.ly. It's small enough to finish in one sitting, but it touches almost everything in this course: resource design, validation, status codes, redirects, a database, security checks and tests. In the [Docker & Deployment](/docker/) course, you'll put this exact app in a container and deploy it.

## The API design

| Method & path | Does | Success |
|---|---|---|
| `POST /api/links` | Create a short link | `201` + link, `Location` header |
| `GET /api/links/{code}` | Link details and click count | `200` |
| `DELETE /api/links/{code}` | Delete a link (owner key required) | `204` |
| `GET /{code}` | **Redirect** to the long URL, count the click | `307` |
| `GET /health` | Health check for load balancers / Docker | `200` |

Request and response for creating a link:

```http
POST /api/links
Content-Type: application/json

{"url": "https://thethtwe-dev.github.io/mycourses/api/", "code": "api-course"}
```

```http
HTTP/1.1 201 Created
Location: /api/links/api-course

{
  "code": "api-course",
  "url": "https://thethtwe-dev.github.io/mycourses/api/",
  "short_url": "http://localhost:8000/api-course",
  "clicks": 0,
  "created_at": "2025-06-01T03:30:00+00:00",
  "delete_key": "dk_Xp3..."
}
```

Design decisions:

- `code` is optional — if missing, the server generates a random 7-character code.
- Only `http` and `https` URLs are accepted (no `javascript:` links!).
- The creator gets a secret `delete_key`, shown **once**; only a hash is stored (like an API key).
- Redirects use **307 Temporary Redirect**, so browsers don't cache them forever and every click reaches us to be counted.

## Project layout

```
shortener/
├── app.py              # the API
├── test_app.py         # tests
└── requirements.txt
```

<!-- check: file=requirements.txt -->
```text
fastapi[standard]>=0.115
```

## The code

<!-- check: file=app.py -->
```python
# app.py
import hashlib
import os
import re
import secrets
import sqlite3
import string
from contextlib import asynccontextmanager, closing
from datetime import datetime, timezone

from fastapi import Depends, FastAPI, Header, HTTPException, Request, Response, status
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, ConfigDict, Field, HttpUrl

DATABASE_PATH = os.environ.get("DATABASE_PATH", "shortener.db")
BASE_URL = os.environ.get("BASE_URL", "http://localhost:8000")
CODE_ALPHABET = string.ascii_letters + string.digits
CODE_PATTERN = r"^[A-Za-z0-9_-]{3,32}$"
RESERVED = {"api", "health", "docs", "openapi.json", "redoc"}

SCHEMA = """
CREATE TABLE IF NOT EXISTS links (
    code            TEXT PRIMARY KEY,
    url             TEXT    NOT NULL,
    delete_key_hash TEXT    NOT NULL,
    clicks          INTEGER NOT NULL DEFAULT 0,
    created_at      TEXT    NOT NULL
)
"""


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


@asynccontextmanager
async def lifespan(app: FastAPI):
    with closing(connect()) as conn, conn:
        conn.execute(SCHEMA)
    yield


app = FastAPI(title="URL Shortener", version="1.0.0", lifespan=lifespan)


def get_db():
    conn = connect()
    try:
        yield conn
    finally:
        conn.close()


# ---------- models ----------

class LinkCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    url: HttpUrl                                    # only http/https, validated
    code: str | None = Field(default=None, pattern=CODE_PATTERN)


class LinkOut(BaseModel):
    code: str
    url: str
    short_url: str
    clicks: int
    created_at: str


class LinkCreated(LinkOut):
    delete_key: str


# ---------- helpers ----------

def hash_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


def random_code(length: int = 7) -> str:
    return "".join(secrets.choice(CODE_ALPHABET) for _ in range(length))


def to_out(row: sqlite3.Row) -> dict:
    return {
        "code": row["code"],
        "url": row["url"],
        "short_url": f"{BASE_URL}/{row['code']}",
        "clicks": row["clicks"],
        "created_at": row["created_at"],
    }


def find_link(db: sqlite3.Connection, code: str) -> sqlite3.Row:
    row = db.execute("SELECT * FROM links WHERE code = ?", (code,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Link not found")
    return row


# ---------- endpoints ----------

@app.get("/health")
def health(db: sqlite3.Connection = Depends(get_db)):
    db.execute("SELECT 1")                          # proves the database is reachable
    return {"status": "ok"}


@app.post("/api/links", response_model=LinkCreated, status_code=status.HTTP_201_CREATED)
def create_link(body: LinkCreate, response: Response, db: sqlite3.Connection = Depends(get_db)):
    code = body.code or random_code()
    if code.lower() in RESERVED:
        raise HTTPException(status_code=422, detail=f"'{code}' is a reserved word")
    delete_key = "dk_" + secrets.token_urlsafe(24)
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        with db:
            db.execute(
                "INSERT INTO links (code, url, delete_key_hash, created_at) VALUES (?, ?, ?, ?)",
                (code, str(body.url), hash_key(delete_key), created_at),
            )
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail=f"The code '{code}' is already taken")
    response.headers["Location"] = f"/api/links/{code}"
    return {**to_out(find_link(db, code)), "delete_key": delete_key}


@app.get("/api/links/{code}", response_model=LinkOut)
def link_details(code: str, db: sqlite3.Connection = Depends(get_db)):
    return to_out(find_link(db, code))


@app.delete("/api/links/{code}", status_code=status.HTTP_204_NO_CONTENT)
def delete_link(code: str, x_delete_key: str = Header(default=""),
                db: sqlite3.Connection = Depends(get_db)):
    row = find_link(db, code)
    if not secrets.compare_digest(hash_key(x_delete_key), row["delete_key_hash"]):
        raise HTTPException(status_code=403, detail="Wrong delete key")
    with db:
        db.execute("DELETE FROM links WHERE code = ?", (code,))


@app.get("/{code}")
def follow(code: str, db: sqlite3.Connection = Depends(get_db)):
    if not re.fullmatch(CODE_PATTERN, code):
        raise HTTPException(status_code=404, detail="Link not found")
    with db:
        row = db.execute(
            "UPDATE links SET clicks = clicks + 1 WHERE code = ? RETURNING url", (code,)
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Link not found")
    return RedirectResponse(row["url"], status_code=status.HTTP_307_TEMPORARY_REDIRECT)
```

Points worth noticing:

- **`HttpUrl`** rejects `javascript:alert(1)`, `ftp://...` and plain text — so the shortener can't be used to hide malicious script links.
- The click count uses a single atomic `UPDATE ... RETURNING` — no race condition between reading and incrementing (see [Transactions](/sql/intermediate/05-transactions)).
- A taken code is detected by the database's `PRIMARY KEY` constraint (→ 409), not by a separate "check, then insert" that two simultaneous requests could both pass.
- `DATABASE_PATH` and `BASE_URL` come from **environment variables** — essential for running the same code locally, in tests and in Docker.
- `/health` touches the database, so it fails if the app can't reach its data.

## The tests

<!-- check: file=test_app.py -->
```python
# test_app.py
import pytest
from fastapi.testclient import TestClient

import app as shortener


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(shortener, "DATABASE_PATH", str(tmp_path / "test.db"))
    with TestClient(shortener.app) as c:        # "with" runs the lifespan → creates the table
        yield c


def create(client, **body):
    return client.post("/api/links", json={"url": "https://example.com/page", **body})


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_create_with_random_code(client):
    r = create(client)
    assert r.status_code == 201
    data = r.json()
    assert len(data["code"]) == 7
    assert r.headers["location"] == f"/api/links/{data['code']}"
    assert data["short_url"].endswith("/" + data["code"])
    assert data["delete_key"].startswith("dk_")


def test_custom_code_and_conflict(client):
    assert create(client, code="my-link").status_code == 201
    assert create(client, code="my-link").status_code == 409


@pytest.mark.parametrize("body", [
    {"url": "javascript:alert(1)"},
    {"url": "not a url"},
    {"url": "https://ok.example", "code": "no spaces!"},
    {"url": "https://ok.example", "code": "ab"},
    {"url": "https://ok.example", "extra": 1},
])
def test_validation(client, body):
    assert client.post("/api/links", json=body).status_code == 422


def test_reserved_code(client):
    assert create(client, code="health").status_code == 422


def test_redirect_counts_clicks(client):
    assert create(client, code="golang").status_code == 201
    for _ in range(3):
        r = client.get("/golang", follow_redirects=False)
        assert r.status_code == 307
        assert r.headers["location"] == "https://example.com/page"
    assert client.get("/api/links/golang").json()["clicks"] == 3


def test_unknown_code_is_404(client):
    assert client.get("/nope", follow_redirects=False).status_code == 404
    assert client.get("/api/links/nope").status_code == 404


def test_delete_requires_the_key(client):
    key = create(client, code="temp").json()["delete_key"]
    assert client.delete("/api/links/temp", headers={"X-Delete-Key": "wrong"}).status_code == 403
    assert client.delete("/api/links/temp", headers={"X-Delete-Key": key}).status_code == 204
    assert client.get("/api/links/temp").status_code == 404
```

```bash
pip install -r requirements.txt pytest
pytest -v
fastapi dev app.py                 # then open http://127.0.0.1:8000/docs
```

Try it with curl:

```bash
curl -s -X POST localhost:8000/api/links -H "Content-Type: application/json" \
     -d '{"url": "https://go.dev", "code": "golang"}'
curl -i localhost:8000/golang          # HTTP/1.1 307 Temporary Redirect, location: https://go.dev/
curl -s localhost:8000/api/links/golang
```

## Ideas to extend it

1. **Expiry:** an optional `expires_at`; expired links return `410 Gone`.
2. **Rate limiting:** limit link creation to 10 per minute per IP with the token bucket from the [Caching & Rate Limits](../intermediate/04-caching-rate-limits-idempotency) lesson (→ `429`).
3. **Click analytics:** a `clicks` table with timestamp and referrer, and `GET /api/links/{code}/stats?by=day` using SQL `GROUP BY`.
4. **Users and API keys:** let users list and manage their own links (remember the ownership checks from [API Security](./02-api-security)).
5. **PostgreSQL:** swap SQLite for PostgreSQL — the Docker course's compose setup gives you one.
6. **Go version:** rebuild it in Go with `net/http` and `database/sql`, and compare.

🎉 **Congratulations — you've finished the HTTP & REST API Design course!** Next: package this app in a container and put it on the internet in [Docker & Deployment](/docker/).
