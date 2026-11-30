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
