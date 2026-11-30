# HTTP Server တည်ဆောက်ခြင်း

Go ရဲ့ standard library မှာ production အဆင့် HTTP server ပါပါတယ်။ ကုမ္ပဏီ အများအပြားက framework မသုံးဘဲ `net/http` ကို တိုက်ရိုက် သုံးကြပါတယ်။

## Hello, web

```go
package main

import (
    "fmt"
    "log"
    "net/http"
)

func main() {
    http.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
        fmt.Fprintln(w, "Hello, web!")
    })

    log.Println("listening on http://localhost:8080")
    log.Fatal(http.ListenAndServe(":8080", nil))
}
```

```bash
go run .
curl http://localhost:8080
```

Request တိုင်းက **ကိုယ်ပိုင် goroutine** မှာ အလိုအလျောက် run တာမို့ server က request အများကြီးကို တပြိုင်နက် ကိုင်တွယ်နိုင်ပါတယ်။

## Method နဲ့ path parameter တွေနဲ့ routing လုပ်ခြင်း

Go 1.22 ကစပြီး `http.ServeMux` က HTTP method တွေနဲ့ `{wildcard}` တွေကို ထောက်ပံ့ပါတယ်:

```go
mux := http.NewServeMux()

mux.HandleFunc("GET /hello/{name}", func(w http.ResponseWriter, r *http.Request) {
    name := r.PathValue("name")
    fmt.Fprintf(w, "Hello, %s!\n", name)
})

mux.HandleFunc("POST /items", createItem)
mux.HandleFunc("GET /items/{id}", getItem)
mux.HandleFunc("DELETE /items/{id}", deleteItem)
mux.HandleFunc("GET /files/{path...}", serveFile)   // {path...} matches the rest

log.Fatal(http.ListenAndServe(":8080", mux))
```

Method မှားတဲ့ request က `405 Method Not Allowed` ကို အလိုအလျောက် ရပါတယ်။

## Query parameter နဲ့ header များ

```go
func search(w http.ResponseWriter, r *http.Request) {
    q := r.URL.Query().Get("q")         // /search?q=golang
    page := r.URL.Query().Get("page")
    agent := r.Header.Get("User-Agent")

    w.Header().Set("Content-Type", "text/plain; charset=utf-8")
    fmt.Fprintf(w, "q=%s page=%s agent=%s\n", q, page, agent)
}
```

## JSON အဝင်နဲ့ အထွက်

```go
type Item struct {
    ID    int     `json:"id"`
    Name  string  `json:"name"`
    Price float64 `json:"price"`
}

func writeJSON(w http.ResponseWriter, status int, v any) {
    w.Header().Set("Content-Type", "application/json")
    w.WriteHeader(status)
    json.NewEncoder(w).Encode(v)
}

func createItem(w http.ResponseWriter, r *http.Request) {
    var item Item
    if err := json.NewDecoder(r.Body).Decode(&item); err != nil {
        writeJSON(w, http.StatusBadRequest, map[string]string{"error": "invalid JSON"})
        return
    }
    if item.Name == "" {
        writeJSON(w, http.StatusBadRequest, map[string]string{"error": "name is required"})
        return
    }
    item.ID = 1
    writeJSON(w, http.StatusCreated, item)
}
```

```bash
curl -X POST localhost:8080/items -d '{"name":"Coffee","price":3.5}'
```

::: warning Header အစဉ်
`w.Header().Set(...)` ကို `w.WriteHeader(...)` ဒါမှမဟုတ် ပထမဆုံး `w.Write(...)` ရဲ့ **ရှေ့** မှာ ခေါ်ပါ။ Body စပြီးတာနဲ့ header တွေကို ပြင်လို့ မရတော့ပါဘူး။
:::

## Handler တွေကို type အဖြစ်

`http.Handler` က interface တစ်ခုပါပဲ:

```go
type Handler interface {
    ServeHTTP(ResponseWriter, *Request)
}
```

ဒါကြောင့် dependency တွေ (database လိုမျိုး) ကို struct ထဲ ထည့်ထားလို့ ရပါတယ်:

```go
type Server struct {
    db *sql.DB
}

func (s *Server) handleUsers(w http.ResponseWriter, r *http.Request) {
    // use s.db here
}

srv := &Server{db: db}
mux.HandleFunc("GET /users", srv.handleUsers)
```

## Middleware

Middleware က handler ကို အုပ်ပြီး request **တိုင်း** မှာ အပြုအမူ ထပ်ထည့်ပေးပါတယ် — logging၊ auth၊ CORS၊ panic ကနေ ပြန်ကောင်းအောင် လုပ်ခြင်း စတာတွေပါ။

```go
func logging(next http.Handler) http.Handler {
    return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
        start := time.Now()
        next.ServeHTTP(w, r)
        log.Printf("%s %s %v", r.Method, r.URL.Path, time.Since(start))
    })
}

func requireAPIKey(next http.Handler) http.Handler {
    return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
        if r.Header.Get("X-API-Key") != "secret" {
            http.Error(w, "unauthorized", http.StatusUnauthorized)
            return
        }
        next.ServeHTTP(w, r)
    })
}

handler := logging(requireAPIKey(mux))
log.Fatal(http.ListenAndServe(":8080", handler))
```

