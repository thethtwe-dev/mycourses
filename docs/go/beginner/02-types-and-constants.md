# Types & Constants

Go is **statically typed**: every value has a type that is known when the program compiles.

## Basic types

| Type | Examples | Notes |
|---|---|---|
| `int`, `int8`…`int64` | `42`, `-7` | `int` is 64-bit on modern machines |
| `uint`, `uint8`…`uint64` | `255` | Non-negative only |
| `float64`, `float32` | `3.14` | Use `float64` by default |
| `string` | `"hello"` | Immutable, UTF-8 |
| `bool` | `true`, `false` | |
| `byte` | `'a'` | Alias for `uint8` |
| `rune` | `'မ'` | Alias for `int32` — one Unicode character |

## Arithmetic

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

## No automatic conversion

Go never converts between types for you — you must do it explicitly:

```go
var count int = 3
var price float64 = 2.5

// total := count * price          // ❌ compile error: mismatched types
total := float64(count) * price    // ✅ 7.5
fmt.Println(total)

f := 9.99
n := int(f)                        // 9 — truncates (not rounded)
```

## Strings and numbers

Use the `strconv` package:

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

::: info `_` the blank identifier
`_` throws away a value you don't need. Here we ignore the error — only do this when you are sure it can't fail.
:::

## Strings, bytes and runes

A Go string is a sequence of **bytes** (UTF-8). English letters are 1 byte, but Myanmar characters are 3 bytes each.

```go
s := "Go မြန်မာ"
fmt.Println(len(s))                    // 21 — bytes, not characters!
fmt.Println(len([]rune(s)))            // 9  — characters (runes)

for i, r := range s {                  // range over a string gives runes
    fmt.Printf("%d: %c\n", i, r)
}
```

Useful functions from the `strings` package:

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

For building long strings efficiently, use `strings.Builder`:

```go
var sb strings.Builder
for i := 0; i < 3; i++ {
    fmt.Fprintf(&sb, "item%d ", i)
}
fmt.Println(sb.String())   // item0 item1 item2
```

## Constants

```go
const Pi = 3.14159
const AppName = "My Courses"

const (
    StatusOK       = 200
    StatusNotFound = 404
)
```

Constants are fixed at compile time and can't be changed.

### iota — auto-incrementing constants

`iota` starts at 0 and increases by 1 on each line of a `const` block. It's Go's way of making enums:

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

## Custom types

You can create a new type based on an existing one:

```go
type Celsius float64
type Fahrenheit float64

func toF(c Celsius) Fahrenheit {
    return Fahrenheit(c*9/5 + 32)
}
```

Now the compiler stops you from mixing `Celsius` and `Fahrenheit` by accident.

## Exercises

1. Read a number of seconds as an `int` and print it as hours, minutes and seconds.
2. Convert the string `"250"` to an int, add 50, and convert it back to a string.
3. Count the characters (runes) in `"မင်္ဂလာပါ"` and compare with `len()`.
4. Define a `Size` type with constants `Small`, `Medium`, `Large` using `iota`.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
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

::: details Solution 2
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

::: details Solution 3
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

Each Myanmar code point takes 3 bytes in UTF-8, so `len()` (bytes) is 3× the rune count. Note that one *visible* syllable can be several runes.
:::

::: details Solution 4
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
