# Project: URL Shortener ကို Ship လုပ်ခြင်း

အားလုံးကို ပေါင်းစပ်ဖို့ အချိန်ရောက်ပါပြီ။ [API course project](/my/api/advanced/04-project-url-shortener) မှာ တည်ဆောက်ခဲ့တဲ့ **URL shortener** ကို ယူပြီး production အသင့် image တစ်ခုအဖြစ် ထုပ်ပိုးကာ အလိုအလျောက် HTTPS ပါတဲ့ Caddy နောက်မှာ deploy လုပ်ပါမယ် — အရင် ကိုယ့် laptop ပေါ်မှာ၊ ပြီးမှ server အစစ်ပေါ်မှာ။

```
 browser ──https──▶ Caddy (:443) ──▶ shortener (:8080) ──▶ SQLite file on a volume
                    auto HTTPS        FastAPI + Uvicorn       /data/shortener.db
```

## အဆင့် ၁: App

`shortener/` folder တစ်ခု ဆောက်ပြီး API project ထဲက file နှစ်ခုကို ထည့်ပါ။ (Copy ကူးဖို့ ဖွင့်ပါ။)

::: details requirements.txt
<!-- check: file=requirements.txt -->
```text
fastapi[standard]>=0.115
```
:::

::: details app.py (API course ကနေ)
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
:::

App ကို အစကတည်းက container တွေအတွက် ဒီဇိုင်းဆွဲထားပါတယ်: environment ကနေ `DATABASE_PATH` နဲ့ `BASE_URL` ကို ဖတ်ပြီး database ကို စစ်တဲ့ `/health` endpoint ရှိပါတယ်။

## အဆင့် ၂: .dockerignore

<!-- check: file=.dockerignore -->
```text
.git
.venv
__pycache__/
*.pyc
*.db
.env
test_*.py
```

`*.db` က local development database ကို image ထဲ မဝင်အောင် တားပါတယ်။

## အဆင့် ၃: Dockerfile

<!-- check: file=Dockerfile, smoke=/health -->
```dockerfile
FROM python:3.13-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DATABASE_PATH=/data/shortener.db \
    BASE_URL=http://localhost:8080

WORKDIR /app

# dependencies first, for the build cache
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

# a non-root user that owns the data folder
RUN useradd --create-home --uid 10001 appuser \
 && mkdir /data && chown appuser:appuser /data
USER appuser
VOLUME ["/data"]

EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/health', timeout=2)" || exit 1

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080", \
     "--proxy-headers", "--forwarded-allow-ips", "*"]
```

- **`/data` ကို volume အဖြစ်** — SQLite ရဲ့ database file က container restart နဲ့ image update တွေကို ခံနိုင်ရပါမယ်။
- **`--proxy-headers`** — Caddy နောက်မှာ app က `X-Forwarded-*` header တွေကနေ client IP အစစ်နဲ့ `https` scheme ကို မြင်ပါတယ်။
- **Health check** — Docker (နဲ့ Compose) က app တကယ် အဆင်သင့်ဖြစ်တဲ့အချိန်ကို သိပါတယ်။

Build လုပ်ပြီး စမ်းကြည့်ပါ:

```bash
docker build -t shortener:1.0 .
docker run --rm -p 8080:8080 -v shortener-data:/data shortener:1.0
```

```bash
curl -s -X POST localhost:8080/api/links -H "Content-Type: application/json" \
     -d '{"url": "https://go.dev", "code": "golang"}'
curl -i localhost:8080/golang        # 307 → https://go.dev/ (the URL is normalized with a trailing slash)
```

Container ကို ရပ်ပြီး `-v shortener-data:/data` တူတူနဲ့ ပြန်စရင် link က ရှိနေဆဲပါ။

## အဆင့် ၄: Caddy ပါတဲ့ Compose

<!-- check: file=Caddyfile -->
```text
{$DOMAIN:localhost} {
    encode gzip
    reverse_proxy app:8080
    header {
        Strict-Transport-Security "max-age=31536000"
        X-Content-Type-Options "nosniff"
    }
}
```

`{$DOMAIN:localhost}` က `DOMAIN` environment variable ကို ဖတ်ပါတယ် — laptop ပေါ်မှာ `localhost` (ပြီးရင် Caddy က local မှာ ယုံကြည်ရတဲ့ certificate ကို သုံးပါတယ်)၊ server ပေါ်မှာ ကိုယ့် domain အစစ်ပါ။

<!-- check: file=compose.yaml, compose -->
```yaml
services:
  caddy:
    image: caddy:2
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    environment:
      DOMAIN: ${DOMAIN:-localhost}
    volumes:
      - ./Caddyfile:/etc/caddy/Caddyfile:ro
      - caddy_data:/data
      - caddy_config:/config
    depends_on:
      app:
        condition: service_healthy

  app:
    image: ${IMAGE:-shortener:1.0}
    build: .
    restart: unless-stopped
    environment:
      BASE_URL: https://${DOMAIN:-localhost}
    volumes:
      - shortener_data:/data

volumes:
  shortener_data:
  caddy_data:
  caddy_config:
```