## Production အသင့် server

Default `http.ListenAndServe` မှာ **timeout မရှိ** တာမို့ နှေးတဲ့ client တွေက server ကို ကုန်ခမ်းသွားအောင် လုပ်နိုင်ပါတယ်။ `http.Server` ကို configure လုပ်ပြီး သေသေသပ်သပ် ပိတ်ပါ:

```go
func main() {
    mux := http.NewServeMux()
    mux.HandleFunc("GET /health", func(w http.ResponseWriter, r *http.Request) {
        w.Write([]byte("ok"))
    })

    srv := &http.Server{
        Addr:              ":8080",
        Handler:           logging(mux),
        ReadHeaderTimeout: 5 * time.Second,
        ReadTimeout:       10 * time.Second,
        WriteTimeout:      10 * time.Second,
        IdleTimeout:       60 * time.Second,
    }

    go func() {
        log.Println("listening on", srv.Addr)
        if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
            log.Fatal(err)
        }
    }()

    ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
    defer stop()
    <-ctx.Done()

    log.Println("shutting down...")
    shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
    defer cancel()
    if err := srv.Shutdown(shutdownCtx); err != nil {   // waits for in-flight requests
        log.Println("shutdown error:", err)
    }
}
```

## httptest နဲ့ handler တွေကို test လုပ်ခြင်း

```go
func TestHealth(t *testing.T) {
    req := httptest.NewRequest("GET", "/health", nil)
    rec := httptest.NewRecorder()

    healthHandler(rec, req)

    if rec.Code != http.StatusOK {
        t.Fatalf("status = %d; want 200", rec.Code)
    }
    if rec.Body.String() != "ok" {
        t.Errorf("body = %q", rec.Body.String())
    }
}
```

## လေ့ကျင့်ခန်းများ

1. လက်ရှိအချိန်ကို JSON အဖြစ် ပြန်ပေးတဲ့ `GET /time` endpoint တစ်ခု ဆောက်ပါ: `{"time": "..."}`။
2. Response တိုင်းမှာ `X-Request-ID` header ထည့်ပေးတဲ့ middleware တစ်ခု ထည့်ပါ။
3. JSON မမှန်ရင် `400` ပြန်ပေးကြောင်း စစ်တဲ့ `POST /items` အတွက် `httptest` test တစ်ခု ရေးပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```go
package main

import (
    "encoding/json"
    "log"
    "net/http"
    "time"
)

func timeHandler(w http.ResponseWriter, r *http.Request) {
    w.Header().Set("Content-Type", "application/json")
    json.NewEncoder(w).Encode(map[string]string{
        "time": time.Now().Format(time.RFC3339),
    })
}

func main() {
    mux := http.NewServeMux()
    mux.HandleFunc("GET /time", timeHandler)
    log.Fatal(http.ListenAndServe(":8080", mux))
}
```
:::

::: details အဖြေ ၂
```go
package main

import (
    "crypto/rand"
    "encoding/hex"
    "net/http"
)

func requestID(next http.Handler) http.Handler {
    return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
        b := make([]byte, 8)
        rand.Read(b)
        w.Header().Set("X-Request-ID", hex.EncodeToString(b)) // set BEFORE the handler writes
        next.ServeHTTP(w, r)
    })
}
```

Mux ကို အုပ်ပြီး သုံးပါ: `http.ListenAndServe(":8080", requestID(mux))`။
:::

::: details အဖြေ ၃
<!-- check: file=items.go -->
```go
// items.go
package main

import (
    "encoding/json"
    "net/http"
)

type Item struct {
    Name  string  `json:"name"`
    Price float64 `json:"price"`
}

func createItem(w http.ResponseWriter, r *http.Request) {
    var item Item
    if err := json.NewDecoder(r.Body).Decode(&item); err != nil {
        http.Error(w, `{"error":"invalid JSON"}`, http.StatusBadRequest)
        return
    }
    w.WriteHeader(http.StatusCreated)
    json.NewEncoder(w).Encode(item)
}

func main() {
    http.HandleFunc("POST /items", createItem)
    http.ListenAndServe(":8080", nil)
}
```

<!-- check: file=items_test.go -->
```go
// items_test.go
package main

import (
    "net/http"
    "net/http/httptest"
    "strings"
    "testing"
)

func TestCreateItemInvalidJSON(t *testing.T) {
    req := httptest.NewRequest(http.MethodPost, "/items", strings.NewReader(`{"name":`))
    rec := httptest.NewRecorder()

    createItem(rec, req)

    if rec.Code != http.StatusBadRequest {
        t.Fatalf("status = %d; want %d", rec.Code, http.StatusBadRequest)
    }
}

func TestCreateItemOK(t *testing.T) {
    req := httptest.NewRequest(http.MethodPost, "/items", strings.NewReader(`{"name":"Tea","price":1.5}`))
    rec := httptest.NewRecorder()

    createItem(rec, req)

    if rec.Code != http.StatusCreated {
        t.Fatalf("status = %d; want %d", rec.Code, http.StatusCreated)
    }
}
```
:::
