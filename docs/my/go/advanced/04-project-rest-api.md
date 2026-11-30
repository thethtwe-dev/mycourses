# Project: Todo REST API

သင်ခဲ့တာတွေ — struct၊ interface၊ error၊ mutex၊ `net/http`၊ context နဲ့ testing — ကိုသုံးပြီး todo list အတွက် JSON API အပြည့်အစုံ တစ်ခု ဆောက်ကြရအောင်။ Standard library ကိုပဲ သုံးပါမယ်။

| Method | Path | ရှင်းလင်းချက် |
|---|---|---|
| `GET` | `/todos` | Todo အားလုံးကို စာရင်းပြ |
| `POST` | `/todos` | Todo အသစ် ဆောက် |
| `GET` | `/todos/{id}` | Todo တစ်ခုကို ယူ |
| `PATCH` | `/todos/{id}` | title / done ကို ပြင် |
| `DELETE` | `/todos/{id}` | Todo ကို ဖျက် |

## Project ပုံစံ

```
todo-api/
├── go.mod
├── main.go
├── store.go
├── handlers.go
└── handlers_test.go
```

```bash
mkdir todo-api && cd todo-api
go mod init todo-api
```

## store.go — data အလွှာ

Handler တွေက `Store` **interface** ပေါ်မှာ မှီခိုထားတာမို့ နောက်ပိုင်း HTTP code ကို မထိဘဲ in-memory store ကို PostgreSQL နဲ့ လဲလို့ ရပါတယ်။

<!-- check: file=store.go -->
```go
package main

import (
    "errors"
    "slices"
    "sync"
    "time"
)

var ErrNotFound = errors.New("todo not found")

type Todo struct {
    ID        int       `json:"id"`
    Title     string    `json:"title"`
    Done      bool      `json:"done"`
    CreatedAt time.Time `json:"created_at"`
}

type Store interface {
    List() []Todo
    Get(id int) (Todo, error)
    Create(title string) Todo
    Update(id int, title *string, done *bool) (Todo, error)
    Delete(id int) error
}

type MemoryStore struct {
    mu     sync.RWMutex
    todos  map[int]Todo
    nextID int
}

func NewMemoryStore() *MemoryStore {
    return &MemoryStore{todos: make(map[int]Todo), nextID: 1}
}

func (s *MemoryStore) List() []Todo {
    s.mu.RLock()
    defer s.mu.RUnlock()
    list := make([]Todo, 0, len(s.todos))
    for _, t := range s.todos {
        list = append(list, t)
    }
    slices.SortFunc(list, func(a, b Todo) int { return a.ID - b.ID })
    return list
}

func (s *MemoryStore) Get(id int) (Todo, error) {
    s.mu.RLock()
    defer s.mu.RUnlock()
    t, ok := s.todos[id]
    if !ok {
        return Todo{}, ErrNotFound
    }
    return t, nil
}

func (s *MemoryStore) Create(title string) Todo {
    s.mu.Lock()
    defer s.mu.Unlock()
    t := Todo{ID: s.nextID, Title: title, CreatedAt: time.Now().UTC()}
    s.todos[t.ID] = t
    s.nextID++
    return t
}

func (s *MemoryStore) Update(id int, title *string, done *bool) (Todo, error) {
    s.mu.Lock()
    defer s.mu.Unlock()
    t, ok := s.todos[id]
    if !ok {
        return Todo{}, ErrNotFound
    }
    if title != nil {
        t.Title = *title
    }
    if done != nil {
        t.Done = *done
    }
    s.todos[id] = t
    return t, nil
}

func (s *MemoryStore) Delete(id int) error {
    s.mu.Lock()
    defer s.mu.Unlock()
    if _, ok := s.todos[id]; !ok {
        return ErrNotFound
    }
    delete(s.todos, id)
    return nil
}
```

::: info Update မှာ `*string` နဲ့ `*bool` ကို ဘာကြောင့် သုံးလဲ?
Pointer က "field ကို မပို့ဘူး" (`nil`) နဲ့ "ဗလာ/false ထားတယ်" ကို ခွဲခြားနိုင်အောင် လုပ်ပေးပါတယ်။ PATCH request တွေက field တချို့ကိုပဲ ပြင်တာ ဒီနည်းနဲ့ပါ။
:::

## handlers.go — HTTP အလွှာ

