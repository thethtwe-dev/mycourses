# Dynamic Programming

**Dynamic programming (DP)** solves a problem by breaking it into **overlapping subproblems**, solving each subproblem **once**, and storing the answer.

A problem is a good fit for DP when it has:

1. **Optimal substructure** — the best answer can be built from best answers to smaller problems.
2. **Overlapping subproblems** — the same smaller problems come up again and again.

You already saw this with Fibonacci in the [Recursion](../intermediate/01-recursion) lesson: memoization turned O(2ⁿ) into O(n).

## Two styles

| Top-down (memoization) | Bottom-up (tabulation) |
|---|---|
| Write the recursion, cache results | Fill a table from the smallest cases up |
| Easier to write from a recursive idea | No recursion limit, often less memory |

## A 5-step recipe

1. **Define the state:** what does `dp[i]` (or `dp[i][j]`) mean, in words?
2. **Find the recurrence:** how does `dp[i]` depend on smaller states?
3. **Base cases:** the smallest states you know directly.
4. **Order:** compute states so dependencies are ready first.
5. **Answer:** which state holds the final answer?

---

## 1. Climbing stairs

You can climb 1 or 2 steps at a time. How many distinct ways to reach step `n`?

1. **State:** `dp[i]` = number of ways to reach step `i`.
2. **Recurrence:** the last move was 1 step (from `i-1`) or 2 steps (from `i-2`): `dp[i] = dp[i-1] + dp[i-2]`.
3. **Base:** `dp[0] = 1`, `dp[1] = 1`.

::: code-group
```python [Python]
def climb_stairs(n):
    if n <= 1:
        return 1
    prev2, prev1 = 1, 1          # dp[i-2], dp[i-1] — only two values needed
    for _ in range(2, n + 1):
        prev2, prev1 = prev1, prev1 + prev2
    return prev1

print(climb_stairs(5))   # 8
```

```go [Go]
func climbStairs(n int) int {
    if n <= 1 {
        return 1
    }
    prev2, prev1 := 1, 1
    for i := 2; i <= n; i++ {
        prev2, prev1 = prev1, prev1+prev2
    }
    return prev1
}
```
:::

O(n) time, O(1) space.

---

## 2. House robber

Houses in a row hold money. You can't rob two **adjacent** houses. What's the maximum you can take?

- **State:** `dp[i]` = best total using houses `0..i`.
- **Recurrence:** either skip house `i` (`dp[i-1]`) or rob it (`dp[i-2] + nums[i]`).

::: code-group
```python [Python]
def rob(nums):
    prev2 = prev1 = 0
    for money in nums:
        prev2, prev1 = prev1, max(prev1, prev2 + money)
    return prev1

print(rob([2, 7, 9, 3, 1]))   # 12  (2 + 9 + 1)
```

```go [Go]
func rob(nums []int) int {
    prev2, prev1 := 0, 0
    for _, money := range nums {
        prev2, prev1 = prev1, max(prev1, prev2+money)
    }
    return prev1
}
```
:::

---

## 3. Coin change

Given coin values and an amount, find the **fewest coins** that make the amount.

Greedy ("take the biggest coin first") fails: with coins `[1, 3, 4]` and amount `6`, greedy gives `4+1+1` (3 coins), but `3+3` (2 coins) is best.

- **State:** `dp[a]` = fewest coins to make amount `a`.
- **Recurrence:** `dp[a] = 1 + min(dp[a - c])` over every coin `c ≤ a`.
- **Base:** `dp[0] = 0`.

::: code-group
```python [Python]
def coin_change(coins, amount):
    INF = float("inf")
    dp = [0] + [INF] * amount
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and dp[a - c] + 1 < dp[a]:
                dp[a] = dp[a - c] + 1
    return dp[amount] if dp[amount] != INF else -1

print(coin_change([1, 3, 4], 6))    # 2
print(coin_change([2], 3))          # -1
```

```go [Go]
func coinChange(coins []int, amount int) int {
    const inf = math.MaxInt32
    dp := make([]int, amount+1)
    for a := 1; a <= amount; a++ {
        dp[a] = inf
        for _, c := range coins {
            if c <= a && dp[a-c] != inf && dp[a-c]+1 < dp[a] {
                dp[a] = dp[a-c] + 1
            }
        }
    }
    if dp[amount] == inf {
        return -1
    }
    return dp[amount]
}
```
:::

O(amount × coins).

---

## 4. Longest common subsequence (2D DP)

