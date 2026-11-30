# Project: URL Shortener API

Test လုပ်ထားတဲ့ API အပြည့်အစုံ တစ်ခု တည်ဆောက်ကြရအောင်: bit.ly လို **URL shortener** တစ်ခုပါ။ တစ်ထိုင်တည်း ပြီးနိုင်လောက်အောင် သေးပေမဲ့ ဒီ course ထဲက အရာအားလုံးနီးပါးကို ထိပါတယ်: resource ဒီဇိုင်း၊ validation၊ status code၊ redirect၊ database၊ security စစ်ဆေးမှုနဲ့ test တွေ။ [Docker & Deployment](/my/docker/) course မှာ ဒီ app အတိအကျကို container ထဲ ထည့်ပြီး deploy လုပ်ရပါမယ်။

## API ဒီဇိုင်း

| Method နဲ့ path | လုပ်တာ | အောင်မြင်ရင် |
|---|---|---|
| `POST /api/links` | Short link တစ်ခု ဆောက် | `201` + link၊ `Location` header |
| `GET /api/links/{code}` | Link အသေးစိတ်နဲ့ click အရေအတွက် | `200` |
| `DELETE /api/links/{code}` | Link ကို ဖျက် (ပိုင်ရှင် key လို) | `204` |
| `GET /{code}` | URL ရှည်ဆီ **redirect** လုပ်၊ click ကို ရေတွက် | `307` |
| `GET /health` | Load balancer / Docker အတွက် health check | `200` |

Link ဆောက်ဖို့ request နဲ့ response:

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

ဒီဇိုင်း ဆုံးဖြတ်ချက်များ:

- `code` က optional ပါ — မပါရင် server က character ၇ လုံးပါတဲ့ ကျပန်း code ထုတ်ပေးပါတယ်။
- `http` နဲ့ `https` URL တွေကိုပဲ လက်ခံပါတယ် (`javascript:` link မရ!)။
- ဆောက်သူက လျှို့ဝှက် `delete_key` ကို ရပြီး **တစ်ခါပဲ** ပြပါတယ်၊ hash ကိုပဲ သိမ်းပါတယ် (API key လိုပါပဲ)။
- Redirect တွေက **307 Temporary Redirect** ကို သုံးတာမို့ browser တွေက ထာဝရ cache မလုပ်ဘဲ click တိုင်း ကျွန်တော်တို့ဆီ ရောက်ပြီး ရေတွက်ခံရပါတယ်။

## Project ပုံစံ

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

## Code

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

သတိပြုသင့်တဲ့ အချက်များ:

- **`HttpUrl`** က `javascript:alert(1)`, `ftp://...` နဲ့ ရိုးရိုး text တွေကို ငြင်းပယ်ပါတယ် — ဒါကြောင့် shortener ကို အန္တရာယ်ရှိတဲ့ script link တွေ ဖုံးကွယ်ဖို့ သုံးလို့ မရပါဘူး။
- Click အရေအတွက်က atomic `UPDATE ... RETURNING` တစ်ခုတည်းကို သုံးပါတယ် — ဖတ်တာနဲ့ တိုးတာကြား race condition မရှိပါဘူး ([Transaction များ](/my/sql/intermediate/05-transactions) ကို ကြည့်ပါ)။
- ယူပြီးသား code ကို database ရဲ့ `PRIMARY KEY` constraint (→ 409) က ရှာတွေ့ပါတယ်၊ တပြိုင်နက် request နှစ်ခုလုံး ဖြတ်ကျော်နိုင်တဲ့ သီးခြား "စစ်ပြီးမှ ထည့်" နည်းနဲ့ မဟုတ်ပါဘူး။
- `DATABASE_PATH` နဲ့ `BASE_URL` က **environment variable** တွေကနေ လာပါတယ် — code တူတူကို local မှာ၊ test တွေမှာနဲ့ Docker မှာ run ဖို့ မရှိမဖြစ်ပါ။
- `/health` က database ကို ထိတာမို့ app က သူ့ data ကို မရောက်နိုင်ရင် fail ဖြစ်ပါတယ်။

## Test များ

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

curl နဲ့ စမ်းကြည့်ပါ:

```bash
curl -s -X POST localhost:8000/api/links -H "Content-Type: application/json" \
     -d '{"url": "https://go.dev", "code": "golang"}'
curl -i localhost:8000/golang          # HTTP/1.1 307 Temporary Redirect, location: https://go.dev/
curl -s localhost:8000/api/links/golang
```

## ဆက်ချဲ့ဖို့ အကြံများ

1. **သက်တမ်းကုန်ခြင်း:** optional `expires_at`၊ သက်တမ်းကုန်တဲ့ link တွေက `410 Gone` ပြန်ပေး။
2. **Rate limiting:** [Caching နဲ့ Rate Limit](../intermediate/04-caching-rate-limits-idempotency) သင်ခန်းစာက token bucket နဲ့ IP တစ်ခုကို တစ်မိနစ် link ဆောက်တာ ၁၀ ခုအထိ ကန့်သတ် (→ `429`)။
3. **Click analytics:** timestamp နဲ့ referrer ပါတဲ့ `clicks` table တစ်ခုနဲ့ SQL `GROUP BY` သုံးတဲ့ `GET /api/links/{code}/stats?by=day`။
4. **User နဲ့ API key များ:** user တွေကို ကိုယ်ပိုင် link တွေ စာရင်းကြည့်ပြီး စီမံခွင့်ပေးပါ ([API Security](./02-api-security) က ပိုင်ဆိုင်မှု စစ်ဆေးချက်တွေကို သတိရပါ)။
5. **PostgreSQL:** SQLite ကို PostgreSQL နဲ့ လဲပါ — Docker course ရဲ့ compose setup က တစ်ခု ပေးပါတယ်။
6. **Go version:** `net/http` နဲ့ `database/sql` နဲ့ Go မှာ ပြန်ဆောက်ပြီး နှိုင်းယှဉ်ပါ။

🎉 **ဂုဏ်ယူပါတယ် — HTTP & REST API Design course ကို ပြီးဆုံးသွားပါပြီ!** နောက်တစ်ဆင့်: ဒီ app ကို container ထဲ ထုပ်ပိုးပြီး [Docker & Deployment](/my/docker/) မှာ internet ပေါ် တင်ပါ။
