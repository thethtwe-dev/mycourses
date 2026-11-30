# Project: Ship the URL Shortener

Time to put everything together. We'll take the **URL shortener** you built in the [API course project](/api/advanced/04-project-url-shortener), package it in a production-ready image, and deploy it behind Caddy with automatic HTTPS — first on your laptop, then on a real server.

```
 browser ──https──▶ Caddy (:443) ──▶ shortener (:8080) ──▶ SQLite file on a volume
                    auto HTTPS        FastAPI + Uvicorn       /data/shortener.db
```

## Step 1: The app

Create a folder `shortener/` with the two files from the API project. (Expand to copy them.)

::: details requirements.txt
<!-- check: file=requirements.txt -->
```text
fastapi[standard]>=0.115
```
:::

::: details app.py (from the API course)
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

The app was designed for containers from the start: it reads `DATABASE_PATH` and `BASE_URL` from the environment, and has a `/health` endpoint that checks the database.

## Step 2: .dockerignore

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

`*.db` keeps your local development database out of the image.

## Step 3: The Dockerfile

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

- **`/data` as a volume** — SQLite's database file must survive container restarts and image updates.
- **`--proxy-headers`** — behind Caddy, the app sees the real client IP and `https` scheme from the `X-Forwarded-*` headers.
- **Health check** — Docker (and Compose) know when the app is really ready.

Build and try it:

```bash
docker build -t shortener:1.0 .
docker run --rm -p 8080:8080 -v shortener-data:/data shortener:1.0
```

```bash
curl -s -X POST localhost:8080/api/links -H "Content-Type: application/json" \
     -d '{"url": "https://go.dev", "code": "golang"}'
curl -i localhost:8080/golang        # 307 → https://go.dev/ (the URL is normalized with a trailing slash)
```

Stop the container, start it again with the same `-v shortener-data:/data`, and the link is still there.

## Step 4: Compose with Caddy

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

`{$DOMAIN:localhost}` reads the `DOMAIN` environment variable — `localhost` on your laptop (Caddy then uses a locally trusted certificate), your real domain on the server.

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

## Step 5: Deploy to a server

On a VPS prepared as in [Servers, Domains & HTTPS](./01-servers-and-https), with an `A` record for `s.example.com` pointing to it:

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

Caddy gets a Let's Encrypt certificate on first start. Visit **https://s.example.com/docs** — your API is live, with HTTPS. 🎉

## Step 6: Backups and updates

SQLite is a single file, so backing it up is simple. Use SQLite's own backup command (safe while the app is running):

```bash
docker compose exec app python -c \
  "import sqlite3; sqlite3.connect('/data/shortener.db').backup(sqlite3.connect('/data/backup.db'))"
docker compose cp app:/data/backup.db ./backups/shortener-$(date +%F).db
```

To update: build and push a new tag, change `IMAGE` in `.env`, then `docker compose pull app && docker compose up -d app`. Automate both with the pipeline from [CI/CD Pipelines](./03-ci-cd-pipeline).

## What you've built

| Skill | Where |
|---|---|
| A tested REST API with a database | API course project |
| A secure, cached, non-root image with a health check | Step 3 |
| Persistent data with a volume | Steps 3–4 |
| Reverse proxy with automatic HTTPS | Step 4 |
| Configuration through environment variables | Steps 4–5 |
| A real deployment, backups and updates | Steps 5–6 |

## Ideas to extend it

1. **PostgreSQL instead of SQLite:** add a `db` service and switch the app to `psycopg` — needed when you run several app containers.
2. **CI/CD:** run the tests, build and push the image, and deploy on every push to `main`.
3. **Monitoring:** add an uptime check on `/health` and an error tracker.
4. **Go version:** rebuild the shortener in Go and use a distroless multi-stage image — compare the image sizes.

🎉 **Congratulations — you've finished the Docker & Deployment course!** You can now take an app from your laptop to the internet, safely and repeatably.
