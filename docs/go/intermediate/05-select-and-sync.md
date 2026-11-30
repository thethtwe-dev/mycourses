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

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
With a mutex:

```go
package main

import (
    "fmt"
    "sync"
)

func main() {
    var (
        mu      sync.Mutex
        counter int
        wg      sync.WaitGroup
    )
    for range 1000 {
        wg.Add(1)
        go func() {
            defer wg.Done()
            mu.Lock()
            counter++
            mu.Unlock()
        }()
    }
    wg.Wait()
    fmt.Println(counter) // always 1000
}
```

With `atomic.Int64` (simpler and faster for a single number):

```go
package main

import (
    "fmt"
    "sync"
    "sync/atomic"
)

func main() {
    var counter atomic.Int64
    var wg sync.WaitGroup
    for range 1000 {
        wg.Add(1)
        go func() {
            defer wg.Done()
            counter.Add(1)
        }()
    }
    wg.Wait()
    fmt.Println(counter.Load()) // always 1000
}
```

The race detector report for the original code shows a `WARNING: DATA RACE` with the two goroutines' stack traces pointing at `counter++`.
:::

::: details Solution 2
```go
package main

import (
    "fmt"
    "math/rand/v2"
    "time"
)

func query(url string) string {
    time.Sleep(time.Duration(rand.IntN(1000)) * time.Millisecond)
    return "response from " + url
}

func firstResponse(urls []string) string {
    ch := make(chan string, len(urls)) // buffered: slower goroutines don't block forever
    for _, u := range urls {
        go func() { ch <- query(u) }()
    }
    return <-ch
}

func main() {
    fmt.Println(firstResponse([]string{"mirror-1", "mirror-2", "mirror-3"}))
}
```

The buffer size matters: with an unbuffered channel, the losing goroutines would wait forever to send — a **goroutine leak**.
:::

::: details Solution 3
<!-- check: file=bank.go -->
```go
// bank.go
package bank

import (
    "errors"
    "sync"
)

var ErrInsufficientFunds = errors.New("insufficient funds")

type Bank struct {
    mu      sync.Mutex
    balance int
}

func (b *Bank) Deposit(amount int) {
    b.mu.Lock()
    defer b.mu.Unlock()
    b.balance += amount
}

func (b *Bank) Withdraw(amount int) error {
    b.mu.Lock()
    defer b.mu.Unlock()
    if amount > b.balance { // check and change under the SAME lock
        return ErrInsufficientFunds
    }
    b.balance -= amount
    return nil
}

func (b *Bank) Balance() int {
    b.mu.Lock()
    defer b.mu.Unlock()
    return b.balance
}
```

<!-- check: file=bank_test.go -->
```go
// bank_test.go
package bank

import (
    "sync"
    "testing"
)

func TestConcurrentDeposits(t *testing.T) {
    var b Bank
    var wg sync.WaitGroup
    for range 100 {
        wg.Add(1)
        go func() {
            defer wg.Done()
            b.Deposit(10)
        }()
    }
    wg.Wait()
    if got := b.Balance(); got != 1000 {
        t.Fatalf("balance = %d; want 1000", got)
    }
}

func TestNeverNegative(t *testing.T) {
    var b Bank
    b.Deposit(50)
    var wg sync.WaitGroup
    for range 100 {
        wg.Add(1)
        go func() {
            defer wg.Done()
            b.Withdraw(1)
        }()
    }
    wg.Wait()
    if got := b.Balance(); got != 0 {
        t.Fatalf("balance = %d; want 0", got)
    }
}
```

Run with `go test -race` — the race detector stays quiet because every access goes through the mutex.
:::
