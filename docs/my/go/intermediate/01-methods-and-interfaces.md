# Method နဲ့ Interface များ

## Method များ

**Method** ဆိုတာ type တစ်ခုနဲ့ တွဲထားတဲ့ function ပါ။ Type ကို နာမည်ရှေ့က **receiver** ထဲမှာ ရေးပါတယ်။

```go
type Rectangle struct {
    Width, Height float64
}

func (r Rectangle) Area() float64 {
    return r.Width * r.Height
}

func main() {
    r := Rectangle{Width: 3, Height: 4}
    fmt.Println(r.Area())   // 12
}
```

## Value receiver နဲ့ pointer receiver

```go
type Counter struct {
    count int
}

func (c Counter) Value() int {   // value receiver: gets a copy
    return c.count
}

func (c *Counter) Increment() {  // pointer receiver: can modify
    c.count++
}

func main() {
    c := Counter{}
    c.Increment()       // Go automatically takes &c
    c.Increment()
    fmt.Println(c.Value())   // 2
}
```

**လက်တွေ့ စည်းမျဉ်း:** method တစ်ခုခုက pointer receiver လိုရင် (ပြင်ဖို့ ဒါမှမဟုတ် struct က ကြီးလို့) တသမတ်တည်း ဖြစ်အောင် အဲဒီ type ရဲ့ method **အားလုံး** ကို pointer receiver သုံးပါ။

## နာမည်ပေးထားတဲ့ ဘယ် type မှာမဆို method ထည့်ခြင်း

```go
type Celsius float64

func (c Celsius) ToFahrenheit() float64 {
    return float64(c)*9/5 + 32
}

fmt.Println(Celsius(100).ToFahrenheit())   // 212
```

## Interface များ

**Interface** က method signature တွေကို စာရင်းပြုစုထားပါတယ်။ အဲဒီ method တွေ ရှိတဲ့ ဘယ် type မဆို interface ကို **အလိုအလျောက်** ကိုက်ညီပါတယ် — `implements` keyword မရှိပါဘူး။

```go
type Shape interface {
    Area() float64
    Perimeter() float64
}

type Rectangle struct{ W, H float64 }
type Circle struct{ R float64 }

func (r Rectangle) Area() float64      { return r.W * r.H }
func (r Rectangle) Perimeter() float64 { return 2 * (r.W + r.H) }

func (c Circle) Area() float64      { return math.Pi * c.R * c.R }
func (c Circle) Perimeter() float64 { return 2 * math.Pi * c.R }

func describe(s Shape) {
    fmt.Printf("%T: area=%.2f perimeter=%.2f\n", s, s.Area(), s.Perimeter())
}

func main() {
    shapes := []Shape{Rectangle{3, 4}, Circle{1}}
    for _, s := range shapes {
        describe(s)
    }
}
```

ဒါကို **structural typing** (ဒါမှမဟုတ် compile time မှာ စစ်တဲ့ "duck typing") လို့ ခေါ်ပါတယ်: *method တွေ ရှိရင် ကိုက်တယ်။*

::: tip Interface တွေကို သေးသေး ထားပါ
အသုံးဝင်ဆုံး Go interface တွေမှာ method တစ်ခု ဒါမှမဟုတ် နှစ်ခုပဲ ပါပါတယ်။ "Interface ကြီးလေ၊ abstraction အားနည်းလေ" ပါ။
:::

## Standard library က interface များ

```go
// fmt.Stringer — controls how a value prints
type Stringer interface {
    String() string
}

func (r Rectangle) String() string {
    return fmt.Sprintf("Rect(%gx%g)", r.W, r.H)
}

fmt.Println(Rectangle{3, 4})   // Rect(3x4)
```

```go
// io.Reader and io.Writer — the backbone of Go I/O
type Reader interface {
    Read(p []byte) (n int, err error)
}
type Writer interface {
    Write(p []byte) (n int, err error)
}
```

File၊ network connection၊ HTTP body၊ buffer နဲ့ compressor တွေ အားလုံးက ဒီ interface တွေကို implement လုပ်ထားတာမို့ စိတ်ကြိုက် ဆက်စပ်သုံးလို့ ရပါတယ်။

## Empty interface: any

`any` (`interface{}` ရဲ့ alias) က **ဘယ်** type ရဲ့ value ကိုမဆို ထည့်ထားနိုင်ပါတယ်:

```go
var v any = 42
v = "hello"
v = []int{1, 2}
```

