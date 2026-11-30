# Goroutines & Channels

Concurrency is Go's superpower. **Goroutines** run functions concurrently, and **channels** let them communicate safely.

## Goroutines

Put `go` before a function call to run it in a new goroutine:

```go
func say(msg string) {
    for i := 0; i < 3; i++ {
        fmt.Println(msg, i)
        time.Sleep(100 * time.Millisecond)
    }
}

func main() {
    go say("goroutine")   // runs concurrently
    say("main")
}
```

Goroutines are extremely cheap — a few KB of memory each. A program can run **hundreds of thousands** of them.

::: warning main doesn't wait
When `main` returns, the program exits — even if goroutines are still running. You need a way to wait for them.
:::

## Waiting with sync.WaitGroup

```go
import "sync"

func main() {
    var wg sync.WaitGroup

    for i := 1; i <= 3; i++ {
        wg.Add(1)
        go func() {
            defer wg.Done()
            fmt.Println("worker", i)
        }()
    }

    wg.Wait()   // blocks until every Done() has been called
    fmt.Println("all done")
}
```

::: info Loop variables (Go 1.22+)
Since Go 1.22, each loop iteration has its own `i`, so capturing it in a goroutine is safe. In older code you'll see `go func(i int) { ... }(i)`.
:::

## Channels

A channel is a typed pipe. One goroutine sends, another receives.

```go
ch := make(chan string)

go func() {
    ch <- "hello"      // send
}()

msg := <-ch            // receive (waits until a value arrives)
fmt.Println(msg)
```

> "Don't communicate by sharing memory; share memory by communicating." — Go proverb

### Unbuffered vs buffered

```go
unbuf := make(chan int)      // send waits until someone receives
buf := make(chan int, 3)     // send only waits when the buffer is full

buf <- 1
buf <- 2
fmt.Println(len(buf), cap(buf))   // 2 3
```

## Closing and ranging over channels

The sender closes a channel to say "no more values". `range` receives until the channel is closed:

```go
func generate(n int) <-chan int {   // returns a receive-only channel
    out := make(chan int)
    go func() {
        defer close(out)
        for i := 1; i <= n; i++ {
            out <- i
        }
    }()
    return out
}

func main() {
    for v := range generate(5) {
        fmt.Println(v)   // 1 2 3 4 5
    }
}
```

Rules:

- Only the **sender** should close a channel.
- Sending on a closed channel **panics**.
- Receiving from a closed channel returns the zero value immediately. Check with `v, ok := <-ch`.

## Directional channel types

```go
func producer(out chan<- int) { out <- 1 }   // send-only
func consumer(in <-chan int)  { <-in }       // receive-only
```

The compiler then stops you from using a channel the wrong way.

## Collecting results

```go
func square(n int, results chan<- int, wg *sync.WaitGroup) {
    defer wg.Done()
    results <- n * n
}

func main() {
    nums := []int{1, 2, 3, 4, 5}
    results := make(chan int, len(nums))
    var wg sync.WaitGroup

    for _, n := range nums {
        wg.Add(1)
        go square(n, results, &wg)
    }

    wg.Wait()
    close(results)

    sum := 0
    for r := range results {
        sum += r
    }
    fmt.Println(sum)   // 55
}
```

## Deadlocks

If every goroutine is waiting and nothing can proceed, Go stops the program:

```go
ch := make(chan int)
ch <- 1   // nobody is receiving!
// fatal error: all goroutines are asleep - deadlock!
```

## Exercises

1. Start 5 goroutines that each sleep for a random time and then print their ID. Wait for all of them.
2. Write a pipeline: `generate(n)` → `square(in)` → print. Each stage is a goroutine connected by channels.
3. Download (or simulate downloading) 10 URLs concurrently and collect `(url, size)` results through a channel.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
```go
package main

import (
    "fmt"
    "math/rand/v2"
    "sync"
    "time"
)

func main() {
    var wg sync.WaitGroup
    for id := 1; id <= 5; id++ {
        wg.Add(1)
        go func() {
            defer wg.Done()
            time.Sleep(time.Duration(rand.IntN(500)) * time.Millisecond)
            fmt.Println("goroutine", id, "done")
        }()
    }
    wg.Wait()
    fmt.Println("all finished") // order of the lines above changes every run
}
```
:::

::: details Solution 2
```go
package main

import "fmt"

func generate(n int) <-chan int {
    out := make(chan int)
    go func() {
        defer close(out)
        for i := 1; i <= n; i++ {
            out <- i
        }
    }()
    return out
}

func square(in <-chan int) <-chan int {
    out := make(chan int)
    go func() {
        defer close(out)
        for v := range in {
            out <- v * v
        }
    }()
    return out
}

func main() {
    for v := range square(generate(5)) {
        fmt.Println(v) // 1 4 9 16 25
    }
}
```
:::

::: details Solution 3
```go
package main

import (
    "fmt"
    "math/rand/v2"
    "sync"
    "time"
)

type result struct {
    URL  string
    Size int
}

func download(url string) int { // simulated
    time.Sleep(time.Duration(rand.IntN(300)) * time.Millisecond)
    return rand.IntN(100_000)
}

func main() {
    urls := make([]string, 10)
    for i := range urls {
        urls[i] = fmt.Sprintf("https://example.com/page/%d", i+1)
    }

    results := make(chan result)
    var wg sync.WaitGroup
    for _, u := range urls {
        wg.Add(1)
        go func() {
            defer wg.Done()
            results <- result{u, download(u)}
        }()
    }
    go func() {
        wg.Wait()
        close(results)
    }()

    total := 0
    for r := range results {
        fmt.Printf("%-30s %6d bytes\n", r.URL, r.Size)
        total += r.Size
    }
    fmt.Println("total:", total)
}
```
:::
