# Error Handling

Go has no exceptions. Errors are ordinary **values** returned from functions, and you handle them with normal `if` statements.

## The error interface

```go
type error interface {
    Error() string
}
```

Any type with an `Error() string` method is an error.

## Creating and returning errors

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

The caller **checks** the error immediately:

```go
result, err := divide(10, 0)
if err != nil {
    fmt.Println("Error:", err)
    return
}
fmt.Println(result)
```

::: tip Handle errors once
Either handle an error (log it, retry, show a message) **or** return it to your caller — not both. Logging *and* returning causes the same error to appear many times in your logs.
:::

## Wrapping errors with context

Use `%w` with `fmt.Errorf` to add context while keeping the original error inside:

```go
func loadConfig(path string) ([]byte, error) {
    data, err := os.ReadFile(path)
    if err != nil {
        return nil, fmt.Errorf("load config %q: %w", path, err)
    }
    return data, nil
}
```

The message becomes a readable chain:

```
load config "app.json": open app.json: no such file or directory
```

## Sentinel errors and errors.Is

A **sentinel error** is a predefined error value that callers can check for:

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

::: warning
Don't compare with `err == ErrNotFound` — it fails once the error is wrapped. Always use `errors.Is`.
:::

## Custom error types and errors.As

When the caller needs **details** about the error, define a struct type:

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

## Combining errors

```go
err := errors.Join(
    errors.New("name is required"),
    errors.New("email is invalid"),
)
fmt.Println(err)
// name is required
// email is invalid
```

## panic and recover

`panic` stops normal execution — use it only for **programmer bugs** that should never happen (like an impossible state), not for normal errors like "file not found".

```go
func mustPositive(n int) int {
    if n < 0 {
        panic("negative value: this is a bug")
    }
    return n
}
```

`recover` can catch a panic inside a deferred function. Servers use this so one bad request doesn't crash everything:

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

## Summary

| Situation | Use |
|---|---|
| Simple error message | `errors.New("...")` |
| Message with values / add context | `fmt.Errorf("...: %w", err)` |
| Caller checks for a specific condition | Sentinel `var ErrX = errors.New(...)` + `errors.Is` |
| Caller needs details | Custom error type + `errors.As` |
| Impossible state / programmer bug | `panic` |

## Exercises

1. Write `parsePort(s string) (int, error)` that returns a wrapped error for non-numbers and an error for values outside 1–65535.
2. Create `ErrInsufficientFunds` and use `errors.Is` to detect it after wrapping it twice.
3. Write a `validateUser` function that collects all problems with `errors.Join`.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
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

::: details Solution 2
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

::: details Solution 3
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
