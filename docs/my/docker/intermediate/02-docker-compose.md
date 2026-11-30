# Docker Compose

တကယ့် app တွေမှာ အပိုင်း အများကြီး ရှိပါတယ်: API၊ database၊ cache နဲ့ background worker ရှိနိုင်ပါတယ်။ **Docker Compose** က အားလုံးကို `compose.yaml` file တစ်ခုတည်းမှာ ဖော်ပြပြီး အတူတူ run ပေးပါတယ်။

## ပထမဆုံး compose file

PostgreSQL ပါတဲ့ API တစ်ခု:

<!-- check: compose -->
```yaml
# compose.yaml
services:
  api:
    build: .                                  # build the image from ./Dockerfile
    ports:
      - "8080:8080"
    environment:
      DATABASE_URL: postgres://shop:secret@db:5432/shop
    depends_on:
      db:
        condition: service_healthy            # wait until the database is ready

  db:
    image: postgres:16
    environment:
      POSTGRES_USER: shop
      POSTGRES_PASSWORD: secret
      POSTGRES_DB: shop
    volumes:
      - pgdata:/var/lib/postgresql/data      # keep data between restarts
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U shop -d shop"]
      interval: 5s
      timeout: 3s
      retries: 10

volumes:
  pgdata:
```

Compose က ကိုယ့်အစား အလိုအလျောက် လုပ်ပေးတာတွေ:

- Private **network** တစ်ခု ဆောက်ပါတယ်၊ service တွေက တစ်ခုနဲ့တစ်ခု **service နာမည်** (`db`) နဲ့ ရောက်ပါတယ်။
- Named **volume** `pgdata` ကို ဆောက်ပါတယ်။
- `api` image ကို build လုပ်ပြီး container တွေကို မှန်ကန်တဲ့ အစဉ်နဲ့ စပါတယ်။

## နေ့စဉ် command များ

```bash
docker compose up -d            # build (if needed) and start everything in the background
docker compose ps               # status of each service
docker compose logs -f api      # follow one service's logs
docker compose exec db psql -U shop     # run a command inside a running service
docker compose up -d --build    # rebuild images after code changes
docker compose restart api
docker compose stop             # stop, keep containers
docker compose down             # stop and remove containers + network (volumes are kept)
docker compose down -v          # ...and delete volumes too ⚠️ (database data!)
```

## Development setup

Development လုပ်နေတုန်း code ပြောင်းလဲမှုတွေကို **ပြန် build မလုပ်ဘဲ** သက်ရောက်စေချင်ပါတယ်။ Source code ကို mount လုပ်ပြီး auto-reload ပါတဲ့ dev server ကို run ပါ:

<!-- check: compose -->
```yaml
# compose.yaml
services:
  api:
    build: .
    command: fastapi dev app.py --host 0.0.0.0 --port 8000
    ports:
      - "8000:8000"
    volumes:
      - ./:/app                     # your code, live inside the container
    environment:
      DATABASE_URL: postgres://shop:secret@db:5432/shop
    depends_on:
      db:
        condition: service_healthy

  db:
    image: postgres:16
    environment:
      POSTGRES_USER: shop
      POSTGRES_PASSWORD: secret
      POSTGRES_DB: shop
    ports:
      - "127.0.0.1:5432:5432"       # reachable from your laptop's tools, not the network
    volumes:
      - pgdata:/var/lib/postgresql/data
      - ./db/init.sql:/docker-entrypoint-initdb.d/init.sql:ro   # runs on first start
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U shop -d shop"]
      interval: 5s
      retries: 10

  redis:
    image: redis:7-alpine

  adminer:                          # a web UI for the database: http://localhost:8081
    image: adminer
    ports:
      - "8081:8080"

volumes:
  pgdata:
```

အဖွဲ့ဝင်အသစ်က repository ကို clone လုပ်ပြီး `docker compose up` ကို run လိုက်ရုံနဲ့ stack တစ်ခုလုံး — API၊ နမူနာ data ပါတဲ့ PostgreSQL၊ Redis နဲ့ database UI — ကို ဘာမှ install မလုပ်ဘဲ မိနစ်ပိုင်းအတွင်း run နေပါပြီ။

::: tip ကနဦး SQL
Official Postgres image က volume ကို **ပထမဆုံးအကြိမ်** ဆောက်တဲ့အခါ `/docker-entrypoint-initdb.d/` ထဲက `.sql` file တိုင်းကို run ပါတယ်။ Data နဲ့ စဖို့ [shop.sql](/sql/shop.sql) နမူနာ database ကို အဲဒီမှာ mount လုပ်ပါ။
:::

