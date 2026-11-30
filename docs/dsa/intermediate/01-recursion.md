# Recursion

A **recursive** function solves a problem by calling **itself** on a smaller version of the same problem.

Every recursive function needs two parts:

1. **Base case** — the smallest input, answered directly (stops the recursion).
2. **Recursive case** — break the problem down and call yourself on the smaller piece.

## Factorial

`5! = 5 × 4 × 3 × 2 × 1`, and notice that `5! = 5 × 4!`.

::: code-group
```python [Python]
def factorial(n):
    if n <= 1:              # base case
        return 1
    return n * factorial(n - 1)   # recursive case

print(factorial(5))   # 120
```

```go [Go]
func factorial(n int) int {
    if n <= 1 { // base case
        return 1
    }
    return n * factorial(n-1) // recursive case
}
```
:::

## The call stack

Each call waits for the one below it to finish:

```
factorial(4)
└─ 4 * factorial(3)
       └─ 3 * factorial(2)
              └─ 2 * factorial(1)
                     └─ 1            ← base case, start returning
              └─ 2 * 1 = 2
       └─ 3 * 2 = 6
└─ 4 * 6 = 24
```

Each waiting call uses memory on the **call stack**. Without a base case (or with very deep recursion) you run out:

- Python: `RecursionError: maximum recursion depth exceeded` (default limit ~1000)
- Go: goroutine stacks grow dynamically, but infinite recursion eventually crashes with `stack overflow`

## Thinking recursively

Don't try to trace every call in your head. Instead:

1. **Trust** that the function works for smaller inputs.
2. Ask: "If I had the answer for the smaller problem, how do I build the answer for this one?"

### Sum of a list

```
sum([3, 1, 4]) = 3 + sum([1, 4])
```

::: code-group
```python [Python]
def total(nums):
    if not nums:
        return 0
    return nums[0] + total(nums[1:])
```

```go [Go]
func total(nums []int) int {
    if len(nums) == 0 {
        return 0
    }
    return nums[0] + total(nums[1:])
}
```
:::

### Reverse a string

```
reverse("abc") = reverse("bc") + "a"
```

```python
def reverse(s):
    if len(s) <= 1:
        return s
    return reverse(s[1:]) + s[0]
```

### Power in O(log n)

`xⁿ = (x^(n/2))²` — halve the problem each time:

::: code-group
```python [Python]
def power(x, n):
    if n == 0:
        return 1
    half = power(x, n // 2)
    if n % 2 == 0:
        return half * half
    return half * half * x

print(power(2, 30))   # 1073741824 — only ~5 levels of recursion
```

```go [Go]
func power(x float64, n int) float64 {
    if n == 0 {
        return 1
    }
    half := power(x, n/2)
    if n%2 == 0 {
        return half * half
    }
    return half * half * x
}
```
:::

## Fibonacci and the danger of repeated work

```
fib(n) = fib(n-1) + fib(n-2),   fib(0) = 0, fib(1) = 1
```

The naive version is **O(2ⁿ)** — it recomputes the same values again and again:

```
                 fib(5)
            ╱              ╲
       fib(4)              fib(3)
      ╱      ╲            ╱     ╲
  fib(3)    fib(2)    fib(2)   fib(1)
  ╱    ╲    ...        ...
fib(2) fib(1)                       ← fib(3) computed twice, fib(2) three times...
```

**Memoization** stores each answer the first time, making it O(n):

::: code-group
```python [Python]
from functools import cache

@cache
def fib(n):
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)

print(fib(90))   # 2880067194370816120 — instant
```

```go [Go]
func fib(n int, memo map[int]int) int {
    if n < 2 {
        return n
    }
    if v, ok := memo[n]; ok {
        return v
    }
    memo[n] = fib(n-1, memo) + fib(n-2, memo)
    return memo[n]
}

// fib(90, map[int]int{})
```
:::

This idea — recursion + remembering answers — is the heart of **dynamic programming** (Advanced level).

## Recursion on nested structures

Recursion shines when data is **nested** to an unknown depth:

::: code-group
```python [Python]
def flatten(items):
    result = []
    for item in items:
        if isinstance(item, list):
            result.extend(flatten(item))   # recurse into sublists
        else:
            result.append(item)
    return result

print(flatten([1, [2, [3, [4]], 5]]))   # [1, 2, 3, 4, 5]
```

```go [Go]
// walk a folder tree recursively
func countFiles(dir string) (int, error) {
    entries, err := os.ReadDir(dir)
    if err != nil {
        return 0, err
    }
    count := 0
    for _, e := range entries {
        if e.IsDir() {
            n, err := countFiles(filepath.Join(dir, e.Name()))
            if err != nil {
                return 0, err
            }
            count += n
        } else {
            count++
        }
    }
    return count, nil
}
```
:::

Trees, file systems, JSON, HTML and graphs are all naturally recursive — you'll use this in every lesson that follows.

## Recursion vs iteration

Any recursion can be rewritten as a loop (often with an explicit stack).

| Recursion | Iteration |
|---|---|
| Shorter and clearer for trees, nested data, divide & conquer | Usually faster, no stack-depth limit |
| Risk of stack overflow on deep input | More bookkeeping code |

## Exercises

1. Write `count_digits(n)` recursively.
2. Write `is_palindrome(s)` recursively: compare the first and last characters, then recurse on the middle.
3. Write `binary(n)` that returns the binary string of `n` (`binary(10)` → `"1010"`).
4. **Tower of Hanoi:** print the moves to move `n` disks from peg A to peg C. How many moves for `n` disks?
5. Generate all permutations of `"abc"` recursively.
