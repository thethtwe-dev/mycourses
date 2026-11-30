# Configuration နဲ့ Secret များ

Image တစ်ခုတည်းက development၊ test နဲ့ production မှာ run ရပါမယ်။ သူတို့ကြား ပြောင်းတာတွေ — database address၊ API key၊ debug flag — က **configuration** ဖြစ်ပြီး image ရဲ့ **အပြင်ဘက်** ကနေ လာသင့်ပါတယ်။

## Twelve-Factor App

လွှမ်းမိုးမှုရှိတဲ့ [Twelve-Factor App](https://12factor.net) လမ်းညွှန်ချက်တွေက ဒီလို ပြောပါတယ်:

> Config ကို **environment** ထဲမှာ သိမ်းပါ။

- ✅ Image တစ်ခု၊ environment အများကြီး — environment variable တွေနဲ့ configure လုပ်။
- ❌ `config.production.py` ဒါမှမဟုတ် password တွေကို image ထဲ ထည့်ပြီး မဖုတ်ပါနဲ့။
- ❌ "ကျွန်တော် ဘယ် server ပေါ်မှာ ရှိလဲ" ပေါ်မူတည်ပြီး အပြုအမူကို မဆုံးဖြတ်ပါနဲ့။

သင့်တော်တဲ့ default တွေနဲ့ စောစော error ပြတာနဲ့အတူ app ထဲမှာ configuration ဖတ်ခြင်း:

::: code-group
```python [Python]
import os

class Settings:
    def __init__(self, env=os.environ):
        self.database_url = env["DATABASE_URL"]                 # required → KeyError if missing
        self.port = int(env.get("PORT", "8080"))
        self.debug = env.get("DEBUG", "false").lower() == "true"
        self.allowed_origins = [o for o in env.get("ALLOWED_ORIGINS", "").split(",") if o]

settings = Settings({"DATABASE_URL": "postgres://db/shop", "DEBUG": "true",
                     "ALLOWED_ORIGINS": "https://shop.example,https://admin.shop.example"})
assert settings.port == 8080 and settings.debug and len(settings.allowed_origins) == 2

try:
    Settings({})                        # fail fast at startup, not on the first request
    raise AssertionError("missing DATABASE_URL must fail")
except KeyError as e:
    print("missing setting:", e)
```

```go [Go]
type Config struct {
    DatabaseURL string
    Port        string
    Debug       bool
}

func LoadConfig() (Config, error) {
    c := Config{
        DatabaseURL: os.Getenv("DATABASE_URL"),
        Port:        cmp.Or(os.Getenv("PORT"), "8080"), // first non-empty value
        Debug:       os.Getenv("DEBUG") == "true",
    }
    if c.DatabaseURL == "" {
        return Config{}, errors.New("DATABASE_URL is required")
    }
    return c, nil
}
```
:::

::: tip စောစော fail ပါစေ
လိုအပ်တဲ့ setting တွေကို **app စတဲ့အချိန်** မှာ စစ်ပြီး ရှင်းလင်းတဲ့ message နဲ့ ထွက်ပါ။ ပျော်ပျော်ရွှင်ရွှင် စပြီး မနက် ၃ နာရီမှာ ပထမ request မှာ crash ဖြစ်တဲ့ server က debug လုပ်ရ အများကြီး ပိုခက်ပါတယ်။
:::

App ကြီးတွေအတွက် **pydantic-settings** (Python) ဒါမှမဟုတ် **envconfig** / **koanf** (Go) က environment variable တွေကို type သတ်မှတ်ထားတဲ့ setting object တွေထဲ ချိတ်ပေးပါတယ်။

## Container တွေဆီ configuration ပေးခြင်း

```bash
docker run -e DEBUG=true -e PORT=9000 myapp           # individual variables
docker run --env-file .env myapp                       # from a file
```

```text
# .env  — NEVER commit this file
DATABASE_URL=postgres://shop:s3cret@db:5432/shop
SECRET_KEY=change-me
DEBUG=false
```

Compose မှာ:

<!-- check: compose -->
```yaml
services:
  api:
    image: shortener:1.0
    env_file:
      - .env                     # loaded into the container
    environment:
      PORT: "8080"               # inline values override the file
      LOG_LEVEL: ${LOG_LEVEL:-info}    # from your shell, with a default
```

`${VAR:-default}` က **interpolation** ပါ: Compose က ဘာမှ မစခင် ကိုယ့် shell ရဲ့ environment (ဒါမှမဟုတ် `compose.yaml` ဘေးက `.env` file) ကို သုံးပြီး အစားထိုးပါတယ်။

ဘယ် variable တွေ ရှိလဲ အဖွဲ့ဝင်တွေ သိအောင် **အတု** value တွေပါတဲ့ `.env.example` ကို commit လုပ်ပါ:

```text
# .env.example — copy to .env and fill in real values
DATABASE_URL=postgres://shop:CHANGE_ME@db:5432/shop
SECRET_KEY=CHANGE_ME
DEBUG=false
```

## Secret တွေက ပိုဂရုစိုက်ရပါတယ်

Environment variable တွေက အဆင်ပြေပေမဲ့ ပေါက်ကြားနိုင်ပါတယ်: `docker inspect`၊ crash report၊ debug စာမျက်နှာနဲ့ child process တွေမှာ ပေါ်ပါတယ်။

တကယ့် secret တွေအတွက် ပိုကောင်းတဲ့ ရွေးချယ်မှုများ:

### Compose secret များ (file များ)

<!-- check: compose -->
```yaml
services:
  api:
    image: shortener:1.0
    secrets:
      - db_password
    environment:
      DB_PASSWORD_FILE: /run/secrets/db_password   # the app reads the password from this file

  db:
    image: postgres:16
    secrets:
      - db_password
    environment:
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password   # many official images support *_FILE

secrets:
  db_password:
    file: ./secrets/db_password.txt       # not committed to Git
```

Secret ကို လိုအပ်တဲ့ container တွေထဲမှာပဲ file အဖြစ် mount လုပ်ပြီး `docker inspect` မှာ မပေါ်ပါဘူး။

### Secret manager များ

Cloud မှာ: **AWS Secrets Manager**, **Google Secret Manager**, **Azure Key Vault**, **HashiCorp Vault**, **Doppler**, **1Password**။ ကိုယ့် deployment က စတင်ချိန်မှာ secret တွေကို ဆွဲယူပါတယ်။ GitHub Actions အတွက် **repository secret** တွေကို သုံးပါ ([CI/CD သင်ခန်းစာ](../advanced/03-ci-cd-pipeline))။

### Secret တွေကို image ထဲ ဘယ်တော့မှ မထည့်ပါနဲ့

```dockerfile
# ❌ visible to anyone who can pull the image — forever, in its layer history
ENV API_KEY=sk_live_abc123
COPY .env /app/.env
ARG NPM_TOKEN           # build args are also stored in the image history!
```

Build တစ်ခုက secret လိုရင် (ဥပမာ private package token) BuildKit secret mount ကို သုံးပါ — အဲဒီ `RUN` အဆင့်အတွင်းမှာပဲ ရပြီး ဘယ်တော့မှ မသိမ်းပါဘူး:

```dockerfile
RUN --mount=type=secret,id=npm_token \
    NPM_TOKEN=$(cat /run/secrets/npm_token) npm ci
```

```bash
docker build --secret id=npm_token,src=$HOME/.npm_token .
```

## စစ်ဆေးစာရင်း

- [ ] Config အားလုံးက environment variable ဒါမှမဟုတ် mount လုပ်ထားတဲ့ file တွေကနေ လာတယ်
- [ ] လိုအပ်တဲ့ setting တွေကို စတင်ချိန်မှာ validate လုပ်တယ်
- [ ] `.env` က `.gitignore` **နဲ့** `.dockerignore` ထဲမှာ ရှိတယ်၊ `.env.example` ကို commit လုပ်ထားတယ်
- [ ] Dockerfile၊ image၊ Git history ဒါမှမဟုတ် log တွေထဲမှာ secret မရှိဘူး
- [ ] Production secret တွေက secret manager ဒါမှမဟုတ် server ပေါ်က ကာကွယ်ထားတဲ့ file ထဲမှာ ရှိတယ်

## လေ့ကျင့်ခန်းများ

1. `SECRET_KEY` (အနည်းဆုံး character ၃၂) ကို လိုအပ်ပြီး default 10 ရှိတဲ့ optional `MAX_UPLOAD_MB` integer ကို ဖတ်တဲ့ Python `load_settings(env)` ကို ရေးပါ။
2. API ရဲ့ log level က shell variable `LOG_LEVEL` ကနေ လာပြီး default `warning` ဖြစ်တဲ့ `compose.yaml` ကို ရေးပါ။
3. Dockerfile ထဲက `ARG SECRET=...` က secret ပေးဖို့ ဘာကြောင့် ဘေးကင်းတဲ့ နည်း မဟုတ်လဲ?

## အဖြေများ

::: details အဖြေ ၁
```python
def load_settings(env):
    secret = env.get("SECRET_KEY", "")
    if len(secret) < 32:
        raise ValueError("SECRET_KEY must be set and at least 32 characters long")
    try:
        max_upload = int(env.get("MAX_UPLOAD_MB", "10"))
    except ValueError:
        raise ValueError("MAX_UPLOAD_MB must be a whole number") from None
    return {"secret_key": secret, "max_upload_mb": max_upload}

assert load_settings({"SECRET_KEY": "x" * 40})["max_upload_mb"] == 10
for bad in ({}, {"SECRET_KEY": "short"}, {"SECRET_KEY": "x" * 40, "MAX_UPLOAD_MB": "ten"}):
    try:
        load_settings(bad)
        raise AssertionError(f"should reject {bad}")
    except ValueError:
        pass
```
:::

::: details အဖြေ ၂
<!-- check: compose -->
```yaml
services:
  api:
    image: shortener:1.0
    environment:
      LOG_LEVEL: ${LOG_LEVEL:-warning}
```
`LOG_LEVEL=debug docker compose up` က run တစ်ခါအတွက် override လုပ်ပါတယ်။
:::

::: details အဖြေ ၃
Build argument တွေကို image metadata နဲ့ layer history (`docker history --no-trunc` က ပြတယ်) ထဲမှာ မှတ်တမ်းတင်ထားတာမို့ image ကို pull လုပ်နိုင်တဲ့ ဘယ်သူမဆို secret ကို ဖတ်နိုင်ပါတယ်။ Build ချိန် secret တွေအတွက် `RUN --mount=type=secret` ကို သုံးပြီး runtime secret တွေအတွက် runtime environment variable ဒါမှမဟုတ် secret file တွေကို သုံးပါ။
:::
