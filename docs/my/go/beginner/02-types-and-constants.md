# Type နဲ့ Constant များ

Go က **statically typed** language ပါ: value တိုင်းမှာ program compile လုပ်ချိန်ကတည်းက သိနေတဲ့ type ရှိပါတယ်။

## အခြေခံ type များ

| Type | ဥပမာ | မှတ်ချက် |
|---|---|---|
| `int`, `int8`…`int64` | `42`, `-7` | ခေတ်မီ စက်တွေမှာ `int` က 64-bit ပါ |
| `uint`, `uint8`…`uint64` | `255` | အနုတ်မဟုတ်တဲ့ ကိန်းသာ |
| `float64`, `float32` | `3.14` | Default အနေနဲ့ `float64` ကို သုံးပါ |
| `string` | `"hello"` | ပြင်လို့မရ (immutable)၊ UTF-8 |
| `bool` | `true`, `false` | |
| `byte` | `'a'` | `uint8` ရဲ့ နာမည်တစ်မျိုး (alias) |
| `rune` | `'မ'` | `int32` ရဲ့ alias — Unicode character တစ်လုံး |

## သင်္ချာ တွက်ချက်ခြင်း

```go
a, b := 17, 5
fmt.Println(a+b, a-b, a*b)  // 22 12 85
fmt.Println(a / b)          // 3   — integer division!
fmt.Println(a % b)          // 2
fmt.Println(17.0 / 5)       // 3.4

x := 10
x += 5   // 15
x++      // 16 (x++ is a statement, not an expression)
```

## အလိုအလျောက် ပြောင်းမပေးပါ

Go က type တစ်ခုကနေ တစ်ခုကို ကိုယ့်အစား ဘယ်တော့မှ မပြောင်းပေးပါဘူး — ကိုယ်တိုင် ရှင်းရှင်းလင်းလင်း ပြောင်းရပါမယ်:

```go
var count int = 3
var price float64 = 2.5

// total := count * price          // ❌ compile error: mismatched types
total := float64(count) * price    // ✅ 7.5
fmt.Println(total)

f := 9.99
n := int(f)                        // 9 — truncates (not rounded)
```

## String နဲ့ ကိန်းများ

`strconv` package ကို သုံးပါ:

```go
import "strconv"

s := strconv.Itoa(42)            // int → "42"
n, err := strconv.Atoi("123")    // "123" → 123
if err != nil {
    fmt.Println("not a number")
}
f, _ := strconv.ParseFloat("3.14", 64)
b, _ := strconv.ParseBool("true")
```

::: info `_` blank identifier
`_` က မလိုတဲ့ value ကို လွှင့်ပစ်ပါတယ်။ ဒီမှာ error ကို လျစ်လျူရှုထားပါတယ် — fail မဖြစ်နိုင်ဘူးလို့ သေချာမှသာ ဒီလိုလုပ်ပါ။
:::

## String၊ byte နဲ့ rune များ

Go string တစ်ခုက **byte** တွေ (UTF-8) အစဉ်လိုက် စီထားတာပါ။ English စာလုံးတွေက 1 byte ဖြစ်ပေမဲ့ မြန်မာ character တွေက တစ်လုံးကို 3 byte စီ ယူပါတယ်။

```go
s := "Go မြန်မာ"
fmt.Println(len(s))                    // 21 — bytes, not characters!
fmt.Println(len([]rune(s)))            // 9  — characters (runes)

for i, r := range s {                  // range over a string gives runes
    fmt.Printf("%d: %c\n", i, r)
}
```

`strings` package ထဲက အသုံးဝင်တဲ့ function များ:

```go
import "strings"

strings.ToUpper("go")                  // "GO"
strings.Contains("golang", "lang")     // true
strings.Split("a,b,c", ",")            // [a b c]
strings.Join([]string{"a", "b"}, "-")  // "a-b"
strings.TrimSpace("  hi  ")            // "hi"
strings.Replace("aaa", "a", "b", 2)    // "bba"
strings.Fields("  go   is fun ")       // [go is fun]
```

String ရှည်ရှည်တွေကို ထိထိရောက်ရောက် ဆောက်ဖို့ `strings.Builder` ကို သုံးပါ:

```go
var sb strings.Builder
for i := 0; i < 3; i++ {
    fmt.Fprintf(&sb, "item%d ", i)
}
fmt.Println(sb.String())   // item0 item1 item2
```

