# Error ကိုင်တွယ်ခြင်း

Go မှာ exception မရှိပါဘူး။ Error တွေက function တွေက ပြန်ပေးတဲ့ ရိုးရိုး **value** တွေဖြစ်ပြီး ရိုးရိုး `if` statement တွေနဲ့ ကိုင်တွယ်ပါတယ်။

## error interface

```go
type error interface {
    Error() string
}
```

`Error() string` method ရှိတဲ့ ဘယ် type မဆို error ပါ။

## Error ဆောက်ခြင်းနဲ့ ပြန်ပေးခြင်း

```go
import (
    "errors"
    "fmt"
)

func divide(a, b float64) (float64, error) {
    if b == 0 {
        return 0, errors.New("division by zero")
    }
    return a / b, nil
}

func withdraw(balance, amount float64) (float64, error) {
    if amount > balance {
        return balance, fmt.Errorf("cannot withdraw %.2f: balance is %.2f", amount, balance)
    }
    return balance - amount, nil
}
```

ခေါ်တဲ့သူက error ကို ချက်ချင်း **စစ်** ပါတယ်:

```go
result, err := divide(10, 0)
if err != nil {
    fmt.Println("Error:", err)
    return
}
fmt.Println(result)
```

::: tip Error ကို တစ်ကြိမ်ပဲ ကိုင်တွယ်ပါ
Error ကို ကိုင်တွယ် (log ထုတ်၊ ပြန်ကြိုးစား၊ message ပြ) **ဒါမှမဟုတ်** ခေါ်တဲ့သူဆီ ပြန်ပေး — နှစ်ခုလုံး မလုပ်ပါနဲ့။ Log ထုတ်ပြီး *ပြန်ပေးပါ* လုပ်ရင် error တစ်ခုတည်းက log ထဲမှာ အကြိမ်ကြိမ် ပေါ်နေပါလိမ့်မယ်။
:::

## Context ထည့်ပြီး error ကို wrap လုပ်ခြင်း

မူရင်း error ကို အထဲမှာ ထိန်းထားရင်း context ထပ်ထည့်ဖို့ `fmt.Errorf` နဲ့ `%w` ကို သုံးပါ:

```go
func loadConfig(path string) ([]byte, error) {
    data, err := os.ReadFile(path)
    if err != nil {
        return nil, fmt.Errorf("load config %q: %w", path, err)
    }
    return data, nil
}
```

Message က ဖတ်လို့ရတဲ့ ကွင်းဆက်တစ်ခု ဖြစ်လာပါတယ်:

```
load config "app.json": open app.json: no such file or directory
```

## Sentinel error နဲ့ errors.Is

**Sentinel error** ဆိုတာ ခေါ်တဲ့သူက စစ်လို့ရအောင် ကြိုသတ်မှတ်ထားတဲ့ error value ပါ:

```go
var ErrNotFound = errors.New("not found")

func findUser(id int) (string, error) {
    if id != 1 {
        return "", fmt.Errorf("user %d: %w", id, ErrNotFound)
    }
    return "Su", nil
}

func main() {
    _, err := findUser(42)
    if errors.Is(err, ErrNotFound) {   // looks through wrapped errors
        fmt.Println("show a 404 page")
    }
}
```

::: warning သတိပြုရန်
`err == ErrNotFound` နဲ့ မနှိုင်းယှဉ်ပါနဲ့ — error ကို wrap လုပ်လိုက်တာနဲ့ fail ဖြစ်သွားပါတယ်။ `errors.Is` ကို အမြဲ သုံးပါ။
:::

## ကိုယ်ပိုင် error type နဲ့ errors.As

ခေါ်တဲ့သူက error ရဲ့ **အသေးစိတ်** ကို လိုရင် struct type တစ်ခု သတ်မှတ်ပါ:

```go
type ValidationError struct {
    Field   string
    Message string
}

func (e *ValidationError) Error() string {
    return e.Field + ": " + e.Message
}

func validateAge(age int) error {
    if age < 0 {
        return &ValidationError{Field: "age", Message: "must be positive"}
    }
    return nil
}

func main() {
    err := fmt.Errorf("signup failed: %w", validateAge(-5))

    var ve *ValidationError
    if errors.As(err, &ve) {          // finds a *ValidationError in the chain
        fmt.Println("bad field:", ve.Field)
    }
}
```

## Error တွေကို ပေါင်းခြင်း

```go
err := errors.Join(
    errors.New("name is required"),
    errors.New("email is invalid"),
)
fmt.Println(err)
// name is required
// email is invalid
```

