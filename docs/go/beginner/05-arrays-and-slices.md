# Arrays & Slices

## Arrays

An array has a **fixed size** that is part of its type.

```go
var scores [3]int              // [0 0 0]
scores[0] = 90
primes := [5]int{2, 3, 5, 7, 11}
fmt.Println(len(primes))       // 5
```

`[3]int` and `[5]int` are **different types**. Because of this, arrays are rarely used directly — you will almost always use **slices**.

## Slices

A slice is a flexible, growable view of a list of items.

```go
fruits := []string{"apple", "banana"}   // no size inside []
fruits = append(fruits, "mango")
fmt.Println(fruits, len(fruits))        // [apple banana mango] 3
```

::: warning Always assign the result of `append`
`append` may create a new underlying array, so you must write `s = append(s, x)`.
:::

### Slicing

```go
nums := []int{10, 20, 30, 40, 50}
fmt.Println(nums[1:3])   // [20 30]   — start included, end excluded
fmt.Println(nums[:2])    // [10 20]
fmt.Println(nums[3:])    // [40 50]
```

### make, length and capacity

```go
s := make([]int, 0, 10)   // length 0, capacity 10
fmt.Println(len(s), cap(s))
```

- **length** — how many items the slice has now
- **capacity** — how many items fit before Go must allocate a bigger array

If you know roughly how many items you'll add, pre-allocate the capacity to avoid repeated copying.

### How slices work inside

A slice is a small struct: a **pointer** to an array, a **length**, and a **capacity**.

```
 slice  ┌──────┬─────┬─────┐
        │ ptr  │ len │ cap │
        └──┬───┴─────┴─────┘
           ▼
 array  [ 10 | 20 | 30 | 40 | 50 ]
```

This means two slices can share the same data:

```go
a := []int{1, 2, 3, 4}
b := a[1:3]         // [2 3] — shares a's array
b[0] = 99
fmt.Println(a)      // [1 99 3 4]  😮 a changed too!
```

To get an independent copy:

```go
c := make([]int, len(a))
copy(c, a)
// or: c := slices.Clone(a)
```

### Removing an item

```go
s := []int{1, 2, 3, 4, 5}
i := 2
s = append(s[:i], s[i+1:]...)   // remove index 2 → [1 2 4 5]

// or with the slices package (Go 1.21+):
s = slices.Delete(s, 0, 1)      // remove index 0 → [2 4 5]
```

## The slices package

```go
import "slices"

nums := []int{5, 2, 9, 1}
slices.Sort(nums)                       // [1 2 5 9]
fmt.Println(slices.Contains(nums, 9))   // true
fmt.Println(slices.Index(nums, 5))      // 2
fmt.Println(slices.Max(nums))           // 9
slices.Reverse(nums)                    // [9 5 2 1]
```

Sorting by a custom rule:

```go
people := []struct {
    Name string
    Age  int
}{{"Su", 25}, {"Aung", 30}, {"Hla", 22}}

slices.SortFunc(people, func(a, b struct {
    Name string
    Age  int
}) int {
    return a.Age - b.Age
})
```

(This looks long because of the anonymous struct — after the **Structs** lesson you'll give it a name.)

## 2D slices

```go
grid := [][]int{
    {1, 2, 3},
    {4, 5, 6},
}
fmt.Println(grid[1][2])   // 6

for _, row := range grid {
    for _, v := range row {
        fmt.Print(v, " ")
    }
    fmt.Println()
}
```

## nil slices

```go
var s []int          // nil slice: len 0, no allocation
fmt.Println(s == nil, len(s))   // true 0
s = append(s, 1)     // works fine
```

A nil slice behaves like an empty slice in almost every way — you don't need to check for `nil` before `append` or `range`.

## Exercises

1. Write `reverse(s []int) []int` that returns a new reversed slice without modifying the input.
2. Write `unique(s []string) []string` that removes duplicates while keeping order.
3. Write `chunk(s []int, size int) [][]int` that splits a slice into groups.
4. Experiment: append to a slice in a loop and print `len` and `cap` after each append. What pattern do you see?

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
```go
func reverse(s []int) []int {
    out := make([]int, len(s))
    for i, v := range s {
        out[len(s)-1-i] = v
    }
    return out
}
```
:::

::: details Solution 2
```go
func unique(s []string) []string {
    seen := map[string]bool{}
    var out []string
    for _, v := range s {
        if !seen[v] {
            seen[v] = true
            out = append(out, v)
        }
    }
    return out
}
```
:::

::: details Solution 3
```go
func chunk(s []int, size int) [][]int {
    var out [][]int
    for i := 0; i < len(s); i += size {
        end := min(i+size, len(s))
        out = append(out, s[i:end])
    }
    return out
}

// chunk([]int{1, 2, 3, 4, 5}, 2) → [[1 2] [3 4] [5]]
```
:::

::: details Solution 4
```go
package main

import "fmt"

func main() {
    var s []int
    prevCap := -1
    for i := range 20 {
        s = append(s, i)
        if cap(s) != prevCap {
            fmt.Printf("len=%2d cap=%2d\n", len(s), cap(s))
            prevCap = cap(s)
        }
    }
}
```

Output: capacity jumps `1, 2, 4, 8, 16, 32...` — it **doubles** each time the slice is full (for large slices Go grows more slowly, about 1.25×). Because growth is rare, `append` is O(1) on average.
:::
