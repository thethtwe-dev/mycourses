# select၊ Mutex နဲ့ Race Condition များ

## select

`select` က **channel operation အများကြီး** ကို စောင့်ပြီး အရင်အဆင်သင့်ဖြစ်တဲ့ တစ်ခုကို run ပါတယ်။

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

### Timeout များ

```go
select {
case result := <-ch:
    fmt.Println(result)
case <-time.After(2 * time.Second):
    fmt.Println("timeout!")
}
```

### Block မလုပ်တဲ့ operation များ

```go
select {
case msg := <-ch:
    fmt.Println("got", msg)
default:
    fmt.Println("nothing ready, moving on")
}
```

### ထွက်ဖို့ signal ပါတဲ့ ticker loop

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

## Race condition များ

Goroutine နှစ်ခုက variable တစ်ခုတည်းကို ဝင်သုံးပြီး အနည်းဆုံး တစ်ခုက ရေးနေရင် **data race** ဖြစ်ပါတယ်။ ရလဒ်ကို ကြိုမခန့်မှန်းနိုင်ပါဘူး။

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

Go မှာ built-in race detector ပါပါတယ် — မကြာခဏ သုံးပါ:

```bash
go run -race .
go test -race ./...
```

## sync.Mutex

Mutex ("mutual exclusion") က code အပိုင်းတစ်ခုထဲကို တစ်ကြိမ်မှာ goroutine တစ်ခုကိုပဲ ဝင်ခွင့်ပေးပါတယ်။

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

::: tip အကြံပြုချက်
Mutex ကို သူကာကွယ်တဲ့ data နဲ့ ကပ်ထားပါ။ Mutex ပါတဲ့ struct ကို copy မကူးပါနဲ့ — pointer receiver ကို အမြဲ သုံးပါ။
:::

### RWMutex

ရေးတာထက် ဖတ်တာက အများကြီး ပိုများရင် `sync.RWMutex` က ဖတ်သူ အများကြီးကို တပြိုင်နက် ခွင့်ပြုပါတယ်:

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

## တခြား sync tool များ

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

## Channel လား mutex လား?

| ဒီလိုဆိုရင် channel သုံးပါ... | ဒီလိုဆိုရင် mutex သုံးပါ... |
|---|---|
| Goroutine တွေကြား data ပိုင်ဆိုင်မှုကို လွှဲပြောင်းတာ | မျှသုံးတဲ့ state (cache၊ counter) ကို ကာကွယ်တာ |
| အဆင့်တွေကို ညှိနှိုင်းတာ (pipeline၊ worker pool) | Critical section က သေးပြီး ရိုးရှင်းတယ် |
| Event တွေကို အချက်ပြတာ (done၊ cancel) | |

## လေ့ကျင့်ခန်းများ

1. Race ဖြစ်နေတဲ့ counter ကို `go run -race .` နဲ့ run ပြီး report ကို ဖတ်ပါ။ ပြီးရင် `Mutex` နဲ့ တစ်ခါ၊ `atomic.Int64` နဲ့ တစ်ခါ ပြင်ပါ။
2. URL အားလုံးကို တပြိုင်နက် query လုပ်ပြီး အရင်ဖြေတဲ့ တစ်ခုကို ပြန်ပေးတဲ့ `firstResponse(urls []string) string` ကို ရေးပါ (ကျပန်း sleep နဲ့ simulate လုပ်ပါ)။
3. `Deposit`, `Withdraw` နဲ့ `Balance` ပါတဲ့ thread-safe `Bank` တစ်ခု ဆောက်ပြီး goroutine ၁၀၀ နဲ့ တပြိုင်နက် test လုပ်ပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
Mutex နဲ့:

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

`atomic.Int64` နဲ့ (ကိန်းတစ်ခုတည်းအတွက် ပိုရိုးရှင်းပြီး ပိုမြန်ပါတယ်):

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

မူရင်း code အတွက် race detector report မှာ `WARNING: DATA RACE` နဲ့အတူ `counter++` ကို ညွှန်ပြနေတဲ့ goroutine နှစ်ခုရဲ့ stack trace တွေ ပြပါတယ်။
:::

::: details အဖြေ ၂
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

Buffer အရွယ်အစားက အရေးကြီးပါတယ်: unbuffered channel ဆိုရင် ရှုံးတဲ့ goroutine တွေက ပို့ဖို့ ထာဝရ စောင့်နေပါလိမ့်မယ် — ဒါကို **goroutine leak** လို့ ခေါ်ပါတယ်။
:::

::: details အဖြေ ၃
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

`go test -race` နဲ့ run ပါ — access တိုင်းက mutex ကို ဖြတ်သွားတာမို့ race detector က ဘာမှ မပြောပါဘူး။
:::
