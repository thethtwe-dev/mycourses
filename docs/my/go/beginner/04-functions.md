# Function များ

## Function ကြေညာခြင်း

```go
func add(a int, b int) int {
    return a + b
}

// parameters of the same type can share the type
func multiply(a, b int) int {
    return a * b
}
```

## Value အများကြီး ပြန်ပေးခြင်း

Go function တွေက value တစ်ခုထက်ပိုပြီး ပြန်ပေးနိုင်ပါတယ်။ Go က error တွေကို ဒီနည်းနဲ့ အသိပေးပါတယ်:

```go
func divide(a, b float64) (float64, error) {
    if b == 0 {
        return 0, errors.New("cannot divide by zero")
    }
    return a / b, nil
}

func main() {
    result, err := divide(10, 0)
    if err != nil {
        fmt.Println("Error:", err)
        return
    }
    fmt.Println(result)
}
```

::: tip Go ရေးဟန်
`value, err := f()` နောက်မှာ `if err != nil { ... }` လိုက်တာက Go မှာ အအသုံးအများဆုံး pattern ပါ။ **Error ကိုင်တွယ်ခြင်း** သင်ခန်းစာမှာ ပိုသင်ရပါမယ်။
:::

### နာမည်ပေးထားတဲ့ return value များ

```go
func minMax(nums []int) (min, max int) {
    min, max = nums[0], nums[0]
    for _, n := range nums {
        if n < min {
            min = n
        }
        if n > max {
            max = n
        }
    }
    return // returns min and max
}
```

နာမည်က အဓိပ္ပာယ် ထပ်ပေးနိုင်တဲ့ function တိုတိုလေးတွေမှာ named return ကို သုံးပါ။ Function ရှည်ရှည်တွေမှာတော့ code ကို လိုက်ဖတ်ရ ခက်စေနိုင်ပါတယ်။

## Variadic function များ

`...` က argument ဘယ်နှစ်ခုမဆို လက်ခံပါတယ်:

```go
func sum(nums ...int) int {
    total := 0
    for _, n := range nums {
        total += n
    }
    return total
}

fmt.Println(sum(1, 2, 3))      // 6
nums := []int{4, 5, 6}
fmt.Println(sum(nums...))      // 15 — spread a slice
```

## Function တွေက value တွေပါ

```go
func apply(nums []int, f func(int) int) []int {
    result := make([]int, 0, len(nums))
    for _, n := range nums {
        result = append(result, f(n))
    }
    return result
}

double := func(x int) int { return x * 2 }
fmt.Println(apply([]int{1, 2, 3}, double))   // [2 4 6]
```

## Closure များ

Function တစ်ခုက သူ့ပတ်ဝန်းကျင်က variable တွေကို ဖမ်းယူထားနိုင်ပါတယ်:

```go
func counter() func() int {
    count := 0
    return func() int {
        count++
        return count
    }
}

next := counter()
fmt.Println(next(), next(), next())   // 1 2 3
```

## defer

`defer` က call တစ်ခုကို **ပတ်ဝန်းကျင် function က return ပြန်တဲ့အခါ** run ဖို့ စီစဉ်ထားပေးပါတယ်။ Cleanup အတွက် သုံးပါတယ်:

```go
func readFile(path string) error {
    f, err := os.Open(path)
    if err != nil {
        return err
    }
    defer f.Close()   // runs when readFile returns, no matter how

    // ... use f ...
    return nil
}
```

Defer လုပ်ထားတဲ့ call အများကြီးက **ပြောင်းပြန်** အစဉ်နဲ့ run ပါတယ် (နောက်ဆုံးဝင်တာ အရင်ထွက် — last in, first out):

```go
func main() {
    defer fmt.Println("1")
    defer fmt.Println("2")
    fmt.Println("start")
}
// start
// 2
// 1
```

## Export လုပ်ထားတာနဲ့ မလုပ်ထားတာ

Go မှာ **စာလုံးအကြီး** နဲ့ စတဲ့ နာမည်ကို တခြား package တွေက မြင်ရပါတယ် (exported)။ စာလုံးအသေးနဲ့ စတဲ့ နာမည်တွေက package အတွင်းမှာပဲ သုံးလို့ရပါတယ်။

```go
func Add(a, b int) int { return a + b } // exported: other packages can call it
func helper()          {}               // unexported: only this package
```

## လေ့ကျင့်ခန်းများ

1. `isPrime(n int) bool` ကို ရေးပြီး 100 အောက် prime ကိန်းအားလုံးကို print ထုတ်ပါ။
2. `stats(nums ...float64) (min, max, avg float64)` ကို ရေးပါ။
3. အသက်က ကိန်းမဟုတ်ရင် ဒါမှမဟုတ် အနုတ်ဖြစ်နေရင် error ပြန်ပေးတဲ့ `parseAge(s string) (int, error)` ကို ရေးပါ။
4. `makeMultiplier(factor int) func(int) int` closure ကို ရေးပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```go
package main

import "fmt"

func isPrime(n int) bool {
    if n < 2 {
        return false
    }
    for d := 2; d*d <= n; d++ {
        if n%d == 0 {
            return false
        }
    }
    return true
}

func main() {
    for n := 2; n < 100; n++ {
        if isPrime(n) {
            fmt.Print(n, " ")
        }
    }
    fmt.Println()
}
```
:::

::: details အဖြေ ၂
```go
package main

import "fmt"

func stats(nums ...float64) (min, max, avg float64) {
    if len(nums) == 0 {
        return 0, 0, 0
    }
    min, max = nums[0], nums[0]
    sum := 0.0
    for _, n := range nums {
        if n < min {
            min = n
        }
        if n > max {
            max = n
        }
        sum += n
    }
    return min, max, sum / float64(len(nums))
}

func main() {
    fmt.Println(stats(4, 8, 15, 16, 23, 42)) // 4 42 18
}
```
:::

::: details အဖြေ ၃
```go
package main

import (
    "errors"
    "fmt"
    "strconv"
)

func parseAge(s string) (int, error) {
    age, err := strconv.Atoi(s)
    if err != nil {
        return 0, fmt.Errorf("age %q is not a number", s)
    }
    if age < 0 {
        return 0, errors.New("age cannot be negative")
    }
    return age, nil
}

func main() {
    for _, input := range []string{"25", "abc", "-3"} {
        age, err := parseAge(input)
        if err != nil {
            fmt.Println("error:", err)
            continue
        }
        fmt.Println("age:", age)
    }
}
```
:::

::: details အဖြေ ၄
```go
package main

import "fmt"

func makeMultiplier(factor int) func(int) int {
    return func(x int) int {
        return x * factor
    }
}

func main() {
    double := makeMultiplier(2)
    triple := makeMultiplier(3)
    fmt.Println(double(10), triple(10)) // 20 30
}
```
:::
