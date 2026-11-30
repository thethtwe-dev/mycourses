# Compose နဲ့ Deploy လုပ်ခြင်း

အပိုင်းအစတွေကို ထပ်ခါထပ်ခါ လုပ်လို့ရတဲ့ deployment အဖြစ် ပြောင်းကြရအောင်: app၊ database၊ HTTPS ပါတဲ့ reverse proxy၊ backup နဲ့ ဒုက္ခမရှိဘဲ update လုပ်နည်း။

## Production compose file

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

Development setup နဲ့ ကွာခြားချက်များ:

| Development | Production |
|---|---|
| Laptop ပေါ်မှာ `build: .` | CI က build လုပ်ပြီး registry ကို push လုပ်ထားတဲ့ `image:` |
| Source code ကို bind-mount | Code ကို image ထဲ ဖုတ်ထား |
| Reload ပါတဲ့ `fastapi dev` | Production server၊ worker အများကြီး |
| Tool တွေအတွက် database port ကို publish | Database port ကို publish မလုပ် |
| — | `restart: unless-stopped`၊ health check၊ log rotation |

`$${POSTGRES_USER}` (`$` နှစ်ခု) က Compose ကနေ `$` အတိုင်း ဖြတ်သွားတာမို့ variable ကို container **ထဲမှာ** expand လုပ်ပါတယ်။

## Server folder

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

`.env` ထဲက `APP_VERSION` ကို compose file ထဲက `${APP_VERSION}` interpolation အတွက်လည်း သုံးပါတယ်။

## Deploy နဲ့ update လုပ်ခြင်း

ပထမဆုံး deployment:

```bash
ssh deploy@your-server
cd /srv/shop
docker compose -f compose.prod.yaml pull
docker compose -f compose.prod.yaml up -d
docker compose -f compose.prod.yaml ps
```

Version အသစ်ကို deploy လုပ်ခြင်း:

```bash
sed -i 's/^APP_VERSION=.*/APP_VERSION=1.5.0/' .env
docker compose -f compose.prod.yaml pull api       # download the new image first
docker compose -f compose.prod.yaml up -d api      # recreate only the api container
docker image prune -f                              # remove old images
```

Rollback လုပ်တာက ရှေ့ version နံပါတ်နဲ့ command တူတူပါပဲ — ဒါကြောင့် image တွေကို `latest` တစ်ခုတည်း မဟုတ်ဘဲ version တွေနဲ့ tag လုပ်တာပါ။

::: info Downtime
Container ကို ပြန်ဆောက်တာက စက္ကန့်အနည်းငယ် downtime ဖြစ်စေပါတယ်။ Zero-downtime deploy အတွက် copy နှစ်ခု run ပြီး traffic ကို သူတို့ကြား ပြောင်းပါ (blue-green)၊ ဒါမှမဟုတ် rolling update လုပ်ပေးတဲ့ platform (Cloud Run, Kubernetes, Docker Swarm) ကို သုံးပါ။ Project အများအပြားအတွက် အေးဆေးတဲ့ နာရီမှာ စက္ကန့်အနည်းငယ်က လုံးဝ အဆင်ပြေပါတယ်။
:::

## Database migration များ

Schema ပြောင်းလဲမှုတွေက code အသစ်က လိုအပ်မှုမတိုင်ခင် **အရင်** run ရပါမယ်။ အသုံးများတဲ့ pattern က image အသစ်ကနေ တစ်ခါသုံး container တစ်ခုပါ:

```bash
docker compose -f compose.prod.yaml run --rm api alembic upgrade head      # Python/Alembic
docker compose -f compose.prod.yaml run --rm api ./app migrate             # or your app's command
```

Migration တွေကို **နောက်ပြန် ကိုက်ညီ** အောင် လုပ်ပါ (column တွေကို မသုံးခင် ထည့်၊ code က မသုံးတော့မှသာ ဖယ်)၊ ဒါမှ ပြောင်းနေတုန်း version အဟောင်းနဲ့ အသစ်က schema တူတူပေါ်မှာ run နိုင်မှာပါ။

