# Array နဲ့ Slice များ

## Array များ

Array မှာ **ပုံသေ အရွယ်အစား** ရှိပြီး အဲဒါက သူ့ type ရဲ့ အစိတ်အပိုင်း ဖြစ်ပါတယ်။

```go
var scores [3]int              // [0 0 0]
scores[0] = 90
primes := [5]int{2, 3, 5, 7, 11}
fmt.Println(len(primes))       // 5
```

`[3]int` နဲ့ `[5]int` က **မတူတဲ့ type** တွေပါ။ ဒါကြောင့် array ကို တိုက်ရိုက် သုံးတာ ရှားပါတယ် — **slice** ကိုပဲ အမြဲနီးပါး သုံးရပါလိမ့်မယ်။

## Slice များ

Slice ဆိုတာ item list တစ်ခုကို ကြည့်တဲ့၊ ပြောင်းလွယ်ပြင်လွယ်ရှိပြီး ကြီးထွားနိုင်တဲ့ view တစ်ခုပါ။

```go
fruits := []string{"apple", "banana"}   // no size inside []
fruits = append(fruits, "mango")
fmt.Println(fruits, len(fruits))        // [apple banana mango] 3
```

::: warning `append` ရဲ့ ရလဒ်ကို အမြဲ assign လုပ်ပါ
`append` က underlying array အသစ် ဆောက်နိုင်တာမို့ `s = append(s, x)` လို့ ရေးရပါမယ်။
:::

### Slicing

```go
nums := []int{10, 20, 30, 40, 50}
fmt.Println(nums[1:3])   // [20 30]   — start included, end excluded
fmt.Println(nums[:2])    // [10 20]
fmt.Println(nums[3:])    // [40 50]
```

### make၊ length နဲ့ capacity

```go
s := make([]int, 0, 10)   // length 0, capacity 10
fmt.Println(len(s), cap(s))
```

- **length** — slice ထဲမှာ အခု item ဘယ်နှခု ရှိလဲ
- **capacity** — Go က array ပိုကြီးကြီး ထပ်ယူ (allocate) မလုပ်ရခင် item ဘယ်နှခု ဆံ့လဲ

Item ဘယ်လောက် ထည့်မလဲ အကြမ်းဖျင်း သိရင် ထပ်ခါထပ်ခါ copy ကူးတာ မဖြစ်အောင် capacity ကို ကြိုယူထားပါ။

### Slice တွေ အတွင်းပိုင်းမှာ ဘယ်လိုအလုပ်လုပ်လဲ

Slice ဆိုတာ struct သေးသေးလေး တစ်ခုပါ: array ကို ညွှန်တဲ့ **pointer**၊ **length** နဲ့ **capacity**။

```
 slice  ┌──────┬─────┬─────┐
        │ ptr  │ len │ cap │
        └──┬───┴─────┴─────┘
           ▼
 array  [ 10 | 20 | 30 | 40 | 50 ]
```

ဆိုလိုတာက slice နှစ်ခုက data တစ်ခုတည်းကို မျှသုံးနေနိုင်ပါတယ်:

```go
a := []int{1, 2, 3, 4}
b := a[1:3]         // [2 3] — shares a's array
b[0] = 99
fmt.Println(a)      // [1 99 3 4]  😮 a changed too!
```

သီးခြား copy တစ်ခု လိုချင်ရင်:

```go
c := make([]int, len(a))
copy(c, a)
// or: c := slices.Clone(a)
```

### Item တစ်ခု ဖယ်ခြင်း

```go
s := []int{1, 2, 3, 4, 5}
i := 2
s = append(s[:i], s[i+1:]...)   // remove index 2 → [1 2 4 5]

// or with the slices package (Go 1.21+):
s = slices.Delete(s, 0, 1)      // remove index 0 → [2 4 5]
```

## slices package

```go
import "slices"

nums := []int{5, 2, 9, 1}
slices.Sort(nums)                       // [1 2 5 9]
fmt.Println(slices.Contains(nums, 9))   // true
fmt.Println(slices.Index(nums, 5))      // 2
fmt.Println(slices.Max(nums))           // 9
slices.Reverse(nums)                    // [9 5 2 1]
```