<!-- check: file=handlers.go -->
```go
package main

import (
    "encoding/json"
    "errors"
    "net/http"
    "strconv"
    "strings"
)

type API struct {
    store Store
}

func NewAPI(store Store) http.Handler {
    api := &API{store: store}
    mux := http.NewServeMux()
    mux.HandleFunc("GET /todos", api.list)
    mux.HandleFunc("POST /todos", api.create)
    mux.HandleFunc("GET /todos/{id}", api.get)
    mux.HandleFunc("PATCH /todos/{id}", api.update)
    mux.HandleFunc("DELETE /todos/{id}", api.delete)
    return mux
}

func (a *API) list(w http.ResponseWriter, r *http.Request) {
    writeJSON(w, http.StatusOK, a.store.List())
}

func (a *API) create(w http.ResponseWriter, r *http.Request) {
    var body struct {
        Title string `json:"title"`
    }
    if err := json.NewDecoder(r.Body).Decode(&body); err != nil {
        writeError(w, http.StatusBadRequest, "invalid JSON")
        return
    }
    title := strings.TrimSpace(body.Title)
    if title == "" {
        writeError(w, http.StatusBadRequest, "title is required")
        return
    }
    writeJSON(w, http.StatusCreated, a.store.Create(title))
}

func (a *API) get(w http.ResponseWriter, r *http.Request) {
    id, ok := parseID(w, r)
    if !ok {
        return
    }
    todo, err := a.store.Get(id)
    if err != nil {
        handleStoreError(w, err)
        return
    }
    writeJSON(w, http.StatusOK, todo)
}

func (a *API) update(w http.ResponseWriter, r *http.Request) {
    id, ok := parseID(w, r)
    if !ok {
        return
    }
    var body struct {
        Title *string `json:"title"`
        Done  *bool   `json:"done"`
    }
    if err := json.NewDecoder(r.Body).Decode(&body); err != nil {
        writeError(w, http.StatusBadRequest, "invalid JSON")
        return
    }
    todo, err := a.store.Update(id, body.Title, body.Done)
    if err != nil {
        handleStoreError(w, err)
        return
    }
    writeJSON(w, http.StatusOK, todo)
}

func (a *API) delete(w http.ResponseWriter, r *http.Request) {
    id, ok := parseID(w, r)
    if !ok {
        return
    }
    if err := a.store.Delete(id); err != nil {
        handleStoreError(w, err)
        return
    }
    w.WriteHeader(http.StatusNoContent)
}

// ---- helpers ----

func parseID(w http.ResponseWriter, r *http.Request) (int, bool) {
    id, err := strconv.Atoi(r.PathValue("id"))
    if err != nil || id < 1 {
        writeError(w, http.StatusBadRequest, "id must be a positive integer")
        return 0, false
    }
    return id, true
}

func handleStoreError(w http.ResponseWriter, err error) {
    if errors.Is(err, ErrNotFound) {
        writeError(w, http.StatusNotFound, err.Error())
        return
    }
    writeError(w, http.StatusInternalServerError, "internal error")
}

func writeJSON(w http.ResponseWriter, status int, v any) {
    w.Header().Set("Content-Type", "application/json")
    w.WriteHeader(status)
    json.NewEncoder(w).Encode(v)
}

func writeError(w http.ResponseWriter, status int, msg string) {
    writeJSON(w, status, map[string]string{"error": msg})
}
```

## main.go — ချိတ်ဆက်ခြင်းနဲ့ graceful shutdown

<!-- check: file=main.go -->
```go
package main

import (
    "context"
    "errors"
    "log"
    "net/http"
    "os"
    "os/signal"
    "syscall"
    "time"
)

func logging(next http.Handler) http.Handler {
    return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
        start := time.Now()
        next.ServeHTTP(w, r)
        log.Printf("%s %s (%v)", r.Method, r.URL.Path, time.Since(start))
    })
}

func main() {
    srv := &http.Server{
        Addr:              ":8080",
        Handler:           logging(NewAPI(NewMemoryStore())),
        ReadHeaderTimeout: 5 * time.Second,
    }

    go func() {
        log.Println("listening on http://localhost:8080")
        if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
            log.Fatal(err)
        }
    }()

    ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
    defer stop()
    <-ctx.Done()

    shutdownCtx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
    defer cancel()
    srv.Shutdown(shutdownCtx)
    log.Println("bye 👋")
}
```

## စမ်းကြည့်ပါ

```bash
go run .
```

