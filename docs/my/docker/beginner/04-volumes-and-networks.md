# Volume နဲ့ Network များ

Container တွေက **လွှင့်ပစ်လို့ရ** ပါတယ်: တစ်ခုကို ဖျက်လိုက်ရင် အထဲမှာ ရေးထားတဲ့ file တိုင်း ပျောက်သွားပါတယ်။ Default အနေနဲ့ container တွေက တစ်ခုနဲ့တစ်ခု နာမည်နဲ့ ရှာလို့လည်း မရပါဘူး။ **Volume** တွေက ပထမ ပြဿနာကို ဖြေရှင်းပြီး **network** တွေက ဒုတိယကို ဖြေရှင်းပါတယ်။

## Container storage ရဲ့ ပြဿနာ

```bash
docker run -d --name db -e POSTGRES_PASSWORD=secret postgres:16
# ... create tables, insert data ...
docker rm -f db          # 💥 the data is gone with the container
```

Container တစ်ခုချင်းမှာ ဖတ်ရုံသာ image ရဲ့ အပေါ်မှာ ပါးလွှာတဲ့ **ရေးလို့ရတဲ့ layer** ရှိပါတယ်။ Container နဲ့အတူ ရှင်ပြီး container နဲ့အတူ ပျောက်ပါတယ်။

## Named volume များ

**Volume** ဆိုတာ ဘယ် container နဲ့မှ မမှီခိုဘဲ ရှိနေတဲ့ Docker စီမံတဲ့ storage ပါ:

```bash
docker volume create pgdata

docker run -d --name db \
  -e POSTGRES_PASSWORD=secret \
  -v pgdata:/var/lib/postgresql/data \
  postgres:16
```

`-v pgdata:/var/lib/postgresql/data` က volume `pgdata` ကို Postgres က data သိမ်းတဲ့ folder မှာ mount လုပ်ပါတယ်။ အခု:

```bash
docker rm -f db                                   # delete the container
docker run -d --name db -e POSTGRES_PASSWORD=secret \
  -v pgdata:/var/lib/postgresql/data postgres:16  # new container, same volume → data is still there ✅
```

```bash
docker volume ls
docker volume inspect pgdata
docker volume rm pgdata       # only when you really want to delete the data!
```

**Database တွေနဲ့ app က ထိန်းထားရမယ့် data အားလုံး** အတွက် named volume ကို သုံးပါ။

## Bind mount: ကိုယ့်ကွန်ပျူတာက folder ကို မျှသုံးခြင်း

**Bind mount** က host ပေါ်က folder တစ်ခုကို container ထဲ ချိတ်ပေးပါတယ် — ပြန် build မလုပ်ဘဲ code ပြောင်းလဲမှုတွေ ချက်ချင်း ပေါ်စေချင်တဲ့ **development** အတွက် အကောင်းဆုံးပါ:

```bash
docker run --rm -it -p 8000:8000 \
  -v "$(pwd)":/app -w /app \
  python:3.13-slim \
  python -m http.server 8000
```

ကိုယ့်ကွန်ပျူတာပေါ်က file ကို ပြင်ရင် → container က ချက်ချင်း မြင်ပါတယ်။

| | Named volume | Bind mount |
|---|---|---|
| ရေးပုံ | `-v name:/path` | `-v /host/path:/path` (absolute path ဒါမှမဟုတ် `$(pwd)`) |
| စီမံသူ | Docker | ကိုယ် |
| အသင့်တော်ဆုံး | Production မှာ database data၊ upload များ | Development အတွင်း source code၊ config file များ |

Mount ကို ဖတ်ရုံသာ ဖြစ်အောင် `:ro` ထည့်ပါ: `-v ./nginx.conf:/etc/nginx/nginx.conf:ro`။

::: warning Volume တွေကို backup လုပ်ပါ
Volume က `docker rm` ကို ခံနိုင်ပေမဲ့ disk ပျက်တာ ဒါမှမဟုတ် `docker volume rm` ကို မခံနိုင်ပါဘူး။ Database တွေကို သူတို့ကိုယ်ပိုင် tool (`pg_dump`) နဲ့ backup လုပ်ပါ — [Compose နဲ့ Deploy လုပ်ခြင်း](../advanced/02-deploying-with-compose) ကို ကြည့်ပါ။
:::

## Network များ: container တွေကို ဆက်သွယ်ခွင့်ပေးခြင်း

**ကိုယ်တိုင်သတ်မှတ်ထားတဲ့ network** တစ်ခုတည်းပေါ်က container တွေက တစ်ခုနဲ့တစ်ခု **နာမည်နဲ့** ရောက်နိုင်ပါတယ် — Docker က သူတို့အတွက် DNS server သေးသေးလေး တစ်ခု run ပေးပါတယ်:

```bash
docker network create shopnet

docker run -d --name db --network shopnet \
  -e POSTGRES_PASSWORD=secret postgres:16

docker run -d --name api --network shopnet -p 8000:8000 \
  -e DATABASE_URL=postgres://postgres:secret@db:5432/postgres \
  my-api:1.0
```