ကိုယ်ပိုင် စည်းမျဉ်းနဲ့ စီခြင်း:

```go
people := []struct {
    Name string
    Age  int
}{{"Su", 25}, {"Aung", 30}, {"Hla", 22}}

slices.SortFunc(people, func(a, b struct {
    Name string
    Age  int
}) int {
    return a.Age - b.Age
})
```

(Anonymous struct ကြောင့် ရှည်နေတာပါ — **Struct** သင်ခန်းစာပြီးရင် နာမည်ပေးလို့ ရပါပြီ။)

## 2D slice များ

```go
grid := [][]int{
    {1, 2, 3},
    {4, 5, 6},
}
fmt.Println(grid[1][2])   // 6

for _, row := range grid {
    for _, v := range row {
        fmt.Print(v, " ")
    }
    fmt.Println()
}
```

## nil slice များ

```go
var s []int          // nil slice: len 0, no allocation
fmt.Println(s == nil, len(s))   // true 0
s = append(s, 1)     // works fine
```

nil slice က slice ဗလာနဲ့ နည်းလမ်းတိုင်းနီးပါး အတူတူ အလုပ်လုပ်ပါတယ် — `append` ဒါမှမဟုတ် `range` မလုပ်ခင် `nil` ဖြစ်မဖြစ် စစ်စရာ မလိုပါဘူး။

## လေ့ကျင့်ခန်းများ

1. Input ကို မပြင်ဘဲ ပြောင်းပြန်လှန်ထားတဲ့ slice အသစ်ကို ပြန်ပေးတဲ့ `reverse(s []int) []int` ကို ရေးပါ။
2. အစဉ်ကို ထိန်းထားရင်း ထပ်နေတာတွေကို ဖယ်ပေးတဲ့ `unique(s []string) []string` ကို ရေးပါ။
3. Slice ကို အုပ်စုတွေအဖြစ် ခွဲပေးတဲ့ `chunk(s []int, size int) [][]int` ကို ရေးပါ။
4. စမ်းသပ်ကြည့်ပါ: loop ထဲမှာ slice ကို append လုပ်ပြီး append တစ်ခါတိုင်း `len` နဲ့ `cap` ကို print ထုတ်ပါ။ ဘယ်လို pattern တွေ့ရလဲ?

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```go
func reverse(s []int) []int {
    out := make([]int, len(s))
    for i, v := range s {
        out[len(s)-1-i] = v
    }
    return out
}
```
:::

::: details အဖြေ ၂
```go
func unique(s []string) []string {
    seen := map[string]bool{}
    var out []string
    for _, v := range s {
        if !seen[v] {
            seen[v] = true
            out = append(out, v)
        }
    }
    return out
}
```
:::

::: details အဖြေ ၃
```go
func chunk(s []int, size int) [][]int {
    var out [][]int
    for i := 0; i < len(s); i += size {
        end := min(i+size, len(s))
        out = append(out, s[i:end])
    }
    return out
}

// chunk([]int{1, 2, 3, 4, 5}, 2) → [[1 2] [3 4] [5]]
```
:::

::: details အဖြေ ၄
```go
package main

import "fmt"

func main() {
    var s []int
    prevCap := -1
    for i := range 20 {
        s = append(s, i)
        if cap(s) != prevCap {
            fmt.Printf("len=%2d cap=%2d\n", len(s), cap(s))
            prevCap = cap(s)
        }
    }
}
```

ရလဒ်: capacity က `1, 2, 4, 8, 16, 32...` ဆိုပြီး ခုန်တက်သွားပါတယ် — slice ပြည့်တိုင်း **နှစ်ဆ** တိုးပါတယ် (slice ကြီးတွေအတွက်တော့ Go က ပိုဖြည်းဖြည်း၊ ၁.၂၅ ဆလောက် တိုးပါတယ်)။ တိုးရတာ ရှားတာမို့ `append` က ပျမ်းမျှအားဖြင့် O(1) ပါ။
:::
