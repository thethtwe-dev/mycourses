# Test ရေးခြင်း

Go မှာ testing က built-in ပါပြီးသားပါ — framework မလိုပါဘူး။

## ပထမဆုံး test

Test file တွေက `_test.go` နဲ့ ဆုံးပြီး သူတို့ test လုပ်တဲ့ code ဘေးမှာ ရှိပါတယ်။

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

- `t.Errorf` က failure ကို report လုပ်ပြီး test ကို **ဆက်လုပ်** ပါတယ်။
- `t.Fatalf` က failure ကို report လုပ်ပြီး ဒီ test ကို **ရပ်** ပါတယ်။

## Table-driven test များ

Go မှာ အသုံးအများဆုံး testing ပုံစံပါ — test function တစ်ခု၊ case အများကြီး:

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

`t.Run` က **subtest** တွေ ဆောက်ပေးတာမို့ ဘယ် case ပျက်သွားလဲဆိုတာ failure မှာ အတိအကျ ပြပါတယ်:

```
--- FAIL: TestIsPalindrome/mixed_case
```

## Error တွေကို test လုပ်ခြင်း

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

## Helper များ

```go
func assertEqual[T comparable](t *testing.T, got, want T) {
    t.Helper()   // report the caller's line number on failure, not this one
    if got != want {
        t.Errorf("got %v; want %v", got, want)
    }
}
```

## Interface နဲ့ test လုပ်ခြင်း (fake များ)

Interface ပေါ်မှာ မှီခိုထားပြီး test တွေမှာ fake တစ်ခု ထည့်ပေးပါ:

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

## Benchmark များ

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

## Example test များ (run လို့ရတဲ့ documentation)

```go
func ExampleAdd() {
    fmt.Println(Add(2, 3))
    // Output: 5
}
```

Print ထုတ်တဲ့ output က `// Output:` comment နဲ့ မကိုက်ရင် test fail ဖြစ်ပြီး ဒါက package documentation ထဲမှာလည်း ပေါ်ပါတယ်။

## လေ့ကျင့်ခန်းများ

1. `FizzBuzz(n int) string` function အတွက် edge case တွေပါ ပါဝင်တဲ့ table-driven test တွေ ရေးပါ။
2. `Push`, `Pop` နဲ့ `Len` ပါတဲ့ `Stack` type တစ်ခု ရေးပြီး stack ဗလာမှာ `Pop` လုပ်ရင် error ပြန်ပေးကြောင်း test လုပ်ပါ။
3. အပိုင်း ၁,၀၀၀ အတွက် `+` နဲ့ string ဆက်တာနဲ့ `strings.Builder` ကို နှိုင်းယှဉ်တဲ့ benchmark ရေးပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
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

::: details အဖြေ ၂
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

::: details အဖြေ ၃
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

`+` က တစ်ခါတိုင်း string အသစ် ဆောက်ပါတယ် (allocation ≈1000 ခု၊ O(n²) copy ကူးခြင်း)။ `strings.Builder` ကတော့ buffer တစ်ခုတည်းကို ချဲ့သွားပါတယ် (allocation အနည်းငယ်ပဲ)။ Builder က ၁၀–၅၀ ဆလောက် ပိုမြန်မယ်လို့ မျှော်လင့်ရပါမယ်။
:::
