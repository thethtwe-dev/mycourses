# Concurrency Pattern များ

Goroutine၊ channel၊ `select` နဲ့ `context` ကို သိပြီဆိုတော့ တကယ့် program တွေမှာ သုံးရမယ့် pattern တွေအဖြစ် ပေါင်းစပ်ကြည့်ကြရအောင်။

## ၁။ Worker pool

တစ်ပြိုင်နက် run တဲ့ task အရေအတွက်ကို ကန့်သတ်ပါ — ဥပမာ database connection ၁၀,၀၀၀ ကို တစ်ခါတည်း မဖွင့်မိအောင်ပါ။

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

မှတ်ထားရမယ့် ပုံစံ:

```
          ┌─▶ worker 1 ─┐
 jobs ────┼─▶ worker 2 ─┼───▶ results
          └─▶ worker 3 ─┘
```

## ၂။ Pipeline

အဆင့်တွေကို channel တွေနဲ့ ဆက်ပါ။ အဆင့်တိုင်းက ကိုယ်ပိုင် goroutine မှာ run ပါတယ်။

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

ပို့တိုင်း `ctx.Done()` ပါတဲ့ `select` က လက်ခံသူ စောစော ရပ်သွားရင်တောင် ဘယ် goroutine မှ ပိတ်မိမနေအောင် သေချာစေပါတယ်။

## ၃။ Fan-out / fan-in

**Fan-out:** goroutine အများကြီးက channel တစ်ခုတည်းကနေ ဖတ်ပါတယ်။
**Fan-in:** channel အများကြီးကို တစ်ခုတည်းအဖြစ် ပေါင်းပါတယ်။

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

## ၄။ errgroup — task တွေ run ပြီး ပထမဆုံး error မှာ ရပ်ခြင်း

`golang.org/x/sync/errgroup` package က WaitGroup၊ error ကိုင်တွယ်ခြင်းနဲ့ context cancellation ကို ပေါင်းပေးထားပါတယ်:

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

## ၅။ Rate limiting

```go
limiter := time.NewTicker(200 * time.Millisecond)   // 5 per second
defer limiter.Stop()

for _, req := range requests {
    <-limiter.C
    go handle(req)
}
```

ပိုထိန်းချုပ်ချင်ရင် (burst တွေအတွက်) `golang.org/x/time/rate` ကို သုံးပါ။

## ၆။ Buffered channel နဲ့ semaphore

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

## Goroutine leak ကို ရှောင်ခြင်း

Goroutine တစ်ခုက ထာဝရ block ဖြစ်နေရင် — ဘယ်သူမှ မလက်ခံတဲ့ send ဒါမှမဟုတ် ဘယ်သူမှ မပို့တဲ့ receive မှာ — **leak** ဖြစ်ပါတယ်။ Leak ဖြစ်နေတဲ့ goroutine တွေက memory ကို ထာဝရ ဖြုန်းနေပါတယ်။

စစ်ဆေးစာရင်း:
- Goroutine တိုင်းမှာ **ထွက်** ဖို့ နည်းလမ်း ရှင်းရှင်းလင်းလင်း ရှိရမယ်။
- လက်ခံသူ ရပ်သွားနိုင်ရင် send တိုင်းမှာ `ctx.Done()` ပါတဲ့ `select` ရှိရမယ်။
- Channel ရဲ့ ပို့တဲ့ goroutine တွေကို **ဆောက်တဲ့သူ** က channel ကို **ပိတ်** ဖို့ တာဝန်ရှိတယ်။

## လေ့ကျင့်ခန်းများ

1. Worker ၄ ခုသုံးပြီး folder တစ်ခုထဲက file တိုင်းရဲ့ SHA-256 hash ကို တွက်တဲ့ worker pool တစ်ခု ဆောက်ပါ။
2. အဆင့် ၃ ဆင့်ပါတဲ့ pipeline တစ်ခု ဆောက်ပါ: file ထဲက စာကြောင်းတွေ ဖတ် → စာလုံးအကြီး ပြောင်း → စကားလုံး ရေတွက်။
3. `errgroup` ကိုသုံးပြီး URL ၅ ခုကို တစ်ကြိမ်မှာ ၂ ခုစီ ကန့်သတ်ကာ fetch လုပ်ပါ။ URL တစ်ခု မမှန်ရင် ချက်ချင်း fail ဖြစ်အောင် လုပ်ပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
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

::: details အဖြေ ၂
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

::: details အဖြေ ၃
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
