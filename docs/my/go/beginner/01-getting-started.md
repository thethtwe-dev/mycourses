# Go စတင်ခြင်း

## Go install လုပ်ခြင်း

ကိုယ့် OS အတွက် installer ကို [go.dev/dl](https://go.dev/dl/) ကနေ download လုပ်ပြီး install လုပ်ပါ။

မှန်မှန်ကန်ကန် install ဖြစ်မဖြစ် စစ်ကြည့်ပါ:

```bash
go version
```

::: tip Editor ပြင်ဆင်ခြင်း
VS Code မှာ တရားဝင် **Go** extension ကို install လုပ်ပါ။ Autocomplete၊ save လုပ်တိုင်း format ချပေးခြင်းနဲ့ error တွေကို အရောင်နဲ့ ပြပေးခြင်း စတာတွေ ရပါမယ်။
:::

## ပထမဆုံး program

Project folder တစ်ခု ဆောက်ပြီး **module** (Go project တစ်ခု) ကို initialize လုပ်ပါ:

```bash
mkdir hello && cd hello
go mod init hello
```

ဒါက `go.mod` file တစ်ခု ဆောက်ပေးပါတယ်။ အခု `main.go` ကို ဆောက်ပါ:

```go
package main

import "fmt"

func main() {
    fmt.Println("Hello, Go!")
}
```

Run ကြည့်ပါ:

```bash
go run .
```

```
Hello, Go!
```

### အပိုင်းတစ်ခုချင်းရဲ့ အဓိပ္ပာယ်

| Code | အဓိပ္ပာယ် |
|---|---|
| `package main` | ဒီ package က run လို့ရတဲ့ program အဖြစ် build ဖြစ်ပါတယ် |
| `import "fmt"` | `fmt` package (format ချခြင်းနဲ့ print ထုတ်ခြင်း) ကို သုံးမယ် |
| `func main()` | Program က ဒီကနေ စပါတယ် |

## Binary build လုပ်ခြင်း

```bash
go build -o hello .
./hello
```

Go က dependency မလိုတဲ့ **file တစ်ခုတည်း** အဖြစ် compile လုပ်ပေးပါတယ် — OS တူတဲ့ တခြားစက်ကို copy ကူးပြီး run လို့ရပါတယ်။ တခြား OS အတွက်လည်း compile (cross-compile) လုပ်လို့ ရပါတယ်:

```bash
GOOS=windows GOARCH=amd64 go build -o hello.exe .
```

## Variable များ

Variable ကြေညာနည်း နှစ်မျိုး ရှိပါတယ်:

```go
package main

import "fmt"

func main() {
    // 1. var with an explicit type
    var name string = "ThetHtwe"
    var age int = 25

    // 2. short declaration := (Go infers the type)
    height := 5.8      // float64
    isStudent := true  // bool

    fmt.Printf("My name is %s. I am %d years old.\n", name, age)
    fmt.Println(height, isStudent)
}
```

::: warning မသုံးတဲ့ variable တွေက error ပါ
ကြေညာထားပြီး ဘယ်တော့မှ မသုံးတဲ့ variable က Go မှာ **compile error** ပါ။ မသုံးတဲ့ import တွေလည်း error ပါပဲ။ ဒါက code ကို သန့်ရှင်းအောင် ထိန်းပေးပါတယ်။
:::

::: tip `:=` ကို ဘယ်မှာ သုံးလို့ရလဲ?
Function ထဲမှာပဲ ရပါတယ်။ Package အဆင့် (function အပြင်ဘက်) မှာတော့ `var` ကို သုံးရပါမယ်။
:::

### Zero value များ

Value မပေးဘဲ ကြေညာထားတဲ့ variable က သူ့ type ရဲ့ **zero value** ကို ရပါတယ် — Go မှာ "initialize မလုပ်ရသေးတဲ့" အမှိုက် value ဆိုတာ ဘယ်တော့မှ မရှိပါဘူး:

```go
var count int      // 0
var price float64  // 0
var name string    // "" (empty string)
var ok bool        // false
```

## Print ထုတ်ခြင်း

```go
name, age := "Su", 20

fmt.Println("Name:", name, "Age:", age)        // spaces added automatically
fmt.Printf("%s is %d years old\n", name, age)  // formatted
msg := fmt.Sprintf("%s (%d)", name, age)       // format into a string
fmt.Println(msg)
```

| Verb | အဓိပ္ပာယ် |
|---|---|
| `%v` | ဘယ် value မဆို၊ default format |
| `%+v` | Field နာမည်တွေပါတဲ့ struct |
| `%T` | Type |
| `%d` | ကိန်းပြည့် |
| `%s` | String |
| `%q` | Quote ပါတဲ့ string |
| `%.2f` | ဒဿမ ၂ နေရာပါတဲ့ float |

## Code ကို format ချခြင်း

```bash
go fmt ./...
```

Go မှာ တရားဝင် code style **တစ်မျိုးတည်း** ရှိပါတယ်။ `go fmt` က code ကို အလိုအလျောက် format ချပေးတာမို့ Go project တိုင်းက ပုံစံတူ ဖြစ်နေပါတယ်။

## လေ့ကျင့်ခန်းများ

1. ကိုယ့်နာမည်နဲ့ မွေးရပ်မြို့ကို variable နှစ်ခုမှာ သိမ်းပြီး `fmt.Printf` နဲ့ print ထုတ်ပါ။
2. Variable အမျိုးမျိုးရဲ့ type ကို `%T` နဲ့ print ထုတ်ပါ။
3. `int`, `string`, `bool` နဲ့ `float64` type variable တွေကို value မပေးဘဲ ကြေညာပြီး သူတို့ရဲ့ zero value တွေကို `%v` နဲ့ print ထုတ်ပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```go
package main

import "fmt"

func main() {
    name := "Su Su"
    hometown := "Mandalay"
    fmt.Printf("My name is %s and I'm from %s.\n", name, hometown)
}
```
:::

::: details အဖြေ ၂
```go
package main

import "fmt"

func main() {
    a := 42
    b := 3.14
    c := "hello"
    d := true
    e := []int{1, 2}
    fmt.Printf("%T %T %T %T %T\n", a, b, c, d, e)
    // int float64 string bool []int
}
```
:::

::: details အဖြေ ၃
```go
package main

import "fmt"

func main() {
    var i int
    var s string
    var b bool
    var f float64
    fmt.Printf("%v %q %v %v\n", i, s, b, f)
    // 0 "" false 0     (%q shows the empty string clearly)
}
```
:::
