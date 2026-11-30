# Multi-stage Builds

To **build** an app you need compilers, build tools and dev dependencies. To **run** it you need much less. A **multi-stage build** uses one stage to build, then copies only the result into a small, clean final image.

Smaller images download faster, start faster, cost less to store, and have fewer packages that could contain security vulnerabilities.

## The Go app

<!-- check: file=go.mod -->
```text
module example.com/hello

go 1.24
```

<!-- check: file=main.go -->
```go
// main.go
package main

import (
    "encoding/json"
    "log"
    "net/http"
    "os"
)

func main() {
    port := os.Getenv("PORT")
    if port == "" {
        port = "8080"
    }

    mux := http.NewServeMux()
    mux.HandleFunc("GET /health", func(w http.ResponseWriter, r *http.Request) {
        writeJSON(w, map[string]string{"status": "ok"})
    })
    mux.HandleFunc("GET /", func(w http.ResponseWriter, r *http.Request) {
        writeJSON(w, map[string]string{"message": "Mingalaba from Go"})
    })

    log.Printf("listening on :%s", port)
    log.Fatal(http.ListenAndServe(":"+port, mux))
}

func writeJSON(w http.ResponseWriter, v any) {
    w.Header().Set("Content-Type", "application/json")
    json.NewEncoder(w).Encode(v)
}
```

## A single-stage image (the naive way)

```dockerfile
FROM golang:1.24
WORKDIR /src
COPY . .
RUN go build -o /app .
CMD ["/app"]
```

This works, but the image contains the entire Go toolchain and Debian: **~850 MB** — to run an 8 MB binary.

## The multi-stage version

<!-- check: file=Dockerfile, smoke=/health -->
```dockerfile
# ---------- stage 1: build ----------
FROM golang:1.24 AS build
WORKDIR /src

# download dependencies first, so this layer is cached between builds
COPY go.mod ./
RUN go mod download

COPY . .
# CGO_ENABLED=0 → a static binary with no dependency on C libraries
RUN CGO_ENABLED=0 GOOS=linux go build -ldflags="-s -w" -o /out/app .

# ---------- stage 2: run ----------
FROM gcr.io/distroless/static-debian12:nonroot
COPY --from=build /out/app /app
EXPOSE 8080
USER nonroot:nonroot
ENTRYPOINT ["/app"]
```

- `AS build` names the first stage.
- `COPY --from=build` copies **only** the compiled binary from it. Everything else in the build stage is thrown away.
- **Distroless** images contain only what's needed to run a program: no shell, no package manager. The final image is about **10 MB**.

```bash
docker build -t hello-go:1.0 .
docker images hello-go          # ~10 MB instead of ~850 MB
docker run --rm -p 8080:8080 hello-go:1.0
```

| Final base image | Size | Has a shell? | Notes |
|---|---|---|---|
| `scratch` | 0 MB | no | Completely empty; you must add CA certificates yourself for HTTPS calls |
| `gcr.io/distroless/static` | ~2 MB | no | CA certs, timezone data, a non-root user included |
| `alpine` | ~8 MB | yes | Handy for debugging; uses musl libc |
| `debian:12-slim` | ~75 MB | yes | When you need system packages |

::: tip Debugging distroless containers
No shell means `docker exec -it ... sh` won't work. Use the `:debug` variants of distroless images while investigating, or `docker debug` in Docker Desktop.
:::

## Multi-stage for Python

Python isn't compiled, but packages with C extensions may need compilers to install. Build them in one stage, copy the installed environment into a slim final stage:

```dockerfile
# ---------- stage 1: install dependencies ----------
FROM python:3.13-slim AS build
RUN apt-get update && apt-get install -y --no-install-recommends build-essential \
    && rm -rf /var/lib/apt/lists/*
RUN python -m venv /venv
ENV PATH="/venv/bin:$PATH"
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ---------- stage 2: run ----------
FROM python:3.13-slim
ENV PATH="/venv/bin:$PATH" PYTHONUNBUFFERED=1
COPY --from=build /venv /venv            # the packages, without the compilers
WORKDIR /app
COPY . .
RUN useradd --create-home appuser
USER appuser
CMD ["python", "app.py"]
```

## Other multi-stage tricks

**Run tests during the build** — the image only builds if they pass:

```dockerfile
FROM golang:1.24 AS test
WORKDIR /src
COPY . .
RUN go test ./...

FROM golang:1.24 AS build
# ...
```

`docker build --target test .` builds only up to the `test` stage.

**Build frontend assets** with Node in one stage and serve the generated files with Nginx in the final stage — the final image contains no Node at all.

## Exercises

1. Build both the single-stage and multi-stage Go images and compare their sizes with `docker images`.
2. Change the final stage to `FROM scratch`. Does the `/health` endpoint still work? What would break if the app made HTTPS requests to other servers?
3. Add a `test` stage to the Go Dockerfile that runs `go vet ./...` and `go test ./...`, and make the build stage depend on it passing.

## Solutions

::: details Solution 1
```bash
docker build -t hello-go:single -f Dockerfile.single .
docker build -t hello-go:multi .
docker images hello-go
# hello-go   multi    ...   ~10MB
# hello-go   single   ...   ~850MB
```
:::

::: details Solution 2
```dockerfile
FROM scratch
COPY --from=build /out/app /app
USER 65532:65532
ENTRYPOINT ["/app"]
```
`/health` still works — the static binary needs nothing else. But `scratch` has **no CA certificates**, so outgoing HTTPS calls fail with "x509: certificate signed by unknown authority". Fix: `COPY --from=build /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/` — or just use distroless, which includes them.
:::

::: details Solution 3
```dockerfile
FROM golang:1.24 AS test
WORKDIR /src
COPY go.mod ./
RUN go mod download
COPY . .
RUN go vet ./... && go test ./...

FROM test AS build
RUN CGO_ENABLED=0 go build -ldflags="-s -w" -o /out/app .

FROM gcr.io/distroless/static-debian12:nonroot
COPY --from=build /out/app /app
USER nonroot:nonroot
ENTRYPOINT ["/app"]
```
Because `build` starts `FROM test`, the build stage only runs after `go vet` and `go test` succeed.
:::
