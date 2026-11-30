# Maps

A map stores **key → value** pairs, with fast lookup by key.

```go
ages := map[string]int{
    "Aung": 30,
    "Su":   25,
}

ages["Hla"] = 22          // add
ages["Su"] = 26           // update
delete(ages, "Aung")      // remove
fmt.Println(ages["Su"])   // 26
fmt.Println(len(ages))    // 2
```

## Checking if a key exists

Reading a missing key returns the **zero value** — it does not fail:

```go
fmt.Println(ages["Nobody"])   // 0
```

So how do you tell "missing" from "value is 0"? Use the **comma ok** idiom:

```go
age, ok := ages["Nobody"]
if !ok {
    fmt.Println("not found")
}

if age, ok := ages["Su"]; ok {
    fmt.Println("Su is", age)
}
```

## Creating maps

```go
m1 := map[string]int{}         // empty, ready to use
m2 := make(map[string]int)     // same
m3 := make(map[string]int, 100) // with a size hint

var m4 map[string]int          // nil map
// m4["x"] = 1                 // ❌ panic: assignment to entry in nil map
```

::: danger nil maps
You can **read** from a nil map, but writing to it crashes the program. Always create maps with `make` or a literal.
:::

## Looping

```go
prices := map[string]int{"apple": 500, "mango": 1200, "lime": 100}

for fruit, price := range prices {
    fmt.Println(fruit, price)
}
```

::: warning Random order
Map iteration order is **random** on purpose. If you need a stable order, sort the keys first:

```go
keys := slices.Sorted(maps.Keys(prices))   // Go 1.23+
for _, k := range keys {
    fmt.Println(k, prices[k])
}
```
:::

## Counting words

A classic map use:

```go
text := "go is fun and go is fast"
counts := map[string]int{}
for _, word := range strings.Fields(text) {
    counts[word]++    // missing keys start at 0
}
fmt.Println(counts)   // map[and:1 fast:1 fun:1 go:2 is:2]
```

## Maps of slices and nested maps

```go
// group students by class
classes := map[string][]string{}
classes["A"] = append(classes["A"], "Aung")
classes["A"] = append(classes["A"], "Su")
classes["B"] = append(classes["B"], "Hla")

// nested map — inner maps must be created first
scores := map[string]map[string]int{}
scores["Aung"] = map[string]int{}
scores["Aung"]["math"] = 90
```

## Sets with maps

Go has no built-in set type. Use a map with empty struct values:

```go
seen := map[string]struct{}{}
seen["go"] = struct{}{}
seen["python"] = struct{}{}

if _, ok := seen["go"]; ok {
    fmt.Println("already seen")
}
```

`struct{}` takes zero bytes of memory. Some people use `map[string]bool` instead, which is easier to read.

## Maps are references

Passing a map to a function does **not** copy it — changes are visible to the caller:

```go
func addBonus(scores map[string]int) {
    for name := range scores {
        scores[name] += 5
    }
}
```

## Exercises

1. Count how many times each letter appears in a word.
2. Given a slice of words, group them by their first letter into `map[byte][]string`.
3. Find the first non-repeating character in a string, e.g. `"swiss"` → `'w'`.
4. Write `invert(m map[string]int) map[int]string`.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
```go
package main

import "fmt"

func main() {
    counts := map[rune]int{}
    for _, ch := range "mississippi" {
        counts[ch]++
    }
    for ch, n := range counts {
        fmt.Printf("%c: %d\n", ch, n)
    }
}
```
:::

::: details Solution 2
```go
func groupByFirstLetter(words []string) map[byte][]string {
    groups := map[byte][]string{}
    for _, w := range words {
        if w == "" {
            continue
        }
        groups[w[0]] = append(groups[w[0]], w)
    }
    return groups
}
```
:::

::: details Solution 3
```go
func firstUnique(s string) (rune, bool) {
    counts := map[rune]int{}
    for _, ch := range s {
        counts[ch]++
    }
    for _, ch := range s { // second pass keeps the original order
        if counts[ch] == 1 {
            return ch, true
        }
    }
    return 0, false
}

// firstUnique("swiss") → 'w', true
```
:::

::: details Solution 4
```go
func invert(m map[string]int) map[int]string {
    out := make(map[int]string, len(m))
    for k, v := range m {
        out[v] = k // if two keys share a value, only one survives
    }
    return out
}
```
:::
