# Generic များ

Generic တွေက type safety ကို မထိခိုက်ဘဲ **type အမျိုးမျိုး** နဲ့ အလုပ်လုပ်တဲ့ function နဲ့ type တွေကို ရေးနိုင်အောင် လုပ်ပေးပါတယ်။

## ပြဿနာ

Generic မရှိရင် type တစ်ခုချင်းစီအတွက် function တစ်ခုတည်းကို ထပ်ခါထပ်ခါ ရေးရပါလိမ့်မယ်:

```go
func SumInts(nums []int) int             { /* loop and add */ }
func SumFloats(nums []float64) float64 { /* the exact same loop again */ }
```

## Generic function များ

Type parameter တွေကို လေးထောင့်ကွင်း `[]` ထဲမှာ ရေးပါတယ်:

```go
type Number interface {
    ~int | ~int64 | ~float64
}

func Sum[T Number](nums []T) T {
    var total T
    for _, n := range nums {
        total += n
    }
    return total
}

func main() {
    fmt.Println(Sum([]int{1, 2, 3}))         // 6
    fmt.Println(Sum([]float64{1.5, 2.5}))    // 4
}
```

- `T` က **type parameter** ပါ။
- `Number` က **constraint** ပါ — `T` က ဘယ် type တွေ ဖြစ်နိုင်လဲ ပြောပါတယ်။
- `~int` ဆိုတာ "int **ဒါမှမဟုတ် underlying type က int ဖြစ်တဲ့ ဘယ် type မဆို**" (ဥပမာ `type Score int`) လို့ ဆိုလိုပါတယ်။

Go က argument တွေကနေ `T` ကို များသောအားဖြင့် **ခန့်မှန်း (infer)** ပေးတာမို့ `Sum[int](...)` လို့ ရေးရတာ ရှားပါတယ်။

## Built-in constraint များ

```go
import "cmp"

// any        — any type at all
// comparable — types that support == and != (needed for map keys)
// cmp.Ordered — types that support < <= > >=

func Max[T cmp.Ordered](a, b T) T {
    if a > b {
        return a
    }
    return b
}

func Contains[T comparable](items []T, target T) bool {
    for _, item := range items {
        if item == target {
            return true
        }
    }
    return false
}
```

## Map၊ Filter၊ Reduce

```go
func Map[T, U any](items []T, f func(T) U) []U {
    out := make([]U, 0, len(items))
    for _, item := range items {
        out = append(out, f(item))
    }
    return out
}

func Filter[T any](items []T, keep func(T) bool) []T {
    var out []T
    for _, item := range items {
        if keep(item) {
            out = append(out, item)
        }
    }
    return out
}

func Reduce[T, A any](items []T, initial A, f func(A, T) A) A {
    acc := initial
    for _, item := range items {
        acc = f(acc, item)
    }
    return acc
}

func main() {
    nums := []int{1, 2, 3, 4, 5}
    squares := Map(nums, func(n int) int { return n * n })
    evens := Filter(nums, func(n int) bool { return n%2 == 0 })
    labels := Map(nums, func(n int) string { return fmt.Sprintf("#%d", n) })
    total := Reduce(nums, 0, func(acc, n int) int { return acc + n })
    fmt.Println(squares, evens, labels, total)
}
```

## Generic type များ

```go
type Stack[T any] struct {
    items []T
}

func (s *Stack[T]) Push(v T) {
    s.items = append(s.items, v)
}

func (s *Stack[T]) Pop() (T, bool) {
    var zero T
    if len(s.items) == 0 {
        return zero, false
    }
    v := s.items[len(s.items)-1]
    s.items = s.items[:len(s.items)-1]
    return v, true
}

func main() {
    var s Stack[string]
    s.Push("a")
    s.Push("b")
    v, _ := s.Pop()
    fmt.Println(v)   // b
}
```

Generic `Pair` နဲ့ generic `Set`:

```go
type Pair[K comparable, V any] struct {
    Key   K
    Value V
}

type Set[T comparable] map[T]struct{}

func (s Set[T]) Add(v T) { s[v] = struct{}{} }

func (s Set[T]) Has(v T) bool {
    _, ok := s[v]
    return ok
}
```

## Standard library မှာ အများကြီး ရှိပြီးသားပါ

ကိုယ်တိုင် မရေးခင် `slices` နဲ့ `maps` ကို အရင်ကြည့်ပါ:

```go
slices.Contains(nums, 3)
slices.Index(nums, 3)
slices.Max(nums)
slices.SortFunc(people, func(a, b Person) int { return cmp.Compare(a.Age, b.Age) })
maps.Keys(m)
```

## Generic ကို ဘယ်အချိန် သုံးမလဲ

✅ Data structure တွေ (stack, queue, tree, set) နဲ့ slice/map ပေါ်က helper တွေ။
❌ ရိုးရိုး interface နဲ့ ရတဲ့အခါ — value ပေါ်မှာ method တွေကိုပဲ ခေါ်ရင် interface က ပိုရိုးရှင်းပါတယ်။

## လေ့ကျင့်ခန်းများ

1. Slice ဗလာဆိုရင် error ပြန်ပေးတဲ့ `Min[T cmp.Ordered](items []T) (T, error)` ကို ရေးပါ။
2. `Enqueue`, `Dequeue` နဲ့ `Len` ပါတဲ့ generic `Queue[T]` ကို ရေးပါ။
3. `GroupBy[T any, K comparable](items []T, key func(T) K) map[K][]T` ကို ရေးပြီး စကားလုံးတွေကို အရှည်အလိုက် အုပ်စုဖွဲ့ဖို့ သုံးပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```go
package main

import (
    "cmp"
    "errors"
    "fmt"
)

func Min[T cmp.Ordered](items []T) (T, error) {
    var zero T
    if len(items) == 0 {
        return zero, errors.New("empty slice")
    }
    m := items[0]
    for _, v := range items[1:] {
        if v < m {
            m = v
        }
    }
    return m, nil
}

func main() {
    fmt.Println(Min([]int{4, 2, 8}))          // 2 <nil>
    fmt.Println(Min([]string{"go", "c", "py"})) // c <nil>
    fmt.Println(Min([]float64{}))             // 0 empty slice
}
```
:::

::: details အဖြေ ၂
```go
type Queue[T any] struct {
    items []T
}

func (q *Queue[T]) Enqueue(v T) { q.items = append(q.items, v) }
func (q *Queue[T]) Len() int    { return len(q.items) }

func (q *Queue[T]) Dequeue() (T, bool) {
    var zero T
    if len(q.items) == 0 {
        return zero, false
    }
    v := q.items[0]
    q.items = q.items[1:]
    return v, true
}
```
:::

::: details အဖြေ ၃
```go
package main

import "fmt"

func GroupBy[T any, K comparable](items []T, key func(T) K) map[K][]T {
    groups := make(map[K][]T)
    for _, item := range items {
        k := key(item)
        groups[k] = append(groups[k], item)
    }
    return groups
}

func main() {
    words := []string{"go", "is", "fun", "and", "fast", "code"}
    byLen := GroupBy(words, func(w string) int { return len(w) })
    fmt.Println(byLen) // map[2:[go is] 3:[fun and] 4:[fast code]]
}
```
:::
