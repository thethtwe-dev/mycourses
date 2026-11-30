# Testing

Go has testing built in — no framework needed.

## Your first test

Test files end with `_test.go` and live next to the code they test.

```go
// calc.go
package calc

func Add(a, b int) int {
    return a + b
}
```

```go
// calc_test.go
package calc

import "testing"

func TestAdd(t *testing.T) {
    got := Add(2, 3)
    want := 5
    if got != want {
        t.Errorf("Add(2, 3) = %d; want %d", got, want)
    }
}
```

```bash
go test ./...
go test -v ./...        # verbose
go test -run TestAdd    # only matching tests
go test -race ./...     # with the race detector
go test -cover ./...    # show coverage percentage
```

- `t.Errorf` reports a failure and **continues** the test.
- `t.Fatalf` reports a failure and **stops** this test.

## Table-driven tests

The most common Go testing style — one test function, many cases:

```go
func TestIsPalindrome(t *testing.T) {
    tests := []struct {
        name  string
        input string
        want  bool
    }{
        {"empty", "", true},
        {"single letter", "a", true},
        {"palindrome", "racecar", true},
        {"not palindrome", "hello", false},
        {"mixed case", "Level", true},
    }

    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            if got := IsPalindrome(tt.input); got != tt.want {
                t.Errorf("IsPalindrome(%q) = %v; want %v", tt.input, got, tt.want)
            }
        })
    }
}
```

```go
func IsPalindrome(s string) bool {
    r := []rune(strings.ToLower(s))
    for i, j := 0, len(r)-1; i < j; i, j = i+1, j-1 {
        if r[i] != r[j] {
            return false
        }
    }
    return true
}
```

`t.Run` creates **subtests**, so failures show exactly which case broke:

```
--- FAIL: TestIsPalindrome/mixed_case
```

## Testing errors

```go
func TestDivideByZero(t *testing.T) {
    _, err := Divide(1, 0)
    if err == nil {
        t.Fatal("expected an error, got nil")
    }
    if !errors.Is(err, ErrDivideByZero) {
        t.Errorf("got %v; want ErrDivideByZero", err)
    }
}
```

## Helpers

```go
func assertEqual[T comparable](t *testing.T, got, want T) {
    t.Helper()   // report the caller's line number on failure, not this one
    if got != want {
        t.Errorf("got %v; want %v", got, want)
    }
}
```

## Testing with interfaces (fakes)

Depend on an interface, then pass a fake in tests:

```go
type Clock interface {
    Now() time.Time
}

func Greeting(c Clock) string {
    if c.Now().Hour() < 12 {
        return "Good morning"
    }
    return "Good afternoon"
}

// in the test file
type fakeClock struct{ t time.Time }

func (f fakeClock) Now() time.Time { return f.t }

func TestGreeting(t *testing.T) {
    morning := fakeClock{time.Date(2025, 1, 1, 9, 0, 0, 0, time.UTC)}
    if got := Greeting(morning); got != "Good morning" {
        t.Errorf("got %q", got)
    }
}
```

## Benchmarks

```go
func BenchmarkIsPalindrome(b *testing.B) {
    for b.Loop() {               // Go 1.24+; older: for i := 0; i < b.N; i++
        IsPalindrome("racecar")
    }
}
```

```bash
go test -bench=. -benchmem
```

## Example tests (documentation that runs)

```go
func ExampleAdd() {
    fmt.Println(Add(2, 3))
    // Output: 5
}
```

The test fails if the printed output doesn't match the `// Output:` comment, and it appears in the package documentation.

## Exercises

1. Write table-driven tests for a `FizzBuzz(n int) string` function, including edge cases.
2. Write a `Stack` type with `Push`, `Pop` and `Len`, and test that `Pop` on an empty stack returns an error.
3. Write a benchmark comparing string concatenation with `+` vs `strings.Builder` for 1,000 pieces.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
<!-- check: file=fizzbuzz.go -->
```go
// fizzbuzz.go
package exercises

import "strconv"

func FizzBuzz(n int) string {
    switch {
    case n%15 == 0:
        return "FizzBuzz"
    case n%3 == 0:
        return "Fizz"
    case n%5 == 0:
        return "Buzz"
    default:
        return strconv.Itoa(n)
    }
}
```

<!-- check: file=fizzbuzz_test.go -->
```go
// fizzbuzz_test.go
package exercises

import "testing"

func TestFizzBuzz(t *testing.T) {
    tests := []struct {
        n    int
        want string
    }{
        {1, "1"}, {3, "Fizz"}, {5, "Buzz"}, {15, "FizzBuzz"},
        {30, "FizzBuzz"}, {0, "FizzBuzz"}, {-3, "Fizz"}, {98, "98"},
    }
    for _, tt := range tests {
        if got := FizzBuzz(tt.n); got != tt.want {
            t.Errorf("FizzBuzz(%d) = %q; want %q", tt.n, got, tt.want)
        }
    }
}
```
:::

::: details Solution 2
<!-- check: file=stack.go -->
```go
// stack.go
package exercises

import "errors"

var ErrEmptyStack = errors.New("stack is empty")

type Stack struct {
    items []int
}

func (s *Stack) Push(v int) { s.items = append(s.items, v) }
func (s *Stack) Len() int   { return len(s.items) }

func (s *Stack) Pop() (int, error) {
    if len(s.items) == 0 {
        return 0, ErrEmptyStack
    }
    v := s.items[len(s.items)-1]
    s.items = s.items[:len(s.items)-1]
    return v, nil
}
```

<!-- check: file=stack_test.go -->
```go
// stack_test.go
package exercises

import (
    "errors"
    "testing"
)

func TestPopEmpty(t *testing.T) {
    var s Stack
    if _, err := s.Pop(); !errors.Is(err, ErrEmptyStack) {
        t.Fatalf("got %v; want ErrEmptyStack", err)
    }
}

func TestPushPop(t *testing.T) {
    var s Stack
    s.Push(1)
    s.Push(2)
    if v, _ := s.Pop(); v != 2 {
        t.Errorf("Pop = %d; want 2 (last in, first out)", v)
    }
    if s.Len() != 1 {
        t.Errorf("Len = %d; want 1", s.Len())
    }
}
```
:::

::: details Solution 3
<!-- check: file=concat_test.go -->
```go
// concat_test.go
package exercises

import (
    "strings"
    "testing"
)

func BenchmarkConcatPlus(b *testing.B) {
    for b.Loop() {
        s := ""
        for range 1000 {
            s += "x"
        }
    }
}

func BenchmarkConcatBuilder(b *testing.B) {
    for b.Loop() {
        var sb strings.Builder
        for range 1000 {
            sb.WriteString("x")
        }
        _ = sb.String()
    }
}
```

```bash
go test -bench=Concat -benchmem
```

`+` creates a new string every time (≈1000 allocations, O(n²) copying); `strings.Builder` grows one buffer (a handful of allocations). Expect the Builder to be roughly 10–50× faster.
:::
