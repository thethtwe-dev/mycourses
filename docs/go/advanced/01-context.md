# Context

`context.Context` carries **cancellation signals**, **deadlines** and request-scoped values across function calls and goroutines. Almost every function that does I/O in Go takes a context as its first argument.

## Why it's needed

Imagine an HTTP request starts a database query and two API calls. If the user closes the browser, all that work should stop. Context is how the "stop!" message travels down to every goroutine.

## Creating contexts

```go
ctx := context.Background()   // the root context — use in main and tests

// cancel manually
ctx, cancel := context.WithCancel(context.Background())
defer cancel()

// cancel automatically after a duration
ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
defer cancel()

// cancel at a specific time
ctx, cancel := context.WithDeadline(context.Background(), time.Now().Add(time.Minute))
defer cancel()
```

::: warning Always call cancel
`defer cancel()` releases resources even if the work finishes early. `go vet` warns you if you forget.
:::

## Respecting cancellation

A function that might take long should watch `ctx.Done()`:

```go
func slowWork(ctx context.Context) (string, error) {
    select {
    case <-time.After(3 * time.Second):     // pretend work
        return "result", nil
    case <-ctx.Done():
        return "", ctx.Err()                 // context.Canceled or context.DeadlineExceeded
    }
}

func main() {
    ctx, cancel := context.WithTimeout(context.Background(), time.Second)
    defer cancel()

    result, err := slowWork(ctx)
    if errors.Is(err, context.DeadlineExceeded) {
        fmt.Println("gave up after 1s")
        return
    }
    fmt.Println(result)
}
```

In a loop:

```go
func process(ctx context.Context, items []string) error {
    for _, item := range items {
        if err := ctx.Err(); err != nil {
            return err                    // stop early if cancelled
        }
        handle(item)
    }
    return nil
}
```

## Context flows down

Contexts form a **tree**. Cancelling a parent cancels all its children:

```go
parent, cancelParent := context.WithCancel(context.Background())
child, cancelChild := context.WithTimeout(parent, 10*time.Second)
defer cancelChild()

cancelParent()          // child is cancelled too
<-child.Done()
fmt.Println(child.Err()) // context canceled
```

## Using context with the standard library

```go
// HTTP client request
req, _ := http.NewRequestWithContext(ctx, "GET", "https://example.com", nil)
resp, err := http.DefaultClient.Do(req)

// HTTP server — each request has its own context,
// cancelled when the client disconnects
func handler(w http.ResponseWriter, r *http.Request) {
    ctx := r.Context()
    rows, err := db.QueryContext(ctx, "SELECT ...")
    // ...
}
```

## Stopping goroutines

```go
func worker(ctx context.Context, id int) {
    for {
        select {
        case <-ctx.Done():
            fmt.Println("worker", id, "stopping")
            return
        default:
            fmt.Println("worker", id, "working")
            time.Sleep(300 * time.Millisecond)
        }
    }
}

func main() {
    ctx, cancel := context.WithCancel(context.Background())
    for i := 1; i <= 3; i++ {
        go worker(ctx, i)
    }
    time.Sleep(time.Second)
    cancel()                          // all workers stop
    time.Sleep(100 * time.Millisecond)
}
```

### Graceful shutdown on Ctrl+C

```go
ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
defer stop()

<-ctx.Done()   // blocks until Ctrl+C
fmt.Println("shutting down...")
```

## Context values

Contexts can carry request-scoped values like a request ID or the logged-in user:

```go
type ctxKey string

const requestIDKey ctxKey = "requestID"

ctx = context.WithValue(ctx, requestIDKey, "abc-123")

if id, ok := ctx.Value(requestIDKey).(string); ok {
    fmt.Println("request:", id)
}
```

::: danger Don't abuse context values
Use them only for request-scoped data that crosses API boundaries (trace IDs, auth info). **Never** pass normal function parameters through context — it hides dependencies.
:::

## Rules of context

1. Pass `ctx` as the **first parameter**, named `ctx`.
2. Never store a context inside a struct — pass it to each call.
3. Never pass `nil` — use `context.TODO()` if you're unsure.
4. Always `defer cancel()`.

## Exercises

1. Write `fetchWithTimeout(url string, d time.Duration)` that cancels the HTTP request if it takes longer than `d`.
2. Start 5 workers that print messages until the program receives Ctrl+C, then stop them all cleanly.
3. Write middleware-style code that adds a random request ID to a context and logs it in a deeper function.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
```go
package main

import (
    "context"
    "fmt"
    "io"
    "net/http"
    "time"
)

func fetchWithTimeout(url string, d time.Duration) ([]byte, error) {
    ctx, cancel := context.WithTimeout(context.Background(), d)
    defer cancel()

    req, err := http.NewRequestWithContext(ctx, http.MethodGet, url, nil)
    if err != nil {
        return nil, err
    }
    resp, err := http.DefaultClient.Do(req)
    if err != nil {
        return nil, fmt.Errorf("fetch %s: %w", url, err) // wraps context.DeadlineExceeded on timeout
    }
    defer resp.Body.Close()
    return io.ReadAll(resp.Body)
}

func main() {
    _, err := fetchWithTimeout("https://example.com", 10*time.Millisecond)
    fmt.Println(err)
}
```
:::

::: details Solution 2
```go
package main

import (
    "context"
    "fmt"
    "os"
    "os/signal"
    "sync"
    "syscall"
    "time"
)

func worker(ctx context.Context, id int, wg *sync.WaitGroup) {
    defer wg.Done()
    ticker := time.NewTicker(500 * time.Millisecond)
    defer ticker.Stop()
    for {
        select {
        case <-ctx.Done():
            fmt.Printf("worker %d: stopping\n", id)
            return
        case <-ticker.C:
            fmt.Printf("worker %d: working\n", id)
        }
    }
}

func main() {
    ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
    defer stop()

    var wg sync.WaitGroup
    for id := 1; id <= 5; id++ {
        wg.Add(1)
        go worker(ctx, id, &wg)
    }

    <-ctx.Done() // wait for Ctrl+C
    wg.Wait()    // wait for every worker to finish cleanly
    fmt.Println("all workers stopped")
}
```
:::

::: details Solution 3
```go
package main

import (
    "context"
    "fmt"
    "log"
    "math/rand/v2"
)

type ctxKey string

const requestIDKey ctxKey = "request-id"

func withRequestID(ctx context.Context) context.Context {
    id := fmt.Sprintf("%08x", rand.Uint32())
    return context.WithValue(ctx, requestIDKey, id)
}

func requestID(ctx context.Context) string {
    if id, ok := ctx.Value(requestIDKey).(string); ok {
        return id
    }
    return "unknown"
}

func saveOrder(ctx context.Context, item string) {
    log.Printf("[%s] saving order for %s", requestID(ctx), item) // deep inside the call chain
}

func handleRequest(ctx context.Context, item string) {
    saveOrder(ctx, item)
}

func main() {
    ctx := withRequestID(context.Background()) // "middleware" step
    handleRequest(ctx, "coffee")
}
```
:::
