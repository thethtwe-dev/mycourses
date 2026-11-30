# Big-O: Measuring Efficiency

How do we say one algorithm is "faster" than another? Timing it isn't enough — it depends on the computer, the language and the input. Instead we ask:

> **As the input size `n` grows, how does the number of steps grow?**

That's what **Big-O notation** describes.

## A first example

Find whether a number is in a list:

::: code-group
```python [Python]
def contains(nums, target):
    for n in nums:          # in the worst case, checks every item
        if n == target:
            return True
    return False
```

```go [Go]
func contains(nums []int, target int) bool {
    for _, n := range nums { // in the worst case, checks every item
        if n == target {
            return true
        }
    }
    return false
}
```
:::

With 10 items it does up to 10 checks; with 1,000,000 items, up to 1,000,000. The work grows **linearly** with `n`, so it is **O(n)**.

## Common complexities

| Big-O | Name | Example | n = 1,000,000 → steps |
|---|---|---|---|
| **O(1)** | Constant | Read `arr[i]`, dict lookup | 1 |
| **O(log n)** | Logarithmic | Binary search | ~20 |
| **O(n)** | Linear | Loop through a list | 1,000,000 |
| **O(n log n)** | Linearithmic | Good sorting (merge sort) | ~20,000,000 |
| **O(n²)** | Quadratic | Nested loops over the list | 1,000,000,000,000 |
| **O(2ⁿ)** | Exponential | All subsets | more than atoms in the universe |

Notice how quickly the bottom rows explode. Going from O(n²) to O(n log n) is often the difference between "runs forever" and "instant".

::: tip Rule of thumb
A computer does roughly **100 million simple operations per second**. If `n = 100,000`, an O(n²) algorithm needs 10 billion steps (~100 s) — too slow. O(n log n) needs ~1.7 million (instant).
:::

## Rules for calculating Big-O

**1. Drop constants.** O(2n) → O(n). O(500) → O(1).

<!-- check: skip -->
```python
for x in nums: print(x)   # n
for x in nums: print(x)   # n   → total 2n → O(n)
```

**2. Keep only the biggest term.** O(n² + n) → O(n²). When `n` is huge, `n` is tiny compared to `n²`.

**3. Nested loops multiply.**

::: code-group
```python [Python]
def has_duplicate(nums):          # O(n²)
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] == nums[j]:
                return True
    return False
```

```go [Go]
func hasDuplicate(nums []int) bool { // O(n²)
    for i := 0; i < len(nums); i++ {
        for j := i + 1; j < len(nums); j++ {
            if nums[i] == nums[j] {
                return true
            }
        }
    }
    return false
}
```
:::

**4. Halving each step → log n.**

```python
n = 1_000_000
steps = 0
while n > 1:
    n //= 2
    steps += 1
print(steps)   # 19 — log₂(1,000,000) ≈ 20
```

**5. Different inputs get different letters.** Looping over list `a` then list `b` is O(a + b); nested is O(a × b).

## The same problem, faster

`has_duplicate` above is O(n²). Using a set (O(1) lookups) makes it O(n):

::: code-group
```python [Python]
def has_duplicate(nums):          # O(n)
    seen = set()
    for n in nums:
        if n in seen:
            return True
        seen.add(n)
    return False
```

```go [Go]
func hasDuplicate(nums []int) bool { // O(n)
    seen := make(map[int]bool)
    for _, n := range nums {
        if seen[n] {
            return true
        }
        seen[n] = true
    }
    return false
}
```
:::

This is the most common trick in this whole course: **trade a little memory for a lot of speed**.

## Space complexity

Big-O also measures **extra memory**. The set version uses O(n) extra space; the nested-loop version uses O(1). Often you trade one for the other.

## Best, average and worst case

`contains()` finds the target immediately if it's first (best case O(1)), but usually we care about the **worst case** — it's a guarantee.

## Cost of common operations

| Operation | Python `list` / Go slice | Python `dict`/`set` / Go `map` |
|---|---|---|
| Access by index | O(1) | — |
| Search for a value | O(n) | **O(1)** average |
| Append at end | O(1) amortised | O(1) |
| Insert / delete at start | **O(n)** | — |
| Insert / delete by key | — | O(1) average |
| Sort | O(n log n) | — |

## Exercises

What is the Big-O time complexity of each?

1. Printing every pair `(i, j)` from a list of `n` items.
2. Summing the digits of a number `n` (e.g. 4821 → 15).
3. For each item in list `a` (size m), checking if it's in **set** `b` (size k).
4. Rewrite `count_common(a, b)` — which counts items in both lists — from O(n²) to O(n).

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Answers 1–3
1. **O(n²)** — there are n × n (or n(n−1)/2) pairs, and printing each is O(1).
2. **O(log n)** — each step removes one digit (`n //= 10`), and a number `n` has about log₁₀(n) digits. (In terms of the number of digits `d`, it's O(d).)
3. **O(m)** — m lookups, each O(1) on average in a set. Building the set `b` from a list would add O(k), giving O(m + k).
:::

:::: details Solution 4
::: code-group
```python [Python]
def count_common_slow(a, b):          # O(n²): `in` on a list is O(n)
    return sum(1 for x in a if x in b)

def count_common(a, b):               # O(n): set lookups are O(1)
    b_set = set(b)
    return sum(1 for x in a if x in b_set)

assert count_common([1, 2, 3, 4], [3, 4, 5]) == count_common_slow([1, 2, 3, 4], [3, 4, 5]) == 2
```

```go [Go]
func countCommon(a, b []int) int {
    set := make(map[int]bool, len(b))
    for _, x := range b {
        set[x] = true
    }
    count := 0
    for _, x := range a {
        if set[x] {
            count++
        }
    }
    return count
}
```
:::
::::
