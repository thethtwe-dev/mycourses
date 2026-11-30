# Packages & Modules

## Packages

Every Go file belongs to a **package**. A package is simply a folder of `.go` files that share the same `package` name.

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

## Modules

A **module** is a collection of packages with a `go.mod` file at its root. The module path is how others import it — usually its repository URL:

```bash
go mod init github.com/thethtwe-dev/myapp
```

```
// go.mod
module github.com/thethtwe-dev/myapp

go 1.24
```

## Adding dependencies

Import a package in your code, then run `go mod tidy`:

```go
import "github.com/google/uuid"

id := uuid.New()
```

```bash
go mod tidy      # downloads missing modules, removes unused ones
```

Or add one directly:

```bash
go get github.com/google/uuid@latest
```

Two files track dependencies:

- `go.mod` — the modules you depend on and their versions
- `go.sum` — checksums to make sure downloads are not tampered with

Commit **both** files to git.

## Project layout

A common layout for applications:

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
Go enforces this: packages under `internal/` can only be imported by code inside the same module. Use it for code that isn't meant to be a public library.
:::

Start simple. A small program can just be `main.go` in the root. Add folders when the code grows.

## Package naming

- Short, lowercase, one word: `store`, `auth`, `httputil`
- Avoid generic names like `utils`, `common`, `helpers`
- The package name is part of how things read: `store.New()`, `auth.Login()` — so avoid repetition like `store.StoreNew()`

## init functions

A package can have `func init()` that runs automatically before `main`. Use it rarely — explicit setup in `main` is easier to follow.

## Useful go commands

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

## Exercises

1. Create a module with a `cmd/greet/main.go` and an `internal/greeting` package that exports `Hello(name string) string`.
2. Add `github.com/google/uuid` as a dependency and print a new UUID.
3. Try importing an unexported function from another package. Read the compiler error.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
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

::: details Solution 2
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

`go.mod` now lists `github.com/google/uuid` in a `require` block, and `go.sum` contains its checksums.
:::

::: details Solution 3
If `greeting` has `func helper() {}` and `main.go` calls `greeting.helper()`, the compiler says:

```
./main.go:9:14: undefined: greeting.helper
```

Go doesn't even admit the name exists outside the package — that's how unexported names keep a package's internals private. (In the same way, importing an `internal/` package from a *different* module fails with `use of internal package ... not allowed`.)
:::
