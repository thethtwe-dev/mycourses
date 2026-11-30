# Context

`context.Context` က **ဖျက်သိမ်းဖို့ signal** တွေ၊ **deadline** တွေနဲ့ request တစ်ခုအတွက်သာ သက်ဆိုင်တဲ့ value တွေကို function call တွေနဲ့ goroutine တွေကြား သယ်ဆောင်ပေးပါတယ်။ Go မှာ I/O လုပ်တဲ့ function တိုင်းနီးပါးက context ကို ပထမဆုံး argument အဖြစ် ယူပါတယ်။

## ဘာကြောင့် လိုအပ်လဲ

HTTP request တစ်ခုက database query တစ်ခုနဲ့ API call နှစ်ခုကို စလိုက်တယ်ဆိုပါစို့။ User က browser ကို ပိတ်လိုက်ရင် အဲဒီအလုပ်အားလုံး ရပ်သင့်ပါတယ်။ "ရပ်!" ဆိုတဲ့ message ကို goroutine တိုင်းဆီ ရောက်အောင် ပို့ပေးတာက context ပါ။

## Context ဆောက်ခြင်း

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

::: warning cancel ကို အမြဲ ခေါ်ပါ
`defer cancel()` က အလုပ်စောစော ပြီးသွားရင်တောင် resource တွေကို ပြန်လွှတ်ပေးပါတယ်။ မေ့သွားရင် `go vet` က သတိပေးပါတယ်။
:::

## Cancellation ကို လေးစားခြင်း

ကြာနိုင်တဲ့ function တစ်ခုက `ctx.Done()` ကို စောင့်ကြည့်သင့်ပါတယ်:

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

Loop ထဲမှာ:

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

## Context က အောက်ကို စီးဆင်းပါတယ်

Context တွေက **သစ်ပင်** (tree) ပုံစံ ဖြစ်ပါတယ်။ Parent ကို cancel လုပ်ရင် သူ့ child အားလုံးကို cancel လုပ်ပါတယ်:

```go
parent, cancelParent := context.WithCancel(context.Background())
child, cancelChild := context.WithTimeout(parent, 10*time.Second)
defer cancelChild()

cancelParent()          // child is cancelled too
<-child.Done()
fmt.Println(child.Err()) // context canceled
```

## Standard library နဲ့ context သုံးခြင်း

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

## Goroutine တွေကို ရပ်ခြင်း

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

### Ctrl+C နှိပ်ရင် သေသေသပ်သပ် ပိတ်ခြင်း (graceful shutdown)

```go
ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
defer stop()

<-ctx.Done()   // blocks until Ctrl+C
fmt.Println("shutting down...")
```

## Context value များ

Context တွေက request ID ဒါမှမဟုတ် login ဝင်ထားတဲ့ user လို request တစ်ခုအတွက် သက်ဆိုင်တဲ့ value တွေကို သယ်ဆောင်နိုင်ပါတယ်:

```go
type ctxKey string

const requestIDKey ctxKey = "requestID"

ctx = context.WithValue(ctx, requestIDKey, "abc-123")

if id, ok := ctx.Value(requestIDKey).(string); ok {
    fmt.Println("request:", id)
}
```

::: danger Context value တွေကို အလွဲသုံး မလုပ်ပါနဲ့
API နယ်နိမိတ်တွေ ဖြတ်ကျော်ရတဲ့ request-scoped data (trace ID၊ auth info) တွေအတွက်ပဲ သုံးပါ။ ရိုးရိုး function parameter တွေကို context ကနေ **ဘယ်တော့မှ** မပို့ပါနဲ့ — dependency တွေကို ဖုံးကွယ်ထားသလို ဖြစ်သွားပါတယ်။
:::

## Context ရဲ့ စည်းမျဉ်းများ

1. `ctx` ကို **ပထမဆုံး parameter** အဖြစ် `ctx` နာမည်နဲ့ ပေးပါ။
2. Context ကို struct ထဲမှာ ဘယ်တော့မှ မသိမ်းပါနဲ့ — call တစ်ခုချင်းဆီ ပေးပါ။
3. `nil` ကို ဘယ်တော့မှ မပေးပါနဲ့ — မသေချာရင် `context.TODO()` ကို သုံးပါ။
4. `defer cancel()` ကို အမြဲ လုပ်ပါ။

## လေ့ကျင့်ခန်းများ

1. HTTP request က `d` ထက် ကြာရင် cancel လုပ်ပေးတဲ့ `fetchWithTimeout(url string, d time.Duration)` ကို ရေးပါ။
2. Program က Ctrl+C ကို မရမချင်း message တွေ print ထုတ်နေတဲ့ worker ၅ ခု စပြီး ရလာရင် အားလုံးကို သေသေသပ်သပ် ရပ်ပါ။
3. Context ထဲကို ကျပန်း request ID တစ်ခု ထည့်ပြီး အောက်ပိုင်း function တစ်ခုမှာ log ထုတ်တဲ့ middleware ပုံစံ code ရေးပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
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

::: details အဖြေ ၂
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

::: details အဖြေ ၃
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
