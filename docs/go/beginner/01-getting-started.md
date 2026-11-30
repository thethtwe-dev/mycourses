# Getting Started

## Installing Go

Download the installer for your OS from [go.dev/dl](https://go.dev/dl/) and install it.

Check that it installed correctly:

```bash
go version
```

::: tip Editor setup
In VS Code, install the official **Go** extension. It gives you autocomplete, formatting on save, and error highlighting.
:::

## Your first program

Create a project folder and initialize a **module** (a Go project):

```bash
mkdir hello && cd hello
go mod init hello
```

This creates a `go.mod` file. Now create `main.go`:

```go
package main

import "fmt"

func main() {
    fmt.Println("Hello, Go!")
}
```

Run it:

```bash
go run .
```

```
Hello, Go!
```

### What each part means

| Code | Meaning |
|---|---|
| `package main` | This package builds into a runnable program |
| `import "fmt"` | Use the `fmt` package (formatting and printing) |
| `func main()` | The program starts here |

## Building a binary

```bash
go build -o hello .
./hello
```

Go compiles to a **single file** with no dependencies — you can copy it to another machine with the same OS and run it. You can even cross-compile:

```bash
GOOS=windows GOARCH=amd64 go build -o hello.exe .
```

## Variables

There are two ways to declare a variable:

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

::: warning Unused variables are errors
A variable that is declared but never used is a **compile error** in Go. Unused imports are errors too. This keeps code clean.
:::

::: tip Where can you use `:=`?
Only inside functions. At package level (outside functions) you must use `var`.
:::

### Zero values

A variable declared without a value gets its type's **zero value** — Go never has "uninitialized" garbage:

```go
var count int      // 0
var price float64  // 0
var name string    // "" (empty string)
var ok bool        // false
```

## Printing

```go
name, age := "Su", 20

fmt.Println("Name:", name, "Age:", age)        // spaces added automatically
fmt.Printf("%s is %d years old\n", name, age)  // formatted
msg := fmt.Sprintf("%s (%d)", name, age)       // format into a string
fmt.Println(msg)
```

| Verb | Meaning |
|---|---|
| `%v` | Any value, default format |
| `%+v` | Struct with field names |
| `%T` | The type |
| `%d` | Integer |
| `%s` | String |
| `%q` | Quoted string |
| `%.2f` | Float with 2 decimals |

## Formatting code

```bash
go fmt ./...
```

Go has **one** official code style. `go fmt` formats your code automatically, so every Go project looks the same.

## Exercises

1. Store your name and hometown in two variables and print them with `fmt.Printf`.
2. Print the type of several variables with `%T`.
3. Declare variables of type `int`, `string`, `bool` and `float64` without values and print their zero values with `%v`.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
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

::: details Solution 2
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

::: details Solution 3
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
