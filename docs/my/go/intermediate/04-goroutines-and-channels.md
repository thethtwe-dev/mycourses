# Goroutine နဲ့ Channel များ

Concurrency က Go ရဲ့ စွမ်းအားထူးပါ။ **Goroutine** တွေက function တွေကို တပြိုင်နက် run ပေးပြီး **channel** တွေက သူတို့ကို ဘေးကင်းစွာ ဆက်သွယ်နိုင်အောင် လုပ်ပေးပါတယ်။

## Goroutine များ

Function call ရှေ့မှာ `go` ထည့်လိုက်ရင် goroutine အသစ်တစ်ခုမှာ run ပါတယ်:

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

Goroutine တွေက အရမ်းသက်သာပါတယ် — တစ်ခုကို memory KB အနည်းငယ်ပဲ ယူပါတယ်။ Program တစ်ခုက goroutine **သိန်းနဲ့ချီ** run နိုင်ပါတယ်။

::: warning main က မစောင့်ပါဘူး
`main` return ပြန်တာနဲ့ goroutine တွေ run နေဆဲ ဖြစ်နေရင်တောင် program ပိတ်သွားပါတယ်။ သူတို့ကို စောင့်ဖို့ နည်းလမ်း လိုပါတယ်။
:::

## sync.WaitGroup နဲ့ စောင့်ခြင်း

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

::: info Loop variable များ (Go 1.22+)
Go 1.22 ကစပြီး loop တစ်ပတ်တိုင်းမှာ ကိုယ်ပိုင် `i` ရှိတာမို့ goroutine ထဲမှာ ဖမ်းယူတာ ဘေးကင်းပါတယ်။ Code အဟောင်းတွေမှာ `go func(i int) { ... }(i)` ကို တွေ့ရပါလိမ့်မယ်။
:::

## Channel များ

Channel ဆိုတာ type သတ်မှတ်ထားတဲ့ ပိုက်လိုင်းတစ်ခုပါ။ Goroutine တစ်ခုက ပို့ပြီး နောက်တစ်ခုက လက်ခံပါတယ်။

```go
ch := make(chan string)

go func() {
    ch <- "hello"      // send
}()

msg := <-ch            // receive (waits until a value arrives)
fmt.Println(msg)
```

> "Memory ကို မျှသုံးပြီး ဆက်သွယ်မနေနဲ့၊ ဆက်သွယ်ခြင်းနဲ့ memory ကို မျှသုံးပါ။" — Go စကားပုံ

### Unbuffered နဲ့ buffered

```go
unbuf := make(chan int)      // send waits until someone receives
buf := make(chan int, 3)     // send only waits when the buffer is full

buf <- 1
buf <- 2
fmt.Println(len(buf), cap(buf))   // 2 3
```

## Channel ကို ပိတ်ခြင်းနဲ့ range ပတ်ခြင်း

ပို့တဲ့သူက "value မရှိတော့ဘူး" လို့ ပြောဖို့ channel ကို ပိတ်ပါတယ်။ `range` က channel မပိတ်မချင်း လက်ခံနေပါတယ်:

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

စည်းမျဉ်းများ:

- **ပို့တဲ့သူ** ကပဲ channel ကို ပိတ်သင့်ပါတယ်။
- ပိတ်ထားတဲ့ channel ကို ပို့ရင် **panic** ဖြစ်ပါတယ်။
- ပိတ်ထားတဲ့ channel ကနေ လက်ခံရင် zero value ကို ချက်ချင်း ပြန်ပေးပါတယ်။ `v, ok := <-ch` နဲ့ စစ်ပါ။

## ဦးတည်ချက်ပါတဲ့ channel type များ

```go
func producer(out chan<- int) { out <- 1 }   // send-only
func consumer(in <-chan int)  { <-in }       // receive-only
```

ဒါဆိုရင် channel ကို မှားသုံးမိတာကို compiler က တားပေးပါတယ်။

## ရလဒ်တွေ စုဆောင်းခြင်း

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

## Deadlock များ

Goroutine အားလုံး စောင့်နေပြီး ဘာမှ ရှေ့ဆက်မသွားနိုင်တော့ရင် Go က program ကို ရပ်လိုက်ပါတယ်:

```go
ch := make(chan int)
ch <- 1   // nobody is receiving!
// fatal error: all goroutines are asleep - deadlock!
```

## လေ့ကျင့်ခန်းများ

1. ကျပန်းအချိန် အိပ်ပြီးမှ ကိုယ့် ID ကို print ထုတ်တဲ့ goroutine ၅ ခု စပါ။ အားလုံးကို စောင့်ပါ။
2. Pipeline တစ်ခု ရေးပါ: `generate(n)` → `square(in)` → print။ အဆင့်တိုင်းက channel တွေနဲ့ ချိတ်ထားတဲ့ goroutine ဖြစ်ရပါမယ်။
3. URL ၁၀ ခုကို တပြိုင်နက် download လုပ် (ဒါမှမဟုတ် download လုပ်သလို simulate လုပ်) ပြီး `(url, size)` ရလဒ်တွေကို channel ကနေ စုပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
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

::: details အဖြေ ၂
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

::: details အဖြေ ၃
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
