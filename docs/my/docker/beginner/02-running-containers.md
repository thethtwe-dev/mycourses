# Container များ Run ခြင်း

## ပထမဆုံး တကယ့် container များ

```bash
docker run --rm python:3.13-slim python -c "print('Hello from a container!')"
```

`docker run IMAGE COMMAND` က image ကနေ container တစ်ခု ဆောက်ပြီး command ကို run ပါတယ်။ `--rm` က container ထွက်သွားတဲ့အခါ ဖျက်ပေးပါတယ်။

Container ထဲမှာ interactive shell:

```bash
docker run --rm -it python:3.13-slim bash
root@3f9c2a1b:/# python --version
Python 3.13.x
root@3f9c2a1b:/# exit
```

`-i` က input ကို ဖွင့်ထားပြီး `-t` က terminal ပေးပါတယ်။ အထဲမှာ ပြောင်းသမျှ container ကို ဖယ်တဲ့အခါ ပျောက်သွားပါတယ်။

## အမြဲ run နေတဲ့ service များ

```bash
docker run -d --name web -p 8080:80 nginx:1.27
```

| Flag | အဓိပ္ပာယ် |
|---|---|
| `-d` | **Detached**: background မှာ run |
| `--name web` | ကျပန်း ID မလိုအောင် နာမည်တစ်ခု |
| `-p 8080:80` | Port ကို publish: **host port 8080 → container port 80** |

`http://localhost:8080` ကို ဖွင့်ပါ — container ထဲမှာ run နေတဲ့ Nginx ပါ။

```
 your browser ──▶ localhost:8080 ──(port mapping)──▶ container port 80 ──▶ nginx
```

::: tip Port: host အရင်၊ container နောက်
`-p HOST:CONTAINER`။ Container က ကိုယ်ပိုင် port တွေကို နားထောင်ပါတယ်၊ publish မလုပ်ရင် အပြင်ကနေ ဘာမှ ရောက်လို့ မရပါဘူး။
:::

## Container တွေကို စီမံခြင်း

```bash
docker ps                    # running containers
docker ps -a                 # all, including stopped
docker logs web              # what the container printed
docker logs -f web           # follow the logs live (Ctrl+C to stop following)
docker exec -it web sh       # open a shell INSIDE the running container
docker stop web              # stop (sends SIGTERM, then SIGKILL after 10 s)
docker start web             # start it again
docker restart web
docker rm web                # delete a stopped container (-f to force a running one)
docker stats                 # live CPU / memory usage
docker inspect web           # all details as JSON (IP address, mounts, env...)
```

## Environment variable များ

Configuration တွေကို environment variable တွေကနေ ထည့်ပါတယ်:

```bash
docker run -d --name db \
  -e POSTGRES_PASSWORD=secret \
  -e POSTGRES_DB=shop \
  -p 5432:5432 \
  postgres:16
```

အခု PostgreSQL server အစစ်တစ်ခု ရပါပြီ — install မလိုဘဲ `docker rm -f db` က လုံးဝ ဖယ်ရှားပေးပါတယ်။ Container ကိုယ်တိုင်ကနေ ချိတ်ပါ:

```bash
docker exec -it db psql -U postgres -d shop
```

([PostgreSQL သင်ခန်းစာ](/my/sql/advanced/03-postgresql) က Postgres run ဖို့ အကြံပြုတာ ဒီနည်းပါ။)

## Image များ

```bash
docker pull redis:7          # download an image
docker images                # list local images
docker rmi redis:7           # delete an image
docker image prune           # delete unused ("dangling") images
docker system df             # how much disk Docker uses
docker system prune          # clean up stopped containers, unused networks, dangling images
```

### Image နာမည်နဲ့ tag များ

```
ghcr.io/thethtwe-dev/shortener:1.2.0
└──┬──┘ └─────┬─────┘ └───┬───┘ └─┬─┘
registry   namespace     name     tag
```