## panic နဲ့ recover

`panic` က ပုံမှန် run နေတာကို ရပ်လိုက်ပါတယ် — "file not found" လို ပုံမှန် error တွေအတွက် မဟုတ်ဘဲ ဘယ်တော့မှ မဖြစ်သင့်တဲ့ **programmer bug** တွေ (မဖြစ်နိုင်တဲ့ state လိုမျိုး) အတွက်ပဲ သုံးပါ။

```go
func mustPositive(n int) int {
    if n < 0 {
        panic("negative value: this is a bug")
    }
    return n
}
```

`recover` က deferred function ထဲမှာ panic ကို ဖမ်းနိုင်ပါတယ်။ Request မကောင်းတစ်ခုကြောင့် အားလုံး crash မဖြစ်အောင် server တွေက ဒါကို သုံးပါတယ်:

```go
func safeRun(f func()) {
    defer func() {
        if r := recover(); r != nil {
            fmt.Println("recovered:", r)
        }
    }()
    f()
}
```

## အနှစ်ချုပ်

| အခြေအနေ | သုံးရမှာ |
|---|---|
| ရိုးရိုး error message | `errors.New("...")` |
| Value ပါတဲ့ message / context ထည့်ခြင်း | `fmt.Errorf("...: %w", err)` |
| ခေါ်တဲ့သူက သီးသန့် အခြေအနေကို စစ်ရမယ် | Sentinel `var ErrX = errors.New(...)` + `errors.Is` |
| ခေါ်တဲ့သူက အသေးစိတ် လိုတယ် | ကိုယ်ပိုင် error type + `errors.As` |
| မဖြစ်နိုင်တဲ့ state / programmer bug | `panic` |

## လေ့ကျင့်ခန်းများ

1. ကိန်းမဟုတ်ရင် wrap လုပ်ထားတဲ့ error၊ 1–65535 အပြင်ဘက် value ဆိုရင် error ပြန်ပေးတဲ့ `parsePort(s string) (int, error)` ကို ရေးပါ။
2. `ErrInsufficientFunds` ကို ဆောက်ပြီး နှစ်ထပ် wrap လုပ်ပြီးနောက် `errors.Is` နဲ့ ဖမ်းပါ။
3. ပြဿနာ အားလုံးကို `errors.Join` နဲ့ စုပေးတဲ့ `validateUser` function ကို ရေးပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```go
package main

import (
    "fmt"
    "strconv"
)

func parsePort(s string) (int, error) {
    port, err := strconv.Atoi(s)
    if err != nil {
        return 0, fmt.Errorf("parse port %q: %w", s, err)
    }
    if port < 1 || port > 65535 {
        return 0, fmt.Errorf("port %d out of range 1-65535", port)
    }
    return port, nil
}

func main() {
    for _, s := range []string{"8080", "http", "70000"} {
        p, err := parsePort(s)
        fmt.Println(p, err)
    }
}
```
:::

::: details အဖြေ ၂
```go
package main

import (
    "errors"
    "fmt"
)

var ErrInsufficientFunds = errors.New("insufficient funds")

func withdraw(balance, amount int) error {
    if amount > balance {
        return fmt.Errorf("withdraw %d: %w", amount, ErrInsufficientFunds)
    }
    return nil
}

func checkout(balance, total int) error {
    if err := withdraw(balance, total); err != nil {
        return fmt.Errorf("checkout failed: %w", err)
    }
    return nil
}

func main() {
    err := checkout(100, 500)
    fmt.Println(err) // checkout failed: withdraw 500: insufficient funds
    fmt.Println(errors.Is(err, ErrInsufficientFunds)) // true — found through 2 layers
}
```
:::

::: details အဖြေ ၃
```go
package main

import (
    "errors"
    "fmt"
    "strings"
)

type User struct {
    Name  string
    Email string
    Age   int
}

func validateUser(u User) error {
    var errs []error
    if strings.TrimSpace(u.Name) == "" {
        errs = append(errs, errors.New("name is required"))
    }
    if !strings.Contains(u.Email, "@") {
        errs = append(errs, fmt.Errorf("email %q is invalid", u.Email))
    }
    if u.Age < 13 {
        errs = append(errs, errors.New("must be at least 13 years old"))
    }
    return errors.Join(errs...)
}

func main() {
    fmt.Println(validateUser(User{Email: "nope", Age: 10}))
    fmt.Println(validateUser(User{Name: "Su", Email: "su@mail.com", Age: 20})) // <nil>
}
```
:::
