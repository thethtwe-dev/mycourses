# Generics

Generics let you write functions and types that work with **many types** while staying type-safe.

## The problem

Without generics you'd write the same function again for each type:

```go
func SumInts(nums []int) int             { /* loop and add */ }
func SumFloats(nums []float64) float64 { /* the exact same loop again */ }
```

## Generic functions

Type parameters go in square brackets:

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

- `T` is a **type parameter**.
- `Number` is a **constraint** — it says which types `T` may be.
- `~int` means "int **or any type whose underlying type is int**" (like `type Score int`).

Go usually **infers** `T` from the arguments, so you rarely write `Sum[int](...)`.

## Built-in constraints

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

## Map, Filter, Reduce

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

## Generic types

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

A generic `Pair` and a generic `Set`:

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

## The standard library already has many

Before writing your own, check `slices` and `maps`:

```go
slices.Contains(nums, 3)
slices.Index(nums, 3)
slices.Max(nums)
slices.SortFunc(people, func(a, b Person) int { return cmp.Compare(a.Age, b.Age) })
maps.Keys(m)
```

## When to use generics

✅ Data structures (stacks, queues, trees, sets) and helpers on slices/maps.
❌ When a normal interface works — if you only call methods on a value, an interface is simpler.

## Exercises

1. Write `Min[T cmp.Ordered](items []T) (T, error)` that returns an error for an empty slice.
2. Write a generic `Queue[T]` with `Enqueue`, `Dequeue` and `Len`.
3. Write `GroupBy[T any, K comparable](items []T, key func(T) K) map[K][]T` and use it to group words by length.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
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

::: details Solution 2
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

::: details Solution 3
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
