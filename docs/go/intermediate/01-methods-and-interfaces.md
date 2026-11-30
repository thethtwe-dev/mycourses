# Methods & Interfaces

## Methods

A **method** is a function attached to a type. The type goes in the **receiver** before the name.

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

## Value vs pointer receivers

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

**Rule of thumb:** if any method needs a pointer receiver (to modify, or because the struct is large), make **all** methods on that type use pointer receivers for consistency.

## Methods on any named type

```go
type Celsius float64

func (c Celsius) ToFahrenheit() float64 {
    return float64(c)*9/5 + 32
}

fmt.Println(Celsius(100).ToFahrenheit())   // 212
```

## Interfaces

An **interface** lists method signatures. Any type that has those methods **automatically** satisfies the interface — there is no `implements` keyword.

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

This is called **structural typing** (or "duck typing" checked at compile time): *if it has the methods, it fits.*

::: tip Keep interfaces small
The most useful Go interfaces have one or two methods. "The bigger the interface, the weaker the abstraction."
:::

## Interfaces from the standard library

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

Files, network connections, HTTP bodies, buffers and compressors all implement these, so they can be plugged together freely.

## The empty interface: any

`any` (alias for `interface{}`) can hold a value of **any** type:

```go
var v any = 42
v = "hello"
v = []int{1, 2}
```

Use `any` sparingly — you lose type safety. Prefer specific types or generics.

## Type assertions and type switches

To get the concrete value back out of an interface:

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

## Accept interfaces, return structs

A common Go guideline:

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

## Exercises

1. Add a `Triangle` type to the `Shape` example and print the total area of all shapes.
2. Give a `Money` type (amount in cents) a `String()` method that prints `"$12.34"`.
3. Define a `Notifier` interface with `Notify(msg string) error` and implement `EmailNotifier` and `SMSNotifier`. Write `notifyAll(ns []Notifier, msg string)`.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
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

::: details Solution 2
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

::: details Solution 3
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