`any` ကို နည်းနည်းပဲ သုံးပါ — type safety ပျောက်သွားပါတယ်။ သီးသန့် type တွေ ဒါမှမဟုတ် generic တွေကို ပိုသုံးပါ။

## Type assertion နဲ့ type switch များ

Interface ထဲကနေ concrete value ကို ပြန်ထုတ်ယူဖို့:

```go
var s Shape = Circle{R: 2}

c, ok := s.(Circle)       // type assertion with "comma ok"
if ok {
    fmt.Println("radius:", c.R)
}

switch v := s.(type) {    // type switch
case Rectangle:
    fmt.Println("rectangle", v.W, v.H)
case Circle:
    fmt.Println("circle", v.R)
default:
    fmt.Println("unknown shape")
}
```

## Interface ကို လက်ခံ၊ struct ကို ပြန်ပေး

အသုံးများတဲ့ Go လမ်းညွှန်ချက် တစ်ခု:

```go
// ✅ accepts any writer: a file, os.Stdout, a network connection, a buffer in tests
func WriteReport(w io.Writer, data []string) error {
    for _, line := range data {
        if _, err := fmt.Fprintln(w, line); err != nil {
            return err
        }
    }
    return nil
}

WriteReport(os.Stdout, []string{"a", "b"})
```

## လေ့ကျင့်ခန်းများ

1. `Shape` ဥပမာထဲကို `Triangle` type ထည့်ပြီး shape အားလုံးရဲ့ ဧရိယာ စုစုပေါင်းကို print ထုတ်ပါ။
2. `Money` type (amount ကို cent နဲ့) ကို `"$12.34"` လို့ print ထုတ်တဲ့ `String()` method ထည့်ပေးပါ။
3. `Notify(msg string) error` ပါတဲ့ `Notifier` interface တစ်ခု သတ်မှတ်ပြီး `EmailNotifier` နဲ့ `SMSNotifier` ကို implement လုပ်ပါ။ `notifyAll(ns []Notifier, msg string)` ကို ရေးပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```go
package main

import (
    "fmt"
    "math"
)

type Shape interface {
    Area() float64
}

type Rectangle struct{ W, H float64 }
type Circle struct{ R float64 }
type Triangle struct{ A, B, C float64 } // side lengths

func (r Rectangle) Area() float64 { return r.W * r.H }
func (c Circle) Area() float64    { return math.Pi * c.R * c.R }

func (t Triangle) Area() float64 { // Heron's formula
    s := (t.A + t.B + t.C) / 2
    return math.Sqrt(s * (s - t.A) * (s - t.B) * (s - t.C))
}

func main() {
    shapes := []Shape{Rectangle{3, 4}, Circle{1}, Triangle{3, 4, 5}}
    total := 0.0
    for _, s := range shapes {
        total += s.Area()
    }
    fmt.Printf("total area: %.2f\n", total) // 12 + 3.14 + 6 = 21.14
}
```
:::

::: details အဖြေ ၂
```go
package main

import "fmt"

type Money int64 // cents

func (m Money) String() string {
    sign := ""
    if m < 0 {
        sign, m = "-", -m
    }
    return fmt.Sprintf("%s$%d.%02d", sign, m/100, m%100)
}

func main() {
    fmt.Println(Money(1234)) // $12.34
    fmt.Println(Money(5))    // $0.05
    fmt.Println(Money(-250)) // -$2.50
}
```
:::

::: details အဖြေ ၃
```go
package main

import (
    "errors"
    "fmt"
)

type Notifier interface {
    Notify(msg string) error
}

type EmailNotifier struct{ Address string }
type SMSNotifier struct{ Phone string }

func (e EmailNotifier) Notify(msg string) error {
    fmt.Printf("📧 to %s: %s\n", e.Address, msg)
    return nil
}

func (s SMSNotifier) Notify(msg string) error {
    if len(msg) > 160 {
        return errors.New("SMS too long")
    }
    fmt.Printf("📱 to %s: %s\n", s.Phone, msg)
    return nil
}

func notifyAll(ns []Notifier, msg string) error {
    var errs []error
    for _, n := range ns {
        if err := n.Notify(msg); err != nil {
            errs = append(errs, err)
        }
    }
    return errors.Join(errs...) // nil if there were no errors
}

func main() {
    err := notifyAll([]Notifier{
        EmailNotifier{"su@example.com"},
        SMSNotifier{"09-123456"},
    }, "Your order has shipped")
    fmt.Println("errors:", err)
}
```
:::
