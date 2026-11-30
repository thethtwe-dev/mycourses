# Building an HTTP Server

Go's standard library includes a production-quality HTTP server. Many companies use `net/http` directly without any framework.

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

Every request runs in its **own goroutine** automatically, so the server handles many requests at once.

## Routing with methods and path parameters

Since Go 1.22, `http.ServeMux` supports HTTP methods and `{wildcards}`:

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

A request with the wrong method gets an automatic `405 Method Not Allowed`.

## Query parameters and headers

```go
func search(w http.ResponseWriter, r *http.Request) {
    q := r.URL.Query().Get("q")         // /search?q=golang
    page := r.URL.Query().Get("page")
    agent := r.Header.Get("User-Agent")

    w.Header().Set("Content-Type", "text/plain; charset=utf-8")
    fmt.Fprintf(w, "q=%s page=%s agent=%s\n", q, page, agent)
}
```

## JSON in and out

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

::: warning Header order
Call `w.Header().Set(...)` **before** `w.WriteHeader(...)` or the first `w.Write(...)`. Headers can't be changed after the body starts.
:::

## Handlers as types

`http.Handler` is just an interface:

```go
type Handler interface {
    ServeHTTP(ResponseWriter, *Request)
}
```

So you can put dependencies (like a database) in a struct:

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

Middleware wraps a handler to add behaviour to **every** request — logging, auth, CORS, recovering from panics.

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

## A production-ready server

The default `http.ListenAndServe` has **no timeouts**, which can let slow clients exhaust your server. Configure an `http.Server` and shut it down gracefully:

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

## Testing handlers with httptest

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

## Exercises

1. Build a `GET /time` endpoint that returns the current time as JSON: `{"time": "..."}`.
2. Add a middleware that adds an `X-Request-ID` header to every response.
3. Write a `httptest` test for `POST /items` that checks a `400` is returned for invalid JSON.