## အဓိက compose option များ

| Option | ရည်ရွယ်ချက် |
|---|---|
| `image:` / `build:` | ရှိပြီးသား image ကို သုံး ဒါမှမဟုတ် Dockerfile ကနေ build |
| `ports:` | Port တွေကို publish `"host:container"` |
| `environment:` / `env_file:` | Environment variable များ (inline ဒါမှမဟုတ် file ကနေ) |
| `volumes:` | Named volume ဒါမှမဟုတ် bind mount များ |
| `depends_on:` | စတင်တဲ့ အစဉ် (health check ကို စောင့်ဖို့ `condition: service_healthy` နဲ့) |
| `restart:` | `unless-stopped` / `always` — crash နဲ့ reboot ပြီးနောက် ပြန်စ |
| `command:` | Image ရဲ့ default command ကို override |
| `healthcheck:` | Service အဆင်သင့်ဖြစ်ပြီလား ဘယ်လို သိမလဲ |
| `profiles:` | Optional service များ၊ `--profile` နဲ့မှ စ |

## Compose file အများကြီး

Base file တစ်ခု ထားပြီး environment အလိုက် အပိုင်းတွေကို override လုပ်ပါ:

```bash
docker compose -f compose.yaml -f compose.prod.yaml up -d
```

နောက်က file တွေထဲက value တွေက ရှေ့က file တွေကို override လုပ်ပါတယ်။ အသုံးများတဲ့ pattern: development အတွက် `compose.yaml` (bind mount, debug tool) နဲ့ အဲဒါတွေ မပါတဲ့ production file။

## Service ကို scale လုပ်ခြင်း

```bash
docker compose up -d --scale worker=3
```

`worker` service ရဲ့ copy သုံးခု (ဥပမာ background job processor တွေ) ကို run ပါတယ်။ Publish လုပ်ထားတဲ့ ပုံသေ port ရှိတဲ့ service တွေကို ဒီနည်းနဲ့ scale လုပ်လို့ မရပါဘူး — အဲဒီအစား ရှေ့မှာ load balancer တစ်ခု ထားပါ။

## လေ့ကျင့်ခန်းများ

1. Redis နဲ့ [Dockerfile ရေးခြင်း](../beginner/03-writing-dockerfiles) က `hello-api` image ကို API ကို host port 8080 မှာ ထားပြီး run တဲ့ `compose.yaml` ရေးပါ။
2. Python သုံးပြီး `/health` ကို ခေါ်တဲ့ health check ကို API service ထဲ ထည့်ပြီး ဒုတိယ service ကို healthy ဖြစ်တဲ့အထိ စောင့်ခိုင်းပါ။
3. `docker compose down` နဲ့ `docker compose down -v` ဘာကွာလဲ? ဒုတိယ တစ်ခုက ဘယ်အချိန်မှာ ဒုက္ခပေးနိုင်လဲ?

## အဖြေများ

::: details အဖြေ ၁
<!-- check: compose -->
```yaml
services:
  api:
    build: .
    image: hello-api:1.0
    ports:
      - "8080:8080"
    environment:
      GREETING: Hello from Compose
  cache:
    image: redis:7-alpine
```
:::

::: details အဖြေ ၂
<!-- check: compose -->
```yaml
services:
  api:
    build: .
    ports:
      - "8080:8080"
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8080/health', timeout=2)"]
      interval: 10s
      timeout: 3s
      retries: 5
      start_period: 5s

  smoke-test:
    image: curlimages/curl:8.10.1
    command: ["curl", "-fsS", "http://api:8080/"]
    depends_on:
      api:
        condition: service_healthy
```
`smoke-test` က `api` က healthy လို့ report လုပ်မှသာ စပြီး service နာမည် `api` နဲ့ ရောက်ပါတယ်။
:::

::: details အဖြေ ၃
`down` က container တွေနဲ့ network ကို ဖယ်ပေမဲ့ **named volume တွေကို ထားပါတယ်**၊ ဒါကြောင့် database data က ကျန်ပါတယ်။ `down -v` က volume တွေကိုပါ ဖျက်ပါတယ် — development မှာ သန့်ရှင်းတဲ့ reset အတွက် ကောင်းပေမဲ့ data အစစ်ရှိတဲ့ server ပေါ်မှာ run ရင် ဘေးဒုက္ခပါပဲ။
:::
