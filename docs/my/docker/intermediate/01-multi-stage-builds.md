# Multi-stage Build များ

App ကို **build** လုပ်ဖို့ compiler၊ build tool နဲ့ dev dependency တွေ လိုပါတယ်။ **Run** ဖို့ကတော့ အများကြီး နည်းနည်းပဲ လိုပါတယ်။ **Multi-stage build** က stage တစ်ခုကို build ဖို့ သုံးပြီး ရလဒ်ကိုပဲ သေးငယ်ပြီး သန့်ရှင်းတဲ့ နောက်ဆုံး image ထဲ copy ကူးပါတယ်။

Image သေးလေ download ပိုမြန်၊ စတာ ပိုမြန်၊ သိမ်းဖို့ ကုန်ကျစရိတ် နည်းပြီး security vulnerability ပါနိုင်တဲ့ package တွေ နည်းလေပါ။

## Go app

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

## Single-stage image (ရိုးရိုးနည်း)

```dockerfile
FROM golang:1.24
WORKDIR /src
COPY . .
RUN go build -o /app .
CMD ["/app"]
```

ဒါက အလုပ်လုပ်ပါတယ်၊ ဒါပေမဲ့ image ထဲမှာ Go toolchain တစ်ခုလုံးနဲ့ Debian ပါတာမို့ 8 MB binary တစ်ခု run ဖို့ **~850 MB** ဖြစ်နေပါတယ်။

## Multi-stage version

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

- `AS build` က ပထမ stage ကို နာမည်ပေးပါတယ်။
- `COPY --from=build` က အဲဒီကနေ compile လုပ်ထားတဲ့ binary **ကိုပဲ** copy ကူးပါတယ်။ Build stage ထဲက ကျန်တာ အားလုံးကို လွှင့်ပစ်ပါတယ်။
- **Distroless** image တွေမှာ program run ဖို့ လိုတာပဲ ပါပါတယ်: shell မပါ၊ package manager မပါ။ နောက်ဆုံး image က **10 MB** လောက်ပါ။

```bash
docker build -t hello-go:1.0 .
docker images hello-go          # ~10 MB instead of ~850 MB
docker run --rm -p 8080:8080 hello-go:1.0
```

| နောက်ဆုံး base image | အရွယ်အစား | Shell ပါလား? | မှတ်ချက် |
|---|---|---|---|
| `scratch` | 0 MB | မပါ | လုံးဝ ဗလာ၊ HTTPS call တွေအတွက် CA certificate ကို ကိုယ်တိုင် ထည့်ရမယ် |
| `gcr.io/distroless/static` | ~2 MB | မပါ | CA cert၊ timezone data၊ non-root user ပါ |
| `alpine` | ~8 MB | ပါ | Debug လုပ်ဖို့ အဆင်ပြေ၊ musl libc သုံး |
| `debian:12-slim` | ~75 MB | ပါ | System package တွေ လိုတဲ့အခါ |

::: tip Distroless container တွေကို debug လုပ်ခြင်း
Shell မရှိတာမို့ `docker exec -it ... sh` အလုပ်မလုပ်ပါဘူး။ စုံစမ်းနေတုန်း distroless image တွေရဲ့ `:debug` ပုံစံကွဲတွေ ဒါမှမဟုတ် Docker Desktop မှာ `docker debug` ကို သုံးပါ။
:::

## Python အတွက် multi-stage

Python က compile မလုပ်ပေမဲ့ C extension ပါတဲ့ package တွေက install လုပ်ဖို့ compiler လိုနိုင်ပါတယ်။ သူတို့ကို stage တစ်ခုမှာ build လုပ်ပြီး install လုပ်ထားတဲ့ environment ကို slim နောက်ဆုံး stage ထဲ copy ကူးပါ:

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

## တခြား multi-stage လှည့်ကွက်များ

**Build လုပ်နေတုန်း test တွေ run ပါ** — test တွေ အောင်မှသာ image build ဖြစ်ပါတယ်:

```dockerfile
FROM golang:1.24 AS test
WORKDIR /src
COPY . .
RUN go test ./...

FROM golang:1.24 AS build
# ...
```

`docker build --target test .` က `test` stage အထိပဲ build လုပ်ပါတယ်။

Stage တစ်ခုမှာ Node နဲ့ **frontend asset တွေကို build** လုပ်ပြီး နောက်ဆုံး stage မှာ ထုတ်ထားတဲ့ file တွေကို Nginx နဲ့ serve လုပ်ပါ — နောက်ဆုံး image မှာ Node လုံးဝ မပါပါဘူး။

## လေ့ကျင့်ခန်းများ

1. Single-stage နဲ့ multi-stage Go image နှစ်ခုလုံးကို build လုပ်ပြီး `docker images` နဲ့ အရွယ်အစားကို နှိုင်းယှဉ်ပါ။
2. နောက်ဆုံး stage ကို `FROM scratch` ပြောင်းပါ။ `/health` endpoint က အလုပ်လုပ်နေဆဲလား? App က တခြား server တွေဆီ HTTPS request တွေ လုပ်ရင် ဘာပျက်မလဲ?
3. Go Dockerfile ထဲကို `go vet ./...` နဲ့ `go test ./...` ကို run တဲ့ `test` stage တစ်ခု ထည့်ပြီး build stage ကို အဲဒါ အောင်မှ run အောင် လုပ်ပါ။

## အဖြေများ

::: details အဖြေ ၁
```bash
docker build -t hello-go:single -f Dockerfile.single .
docker build -t hello-go:multi .
docker images hello-go
# hello-go   multi    ...   ~10MB
# hello-go   single   ...   ~850MB
```
:::

::: details အဖြေ ၂
```dockerfile
FROM scratch
COPY --from=build /out/app /app
USER 65532:65532
ENTRYPOINT ["/app"]
```
`/health` က အလုပ်လုပ်နေဆဲပါ — static binary က တခြား ဘာမှ မလိုပါဘူး။ ဒါပေမဲ့ `scratch` မှာ **CA certificate မပါ** တာမို့ အပြင်ကို HTTPS call တွေက "x509: certificate signed by unknown authority" နဲ့ fail ဖြစ်ပါတယ်။ ပြင်နည်း: `COPY --from=build /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/` — ဒါမှမဟုတ် ပါပြီးသား distroless ကို သုံးလိုက်ပါ။
:::

::: details အဖြေ ၃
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
`build` က `FROM test` နဲ့ စတာမို့ build stage က `go vet` နဲ့ `go test` အောင်မှသာ run ပါတယ်။
:::
