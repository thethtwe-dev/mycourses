# Pointers

A **pointer** holds the memory address of a value. Pointers let functions change the original value instead of a copy.

## & and *

- `&x` — "the address of x" → gives a pointer
- `*p` — "the value at p" → follows the pointer

```go
x := 10
p := &x            // p has type *int (pointer to int)

fmt.Println(p)     // 0xc000012345 (some address)
fmt.Println(*p)    // 10

*p = 20            // change the value through the pointer
fmt.Println(x)     // 20
```

```
  x ┌────┐        p ┌──────────┐
    │ 20 │ ◀───── │ &x (addr)│
    └────┘        └──────────┘
```

## Why pointers? Changing values in functions

Go passes arguments **by value** (copies them):

```go
func double(n int) {
    n *= 2            // changes the copy only
}

func doublePtr(n *int) {
    *n *= 2           // changes the original
}

func main() {
    x := 5
    double(x)
    fmt.Println(x)    // 5
    doublePtr(&x)
    fmt.Println(x)    // 10
}
```

## Pointers to structs

This is where pointers are used most:

```go
type Account struct {
    Owner   string
    Balance float64
}

func deposit(a *Account, amount float64) {
    a.Balance += amount   // Go auto-dereferences: same as (*a).Balance
}

func main() {
    acc := Account{Owner: "Su"}
    deposit(&acc, 100)
    fmt.Println(acc.Balance)   // 100
}
```

Creating a struct pointer directly:

```go
acc := &Account{Owner: "Aung"}   // acc is *Account
acc.Balance = 50
```

## new

`new(T)` allocates a zero value of type `T` and returns a pointer to it:

```go
n := new(int)   // *int pointing to 0
*n = 7
```

In practice, `&T{...}` is more common for structs.

## nil pointers

A pointer that points to nothing is `nil`. Following a nil pointer crashes the program:

```go
var p *Account
fmt.Println(p == nil)   // true
// fmt.Println(p.Owner) // ❌ panic: nil pointer dereference
```

Check for `nil` when a pointer might be empty:

```go
func findUser(id int) *User {
    if id != 1 {
        return nil   // "not found"
    }
    return &User{ID: 1, Name: "Su"}
}

if u := findUser(2); u != nil {
    fmt.Println(u.Name)
}
```

## When to use a pointer

| Use a pointer when... | Use a value when... |
|---|---|
| The function must **modify** the value | The value is small and read-only |
| The struct is **large** (avoid copying) | It's a basic type: `int`, `string`, `bool` |
| You need to represent "no value" (`nil`) | It's naturally a value, e.g. `time.Time`, `Point` |

::: info Slices and maps
Slices and maps already contain internal pointers, so you rarely need `*[]int` or `*map[...]`. Passing them directly is enough to modify their **contents**.
:::

::: tip No pointer arithmetic
Unlike C, Go doesn't allow `p++` on pointers. Go is also garbage-collected — you never free memory yourself. Returning a pointer to a local variable is perfectly safe.
:::

## Exercises

1. Write `swap(a, b *int)` that swaps two integers.
2. Write a `Counter` struct and a function `increment(c *Counter)`. Call it 3 times and print the count.
3. Write `resetScores(students []Student)` that sets every student's score to 0. Does it need a pointer? Try it and explain why.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
```go
func swap(a, b *int) {
    *a, *b = *b, *a
}

// x, y := 1, 2
// swap(&x, &y)  → x == 2, y == 1
```
:::

::: details Solution 2
```go
package main

import "fmt"

type Counter struct {
    Count int
}

func increment(c *Counter) {
    c.Count++
}

func main() {
    c := Counter{}
    increment(&c)
    increment(&c)
    increment(&c)
    fmt.Println(c.Count) // 3
}
```
:::

::: details Solution 3
```go
type Student struct {
    Name  string
    Score int
}

func resetScores(students []Student) {
    for i := range students {
        students[i].Score = 0 // modify through the index
    }
}
```

It does **not** need a pointer to the slice: a slice header contains a pointer to the underlying array, so the function changes the caller's elements.

But beware — this version does **nothing**:

```go
func resetScoresWrong(students []Student) {
    for _, s := range students {
        s.Score = 0 // s is a COPY of each element
    }
}
```
:::
