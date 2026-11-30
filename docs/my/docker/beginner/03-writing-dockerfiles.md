# Dockerfile ရေးခြင်း

**Dockerfile** ဆိုတာ ကိုယ်ပိုင် image ဆောက်ဖို့ ချက်နည်းပါ။ Python web app သေးသေးလေး တစ်ခုကို container ထဲ ထည့်ကြည့်ကြရအောင်။

## App

Install လုပ်စရာ ဘာမှ မလိုအောင် Python standard library ကိုပဲ သုံးတဲ့ API သေးသေးလေး:

<!-- check: file=app.py -->
```python
# app.py
import json
import os
import platform
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "8080"))
GREETING = os.environ.get("GREETING", "Mingalaba")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self.reply(200, {"status": "ok"})
        elif self.path == "/":
            self.reply(200, {"message": GREETING, "python": platform.python_version()})
        else:
            self.reply(404, {"error": "not found"})

    def reply(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print(f"listening on 0.0.0.0:{PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
```

::: warning 127.0.0.1 မဟုတ်ဘဲ 0.0.0.0 ကို နားထောင်ပါ
Container ထဲမှာ `127.0.0.1` ဆိုတာ "ဒီ container ထဲကနေပဲ" လို့ ဆိုလိုပါတယ်။ Publish လုပ်ထားတဲ့ port ကနေ connection တွေကို လက်ခံဖို့ server က `0.0.0.0` (interface အားလုံး) ကို နားထောင်ရပါမယ်။
:::

## Dockerfile

`app.py` ဘေးမှာ `Dockerfile` (extension မပါ) လို့ အတိအကျ နာမည်ပေးထားတဲ့ file တစ်ခု ဆောက်ပါ:

<!-- check: file=Dockerfile, smoke=/health -->
```dockerfile
# 1. Start from an official base image with Python installed
FROM python:3.13-slim

# 2. Don't write .pyc files; print logs immediately instead of buffering them
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 3. All following commands run in this folder inside the image
WORKDIR /app

# 4. Copy the code from your computer into the image
COPY app.py .

# 5. Run as a normal user, not root (safer)
RUN useradd --create-home appuser
USER appuser

# 6. Document which port the app uses
EXPOSE 8080

# 7. The command that runs when a container starts
CMD ["python", "app.py"]
```

## Build နဲ့ run

```bash
docker build -t hello-api:1.0 .        # -t = name:tag, "." = build context (this folder)
docker run --rm -p 8080:8080 hello-api:1.0
```

```bash
curl localhost:8080/
# {"message": "Mingalaba", "python": "3.13.x"}

docker run --rm -p 8080:8080 -e GREETING="Hello" hello-api:1.0    # override config
```

## Instruction ကိုးကားချက်

| Instruction | ရည်ရွယ်ချက် |
|---|---|
| `FROM image:tag` | အပေါ်မှာ ဆောက်မယ့် base image (အမြဲ ပထမဆုံး) |
| `WORKDIR /path` | Working directory ကို သတ်မှတ် (ပြီးတော့ ဆောက်) |
| `COPY src dest` | Build context ကနေ image ထဲ file တွေ copy ကူး |
| `RUN command` | **Build ချိန်မှာ** command run (package install၊ user ဆောက်...) |
| `ENV KEY=value` | Environment variable သတ်မှတ် (build ချိန်နဲ့ run ချိန်) |
| `ARG NAME=default` | **Build ချိန်မှာပဲ** ရတဲ့ variable (`--build-arg`) |
| `EXPOSE 8080` | Port ကို မှတ်တမ်းတင် (publish မလုပ်ဘူး — `-p` က လုပ်တယ်) |
| `USER name` | နောက်က command တွေနဲ့ container ကို ဒီ user အနေနဲ့ run |
| `CMD [...]` | Container စတဲ့အခါ default command |
| `ENTRYPOINT [...]` | ပုံသေ executable၊ ပြီးရင် `CMD` က default argument တွေ ပေးတယ် |
| `HEALTHCHECK ...` | Container ကျန်းမာလား စစ်ဖို့ Docker run တဲ့ command |

::: tip CMD အတွက် JSON ("exec") ပုံစံကို သုံးပါ
`CMD ["python", "app.py"]` က Python ကို process 1 အဖြစ် တိုက်ရိုက် run တာမို့ `docker stop` ရဲ့ ပိတ်ဖို့ signal ကို လက်ခံရပါတယ်။ Shell ပုံစံ `CMD python app.py` က `/bin/sh` နဲ့ အုပ်ထားတာမို့ အဲဒီ signal ကို မျိုချပြီး ရပ်တာကို နှေးစေနိုင်ပါတယ်။
:::

## Layer နဲ့ build cache

