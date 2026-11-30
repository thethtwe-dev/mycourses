# Concurrency Patterns

Now that you know goroutines, channels, `select` and `context`, let's combine them into patterns you'll use in real programs.

## 1. Worker pool

Limit how many tasks run at the same time — e.g. don't open 10,000 database connections at once.

```go
type Job struct {
    ID  int
    URL string
}

type Result struct {
    JobID int
    Size  int
    Err   error
}

func worker(ctx context.Context, jobs <-chan Job, results chan<- Result) {
    for job := range jobs {
        select {
        case <-ctx.Done():
            return
        default:
        }
        time.Sleep(100 * time.Millisecond) // pretend to fetch job.URL
        results <- Result{JobID: job.ID, Size: len(job.URL)}
    }
}

func main() {
    ctx := context.Background()
    jobs := make(chan Job)
    results := make(chan Result)

    const numWorkers = 3
    var wg sync.WaitGroup
    for range numWorkers {
        wg.Add(1)
        go func() {
            defer wg.Done()
            worker(ctx, jobs, results)
        }()
    }

    // send jobs
    go func() {
        defer close(jobs)
        for i := 1; i <= 10; i++ {
            jobs <- Job{ID: i, URL: fmt.Sprintf("https://example.com/%d", i)}
        }
    }()

    // close results once all workers finish
    go func() {
        wg.Wait()
        close(results)
    }()

    for r := range results {
        fmt.Printf("job %d → %d bytes\n", r.JobID, r.Size)
    }
}
```

The shape to remember:

```
          ┌─▶ worker 1 ─┐
 jobs ────┼─▶ worker 2 ─┼───▶ results
          └─▶ worker 3 ─┘
```

## 2. Pipeline

Connect stages with channels. Each stage runs in its own goroutine.

```go
func gen(ctx context.Context, nums ...int) <-chan int {
    out := make(chan int)
    go func() {
        defer close(out)
        for _, n := range nums {
            select {
            case out <- n:
            case <-ctx.Done():
                return
            }
        }
    }()
    return out
}

func square(ctx context.Context, in <-chan int) <-chan int {
    out := make(chan int)
    go func() {
        defer close(out)
        for n := range in {
            select {
            case out <- n * n:
            case <-ctx.Done():
                return
            }
        }
    }()
    return out
}

func main() {
    ctx, cancel := context.WithCancel(context.Background())
    defer cancel()

    for v := range square(ctx, square(ctx, gen(ctx, 1, 2, 3))) {
        fmt.Println(v)   // 1 16 81
    }
}
```

The `select` with `ctx.Done()` on every send makes sure no goroutine is left stuck if the consumer stops early.

## 3. Fan-out / fan-in

**Fan-out:** several goroutines read from the same channel.
**Fan-in:** merge several channels into one.

```go
func merge[T any](ctx context.Context, channels ...<-chan T) <-chan T {
    out := make(chan T)
    var wg sync.WaitGroup
    for _, ch := range channels {
        wg.Add(1)
        go func() {
            defer wg.Done()
            for v := range ch {
                select {
                case out <- v:
                case <-ctx.Done():
                    return
                }
            }
        }()
    }
    go func() {
        wg.Wait()
        close(out)
    }()
    return out
}

// fan out to 3 squarers, then fan in
in := gen(ctx, 1, 2, 3, 4, 5, 6)
c1, c2, c3 := square(ctx, in), square(ctx, in), square(ctx, in)
for v := range merge(ctx, c1, c2, c3) {
    fmt.Println(v)   // order is not guaranteed
}
```

## 4. errgroup — run tasks, stop on first error

The `golang.org/x/sync/errgroup` package combines a WaitGroup, error handling and context cancellation:

```bash
go get golang.org/x/sync/errgroup
```

```go
import "golang.org/x/sync/errgroup"

func fetchAll(ctx context.Context, urls []string) ([]string, error) {
    g, ctx := errgroup.WithContext(ctx)
    g.SetLimit(4)                          // at most 4 at once
    results := make([]string, len(urls))

    for i, url := range urls {
        g.Go(func() error {
            req, err := http.NewRequestWithContext(ctx, "GET", url, nil)
            if err != nil {
                return err
            }
            resp, err := http.DefaultClient.Do(req)
            if err != nil {
                return fmt.Errorf("fetch %s: %w", url, err)
            }
            defer resp.Body.Close()
            results[i] = resp.Status       // each goroutine writes its own index — no race
            return nil
        })
    }

    if err := g.Wait(); err != nil {      // first error; ctx is cancelled for the rest
        return nil, err
    }
    return results, nil
}
```

