# 1. Getting Started with Go

## Installing Go

Download the installer for your OS from [go.dev/dl](https://go.dev/dl/) and install it.

Check that it installed correctly by running this in your terminal:

```bash
go version
```

## Your first program

Create a project folder and initialize a Go module:

```bash
mkdir hello && cd hello
go mod init hello
```

Create a file named `main.go` and write:

```go
package main

import "fmt"

func main() {
    fmt.Println("Hello, Go!")
}
```

Run it:

```bash
go run main.go
```

Output:

```
Hello, Go!
```

### What each part means

| Code | Meaning |
|---|---|
| `package main` | Declares that this file is a runnable program |
| `import "fmt"` | Imports the `fmt` package so we can print text |
| `func main()` | The place where the program starts running |

## Variables

There are two ways to declare a variable in Go:

```go
package main

import "fmt"

func main() {
    // Way 1 - declare with var and an explicit type
    var name string = "ThetHtwe"
    var age int = 25

    // Way 2 - short declaration with := (Go infers the type)
    height := 5.8      // float64
    isStudent := true  // bool

    fmt.Printf("My name is %s. I am %d years old.\n", name, age)
    fmt.Println(height, isStudent)
}
```

::: warning Watch out
In Go, a variable that is declared but never used causes a compile error. This is one of Go's rules for keeping code clean.
:::

::: tip Where can you use `:=`?
`:=` only works inside a function. Outside a function (at package level) you must use `var`.
:::

## Exercises

1. Store your name and your hometown in two variables and print them with `fmt.Printf`.
2. Use `fmt.Printf("%T\n", x)` to print the type of each variable.
