# Writing a Dockerfile

A **Dockerfile** is a recipe for building your own image. Let's containerize a small Python web app.

## The app

A tiny API using only Python's standard library, so there's nothing to install:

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

::: warning Listen on 0.0.0.0, not 127.0.0.1
Inside a container, `127.0.0.1` means "only from inside this container". To accept connections through a published port, a server must listen on `0.0.0.0` (all interfaces).
:::

## The Dockerfile

Create a file named exactly `Dockerfile` (no extension) next to `app.py`:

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

## Build and run

```bash
docker build -t hello-api:1.0 .        # -t = name:tag, "." = build context (this folder)
docker run --rm -p 8080:8080 hello-api:1.0
```

```bash
curl localhost:8080/
# {"message": "Mingalaba", "python": "3.13.x"}

docker run --rm -p 8080:8080 -e GREETING="Hello" hello-api:1.0    # override config
```

## Instruction reference

| Instruction | Purpose |
|---|---|
| `FROM image:tag` | The base image to build on (always first) |
| `WORKDIR /path` | Set (and create) the working directory |
| `COPY src dest` | Copy files from the build context into the image |
| `RUN command` | Run a command **at build time** (install packages, create users...) |
| `ENV KEY=value` | Set environment variables (build time and run time) |
| `ARG NAME=default` | A variable available only **at build time** (`--build-arg`) |
| `EXPOSE 8080` | Document the port (doesn't publish it — `-p` does that) |
| `USER name` | Run following commands and the container as this user |
| `CMD [...]` | The default command when the container starts |
| `ENTRYPOINT [...]` | A fixed executable; `CMD` then supplies default arguments |
| `HEALTHCHECK ...` | A command Docker runs to check the container is healthy |

::: tip Use the JSON ("exec") form for CMD
`CMD ["python", "app.py"]` runs Python directly as process 1, so it receives `docker stop`'s shutdown signal. The shell form `CMD python app.py` wraps it in `/bin/sh`, which can swallow that signal and make stopping slow.
:::

## Layers and the build cache

Each instruction creates a **layer**. Docker caches layers: if an instruction and everything before it are unchanged, the cached layer is reused, and the build is nearly instant.

A real app has dependencies. **Order matters** — copy the dependency list first and install, *then* copy the code:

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

The **build context** (the `.` in `docker build .`) is sent to Docker. A `.dockerignore` file keeps junk and secrets out — faster builds, smaller images, no leaked `.env`:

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

## Inspecting images

```bash
docker images hello-api                   # size
docker history hello-api:1.0              # layers and their sizes
docker run --rm -it hello-api:1.0 bash    # look around inside
```

## Exercises

1. Build the image above and run it on host port 9090. What URL do you open?
2. Add a `HEALTHCHECK` instruction that calls `/health` every 30 seconds. (Hint: the slim image has Python but not `curl`.)
3. Change `app.py`, rebuild, and watch which steps say `CACHED`. Then change only the `ENV` line and rebuild — what's different?
4. Why is it a bad idea to put `COPY . .` before installing dependencies?

## Solutions

::: details Solution 1
```bash
docker build -t hello-api:1.0 .
docker run --rm -p 9090:8080 hello-api:1.0
curl localhost:9090/health
```
The app still listens on **8080 inside** the container; `-p 9090:8080` maps host port 9090 to it.
:::

::: details Solution 2
```dockerfile
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/health', timeout=2)" || exit 1
```
`docker ps` then shows `(healthy)` or `(unhealthy)` in the STATUS column. Compose and orchestrators can wait for "healthy" before sending traffic.
:::

::: details Solution 3
Changing `app.py` only invalidates the `COPY app.py .` layer and everything after it; `FROM`, `ENV` and `WORKDIR` say `CACHED`. Changing the `ENV` line invalidates that layer and **all** layers after it, so `WORKDIR`, `COPY`, `RUN useradd` etc. rebuild too. Put things that change rarely near the top.
:::

::: details Solution 4
Any change to any file (even a README) invalidates the `COPY . .` layer, so every later layer — including the slow dependency install — runs again. Copying the dependency file first lets Docker reuse the installed packages until the dependencies themselves change.
:::
