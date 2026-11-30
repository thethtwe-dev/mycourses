# select, Mutex & Race Conditions

## select

`select` waits on **several channel operations** and runs whichever is ready first.

```go
func main() {
    fast := make(chan string)
    slow := make(chan string)

    go func() { time.Sleep(100 * time.Millisecond); fast <- "fast" }()
    go func() { time.Sleep(time.Second); slow <- "slow" }()

    for range 2 {
        select {
        case msg := <-fast:
            fmt.Println(msg)
        case msg := <-slow:
            fmt.Println(msg)
        }
    }
}
```

### Timeouts

```go
select {
case result := <-ch:
    fmt.Println(result)
case <-time.After(2 * time.Second):
    fmt.Println("timeout!")
}
```

### Non-blocking operations

```go
select {
case msg := <-ch:
    fmt.Println("got", msg)
default:
    fmt.Println("nothing ready, moving on")
}
```

### A ticker loop with a quit signal

```go
ticker := time.NewTicker(500 * time.Millisecond)
defer ticker.Stop()
done := make(chan struct{})

go func() {
    time.Sleep(2 * time.Second)
    close(done)            // closing broadcasts to every receiver
}()

for {
    select {
    case t := <-ticker.C:
        fmt.Println("tick", t.Format("15:04:05.000"))
    case <-done:
        fmt.Println("stopped")
        return
    }
}
```

## Race conditions

When two goroutines access the same variable and at least one writes, you have a **data race**. The result is unpredictable.

```go
counter := 0
var wg sync.WaitGroup
for range 1000 {
    wg.Add(1)
    go func() {
        defer wg.Done()
        counter++          // ❌ read-modify-write is not atomic
    }()
}
wg.Wait()
fmt.Println(counter)       // often less than 1000!
```

Go has a built-in race detector — use it often:

```bash
go run -race .
go test -race ./...
```

## sync.Mutex

A mutex ("mutual exclusion") lets only one goroutine into a section of code at a time.

```go
type SafeCounter struct {
    mu sync.Mutex
    m  map[string]int
}

func (c *SafeCounter) Inc(key string) {
    c.mu.Lock()
    defer c.mu.Unlock()
    c.m[key]++
}

func (c *SafeCounter) Get(key string) int {
    c.mu.Lock()
    defer c.mu.Unlock()
    return c.m[key]
}
```

::: tip
Keep the mutex next to the data it protects, and don't copy a struct that contains a mutex — always use a pointer receiver.
:::

### RWMutex

If reads are much more common than writes, `sync.RWMutex` allows many readers at once:

```go
type Cache struct {
    mu   sync.RWMutex
    data map[string]string
}

func (c *Cache) Get(k string) (string, bool) {
    c.mu.RLock()
    defer c.mu.RUnlock()
    v, ok := c.data[k]
    return v, ok
}

func (c *Cache) Set(k, v string) {
    c.mu.Lock()
    defer c.mu.Unlock()
    c.data[k] = v
}
```

## Other sync tools

```go
// sync/atomic — fast counters without a mutex
var hits atomic.Int64
hits.Add(1)
fmt.Println(hits.Load())

// sync.Once — run something exactly once (e.g. lazy setup)
var once sync.Once
once.Do(func() { fmt.Println("init") })
once.Do(func() { fmt.Println("init") })   // ignored
```

## Channels or mutexes?

| Use channels when... | Use a mutex when... |
|---|---|
| Passing ownership of data between goroutines | Protecting shared state (a cache, a counter) |
| Coordinating stages (pipelines, worker pools) | The critical section is small and simple |
| Signalling events (done, cancel) | |

## Exercises

1. Run the racy counter with `go run -race .` and read the report. Then fix it with a `Mutex`, and again with `atomic.Int64`.
2. Write `firstResponse(urls []string) string` that queries all URLs concurrently and returns whichever answers first (simulate with random sleeps).
3. Build a thread-safe `Bank` with `Deposit`, `Withdraw` and `Balance`, and test it with 100 concurrent goroutines.
