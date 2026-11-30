# Package နဲ့ Module များ

## Package များ

Go file တိုင်းက **package** တစ်ခုခုမှာ ပါဝင်ပါတယ်။ Package ဆိုတာ `package` နာမည်တူတဲ့ `.go` file တွေပါတဲ့ folder တစ်ခုပါပဲ။

```
myapp/
├── go.mod
├── main.go                 # package main
└── internal/
    └── calc/
        ├── calc.go         # package calc
        └── calc_test.go
```

```go
// internal/calc/calc.go
package calc

// Add is exported (capital A) — usable from other packages.
func Add(a, b int) int {
    return a + b
}

// clamp is unexported — only usable inside package calc.
func clamp(n, lo, hi int) int {
    return max(lo, min(n, hi))
}
```

```go
// main.go
package main

import (
    "fmt"

    "myapp/internal/calc"   // module path + folder
)

func main() {
    fmt.Println(calc.Add(2, 3))
}
```

## Module များ

**Module** ဆိုတာ root မှာ `go.mod` file ရှိတဲ့ package အစုအဝေးပါ။ Module path က တခြားသူတွေ import လုပ်တဲ့ နည်းလမ်းပါ — များသောအားဖြင့် repository URL ပါ:

```bash
go mod init github.com/thethtwe-dev/myapp
```

```
// go.mod
module github.com/thethtwe-dev/myapp

go 1.24
```

## Dependency ထည့်ခြင်း

Code ထဲမှာ package ကို import လုပ်ပြီး `go mod tidy` ကို run ပါ:

```go
import "github.com/google/uuid"

id := uuid.New()
```

```bash
go mod tidy      # downloads missing modules, removes unused ones
```

ဒါမှမဟုတ် တိုက်ရိုက် ထည့်ပါ:

```bash
go get github.com/google/uuid@latest
```

File နှစ်ခုက dependency တွေကို မှတ်တမ်းတင်ထားပါတယ်:

- `go.mod` — မှီခိုနေတဲ့ module တွေနဲ့ သူတို့ရဲ့ version တွေ
- `go.sum` — download လုပ်တာတွေကို တစ်ယောက်ယောက်က ပြင်ဆင်မထားကြောင်း သေချာစေတဲ့ checksum တွေ

File **နှစ်ခုလုံး** ကို git ထဲ commit လုပ်ပါ။

## Project ပုံစံ

Application တွေအတွက် အသုံးများတဲ့ ပုံစံ:

```
myapp/
├── go.mod
├── cmd/
│   └── myapp/
│       └── main.go        # entry point(s)
├── internal/              # private packages (can't be imported by other modules)
│   ├── store/
│   └── api/
└── README.md
```

::: info `internal/`
Go က ဒါကို မဖြစ်မနေ ကျင့်သုံးပါတယ်: `internal/` အောက်က package တွေကို module တစ်ခုတည်းထဲက code ကပဲ import လုပ်လို့ရပါတယ်။ Public library အဖြစ် ရည်ရွယ်မထားတဲ့ code တွေအတွက် သုံးပါ။
:::

ရိုးရိုးလေးနဲ့ စပါ။ Program သေးသေးလေးဆိုရင် root မှာ `main.go` တစ်ခုတည်း ဖြစ်လည်း ရပါတယ်။ Code ကြီးလာမှ folder တွေ ထည့်ပါ။

## Package နာမည်ပေးခြင်း

- တိုတို၊ စာလုံးအသေး၊ စကားလုံး တစ်လုံး: `store`, `auth`, `httputil`
- `utils`, `common`, `helpers` လို ယေဘုယျ နာမည်တွေကို ရှောင်ပါ
- Package နာမည်က ဖတ်တဲ့ပုံစံရဲ့ အစိတ်အပိုင်း ဖြစ်ပါတယ်: `store.New()`, `auth.Login()` — ဒါကြောင့် `store.StoreNew()` လို ထပ်နေတာမျိုးကို ရှောင်ပါ

## init function များ

Package တစ်ခုမှာ `main` မတိုင်ခင် အလိုအလျောက် run တဲ့ `func init()` ရှိနိုင်ပါတယ်။ ရှားရှားပါးပါးပဲ သုံးပါ — `main` ထဲမှာ ရှင်းရှင်းလင်းလင်း setup လုပ်တာက လိုက်ဖတ်ရ ပိုလွယ်ပါတယ်။

## အသုံးဝင်တဲ့ go command များ

```bash
go run .              # build and run
go build ./...        # build all packages
go test ./...         # run all tests
go vet ./...          # find suspicious code
go fmt ./...          # format code
go mod tidy           # clean up dependencies
go doc fmt.Println    # show documentation
go install github.com/user/tool@latest   # install a CLI tool
```

## လေ့ကျင့်ခန်းများ

1. `cmd/greet/main.go` နဲ့ `Hello(name string) string` ကို export လုပ်ထားတဲ့ `internal/greeting` package ပါတဲ့ module တစ်ခု ဆောက်ပါ။
2. `github.com/google/uuid` ကို dependency အဖြစ် ထည့်ပြီး UUID အသစ်တစ်ခု print ထုတ်ပါ။
3. တခြား package က export မလုပ်ထားတဲ့ function ကို import လုပ်ကြည့်ပါ။ Compiler error ကို ဖတ်ကြည့်ပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```bash
mkdir greet && cd greet
go mod init example.com/greet
mkdir -p cmd/greet internal/greeting
```

<!-- check: skip -->
```go
// internal/greeting/greeting.go
package greeting

import "fmt"

func Hello(name string) string {
    return fmt.Sprintf("Hello, %s!", name)
}
```

<!-- check: skip -->
```go
// cmd/greet/main.go
package main

import (
    "fmt"

    "example.com/greet/internal/greeting"
)

func main() {
    fmt.Println(greeting.Hello("Su"))
}
```

```bash
go run ./cmd/greet
# Hello, Su!
```
:::

::: details အဖြေ ၂
```bash
go get github.com/google/uuid@latest
```

<!-- check: skip -->
```go
package main

import (
    "fmt"

    "github.com/google/uuid"
)

func main() {
    fmt.Println(uuid.New()) // e.g. 9b2c7c5e-1f0a-4b1e-9a9d-3f7a2a6f0c11
}
```

အခု `go.mod` ရဲ့ `require` block ထဲမှာ `github.com/google/uuid` ပါလာပြီး `go.sum` ထဲမှာ သူ့ checksum တွေ ပါလာပါတယ်။
:::

::: details အဖြေ ၃
`greeting` မှာ `func helper() {}` ရှိပြီး `main.go` က `greeting.helper()` ကို ခေါ်ရင် compiler က ဒီလို ပြောပါတယ်:

```
./main.go:9:14: undefined: greeting.helper
```

Go က package အပြင်ဘက်မှာ အဲဒီနာမည် ရှိနေတယ်လို့တောင် လက်မခံပါဘူး — export မလုပ်ထားတဲ့ နာမည်တွေက package ရဲ့ အတွင်းပိုင်းကို ဒီလို သီးသန့် ထိန်းထားပါတယ်။ (အလားတူပဲ *တခြား* module ကနေ `internal/` package ကို import လုပ်ရင် `use of internal package ... not allowed` ဆိုပြီး fail ဖြစ်ပါတယ်။)
:::