## 5. Rate limiting

```go
limiter := time.NewTicker(200 * time.Millisecond)   // 5 per second
defer limiter.Stop()

for _, req := range requests {
    <-limiter.C
    go handle(req)
}
```

For more control (bursts), use `golang.org/x/time/rate`.

## 6. Semaphore with a buffered channel

```go
sem := make(chan struct{}, 3)   // max 3 at once

for _, task := range tasks {
    sem <- struct{}{}            // acquire (blocks when 3 are running)
    go func() {
        defer func() { <-sem }() // release
        run(task)
    }()
}
```

## Avoiding goroutine leaks

A goroutine **leaks** when it blocks forever — on a send nobody receives, or a receive nobody sends. Leaked goroutines waste memory forever.

Checklist:
- Every goroutine has a clear way to **exit**.
- Every send has a `select` with `ctx.Done()` if the receiver might stop.
- Whoever **creates** a channel's sending goroutines is responsible for **closing** it.

## Exercises

1. Build a worker pool that computes SHA-256 hashes of every file in a folder using 4 workers.
2. Build a 3-stage pipeline: read lines from a file → convert to uppercase → count words.
3. Use `errgroup` to fetch 5 URLs with a limit of 2 at a time, and make it fail fast if one URL is invalid.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
```go
package main

import (
    "crypto/sha256"
    "fmt"
    "io"
    "os"
    "path/filepath"
    "sync"
)

type result struct {
    path string
    hash string
    err  error
}

func hashFile(path string) (string, error) {
    f, err := os.Open(path)
    if err != nil {
        return "", err
    }
    defer f.Close()
    h := sha256.New()
    if _, err := io.Copy(h, f); err != nil {
        return "", err
    }
    return fmt.Sprintf("%x", h.Sum(nil)), nil
}

func main() {
    dir := "."
    paths := make(chan string)
    results := make(chan result)

    var wg sync.WaitGroup
    for range 4 { // 4 workers
        wg.Add(1)
        go func() {
            defer wg.Done()
            for p := range paths {
                h, err := hashFile(p)
                results <- result{p, h, err}
            }
        }()
    }

    go func() {
        defer close(paths)
        filepath.WalkDir(dir, func(p string, d os.DirEntry, err error) error {
            if err == nil && !d.IsDir() {
                paths <- p
            }
            return nil
        })
    }()

    go func() {
        wg.Wait()
        close(results)
    }()

    for r := range results {
        if r.err != nil {
            fmt.Println("error:", r.path, r.err)
            continue
        }
        fmt.Printf("%s  %s\n", r.hash[:16], r.path)
    }
}
```
:::

::: details Solution 2
```go
package main

import (
    "bufio"
    "fmt"
    "os"
    "strings"
)

func readLines(path string) <-chan string {
    out := make(chan string)
    go func() {
        defer close(out)
        f, err := os.Open(path)
        if err != nil {
            fmt.Println(err)
            return
        }
        defer f.Close()
        sc := bufio.NewScanner(f)
        for sc.Scan() {
            out <- sc.Text()
        }
    }()
    return out
}

func toUpper(in <-chan string) <-chan string {
    out := make(chan string)
    go func() {
        defer close(out)
        for line := range in {
            out <- strings.ToUpper(line)
        }
    }()
    return out
}

func countWords(in <-chan string) map[string]int {
    counts := map[string]int{}
    for line := range in {
        for _, w := range strings.Fields(line) {
            counts[w]++
        }
    }
    return counts
}

func main() {
    counts := countWords(toUpper(readLines("input.txt")))
    fmt.Println(counts)
}
```
:::

::: details Solution 3
```go
package main

import (
    "context"
    "fmt"
    "net/http"

    "golang.org/x/sync/errgroup"
)

func fetchAll(ctx context.Context, urls []string) error {
    g, ctx := errgroup.WithContext(ctx)
    g.SetLimit(2) // at most 2 requests at a time

    for _, url := range urls {
        g.Go(func() error {
            req, err := http.NewRequestWithContext(ctx, http.MethodGet, url, nil)
            if err != nil {
                return fmt.Errorf("bad url %q: %w", url, err) // fails fast, cancels ctx
            }
            resp, err := http.DefaultClient.Do(req)
            if err != nil {
                return err
            }
            resp.Body.Close()
            fmt.Println(resp.Status, url)
            return nil
        })
    }
    return g.Wait()
}

func main() {
    err := fetchAll(context.Background(), []string{
        "https://go.dev", "https://example.com", "://not-a-url",
        "https://github.com", "https://pkg.go.dev",
    })
    fmt.Println("error:", err)
}
```
:::