## Constant များ

```go
const Pi = 3.14159
const AppName = "My Courses"

const (
    StatusOK       = 200
    StatusNotFound = 404
)
```

Constant တွေကို compile time မှာ ပုံသေ သတ်မှတ်ပြီး ပြောင်းလို့ မရပါဘူး။

### iota — အလိုအလျောက် တိုးသွားတဲ့ constant များ

`iota` က 0 ကနေ စပြီး `const` block ရဲ့ စာကြောင်းတိုင်းမှာ 1 စီ တိုးသွားပါတယ်။ ဒါက Go မှာ enum ဆောက်တဲ့ နည်းလမ်းပါ:

```go
type Weekday int

const (
    Sunday Weekday = iota  // 0
    Monday                 // 1
    Tuesday                // 2
    Wednesday              // 3
)

const (
    _  = iota             // skip 0
    KB = 1 << (10 * iota) // 1 << 10 = 1024
    MB                    // 1 << 20
    GB                    // 1 << 30
)
```

## ကိုယ်ပိုင် type များ

ရှိပြီးသား type တစ်ခုကို အခြေခံပြီး type အသစ် ဆောက်လို့ ရပါတယ်:

```go
type Celsius float64
type Fahrenheit float64

func toF(c Celsius) Fahrenheit {
    return Fahrenheit(c*9/5 + 32)
}
```

အခုဆိုရင် `Celsius` နဲ့ `Fahrenheit` ကို မတော်တဆ ရောသုံးမိရင် compiler က တားပေးပါလိမ့်မယ်။

## လေ့ကျင့်ခန်းများ

1. စက္ကန့်အရေအတွက်ကို `int` အဖြစ် ယူပြီး နာရီ၊ မိနစ်နဲ့ စက္ကန့်အဖြစ် print ထုတ်ပါ။
2. String `"250"` ကို int ပြောင်းပြီး 50 ပေါင်းကာ string ကို ပြန်ပြောင်းပါ။
3. `"မင်္ဂလာပါ"` ထဲက character (rune) အရေအတွက်ကို ရေတွက်ပြီး `len()` နဲ့ နှိုင်းယှဉ်ပါ။
4. `iota` ကိုသုံးပြီး `Small`, `Medium`, `Large` constant တွေပါတဲ့ `Size` type တစ်ခု သတ်မှတ်ပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```go
package main

import "fmt"

func main() {
    var total int
    fmt.Print("Seconds: ")
    fmt.Scan(&total)

    hours := total / 3600
    minutes := total % 3600 / 60
    seconds := total % 60
    fmt.Printf("%d hours %d minutes %d seconds\n", hours, minutes, seconds)
}
```
:::

::: details အဖြေ ၂
```go
package main

import (
    "fmt"
    "strconv"
)

func main() {
    n, err := strconv.Atoi("250")
    if err != nil {
        fmt.Println("not a number:", err)
        return
    }
    s := strconv.Itoa(n + 50)
    fmt.Printf("%q\n", s) // "300"
}
```
:::

::: details အဖြေ ၃
```go
package main

import (
    "fmt"
    "unicode/utf8"
)

func main() {
    s := "မင်္ဂလာပါ"
    fmt.Println(len(s))                    // 27 bytes
    fmt.Println(len([]rune(s)))            // 9 runes
    fmt.Println(utf8.RuneCountInString(s)) // 9 — same, without allocating a slice
}
```

မြန်မာ code point တစ်ခုစီက UTF-8 မှာ 3 byte ယူတာမို့ `len()` (byte အရေအတွက်) က rune အရေအတွက်ရဲ့ ၃ ဆ ဖြစ်ပါတယ်။ *မျက်စိနဲ့မြင်ရတဲ့* အက္ခရာတစ်လုံး (syllable) က rune အများကြီး ဖြစ်နိုင်တာကိုလည်း သတိပြုပါ။
:::

::: details အဖြေ ၄
```go
package main

import "fmt"

type Size int

const (
    Small Size = iota
    Medium
    Large
)

func (s Size) String() string {
    return [...]string{"Small", "Medium", "Large"}[s]
}

func main() {
    fmt.Println(Small, Medium, Large)     // Small Medium Large
    fmt.Println(int(Small), int(Large))   // 0 2
}
```
:::