```bash
curl -X POST localhost:8080/todos -d '{"title":"Learn Go"}'
# {"id":1,"title":"Learn Go","done":false,"created_at":"..."}

curl -X PATCH localhost:8080/todos/1 -d '{"done":true}'
curl localhost:8080/todos
curl -X DELETE localhost:8080/todos/1 -i      # 204 No Content
curl localhost:8080/todos/1                   # {"error":"todo not found"}
```

## handlers_test.go — API တစ်ခုလုံးကို test လုပ်ခြင်း

<!-- check: file=handlers_test.go -->
```go
package main

import (
    "encoding/json"
    "net/http"
    "net/http/httptest"
    "strings"
    "testing"
)

func do(t *testing.T, h http.Handler, method, path, body string) *httptest.ResponseRecorder {
    t.Helper()
    req := httptest.NewRequest(method, path, strings.NewReader(body))
    rec := httptest.NewRecorder()
    h.ServeHTTP(rec, req)
    return rec
}

func TestCreateAndGet(t *testing.T) {
    api := NewAPI(NewMemoryStore())

    rec := do(t, api, "POST", "/todos", `{"title":"Write tests"}`)
    if rec.Code != http.StatusCreated {
        t.Fatalf("create: status %d", rec.Code)
    }

    var created Todo
    json.NewDecoder(rec.Body).Decode(&created)
    if created.ID != 1 || created.Title != "Write tests" {
        t.Fatalf("unexpected todo: %+v", created)
    }

    rec = do(t, api, "GET", "/todos/1", "")
    if rec.Code != http.StatusOK {
        t.Fatalf("get: status %d", rec.Code)
    }
}

func TestValidation(t *testing.T) {
    api := NewAPI(NewMemoryStore())

    tests := []struct {
        name, method, path, body string
        want                     int
    }{
        {"empty title", "POST", "/todos", `{"title":"  "}`, http.StatusBadRequest},
        {"bad json", "POST", "/todos", `{`, http.StatusBadRequest},
        {"bad id", "GET", "/todos/abc", "", http.StatusBadRequest},
        {"missing", "GET", "/todos/99", "", http.StatusNotFound},
        {"wrong method", "PUT", "/todos", "", http.StatusMethodNotAllowed},
    }
    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            if rec := do(t, api, tt.method, tt.path, tt.body); rec.Code != tt.want {
                t.Errorf("status = %d; want %d", rec.Code, tt.want)
            }
        })
    }
}

func TestUpdateAndDelete(t *testing.T) {
    api := NewAPI(NewMemoryStore())
    do(t, api, "POST", "/todos", `{"title":"A"}`)

    rec := do(t, api, "PATCH", "/todos/1", `{"done":true}`)
    var updated Todo
    json.NewDecoder(rec.Body).Decode(&updated)
    if !updated.Done || updated.Title != "A" {
        t.Fatalf("patch should only change done: %+v", updated)
    }

    if rec := do(t, api, "DELETE", "/todos/1", ""); rec.Code != http.StatusNoContent {
        t.Fatalf("delete: status %d", rec.Code)
    }
    if rec := do(t, api, "GET", "/todos/1", ""); rec.Code != http.StatusNotFound {
        t.Fatalf("after delete: status %d", rec.Code)
    }
}
```

```bash
go test -race -v ./...
```

## ဆက်ချဲ့ဖို့ အကြံများ

1. Todo တွေကို JSON file ထဲ၊ ဒါမှမဟုတ် `database/sql` နဲ့ SQLite / PostgreSQL ထဲ သိမ်းပါ — `Store` ကို implement လုပ်တဲ့ type နောက်တစ်ခု ရေးရုံပါပဲ။
2. `GET /todos` မှာ `?done=true` filter နဲ့ pagination (`?limit=10&offset=20`) ထည့်ပါ။
3. API-key middleware နဲ့ panic-recovery middleware ထည့်ပါ။
4. Image သေးသေးလေး ထုတ်ပေးတဲ့ multi-stage build ပါတဲ့ `Dockerfile` ရေးပါ။

🎉 **ဂုဏ်ယူပါတယ် — Go course ကို ပြီးဆုံးသွားပါပြီ!** **OOP** (Go ရဲ့ ချဉ်းကပ်ပုံကို classic OOP နဲ့ နှိုင်းယှဉ်ဖို့) နဲ့ **Data Structures & Algorithms** ကို ဆက်လေ့လာပါ။
