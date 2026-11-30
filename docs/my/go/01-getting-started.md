# ၁။ Go စတင်ခြင်း

## Go install လုပ်ခြင်း

[go.dev/dl](https://go.dev/dl/) ကနေ သင့် OS အတွက် installer ကို download လုပ်ပြီး install လုပ်ပါ။

Install ပြီးမပြီး terminal မှာ စစ်ကြည့်ပါ:

```bash
go version
```

## ပထမဆုံး program

Project folder တစ်ခုဆောက်ပြီး Go module စတင်ပါ:

```bash
mkdir hello && cd hello
go mod init hello
```

`main.go` file ဆောက်ပြီး ဒါကို ရေးပါ:

```go
package main

import "fmt"

func main() {
    fmt.Println("မင်္ဂလာပါ Go!")
}
```

Run ကြည့်ပါ:

```bash
go run main.go
```

ရလဒ်:

```
မင်္ဂလာပါ Go!
```

### Code ကို အပိုင်းလိုက် ရှင်းလင်းချက်

| Code | အဓိပ္ပာယ် |
|---|---|
| `package main` | ဒီ file က run လို့ရတဲ့ program ဖြစ်ကြောင်း ကြေညာတာ |
| `import "fmt"` | စာသား print ထုတ်ဖို့ `fmt` package ကို ယူသုံးတာ |
| `func main()` | Program စ run တဲ့ နေရာ |

## Variable များ

Go မှာ variable ကြေညာနည်း နှစ်မျိုးရှိပါတယ်:

```go
package main

import "fmt"

func main() {
    // နည်း ၁ - var နဲ့ type ကို ရေးပြီး ကြေညာ
    var name string = "ThetHtwe"
    var age int = 25

    // နည်း ၂ - := နဲ့ အတိုကောက် (type ကို Go က ခန့်မှန်းပေးတယ်)
    height := 5.8      // float64
    isStudent := true  // bool

    fmt.Printf("ကျွန်တော့်နာမည် %s ပါ။ အသက် %d နှစ်ပါ။\n", name, age)
    fmt.Println(height, isStudent)
}
```

::: warning သတိပြုရန်
Go မှာ ကြေညာထားပြီး မသုံးတဲ့ variable ရှိရင် compile error တက်ပါတယ်။ ဒါက code ကို သန့်ရှင်းအောင် ထိန်းပေးတဲ့ Go ရဲ့ စည်းကမ်းတစ်ခုပါ။
:::

::: tip `:=` ကို ဘယ်မှာသုံးလို့ရလဲ
`:=` ကို function ထဲမှာပဲ သုံးလို့ရပါတယ်။ Function အပြင်ဘက် (package level) မှာဆိုရင် `var` ကိုသုံးရပါမယ်။
:::

## လေ့ကျင့်ခန်း

1. သင့်နာမည်နဲ့ မွေးရပ်မြို့ကို variable နှစ်ခုမှာ သိမ်းပြီး `fmt.Printf` နဲ့ print ထုတ်ပါ။
2. `fmt.Printf("%T\n", x)` ကိုသုံးပြီး variable တစ်ခုချင်းစီရဲ့ type ကို print ထုတ်ကြည့်ပါ။