The longest sequence of characters appearing in both strings **in order** (not necessarily next to each other). Used by `diff` and `git` to compare files.

`"abcde"` and `"ace"` → `"ace"` (length 3).

- **State:** `dp[i][j]` = LCS length of `a[:i]` and `b[:j]`.
- **Recurrence:**
  - if `a[i-1] == b[j-1]`: `dp[i][j] = dp[i-1][j-1] + 1`
  - else: `dp[i][j] = max(dp[i-1][j], dp[i][j-1])`

```
        ""  a  c  e
    ""   0  0  0  0
    a    0  1  1  1
    b    0  1  1  1
    c    0  1  2  2
    d    0  1  2  2
    e    0  1  2  3   ← answer
```

::: code-group
```python [Python]
def lcs(a, b):
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[m][n]

print(lcs("abcde", "ace"))   # 3
```

```go [Go]
func lcs(a, b string) int {
    m, n := len(a), len(b)
    dp := make([][]int, m+1)
    for i := range dp {
        dp[i] = make([]int, n+1)
    }
    for i := 1; i <= m; i++ {
        for j := 1; j <= n; j++ {
            if a[i-1] == b[j-1] {
                dp[i][j] = dp[i-1][j-1] + 1
            } else {
                dp[i][j] = max(dp[i-1][j], dp[i][j-1])
            }
        }
    }
    return dp[m][n]
}
```
:::

---

## 5. 0/1 Knapsack

Items have a **weight** and a **value**. Your bag holds at most `W` weight. Each item can be taken **once**. Maximise the value.

- **State:** `dp[w]` = best value with capacity `w` using the items seen so far.
- For each item, loop capacity **downwards** so each item is used at most once.

::: code-group
```python [Python]
def knapsack(weights, values, capacity):
    dp = [0] * (capacity + 1)
    for wt, val in zip(weights, values):
        for w in range(capacity, wt - 1, -1):     # backwards!
            dp[w] = max(dp[w], dp[w - wt] + val)
    return dp[capacity]

print(knapsack([1, 3, 4, 5], [1, 4, 5, 7], 7))   # 9 (weights 3 + 4)
```

```go [Go]
func knapsack(weights, values []int, capacity int) int {
    dp := make([]int, capacity+1)
    for i, wt := range weights {
        for w := capacity; w >= wt; w-- {
            dp[w] = max(dp[w], dp[w-wt]+values[i])
        }
    }
    return dp[capacity]
}
```
:::

---

## 6. Longest increasing subsequence

`[10, 9, 2, 5, 3, 7, 101, 18]` → `[2, 3, 7, 18]`, length 4.

- **State:** `dp[i]` = length of the longest increasing subsequence **ending at** `i`.
- **Recurrence:** `dp[i] = 1 + max(dp[j])` for all `j < i` with `nums[j] < nums[i]`.

```python
def lis(nums):
    dp = [1] * len(nums)
    for i in range(len(nums)):
        for j in range(i):
            if nums[j] < nums[i]:
                dp[i] = max(dp[i], dp[j] + 1)
    return max(dp, default=0)

print(lis([10, 9, 2, 5, 3, 7, 101, 18]))   # 4
```

