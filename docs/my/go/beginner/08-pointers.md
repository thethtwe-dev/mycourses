# Pointer များ

**Pointer** က value တစ်ခုရဲ့ memory address ကို သိမ်းထားပါတယ်။ Pointer တွေက function တွေကို copy မဟုတ်ဘဲ မူရင်း value ကို ပြင်နိုင်အောင် လုပ်ပေးပါတယ်။

## & နဲ့ *

- `&x` — "x ရဲ့ address" → pointer ကို ပေးပါတယ်
- `*p` — "p မှာရှိတဲ့ value" → pointer အတိုင်း လိုက်သွားပါတယ်

```go
x := 10
p := &x            // p has type *int (pointer to int)

fmt.Println(p)     // 0xc000012345 (some address)
fmt.Println(*p)    // 10

*p = 20            // change the value through the pointer
fmt.Println(x)     // 20
```

```
  x ┌────┐        p ┌──────────┐
    │ 20 │ ◀───── │ &x (addr)│
    └────┘        └──────────┘
```

## Pointer ဘာကြောင့် လိုလဲ? Function ထဲမှာ value ပြင်ခြင်း

Go က argument တွေကို **value အနေနဲ့** (copy ကူးပြီး) ပေးပို့ပါတယ်:

```go
func double(n int) {
    n *= 2            // changes the copy only
}

func doublePtr(n *int) {
    *n *= 2           // changes the original
}

func main() {
    x := 5
    double(x)
    fmt.Println(x)    // 5
    doublePtr(&x)
    fmt.Println(x)    // 10
}
```

## Struct ကို ညွှန်တဲ့ pointer များ

Pointer ကို အသုံးအများဆုံး နေရာပါ:

```go
type Account struct {
    Owner   string
    Balance float64
}

func deposit(a *Account, amount float64) {
    a.Balance += amount   // Go auto-dereferences: same as (*a).Balance
}

func main() {
    acc := Account{Owner: "Su"}
    deposit(&acc, 100)
    fmt.Println(acc.Balance)   // 100
}
```

Struct pointer ကို တိုက်ရိုက် ဆောက်ခြင်း:

```go
acc := &Account{Owner: "Aung"}   // acc is *Account
acc.Balance = 50
```

## new

`new(T)` က `T` type ရဲ့ zero value တစ်ခုကို နေရာယူပေးပြီး အဲဒါကို ညွှန်တဲ့ pointer ကို ပြန်ပေးပါတယ်:

```go
n := new(int)   // *int pointing to 0
*n = 7
```

လက်တွေ့မှာတော့ struct တွေအတွက် `&T{...}` က ပိုအသုံးများပါတယ်။

## nil pointer များ

ဘာမှ မညွှန်တဲ့ pointer က `nil` ပါ။ nil pointer ကို လိုက်ဖတ်ရင် program crash ဖြစ်ပါတယ်:

```go
var p *Account
fmt.Println(p == nil)   // true
// fmt.Println(p.Owner) // ❌ panic: nil pointer dereference
```

Pointer က ဗလာ ဖြစ်နိုင်တဲ့အခါ `nil` ဖြစ်မဖြစ် စစ်ပါ:

```go
func findUser(id int) *User {
    if id != 1 {
        return nil   // "not found"
    }
    return &User{ID: 1, Name: "Su"}
}

if u := findUser(2); u != nil {
    fmt.Println(u.Name)
}
```

## Pointer ကို ဘယ်အချိန် သုံးမလဲ

| ဒီလိုဆိုရင် pointer သုံးပါ... | ဒီလိုဆိုရင် value သုံးပါ... |
|---|---|
| Function က value ကို **ပြင်** ရမယ် | Value က သေးပြီး ဖတ်ရုံပဲ |
| Struct က **ကြီး** တယ် (copy မကူးချင်ဘူး) | အခြေခံ type ဖြစ်တယ်: `int`, `string`, `bool` |
| "Value မရှိ" (`nil`) ကို ကိုယ်စားပြုဖို့ လိုတယ် | သဘာဝအရ value ဖြစ်တယ်၊ ဥပမာ `time.Time`, `Point` |

::: info Slice နဲ့ map များ
Slice နဲ့ map တွေမှာ အတွင်းပိုင်း pointer တွေ ပါပြီးသားမို့ `*[]int` ဒါမှမဟုတ် `*map[...]` လိုတာ ရှားပါတယ်။ သူတို့ရဲ့ **အထဲက content** ကို ပြင်ဖို့ တိုက်ရိုက် ပေးလိုက်ရုံနဲ့ လုံလောက်ပါတယ်။
:::

::: tip Pointer arithmetic မရှိပါ
C နဲ့ မတူဘဲ Go က pointer တွေပေါ်မှာ `p++` ကို ခွင့်မပြုပါဘူး။ Go မှာ garbage collection ပါတာမို့ memory ကို ကိုယ်တိုင် ပြန်လွှတ်စရာ မလိုပါဘူး။ Local variable ကို ညွှန်တဲ့ pointer ကို return ပြန်တာ လုံးဝ ဘေးကင်းပါတယ်။
:::

## လေ့ကျင့်ခန်းများ

1. ကိန်းပြည့်နှစ်ခုကို နေရာလဲပေးတဲ့ `swap(a, b *int)` ကို ရေးပါ။
2. `Counter` struct တစ်ခုနဲ့ `increment(c *Counter)` function တစ်ခု ရေးပါ။ ၃ ခါ ခေါ်ပြီး count ကို print ထုတ်ပါ။
3. ကျောင်းသားတိုင်းရဲ့ score ကို 0 ထားပေးတဲ့ `resetScores(students []Student)` ကို ရေးပါ။ Pointer လိုသလား? စမ်းကြည့်ပြီး ဘာကြောင့်လဲ ရှင်းပြပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```go
func swap(a, b *int) {
    *a, *b = *b, *a
}

// x, y := 1, 2
// swap(&x, &y)  → x == 2, y == 1
```
:::

::: details အဖြေ ၂
```go
package main

import "fmt"

type Counter struct {
    Count int
}

func increment(c *Counter) {
    c.Count++
}

func main() {
    c := Counter{}
    increment(&c)
    increment(&c)
    increment(&c)
    fmt.Println(c.Count) // 3
}
```
:::

::: details အဖြေ ၃
```go
type Student struct {
    Name  string
    Score int
}

func resetScores(students []Student) {
    for i := range students {
        students[i].Score = 0 // modify through the index
    }
}
```

Slice ကို ညွှန်တဲ့ pointer **မလိုပါဘူး**: slice header ထဲမှာ underlying array ကို ညွှန်တဲ့ pointer ပါတာမို့ function က ခေါ်တဲ့သူရဲ့ element တွေကို ပြင်ပေးပါတယ်။

ဒါပေမဲ့ သတိထားပါ — ဒီ version က **ဘာမှ မလုပ်ပါဘူး**:

```go
func resetScoresWrong(students []Student) {
    for _, s := range students {
        s.Score = 0 // s is a COPY of each element
    }
}
```
:::
