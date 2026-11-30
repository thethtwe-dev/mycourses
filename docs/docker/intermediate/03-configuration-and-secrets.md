# Configuration & Secrets

The same image should run in development, in tests and in production. What changes between them — database addresses, API keys, debug flags — is **configuration**, and it should come from **outside** the image.

## The Twelve-Factor App

The influential [Twelve-Factor App](https://12factor.net) guidelines say:

> Store config in the **environment**.

- ✅ One image, many environments — configured with environment variables.
- ❌ Don't bake `config.production.py` or passwords into the image.
- ❌ Don't decide behaviour based on "which server am I on".

Reading configuration in the app, with sensible defaults and early errors:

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

::: tip Fail fast
Check required settings **when the app starts** and exit with a clear message. A server that starts happily and then crashes on the first request at 3 a.m. is much harder to debug.
:::

For larger apps, **pydantic-settings** (Python) or **envconfig** / **koanf** (Go) map environment variables into typed settings objects.

## Passing configuration to containers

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

In Compose:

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

`${VAR:-default}` is **interpolation**: Compose replaces it using your shell's environment (or a `.env` file next to `compose.yaml`) before starting anything.

Commit a `.env.example` with **fake** values so teammates know which variables exist:

```text
# .env.example — copy to .env and fill in real values
DATABASE_URL=postgres://shop:CHANGE_ME@db:5432/shop
SECRET_KEY=CHANGE_ME
DEBUG=false
```

## Secrets need extra care

Environment variables are convenient, but they can leak: they appear in `docker inspect`, crash reports, debug pages and child processes.

Better options for real secrets:

### Compose secrets (files)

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

The secret is mounted as a file only inside the containers that need it, and doesn't show up in `docker inspect`.

### Secret managers

In the cloud: **AWS Secrets Manager**, **Google Secret Manager**, **Azure Key Vault**, **HashiCorp Vault**, **Doppler**, **1Password**. Your deployment pulls secrets at startup. For GitHub Actions, use **repository secrets** ([CI/CD lesson](../advanced/03-ci-cd-pipeline)).

### Never put secrets in the image

```dockerfile
# ❌ visible to anyone who can pull the image — forever, in its layer history
ENV API_KEY=sk_live_abc123
COPY .env /app/.env
ARG NPM_TOKEN           # build args are also stored in the image history!
```

If a build needs a secret (e.g. a private package token), use BuildKit secret mounts — available only during that `RUN` step, never stored:

```dockerfile
RUN --mount=type=secret,id=npm_token \
    NPM_TOKEN=$(cat /run/secrets/npm_token) npm ci
```

```bash
docker build --secret id=npm_token,src=$HOME/.npm_token .
```

## Checklist

- [ ] All config comes from environment variables or mounted files
- [ ] Required settings are validated at startup
- [ ] `.env` is in `.gitignore` **and** `.dockerignore`; `.env.example` is committed
- [ ] No secrets in Dockerfiles, images, Git history or logs
- [ ] Production secrets live in a secret manager or a protected file on the server

## Exercises

1. Write a Python `load_settings(env)` that requires `SECRET_KEY` (at least 32 characters) and reads an optional `MAX_UPLOAD_MB` integer that defaults to 10.
2. Write a `compose.yaml` where the API's log level comes from the shell variable `LOG_LEVEL`, defaulting to `warning`.
3. Why is `ARG SECRET=...` in a Dockerfile not a safe way to pass a secret?

## Solutions

::: details Solution 1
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

::: details Solution 2
<!-- check: compose -->
```yaml
services:
  api:
    image: shortener:1.0
    environment:
      LOG_LEVEL: ${LOG_LEVEL:-warning}
```
`LOG_LEVEL=debug docker compose up` overrides it for one run.
:::

::: details Solution 3
Build arguments are recorded in the image metadata and layer history (`docker history --no-trunc` shows them), so anyone who can pull the image can read the secret. Use `RUN --mount=type=secret` for build-time secrets and runtime environment variables or secret files for runtime secrets.
:::
