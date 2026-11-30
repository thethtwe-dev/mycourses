# Functions

## Defining functions

```go
func add(a int, b int) int {
    return a + b
}

// parameters of the same type can share the type
func multiply(a, b int) int {
    return a * b
}
```

## Multiple return values

Go functions can return more than one value. This is how Go reports errors:

```go
func divide(a, b float64) (float64, error) {
    if b == 0 {
        return 0, errors.New("cannot divide by zero")
    }
    return a / b, nil
}

func main() {
    result, err := divide(10, 0)
    if err != nil {
        fmt.Println("Error:", err)
        return
    }
    fmt.Println(result)
}
```

::: tip The Go way
`value, err := f()` followed by `if err != nil { ... }` is the most common pattern in Go. You'll learn more in the **Error Handling** lesson.
:::

### Named return values

```go
func minMax(nums []int) (min, max int) {
    min, max = nums[0], nums[0]
    for _, n := range nums {
        if n < min {
            min = n
        }
        if n > max {
            max = n
        }
    }
    return // returns min and max
}
```

Use named returns for short functions where the names add meaning. In long functions they can make code harder to follow.

## Variadic functions

`...` accepts any number of arguments:

```go
func sum(nums ...int) int {
    total := 0
    for _, n := range nums {
        total += n
    }
    return total
}

fmt.Println(sum(1, 2, 3))      // 6
nums := []int{4, 5, 6}
fmt.Println(sum(nums...))      // 15 — spread a slice
```

## Functions are values

```go
func apply(nums []int, f func(int) int) []int {
    result := make([]int, 0, len(nums))
    for _, n := range nums {
        result = append(result, f(n))
    }
    return result
}

double := func(x int) int { return x * 2 }
fmt.Println(apply([]int{1, 2, 3}, double))   // [2 4 6]
```

## Closures

A function can capture variables from its surroundings:

```go
func counter() func() int {
    count := 0
    return func() int {
        count++
        return count
    }
}

next := counter()
fmt.Println(next(), next(), next())   // 1 2 3
```

## defer

`defer` schedules a call to run **when the surrounding function returns**. It's used for cleanup:

```go
func readFile(path string) error {
    f, err := os.Open(path)
    if err != nil {
        return err
    }
    defer f.Close()   // runs when readFile returns, no matter how

    // ... use f ...
    return nil
}
```

Several deferred calls run in **reverse** order (last in, first out):

```go
func main() {
    defer fmt.Println("1")
    defer fmt.Println("2")
    fmt.Println("start")
}
// start
// 2
// 1
```

## Exported vs unexported

In Go, a name starting with a **capital letter** is visible to other packages (exported). Lowercase names are private to the package.

```go
func Add(a, b int) int { return a + b } // exported: other packages can call it
func helper()          {}               // unexported: only this package
```

## Exercises

1. Write `isPrime(n int) bool` and use it to print all primes below 100.
2. Write `stats(nums ...float64) (min, max, avg float64)`.
3. Write `parseAge(s string) (int, error)` that returns an error if the age is not a number or is negative.
4. Write a `makeMultiplier(factor int) func(int) int` closure.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
```go
package main

import "fmt"

func isPrime(n int) bool {
    if n < 2 {
        return false
    }
    for d := 2; d*d <= n; d++ {
        if n%d == 0 {
            return false
        }
    }
    return true
}

func main() {
    for n := 2; n < 100; n++ {
        if isPrime(n) {
            fmt.Print(n, " ")
        }
    }
    fmt.Println()
}
```
:::

::: details Solution 2
```go
package main

import "fmt"

func stats(nums ...float64) (min, max, avg float64) {
    if len(nums) == 0 {
        return 0, 0, 0
    }
    min, max = nums[0], nums[0]
    sum := 0.0
    for _, n := range nums {
        if n < min {
            min = n
        }
        if n > max {
            max = n
        }
        sum += n
    }
    return min, max, sum / float64(len(nums))
}

func main() {
    fmt.Println(stats(4, 8, 15, 16, 23, 42)) // 4 42 18
}
```
:::

::: details Solution 3
```go
package main

import (
    "errors"
    "fmt"
    "strconv"
)

func parseAge(s string) (int, error) {
    age, err := strconv.Atoi(s)
    if err != nil {
        return 0, fmt.Errorf("age %q is not a number", s)
    }
    if age < 0 {
        return 0, errors.New("age cannot be negative")
    }
    return age, nil
}

func main() {
    for _, input := range []string{"25", "abc", "-3"} {
        age, err := parseAge(input)
        if err != nil {
            fmt.Println("error:", err)
            continue
        }
        fmt.Println("age:", age)
    }
}
```
:::

::: details Solution 4
```go
package main

import "fmt"

func makeMultiplier(factor int) func(int) int {
    return func(x int) int {
        return x * factor
    }
}

func main() {
    double := makeMultiplier(2)
    triple := makeMultiplier(3)
    fmt.Println(double(10), triple(10)) // 20 30
}
```
:::
