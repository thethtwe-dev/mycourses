# Image အကောင်းဆုံး အလေ့အကျင့်များ

"အလုပ်လုပ်တဲ့" Dockerfile က အစပဲ ရှိပါသေးတယ်။ **ကောင်းတဲ့** Dockerfile က မြန်မြန် build ဖြစ်၊ image သေးသေး ထုတ်ပေး၊ လုံခြုံပြီး production မှာ ကောင်းကောင်း ပြုမူပါတယ်။

## ၁။ Base image ကို ပုံသေ ချိတ်ပါ

```dockerfile
FROM python                      # ❌ "latest" — changes under you without warning
FROM python:3.13                 # 👍 a major.minor version
FROM python:3.13.1-slim-bookworm # ✅ exact version and OS — fully reproducible
```

အမြင့်ဆုံး ပြန်ထုတ်နိုင်မှုအတွက် **digest** ကို ချိတ်ပါ: `FROM python:3.13-slim@sha256:…`။ Dependabot ဒါမှမဟုတ် Renovate လို tool တွေက base image အသစ် ထွက်တဲ့အခါ pull request တွေ ဖွင့်ပေးနိုင်ပါတယ်။

## ၂။ သေးငယ်တဲ့ base image တွေ သုံးပါ

Package နည်းလေ = download သေးလေ၊ security vulnerability နည်းလေ။

| Language | ကောင်းတဲ့ နောက်ဆုံး image |
|---|---|
| Go | `gcr.io/distroless/static` ဒါမှမဟုတ် `scratch` (multi-stage) |
| Python | `python:3.13-slim` |
| Node.js | `node:22-slim` ဒါမှမဟုတ် `node:22-alpine` |
| Static file များ | `nginx:alpine` ဒါမှမဟုတ် `caddy:alpine` |

## ၃။ Caching အတွက် layer တွေကို အစဉ်စီပါ

ပြောင်းခဲတဲ့ အရာတွေကို အရင်၊ source code ကို နောက်ဆုံး ထားပါ:

```dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt   # cached until requirements change
COPY . .                                              # code changes only rebuild from here
```

## ၄။ RUN တစ်ခုတည်းထဲမှာ ရှင်းလင်းပါ

`RUN` တစ်ခုချင်းက layer တစ်ခုပါ။ **နောက်** layer မှာ ဖျက်ထားတဲ့ file တွေက ရှေ့ layer မှာ နေရာ ယူနေဆဲပါ:

```dockerfile
# ❌ the apt cache stays in the first layer
RUN apt-get update && apt-get install -y curl
RUN rm -rf /var/lib/apt/lists/*

# ✅ one layer, cleaned before the layer is saved
RUN apt-get update \
 && apt-get install -y --no-install-recommends curl \
 && rm -rf /var/lib/apt/lists/*
```

`pip install --no-cache-dir` က pip အတွက် အတူတူ လုပ်ပေးပါတယ်။

## ၅။ Root အနေနဲ့ မ run ပါနဲ့

တိုက်ခိုက်သူက ကိုယ့် app ကို exploit လုပ်နိုင်ရင် container ထဲမှာ root အနေနဲ့ run နေတာက ထွက်ပြေးဖို့နဲ့ ပျက်စီးစေဖို့ အများကြီး ပိုလွယ်စေပါတယ်။

```dockerfile
RUN useradd --create-home --uid 10001 appuser
USER appuser
```

Distroless image တွေက `nonroot` user ပေးပါတယ်။ App ရေးမယ့် folder တွေကို အဲဒီ user ပိုင်ကြောင်း သေချာပါစေ:

```dockerfile
RUN mkdir /data && chown appuser:appuser /data
```

## ၆။ .dockerignore ကို သုံးပါ

`.git`, `.env`, `node_modules`၊ virtual environment၊ test data နဲ့ build output တွေကို build context ထဲ မဝင်ပါစေနဲ့ ([Dockerfile ရေးခြင်း](../beginner/03-writing-dockerfiles))။

## ၇။ Container တစ်ခုကို process တစ်ခု

API ကို container တစ်ခု၊ database ကို နောက်တစ်ခု၊ worker ကို တတိယ တစ်ခုမှာ run ပါ။ ဒါမှ တစ်ခုချင်းကို သီးခြား scale၊ restart နဲ့ update လုပ်နိုင်ပါတယ်။ အတူတူ run ဖို့ Compose ကို သုံးပါ။

## ၈။ ပိတ်ဖို့ signal တွေကို ကိုင်တွယ်ပါ

`docker stop` က `SIGTERM` ကို ပို့ပြီး စောင့် (default ၁၀ စက္ကန့်) ပြီးမှ process ကို kill လုပ်ပါတယ်။ `SIGTERM` ရတဲ့အခါ ကိုယ့် app က လုပ်ဆောင်နေဆဲ request တွေကို ပြီးအောင်လုပ်ပြီး သေသေသပ်သပ် ထွက်သင့်ပါတယ်:

- **Exec ပုံစံ** ကို သုံးပါ: `CMD ["python", "app.py"]` — ဒါမှ ကိုယ့် app က process 1 ဖြစ်ပြီး signal ကို လက်ခံရမှာပါ။
- Uvicorn/FastAPI နဲ့ Go ရဲ့ `http.Server.Shutdown` ([Go HTTP server သင်ခန်းစာ](/my/go/advanced/03-http-server) ကို ကြည့်ပါ) က graceful shutdown ကို ကိုင်တွယ်ပါတယ်။