```bash
docker compose up -d --build
curl -k https://localhost/health          # -k: accept the local development certificate
docker compose logs -f app
```

## အဆင့် ၅: Server ပေါ် deploy လုပ်ခြင်း

[Server၊ Domain နဲ့ HTTPS](./01-servers-and-https) အတိုင်း ပြင်ဆင်ထားပြီး `s.example.com` အတွက် `A` record က ညွှန်ထားတဲ့ VPS ပေါ်မှာ:

```bash
# on your laptop: publish the image (or let CI do it — see the CI/CD lesson)
docker build -t ghcr.io/thethtwe-dev/shortener:1.0 .
docker push ghcr.io/thethtwe-dev/shortener:1.0

# copy the deployment files to the server
ssh deploy@your-server "mkdir -p /srv/shortener"
scp compose.yaml Caddyfile deploy@your-server:/srv/shortener/

# on the server
ssh deploy@your-server
cd /srv/shortener
cat > .env <<'ENV'
DOMAIN=s.example.com
IMAGE=ghcr.io/thethtwe-dev/shortener:1.0
ENV
docker compose pull
docker compose up -d --no-build
docker compose ps
```

Caddy က ပထမဆုံး စတဲ့အခါ Let's Encrypt certificate ကို ယူပါတယ်။ **https://s.example.com/docs** ကို ဝင်ကြည့်ပါ — ကိုယ့် API က HTTPS နဲ့ live ဖြစ်နေပါပြီ။ 🎉

## အဆင့် ၆: Backup နဲ့ update များ

SQLite က file တစ်ခုတည်း ဖြစ်တာမို့ backup လုပ်ရတာ ရိုးရှင်းပါတယ်။ SQLite ရဲ့ ကိုယ်ပိုင် backup command ကို သုံးပါ (app run နေတုန်း ဘေးကင်းပါတယ်):

```bash
docker compose exec app python -c \
  "import sqlite3; sqlite3.connect('/data/shortener.db').backup(sqlite3.connect('/data/backup.db'))"
docker compose cp app:/data/backup.db ./backups/shortener-$(date +%F).db
```

Update လုပ်ဖို့: tag အသစ်ကို build ပြီး push လုပ်၊ `.env` ထဲက `IMAGE` ကို ပြောင်း၊ ပြီးရင် `docker compose pull app && docker compose up -d app`။ နှစ်ခုလုံးကို [CI/CD Pipeline များ](./03-ci-cd-pipeline) ထဲက pipeline နဲ့ အလိုအလျောက် လုပ်ပါ။

## တည်ဆောက်ခဲ့တာတွေ

| ကျွမ်းကျင်မှု | ဘယ်မှာ |
|---|---|
| Database ပါတဲ့ test လုပ်ထားတဲ့ REST API | API course project |
| Health check ပါတဲ့ လုံခြုံ၊ cache ကောင်းပြီး non-root image | အဆင့် ၃ |
| Volume နဲ့ အမြဲတမ်း data | အဆင့် ၃–၄ |
| အလိုအလျောက် HTTPS ပါတဲ့ reverse proxy | အဆင့် ၄ |
| Environment variable တွေကနေ configuration | အဆင့် ၄–၅ |
| တကယ့် deployment၊ backup နဲ့ update များ | အဆင့် ၅–၆ |

## ဆက်ချဲ့ဖို့ အကြံများ

1. **SQLite အစား PostgreSQL:** `db` service တစ်ခု ထည့်ပြီး app ကို `psycopg` ကို ပြောင်းပါ — app container အများကြီး run တဲ့အခါ လိုအပ်ပါတယ်။
2. **CI/CD:** `main` ကို push လုပ်တိုင်း test run၊ image build နဲ့ push လုပ်ပြီး deploy လုပ်ပါ။
3. **Monitoring:** `/health` ပေါ်မှာ uptime check တစ်ခုနဲ့ error tracker တစ်ခု ထည့်ပါ။
4. **Go version:** shortener ကို Go မှာ ပြန်ဆောက်ပြီး distroless multi-stage image ကို သုံးပါ — image အရွယ်အစားတွေကို နှိုင်းယှဉ်ပါ။

🎉 **ဂုဏ်ယူပါတယ် — Docker & Deployment course ကို ပြီးဆုံးသွားပါပြီ!** အခု app တစ်ခုကို laptop ကနေ internet ပေါ်ကို ဘေးကင်းစွာ၊ ထပ်ခါထပ်ခါ လုပ်လို့ရအောင် တင်နိုင်ပါပြီ။