Instruction တိုင်းက **layer** တစ်ခု ဆောက်ပါတယ်။ Docker က layer တွေကို cache လုပ်ပါတယ်: instruction တစ်ခုနဲ့ သူ့ရှေ့က အားလုံး မပြောင်းရင် cache လုပ်ထားတဲ့ layer ကို ပြန်သုံးပြီး build က ချက်ချင်းနီးပါး ဖြစ်ပါတယ်။

တကယ့် app မှာ dependency တွေ ရှိပါတယ်။ **အစဉ်က အရေးကြီးပါတယ်** — dependency list ကို အရင် copy ကူးပြီး install လုပ်၊ *ပြီးမှ* code ကို copy ကူးပါ:

```dockerfile
FROM python:3.13-slim
WORKDIR /app

COPY requirements.txt .                                # changes rarely
RUN pip install --no-cache-dir -r requirements.txt     # cached until requirements.txt changes

COPY . .                                               # changes often — only this layer rebuilds

CMD ["python", "app.py"]
```

```
❌ COPY . .  then  RUN pip install   → every code change reinstalls all packages (slow)
✅ COPY requirements.txt, RUN pip install, then COPY . .  → code changes rebuild in seconds
```

## .dockerignore

**Build context** (`docker build .` ထဲက `.`) ကို Docker ဆီ ပို့ပါတယ်။ `.dockerignore` file က အမှိုက်တွေနဲ့ secret တွေကို ဝင်မလာအောင် တားပါတယ် — build ပိုမြန်၊ image ပိုသေး၊ `.env` မပေါက်ကြား:

<!-- check: file=.dockerignore -->
```text
.git
.venv
__pycache__/
*.pyc
.env
node_modules/
.DS_Store
Dockerfile
```

## Image တွေကို စစ်ဆေးခြင်း

```bash
docker images hello-api                   # size
docker history hello-api:1.0              # layers and their sizes
docker run --rm -it hello-api:1.0 bash    # look around inside
```

## လေ့ကျင့်ခန်းများ

1. အပေါ်က image ကို build လုပ်ပြီး host port 9090 မှာ run ပါ။ ဘယ် URL ကို ဖွင့်ရမလဲ?
2. `/health` ကို စက္ကန့် ၃၀ တိုင်း ခေါ်တဲ့ `HEALTHCHECK` instruction တစ်ခု ထည့်ပါ။ (အရိပ်အမြွက်: slim image မှာ Python ပါပေမဲ့ `curl` မပါပါ။)
3. `app.py` ကို ပြောင်းပြီး ပြန် build လုပ်ကာ ဘယ်အဆင့်တွေက `CACHED` လို့ ပြလဲ ကြည့်ပါ။ ပြီးရင် `ENV` စာကြောင်းကိုပဲ ပြောင်းပြီး ပြန် build လုပ်ပါ — ဘာကွာလဲ?
4. Dependency တွေ မ install ခင် `COPY . .` ထည့်တာ ဘာကြောင့် မကောင်းလဲ?

## အဖြေများ

::: details အဖြေ ၁
```bash
docker build -t hello-api:1.0 .
docker run --rm -p 9090:8080 hello-api:1.0
curl localhost:9090/health
```
App က container **ထဲမှာ 8080** ကို နားထောင်နေဆဲပါ၊ `-p 9090:8080` က host port 9090 ကို အဲဒီဆီ ချိတ်ပေးပါတယ်။
:::

::: details အဖြေ ၂
```dockerfile
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/health', timeout=2)" || exit 1
```
ပြီးရင် `docker ps` က STATUS column မှာ `(healthy)` ဒါမှမဟုတ် `(unhealthy)` ကို ပြပါတယ်။ Compose နဲ့ orchestrator တွေက traffic မပို့ခင် "healthy" ဖြစ်အောင် စောင့်နိုင်ပါတယ်။
:::

::: details အဖြေ ၃
`app.py` ကို ပြောင်းရင် `COPY app.py .` layer နဲ့ သူ့နောက်က အားလုံးကိုပဲ ပျက်စေပါတယ်၊ `FROM`, `ENV` နဲ့ `WORKDIR` က `CACHED` လို့ ပြပါတယ်။ `ENV` စာကြောင်းကို ပြောင်းရင် အဲဒီ layer နဲ့ သူ့နောက်က layer **အားလုံး** ပျက်တာမို့ `WORKDIR`, `COPY`, `RUN useradd` စတာတွေလည်း ပြန် build ပါတယ်။ ပြောင်းခဲတဲ့ အရာတွေကို အပေါ်နား ထားပါ။
:::

::: details အဖြေ ၄
ဘယ် file မဆို (README တောင်) ပြောင်းရင် `COPY . .` layer ပျက်တာမို့ နောက်က layer တိုင်း — နှေးတဲ့ dependency install အပါအဝင် — ပြန် run ပါတယ်။ Dependency file ကို အရင် copy ကူးတာက dependency ကိုယ်တိုင် မပြောင်းမချင်း install လုပ်ထားတဲ့ package တွေကို Docker ပြန်သုံးခွင့် ပေးပါတယ်။
:::