- Registry မပါ → Docker Hub။ Namespace မပါ → official image (`library/python`)။
- Tag မပါ → `latest`။ **`latest` က "အသစ်ဆုံး" လို့ မဆိုလိုပါဘူး** — default tag နာမည် သက်သက်ပါ။ အရေးကြီးတဲ့ ဘယ်အရာအတွက်မဆို version ကို ပုံသေ ချိတ်ပါ: `python:3.13-slim`, `postgres:16.4`။
- ပုံစံကွဲများ: `-slim` (ပိုသေးတဲ့ Debian)၊ `-alpine` (အရမ်းသေး၊ musl libc သုံး — Python package တွေနဲ့ တခါတလေ ပြဿနာ ဖြစ်)။

## Container ရဲ့ သက်တမ်းစက်ဝန်း

```
           docker create          docker start
 image ─────────────────▶ created ──────────────▶ running ──┐
                                        ▲                    │ exits / docker stop
                                        │ docker start       ▼
                                        └────────────── stopped (exited) ──▶ docker rm ──▶ gone
```

`docker run` = `create` + `start` တစ်ဆင့်တည်း။

Restart policy တွေက crash ဒါမှမဟုတ် reboot ပြီးနောက် service တွေကို ဆက် run နေအောင် ထိန်းပါတယ်:

```bash
docker run -d --restart unless-stopped --name web nginx:1.27
```

## Debugging စစ်ဆေးစာရင်း

Container အလုပ်မလုပ်တဲ့အခါ:

1. `docker ps -a` — run နေလား၊ ထွက်သွားပြီလား? Exit code ကို ကြည့်ပါ။
2. `docker logs <name>` — error က ဒီမှာ အမြဲနီးပါး ရှိပါတယ်။
3. `docker exec -it <name> sh` — အထဲမှာ လျှောက်ကြည့်ပါ: file တွေ မျှော်လင့်တဲ့နေရာမှာ ရှိလား? Config မှန်လား?
4. `docker inspect <name>` — port၊ environment variable နဲ့ mount တွေကို စစ်ပါ။
5. App က `0.0.0.0` ကို နားထောင်နေလား? Container **ထဲမှာ** `127.0.0.1` ကိုပဲ နားထောင်တဲ့ app ကို publish လုပ်ထားတဲ့ port ကနေ ရောက်လို့ မရပါဘူး။

## လေ့ကျင့်ခန်းများ

1. Redis ကို `cache` နာမည်နဲ့ background မှာ run ပြီး port 6379 ကို publish လုပ်ကာ `docker exec` နဲ့ အထဲမှာ `redis-cli ping` ကို run ပါ။
2. Python version ကို print ထုတ်ပြီး အလိုအလျောက် ဖယ်ရှားခံရတဲ့ `python:3.13-slim` container တစ်ခု စပါ။
3. `nginx:1.27` ကို host port 9000 မှာ run ပြီး `curl` နဲ့ စစ်ကာ သူ့ log တွေကို ကြည့်ပြီး ရပ်ပြီး ဖယ်ပါ။
4. `docker run -d` ပြီးတာနဲ့ container က ချက်ချင်း ထွက်သွားပါတယ်။ ဘယ် command နှစ်ခုကို အရင် run မလဲ?

## အဖြေများ

::: details အဖြေ ၁
```bash
docker run -d --name cache -p 6379:6379 redis:7
docker exec cache redis-cli ping          # PONG
```
:::

::: details အဖြေ ၂
```bash
docker run --rm python:3.13-slim python --version
```
:::

::: details အဖြေ ၃
```bash
docker run -d --name web9000 -p 9000:80 nginx:1.27
curl -I http://localhost:9000             # HTTP/1.1 200 OK, Server: nginx/...
docker logs web9000                       # shows the request you just made
docker rm -f web9000                      # stop and remove in one step
```
:::

::: details အဖြေ ၄
`docker ps -a` (exit code ကို ကြည့်) နဲ့ `docker logs <name>` (error message ကို ကြည့်)။ အဖြစ်အများဆုံး အကြောင်းရင်းများ: app က စတင်ချိန်မှာ crash ဖြစ်တယ် (environment variable ပျောက်၊ command မှား)၊ ဒါမှမဟုတ် command ပြီးသွားတယ် — container တွေက သူတို့ အဓိက process ပြီးတဲ့အခါ ရပ်ပါတယ်။
:::