O(n²). (There's a clever O(n log n) version using binary search — try it after this lesson.)

## Recognising DP problems

Look for words like: **"number of ways"**, **"minimum/maximum"**, **"longest/shortest"**, **"can you reach/make"** — combined with choices at each step where greedy choices might fail.

## Exercises

1. **Min cost climbing stairs:** each step has a cost; you can climb 1 or 2 steps. Minimise total cost.
2. **Unique paths:** how many ways from the top-left to the bottom-right of an `m × n` grid moving only right/down?
3. **Edit distance:** minimum insert/delete/replace operations to turn one word into another (2D DP).
4. **Word break:** can a string be split into dictionary words? (`"leetcode"`, `["leet", "code"]` → true)
5. **Partition equal subset sum:** can an array be split into two parts with equal sums? (Knapsack variant.)

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

:::: details Solution 1 — Min cost climbing stairs
::: code-group
```python [Python]
def min_cost_climbing(cost):
    # dp[i] = cheapest way to stand on step i (you may start at step 0 or 1)
    prev2, prev1 = 0, 0
    for i in range(2, len(cost) + 1):
        prev2, prev1 = prev1, min(prev1 + cost[i - 1], prev2 + cost[i - 2])
    return prev1

assert min_cost_climbing([10, 15, 20]) == 15
assert min_cost_climbing([1, 100, 1, 1, 1, 100, 1, 1, 100, 1]) == 6
```

```go [Go]
func minCostClimbing(cost []int) int {
    prev2, prev1 := 0, 0
    for i := 2; i <= len(cost); i++ {
        prev2, prev1 = prev1, min(prev1+cost[i-1], prev2+cost[i-2])
    }
    return prev1
}
```
:::
::::

:::: details Solution 2 — Unique paths
::: code-group
```python [Python]
def unique_paths(m, n):
    row = [1] * n                     # first row: only one way to reach each cell
    for _ in range(1, m):
        for j in range(1, n):
            row[j] += row[j - 1]      # from above (row[j]) + from the left (row[j-1])
    return row[-1]

assert unique_paths(3, 7) == 28
assert unique_paths(3, 2) == 3
```

```go [Go]
func uniquePaths(m, n int) int {
    row := make([]int, n)
    for j := range row {
        row[j] = 1
    }
    for i := 1; i < m; i++ {
        for j := 1; j < n; j++ {
            row[j] += row[j-1]
        }
    }
    return row[n-1]
}
```
:::
`dp[i][j] = dp[i-1][j] + dp[i][j-1]`, kept in a single row to use O(n) memory.
::::

:::: details Solution 3 — Edit distance
::: code-group
```python [Python]
def edit_distance(a, b):
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        dp[i][0] = i                  # delete everything
    for j in range(n + 1):
        dp[0][j] = j                  # insert everything
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
            else:
                dp[i][j] = 1 + min(dp[i - 1][j],      # delete
                                   dp[i][j - 1],      # insert
                                   dp[i - 1][j - 1])  # replace
    return dp[m][n]

assert edit_distance("horse", "ros") == 3
assert edit_distance("intention", "execution") == 5
```

```go [Go]
func editDistance(a, b string) int {
    m, n := len(a), len(b)
    dp := make([][]int, m+1)
    for i := range dp {
        dp[i] = make([]int, n+1)
        dp[i][0] = i
    }
    for j := range n + 1 {
        dp[0][j] = j
    }
    for i := 1; i <= m; i++ {
        for j := 1; j <= n; j++ {
            if a[i-1] == b[j-1] {
                dp[i][j] = dp[i-1][j-1]
            } else {
                dp[i][j] = 1 + min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])
            }
        }
    }
    return dp[m][n]
}
```
:::
Spell checkers and DNA comparison tools use this (Levenshtein distance).
::::

:::: details Solution 4 — Word break
::: code-group
```python [Python]
def word_break(s, words):
    words = set(words)
    ok = [True] + [False] * len(s)     # ok[i]: can s[:i] be split into words?
    for i in range(1, len(s) + 1):
        for j in range(i):
            if ok[j] and s[j:i] in words:
                ok[i] = True
                break
    return ok[-1]

assert word_break("leetcode", ["leet", "code"])
assert word_break("applepenapple", ["apple", "pen"])
assert not word_break("catsandog", ["cats", "dog", "sand", "and", "cat"])
```

```go [Go]
func wordBreak(s string, wordList []string) bool {
    words := map[string]bool{}
    for _, w := range wordList {
        words[w] = true
    }
    ok := make([]bool, len(s)+1)
    ok[0] = true
    for i := 1; i <= len(s); i++ {
        for j := range i {
            if ok[j] && words[s[j:i]] {
                ok[i] = true
                break
            }
        }
    }
    return ok[len(s)]
}
```
:::
::::

:::: details Solution 5 — Partition equal subset sum
::: code-group
```python [Python]
def can_partition(nums):
    total = sum(nums)
    if total % 2:
        return False                   # odd total can't split evenly
    target = total // 2
    reachable = [True] + [False] * target   # reachable[s]: some subset sums to s
    for n in nums:
        for s in range(target, n - 1, -1):  # backwards: each number used once (0/1 knapsack)
            reachable[s] = reachable[s] or reachable[s - n]
    return reachable[target]

assert can_partition([1, 5, 11, 5])     # [1, 5, 5] and [11]
assert not can_partition([1, 2, 3, 5])
```

```go [Go]
func canPartition(nums []int) bool {
    total := 0
    for _, n := range nums {
        total += n
    }
    if total%2 != 0 {
        return false
    }
    target := total / 2
    reachable := make([]bool, target+1)
    reachable[0] = true
    for _, n := range nums {
        for s := target; s >= n; s-- {
            reachable[s] = reachable[s] || reachable[s-n]
        }
    }
    return reachable[target]
}
```
:::
::::