## ၉။ Health check ထည့်ပါ

```dockerfile
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/health', timeout=2)" || exit 1
```

ဒါ fail ဖြစ်ရင် Docker က container ကို `unhealthy` လို့ မှတ်ပါတယ်၊ Compose ရဲ့ `depends_on: condition: service_healthy` နဲ့ orchestrator တွေက ဒါကို သုံးပါတယ်။

## ၁၀။ stdout နဲ့ stderr ကို log ထုတ်ပါ

Container ထဲမှာ log file တွေ မရေးပါနဲ့။ stdout/stderr ကို print ထုတ်ပါ — `docker logs` က စုဆောင်းပြီး ဘယ်ကိုမဆို ပို့လို့ရပါတယ်။ (Python က log တွေကို buffer ထဲ မထိန်းထားအောင် `PYTHONUNBUFFERED=1` ကို ထားပါ။)

## ၁၁။ Image တွေကို label တပ်ပါ

```dockerfile
LABEL org.opencontainers.image.source="https://github.com/thethtwe-dev/shortener" \
      org.opencontainers.image.version="1.0.0"
```

Image တွေကို `latest` တစ်ခုတည်း မဟုတ်ဘဲ **version နဲ့ Git commit** နဲ့ tag လုပ်ပါ: `shortener:1.0.0`, `shortener:sha-3c16517`။

## ၁၂။ Vulnerability တွေကို scan လုပ်ပါ

```bash
docker scout cves myapp:1.0            # Docker's built-in scanner
trivy image myapp:1.0                  # popular open-source scanner
```

CI မှာ scanner တစ်ခု run ပြီး base image ထဲက security fix တွေ ရအောင် ပုံမှန် ပြန် build လုပ်ပါ။

## Dockerfile ကို lint လုပ်ပါ

[hadolint](https://github.com/hadolint/hadolint) က ဒီပြဿနာ အများကြီးကို အလိုအလျောက် ဖမ်းပေးပါတယ်:

```bash
docker run --rm -i hadolint/hadolint < Dockerfile
```

## အရင်နဲ့ ပြီးနောက်

```dockerfile
# ❌ before
FROM python
COPY . .
RUN pip install -r requirements.txt
ENV SECRET_KEY=abc123
CMD python app.py
```

```dockerfile
# ✅ after
FROM python:3.13-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd --create-home --uid 10001 appuser && chown -R appuser /app
USER appuser
EXPOSE 8080
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/health', timeout=2)" || exit 1
CMD ["python", "app.py"]
```

## လေ့ကျင့်ခန်းများ

တစ်ခုချင်းထဲက ပြဿနာတွေကို ရှာပြီး ပြင်ပါ:

1.
```dockerfile
FROM node:latest
COPY . /app
RUN cd /app && npm install
CMD npm start
```

2.
```dockerfile
FROM ubuntu:24.04
RUN apt-get update
RUN apt-get install -y python3 python3-pip
RUN rm -rf /var/lib/apt/lists/*
```

3. ကိုယ့် image က 1.2 GB ရှိပါတယ်။ အရင်ဆုံး စစ်မယ့် အရာ သုံးခုကို စာရင်းပြုစုပါ။

## အဖြေများ

::: details အဖြေ ၁
- `node:latest` → ပုံသေ ချိတ်ပါ: `node:22-slim`
- `npm install` မတိုင်ခင် `COPY . /app` → `package.json` နဲ့ `package-lock.json` ကို အရင် copy ကူး၊ `npm ci` run၊ ပြီးမှ ကျန်တာကို copy ကူး
- `npm install` အစား `npm ci` (lockfile version အတိအကျ) ကို သုံးပါ
- Root အနေနဲ့ run တယ် → `USER node` (official image မှာ `node` user ပါတယ်)
- Shell ပုံစံ `CMD npm start` → exec ပုံစံ၊ node ကို တိုက်ရိုက် run တာ အကောင်းဆုံး: `CMD ["node", "server.js"]`
- `.dockerignore` မရှိဖွယ်ရှိ → laptop ပေါ်က `node_modules` က အထဲ copy ကူးခံရတယ်

```dockerfile
FROM node:22-slim
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --omit=dev
COPY . .
USER node
CMD ["node", "server.js"]
```
:::

::: details အဖြေ ၂
သီးခြား `RUN` မှာ ဖယ်လိုက်တဲ့ apt cache က ရှေ့ layer တွေမှာ ရှိနေဆဲဖြစ်ပြီး `--no-install-recommends` လည်း ပျောက်နေပါတယ်။ Layer တစ်ခုတည်းအဖြစ် ပေါင်းပါ — ဒါမှမဟုတ် ပိုကောင်းတာက Python ပါပြီးသား `python:3.13-slim` ကနေ စပါ:

```dockerfile
FROM ubuntu:24.04
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-pip \
 && rm -rf /var/lib/apt/lists/*
```
:::

::: details အဖြေ ၃
1. `docker history <image>` — ဘယ် layer က ကြီးလဲ?
2. Base image — slim/distroless အစား `python`/`node`/`golang` image အပြည့်၊ ဒါမှမဟုတ် နောက်ဆုံး image ထဲမှာ ကျန်နေခဲ့တဲ့ build toolchain (→ multi-stage build)။
3. Build context — `.dockerignore` ပျောက်နေလို့ `.git`, `node_modules`၊ dataset ဒါမှမဟုတ် virtual environment တွေ image ထဲ copy ကူးခံရတာ။
:::
