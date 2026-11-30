# Image Best Practices

A Dockerfile that "works" is the start. A **good** one builds fast, produces a small image, is secure, and behaves well in production.

## 1. Pin your base image

```dockerfile
FROM python                      # ❌ "latest" — changes under you without warning
FROM python:3.13                 # 👍 a major.minor version
FROM python:3.13.1-slim-bookworm # ✅ exact version and OS — fully reproducible
```

For maximum reproducibility, pin the **digest**: `FROM python:3.13-slim@sha256:…`. Tools like Dependabot or Renovate can open pull requests when a new base image is released.

## 2. Use small base images

Fewer packages = smaller downloads and fewer security vulnerabilities.

| Language | Good final image |
|---|---|
| Go | `gcr.io/distroless/static` or `scratch` (multi-stage) |
| Python | `python:3.13-slim` |
| Node.js | `node:22-slim` or `node:22-alpine` |
| Static files | `nginx:alpine` or `caddy:alpine` |

## 3. Order layers for caching

Things that change rarely go first; your source code goes last:

```dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt   # cached until requirements change
COPY . .                                              # code changes only rebuild from here
```

## 4. Clean up in the same RUN

Each `RUN` is a layer. Files deleted in a **later** layer still take up space in the earlier one:

```dockerfile
# ❌ the apt cache stays in the first layer
RUN apt-get update && apt-get install -y curl
RUN rm -rf /var/lib/apt/lists/*

# ✅ one layer, cleaned before the layer is saved
RUN apt-get update \
 && apt-get install -y --no-install-recommends curl \
 && rm -rf /var/lib/apt/lists/*
```

`pip install --no-cache-dir` does the same for pip.

## 5. Don't run as root

If an attacker exploits your app, running as root inside the container makes escaping and damage much easier.

```dockerfile
RUN useradd --create-home --uid 10001 appuser
USER appuser
```

Distroless images provide a `nonroot` user. Make sure folders the app writes to are owned by that user:

```dockerfile
RUN mkdir /data && chown appuser:appuser /data
```

## 6. Use .dockerignore

Keep `.git`, `.env`, `node_modules`, virtual environments, test data and build output out of the build context ([Writing a Dockerfile](../beginner/03-writing-dockerfiles)).

## 7. One process per container

Run the API in one container and the database in another, a worker in a third. Each can then be scaled, restarted and updated independently. Use Compose to run them together.

## 8. Handle shutdown signals

`docker stop` sends `SIGTERM`, waits (10 s by default), then kills the process. Your app should finish in-flight requests and exit cleanly when it receives `SIGTERM`:

- Use the **exec form**: `CMD ["python", "app.py"]` — so your app is process 1 and receives the signal.
- Uvicorn/FastAPI and Go's `http.Server.Shutdown` (see the [Go HTTP server lesson](/go/advanced/03-http-server)) handle graceful shutdown.

## 9. Add a health check

```dockerfile
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/health', timeout=2)" || exit 1
```

Docker marks the container `unhealthy` when this fails; Compose's `depends_on: condition: service_healthy` and orchestrators use it.

## 10. Log to stdout and stderr

Don't write log files inside the container. Print to stdout/stderr — `docker logs` collects them, and you can ship them anywhere. (Set `PYTHONUNBUFFERED=1` so Python doesn't hold logs in a buffer.)

## 11. Label your images

```dockerfile
LABEL org.opencontainers.image.source="https://github.com/thethtwe-dev/shortener" \
      org.opencontainers.image.version="1.0.0"
```

Tag images with the **version and Git commit**, not only `latest`: `shortener:1.0.0`, `shortener:sha-3c16517`.

## 12. Scan for vulnerabilities

```bash
docker scout cves myapp:1.0            # Docker's built-in scanner
trivy image myapp:1.0                  # popular open-source scanner
```

Run a scanner in CI, and rebuild regularly so you pick up security fixes in the base image.

## Lint your Dockerfile

[hadolint](https://github.com/hadolint/hadolint) catches many of these problems automatically:

```bash
docker run --rm -i hadolint/hadolint < Dockerfile
```

## Before and after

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

## Exercises

Find and fix the problems in each:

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

3. Your image is 1.2 GB. List three things you would check first.

## Solutions

::: details Solution 1
- `node:latest` → pin it: `node:22-slim`
- `COPY . /app` before `npm install` → copy `package.json` and `package-lock.json` first, run `npm ci`, then copy the rest
- Use `npm ci` (exact lockfile versions) instead of `npm install`
- Runs as root → `USER node` (the official image includes a `node` user)
- Shell form `CMD npm start` → exec form, ideally running node directly: `CMD ["node", "server.js"]`
- Probably no `.dockerignore` → `node_modules` from the laptop gets copied in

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

::: details Solution 2
The apt cache removed in a separate `RUN` still exists in the earlier layers, and `--no-install-recommends` is missing. Combine into one layer — or better, start from `python:3.13-slim`, which already has Python:

```dockerfile
FROM ubuntu:24.04
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-pip \
 && rm -rf /var/lib/apt/lists/*
```
:::

::: details Solution 3
1. `docker history <image>` — which layer is big?
2. The base image — a full `python`/`node`/`golang` image instead of a slim/distroless one, or a build toolchain left in the final image (→ multi-stage build).
3. The build context — a missing `.dockerignore` copying `.git`, `node_modules`, datasets or virtual environments into the image.
:::
