# Deploying with Compose

Let's turn the pieces into a repeatable deployment: an app, a database, a reverse proxy with HTTPS, backups, and a way to update without drama.

## The production compose file

<!-- check: compose -->
```yaml
# compose.prod.yaml
services:
  caddy:
    image: caddy:2
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./Caddyfile:/etc/caddy/Caddyfile:ro
      - caddy_data:/data
      - caddy_config:/config
    depends_on:
      - api

  api:
    image: ghcr.io/thethtwe-dev/shop-api:${APP_VERSION:-latest}   # a pre-built image, not "build:"
    restart: unless-stopped
    env_file:
      - .env
    depends_on:
      db:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8080/health', timeout=2)"]
      interval: 15s
      timeout: 3s
      retries: 3
    logging:
      driver: json-file
      options:
        max-size: "10m"            # rotate logs so they don't fill the disk
        max-file: "5"

  db:
    image: postgres:16
    restart: unless-stopped
    env_file:
      - .env
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $${POSTGRES_USER} -d $${POSTGRES_DB}"]
      interval: 5s
      retries: 10

volumes:
  pgdata:
  caddy_data:
  caddy_config:
```

Differences from the development setup:

| Development | Production |
|---|---|
| `build: .` on your laptop | `image:` built by CI and pushed to a registry |
| Source code bind-mounted | Code baked into the image |
| `fastapi dev` with reload | Production server, several workers |
| Database port published for tools | No database port published |
| — | `restart: unless-stopped`, health checks, log rotation |

`$${POSTGRES_USER}` (double `$`) passes a literal `$` through Compose, so the variable is expanded **inside** the container.

## The server folder

```
/srv/shop/
├── compose.prod.yaml
├── Caddyfile
└── .env                 # secrets — created on the server, never in Git (chmod 600)
```

```text
# .env (on the server)
APP_VERSION=1.4.0
POSTGRES_USER=shop
POSTGRES_PASSWORD=a-long-random-password
POSTGRES_DB=shop
DATABASE_URL=postgres://shop:a-long-random-password@db:5432/shop
```

`APP_VERSION` in `.env` is also used for the `${APP_VERSION}` interpolation in the compose file.

## Deploying and updating

First deployment:

```bash
ssh deploy@your-server
cd /srv/shop
docker compose -f compose.prod.yaml pull
docker compose -f compose.prod.yaml up -d
docker compose -f compose.prod.yaml ps
```

Deploying a new version:

```bash
sed -i 's/^APP_VERSION=.*/APP_VERSION=1.5.0/' .env
docker compose -f compose.prod.yaml pull api       # download the new image first
docker compose -f compose.prod.yaml up -d api      # recreate only the api container
docker image prune -f                              # remove old images
```

Rolling back is the same command with the previous version number — that's why images are tagged with versions, not only `latest`.

::: info Downtime
Recreating the container causes a few seconds of downtime. For zero-downtime deploys you run two copies and switch traffic between them (blue-green), or use a platform that does rolling updates (Cloud Run, Kubernetes, Docker Swarm). For many projects, a few seconds during a quiet hour is perfectly fine.
:::

## Database migrations

Schema changes must run **before** the new code needs them. A common pattern is a one-off container from the new image:

```bash
docker compose -f compose.prod.yaml run --rm api alembic upgrade head      # Python/Alembic
docker compose -f compose.prod.yaml run --rm api ./app migrate             # or your app's command
```

Make migrations **backwards compatible** (add columns before using them, remove them only after the code stops using them), so old and new versions can run against the same schema during the switch.

## Backups

A database without backups is a disaster waiting to happen. A nightly dump with `pg_dump`:

```bash
#!/bin/sh
# /srv/shop/backup.sh
set -e
STAMP=$(date +%Y-%m-%d_%H%M)
docker compose -f /srv/shop/compose.prod.yaml exec -T db \
  pg_dump -U shop -d shop -F c > /srv/backups/shop_$STAMP.dump
find /srv/backups -name 'shop_*.dump' -mtime +14 -delete      # keep 14 days
```

```bash
crontab -e
# every night at 02:30
30 2 * * * /srv/shop/backup.sh >> /var/log/shop-backup.log 2>&1
```

Then copy backups **off the server** (object storage like S3 / Backblaze B2 / Cloudflare R2, using `rclone` or `restic`). And test a restore regularly:

```bash
docker compose -f compose.prod.yaml exec -T db pg_restore -U shop -d shop_restore_test < shop_2025-06-01_0230.dump
```

## Monitoring basics

- **Uptime:** a free external checker (UptimeRobot, Better Stack, Healthchecks.io) calls `https://api.example.com/health` every minute and alerts you.
- **Logs:** `docker compose logs -f --since 1h api`. Structured JSON logs make searching easier; services like Grafana Loki, Better Stack or Datadog collect them centrally.
- **Resources:** `docker stats`, `df -h` (disk!), `free -h`. Running out of disk is the most common outage on small servers.
- **Errors:** send exceptions to an error tracker such as Sentry.

## Exercises

1. Add a `worker` service to the production compose file that uses the same image as `api` but runs `python worker.py`, restarts automatically, and has no health check.
2. Write the commands to roll back from version `1.5.0` to `1.4.0`.
3. Why must database backups be copied **off** the server?

## Solutions

::: details Solution 1
<!-- check: compose -->
```yaml
services:
  worker:
    image: ghcr.io/thethtwe-dev/shop-api:${APP_VERSION:-latest}
    command: ["python", "worker.py"]
    restart: unless-stopped
    env_file:
      - .env
```
Same image, different command — a common way to run background jobs from the same codebase.
:::

::: details Solution 2
```bash
sed -i 's/^APP_VERSION=.*/APP_VERSION=1.4.0/' .env
docker compose -f compose.prod.yaml pull api
docker compose -f compose.prod.yaml up -d api
```
(If 1.5.0 ran a database migration that 1.4.0 can't handle, roll back the migration first — another reason to keep migrations backwards compatible.)
:::

::: details Solution 3
If the server's disk fails, the provider has an outage, the server is hacked, or someone deletes the wrong folder, backups stored on the same machine are lost with everything else. Off-site copies (ideally in another provider or region) survive.
:::