API က host နာမည် **`db`** — container ရဲ့ နာမည် — ကို ချိတ်ပါတယ်။ Database မှာ `-p` **မပါ** တာ သတိပြုပါ: `api` container ကနေ network ကနေတဆင့် ရောက်နိုင်ပေမဲ့ internet ကနေ မရောက်နိုင်ပါဘူး။ ပြင်ပကမ္ဘာ လိုအပ်တဲ့ port တွေကိုပဲ publish လုပ်ပါ။

```
                        shopnet (private network)
  internet ──▶ :8000 ─┐  ┌───────────┐        ┌────────────┐
                      └─▶│    api    │──db───▶│     db     │  (no published port)
                         └───────────┘  :5432 └────────────┘
```

```bash
docker network ls
docker network inspect shopnet
docker run --rm --network shopnet alpine ping -c 2 db   # name resolution works
```

::: info Default bridge network
`--network` မပါဘဲ စတဲ့ container တွေက default `bridge` network ထဲ ဝင်ပါတယ်၊ အဲဒီမှာ နာမည်နဲ့ ရှာတာ အလုပ် **မလုပ်ပါဘူး**။ ကိုယ်ပိုင် network ကို အမြဲ ဆောက်ပါ — ဒါမှမဟုတ် Docker Compose ကို ကိုယ့်အစား လုပ်ခိုင်းပါ (နောက်အဆင့်)။
:::

### Container ထဲက localhost

Container ထဲမှာ `localhost` ဆိုတာ ကိုယ့်ကွန်ပျူတာ မဟုတ်ဘဲ **container ကိုယ်တိုင်** ပါ။ Container ကနေ ကိုယ့်ကွန်ပျူတာပေါ်က service ကို ရောက်ဖို့ `host.docker.internal` ကို သုံးပါ (Docker Desktop၊ Linux မှာ `--add-host=host.docker.internal:host-gateway` ထည့်ပါ)။

## ဒါတွေကို လက်နဲ့ run ရတာ ပင်ပန်းပါတယ်

Container နှစ်ခု၊ network၊ volume၊ environment variable၊ port mapping... ဒီ command တွေကို တစ်ခါတိုင်း ရိုက်ရတာ မှားလွယ်ပါတယ်။ **Docker Compose** က အားလုံးကို file တစ်ခုတည်းထဲမှာ ဖော်ပြပြီး `docker compose up` နဲ့ အားလုံးကို စပေးပါတယ် — ဒါက [နောက်အဆင့်](../intermediate/02-docker-compose) ပါ။

## လေ့ကျင့်ခန်းများ

1. Volume တစ်ခု ဆောက်ပြီး အဲဒါကို သုံးကာ (`-v name:/data`) `redis-server --appendonly yes` နဲ့ Redis ကို စပါ၊ key တစ်ခု set လုပ်၊ container ကို ဖျက်၊ volume တူနဲ့ အသစ်တစ်ခု စပြီး key ရှိနေဆဲလား စစ်ပါ။
2. PostgreSQL နဲ့ `postgres:16` client container ကို network တစ်ခုတည်းပေါ်မှာ စပြီး client ကနေ server ရဲ့ container နာမည်နဲ့ ချိတ်ပါ။
3. Production server ပေါ်မှာ database ရဲ့ port (`-p 5432:5432`) ကို ဘာကြောင့် publish မလုပ်သင့်လဲ?

## အဖြေများ

::: details အဖြေ ၁
```bash
docker volume create redisdata
docker run -d --name r1 -v redisdata:/data redis:7 redis-server --appendonly yes
docker exec r1 redis-cli set greeting mingalaba
docker rm -f r1

docker run -d --name r2 -v redisdata:/data redis:7 redis-server --appendonly yes
docker exec r2 redis-cli get greeting        # "mingalaba" ✅
docker rm -f r2
```
:::

::: details အဖြေ ၂
```bash
docker network create labnet
docker run -d --name pg --network labnet -e POSTGRES_PASSWORD=secret postgres:16
sleep 3   # give Postgres a moment to start
docker run --rm -it --network labnet -e PGPASSWORD=secret postgres:16 \
  psql -h pg -U postgres -c "select version();"
```
:::

::: details အဖြေ ၃
Database ကို internet တစ်ခုလုံးကို ဖွင့်ပေးသလို ဖြစ်ပါတယ်၊ အဲဒီမှာ bot တွေက ပွင့်နေတဲ့ database port တွေကို အမြဲ scan လုပ်ပြီး အားနည်းတဲ့ password တွေ စမ်းနေပါတယ်။ Database ကို app ကပဲ ရောက်ဖို့ လိုပြီး private Docker network ကနေ ရောက်နိုင်ပါတယ်။ ကိုယ်တိုင် ဝင်ဖို့ လိုရင် SSH tunnel ကို သုံးပါ။
:::