## Backup များ

Backup မရှိတဲ့ database က ဖြစ်လာဖို့ စောင့်နေတဲ့ ဘေးဒုက္ခပါ။ `pg_dump` နဲ့ ညစဉ် dump:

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

ပြီးရင် backup တွေကို **server အပြင်ကို** copy ကူးပါ (`rclone` ဒါမှမဟုတ် `restic` ကိုသုံးပြီး S3 / Backblaze B2 / Cloudflare R2 လို object storage)။ Restore ကိုလည်း ပုံမှန် စမ်းပါ:

```bash
docker compose -f compose.prod.yaml exec -T db pg_restore -U shop -d shop_restore_test < shop_2025-06-01_0230.dump
```

## Monitoring အခြေခံများ

- **Uptime:** အခမဲ့ ပြင်ပ checker (UptimeRobot, Better Stack, Healthchecks.io) က `https://api.example.com/health` ကို တစ်မိနစ်တိုင်း ခေါ်ပြီး သတိပေးပါတယ်။
- **Log များ:** `docker compose logs -f --since 1h api`။ Structured JSON log တွေက ရှာရ ပိုလွယ်စေပါတယ်၊ Grafana Loki၊ Better Stack ဒါမှမဟုတ် Datadog လို service တွေက ဗဟိုမှာ စုဆောင်းပါတယ်။
- **Resource များ:** `docker stats`, `df -h` (disk!), `free -h`။ Disk ကုန်တာက server သေးတွေမှာ အဖြစ်အများဆုံး ပြတ်တောက်မှုပါ။
- **Error များ:** exception တွေကို Sentry လို error tracker ဆီ ပို့ပါ။

## လေ့ကျင့်ခန်းများ

1. Production compose file ထဲကို `api` နဲ့ image တူတူ သုံးပေမဲ့ `python worker.py` ကို run ပြီး အလိုအလျောက် restart လုပ်ကာ health check မပါတဲ့ `worker` service တစ်ခု ထည့်ပါ။
2. Version `1.5.0` ကနေ `1.4.0` ကို rollback လုပ်ဖို့ command တွေ ရေးပါ။
3. Database backup တွေကို server **အပြင်ကို** ဘာကြောင့် copy ကူးရလဲ?

## အဖြေများ

::: details အဖြေ ၁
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
Image တူ၊ command မတူ — codebase တစ်ခုတည်းကနေ background job တွေ run တဲ့ အသုံးများတဲ့ နည်းလမ်းပါ။
:::

::: details အဖြေ ၂
```bash
sed -i 's/^APP_VERSION=.*/APP_VERSION=1.4.0/' .env
docker compose -f compose.prod.yaml pull api
docker compose -f compose.prod.yaml up -d api
```
(1.5.0 က 1.4.0 မကိုင်တွယ်နိုင်တဲ့ database migration တစ်ခု run ခဲ့ရင် migration ကို အရင် rollback လုပ်ပါ — migration တွေကို နောက်ပြန် ကိုက်ညီအောင် ထားရတဲ့ နောက်ထပ် အကြောင်းရင်းပါ။)
:::

::: details အဖြေ ၃
Server ရဲ့ disk ပျက်ရင်၊ provider မှာ ပြတ်တောက်မှု ဖြစ်ရင်၊ server ကို hack ခံရရင် ဒါမှမဟုတ် တစ်ယောက်ယောက်က folder မှားကို ဖျက်ရင် စက်တစ်လုံးတည်းပေါ်မှာ သိမ်းထားတဲ့ backup တွေက ကျန်တာ အားလုံးနဲ့အတူ ပျောက်သွားပါတယ်။ တခြားနေရာက copy တွေ (provider ဒါမှမဟုတ် region တခြား ဖြစ်ရင် အကောင်းဆုံး) က ကျန်ပါတယ်။
:::
