# Greedy & Backtracking

Two opposite strategies:

- **Greedy:** make the best-looking choice at each step and never look back. Fast — but only correct for certain problems.
- **Backtracking:** try every choice, and **undo** it when it leads to a dead end. Correct for search problems — but can be slow.

---

## Greedy algorithms

A greedy algorithm works when a **locally best** choice is always part of a **globally best** answer. You usually need to **sort** first, and you should convince yourself (or prove) that greedy is correct.

### Interval scheduling: most non-overlapping meetings

Which meetings should you attend to fit in as many as possible?

**Greedy rule:** always pick the meeting that **ends earliest** — it leaves the most room for the rest.

::: code-group
```python [Python]
def max_meetings(intervals):
    intervals.sort(key=lambda x: x[1])        # by end time
    count, last_end = 0, float("-inf")
    for start, end in intervals:
        if start >= last_end:
            count += 1
            last_end = end
    return count

print(max_meetings([(1, 3), (2, 4), (3, 5), (0, 7), (5, 8)]))   # 3
```

```go [Go]
func maxMeetings(intervals [][2]int) int {
    slices.SortFunc(intervals, func(a, b [2]int) int { return a[1] - b[1] })
    count, lastEnd := 0, math.MinInt
    for _, iv := range intervals {
        if iv[0] >= lastEnd {
            count++
            lastEnd = iv[1]
        }
    }
    return count
}
```
:::

::: warning Not every greedy rule works
"Pick the **shortest** meeting" or "pick the one that **starts** first" both fail on some inputs. Try to find a counter-example before trusting a greedy rule.
:::

### Jump game

Each number is the maximum jump length from that position. Can you reach the last index?

**Greedy:** track the farthest index reachable so far.

::: code-group
```python [Python]
def can_jump(nums):
    farthest = 0
    for i, jump in enumerate(nums):
        if i > farthest:
            return False              # stuck before reaching i
        farthest = max(farthest, i + jump)
    return True

print(can_jump([2, 3, 1, 1, 4]))   # True
print(can_jump([3, 2, 1, 0, 4]))   # False
```

```go [Go]
func canJump(nums []int) bool {
    farthest := 0
    for i, jump := range nums {
        if i > farthest {
            return false
        }
        farthest = max(farthest, i+jump)
    }
    return true
}
```
:::

### Greedy vs DP

Remember coin change with coins `[1, 3, 4]` and amount 6: greedy gives 3 coins, DP finds 2. When greedy isn't provably correct, use DP.

| Greedy works ✅ | Greedy fails ❌ (use DP) |
|---|---|
| Interval scheduling | Coin change with arbitrary coins |
| Jump game (reachability) | 0/1 knapsack |
| Huffman coding, Dijkstra, minimum spanning tree | Longest increasing subsequence |

---

## Backtracking

Backtracking builds a solution **step by step**. At each step it tries every option, recurses, and then **undoes** the choice to try the next one.

The template:

```python
def backtrack(path, choices):
    if is_complete(path):
        results.append(path.copy())
        return
    for choice in choices:
        if is_valid(choice):
            path.append(choice)        # choose
            backtrack(path, ...)       # explore
            path.pop()                 # un-choose
```

### Subsets

All subsets of `[1, 2, 3]` — at each number, decide "take it" or "skip it".

```
                    []
            ╱                ╲
         [1]                  []
        ╱    ╲              ╱    ╲
    [1,2]    [1]          [2]     []
    ╱  ╲     ╱  ╲        ╱  ╲    ╱  ╲
[1,2,3][1,2][1,3][1]  [2,3] [2] [3]  []
```

::: code-group
```python [Python]
def subsets(nums):
    result, path = [], []

    def backtrack(start):
        result.append(path.copy())
        for i in range(start, len(nums)):
            path.append(nums[i])
            backtrack(i + 1)
            path.pop()

    backtrack(0)
    return result

print(subsets([1, 2, 3]))
# [[], [1], [1, 2], [1, 2, 3], [1, 3], [2], [2, 3], [3]]
```

```go [Go]
func subsets(nums []int) [][]int {
    var result [][]int
    var path []int
    var backtrack func(start int)
    backtrack = func(start int) {
        result = append(result, slices.Clone(path)) // copy! path keeps changing
        for i := start; i < len(nums); i++ {
            path = append(path, nums[i])
            backtrack(i + 1)
            path = path[:len(path)-1]
        }
    }
    backtrack(0)
    return result
}
```
:::

`2ⁿ` subsets → O(n · 2ⁿ). Backtracking is exponential by nature; that's fine for small `n` (up to ~20).

### Permutations

::: code-group
```python [Python]
def permutations(nums):
    result, path, used = [], [], [False] * len(nums)

    def backtrack():
        if len(path) == len(nums):
            result.append(path.copy())
            return
        for i, n in enumerate(nums):
            if used[i]:
                continue
            used[i] = True
            path.append(n)
            backtrack()
            path.pop()
            used[i] = False

    backtrack()
    return result

print(permutations([1, 2, 3]))
# [[1,2,3], [1,3,2], [2,1,3], [2,3,1], [3,1,2], [3,2,1]]
```

```go [Go]
func permutations(nums []int) [][]int {
    var result [][]int
    var path []int
    used := make([]bool, len(nums))
    var backtrack func()
    backtrack = func() {
        if len(path) == len(nums) {
            result = append(result, slices.Clone(path))
            return
        }
        for i, n := range nums {
            if used[i] {
                continue
            }
            used[i] = true
            path = append(path, n)
            backtrack()
            path = path[:len(path)-1]
            used[i] = false
        }
    }
    backtrack()
    return result
}
```
:::

### Pruning: combination sum

Find all combinations of candidates (reusable) that sum to a target. **Prune** branches that already exceed the target — this is what makes backtracking practical.

```python
def combination_sum(candidates, target):
    candidates.sort()
    result, path = [], []

    def backtrack(start, remaining):
        if remaining == 0:
            result.append(path.copy())
            return
        for i in range(start, len(candidates)):
            c = candidates[i]
            if c > remaining:
                break                      # prune: sorted, so the rest are too big too
            path.append(c)
            backtrack(i, remaining - c)    # i, not i + 1 → reuse allowed
            path.pop()

    backtrack(0, target)
    return result

print(combination_sum([2, 3, 6, 7], 7))   # [[2, 2, 3], [7]]
```

### N-Queens

Place `n` queens on an `n × n` chessboard so none attack each other. Track used columns and diagonals in sets so each check is O(1).

::: code-group
```python [Python]
def solve_n_queens(n):
    cols, diag1, diag2 = set(), set(), set()
    board = [["."] * n for _ in range(n)]
    solutions = []

    def place(row):
        if row == n:
            solutions.append(["".join(r) for r in board])
            return
        for c in range(n):
            if c in cols or (row - c) in diag1 or (row + c) in diag2:
                continue
            cols.add(c); diag1.add(row - c); diag2.add(row + c)
            board[row][c] = "Q"
            place(row + 1)
            board[row][c] = "."
            cols.remove(c); diag1.remove(row - c); diag2.remove(row + c)

    place(0)
    return solutions

for row in solve_n_queens(4)[0]:
    print(row)
# .Q..
# ...Q
# Q...
# ..Q.
```

```go [Go]
func solveNQueens(n int) int {
    cols := make([]bool, n)
    diag1 := make([]bool, 2*n) // row - col + n
    diag2 := make([]bool, 2*n) // row + col
    count := 0
    var place func(row int)
    place = func(row int) {
        if row == n {
            count++
            return
        }
        for c := range n {
            if cols[c] || diag1[row-c+n] || diag2[row+c] {
                continue
            }
            cols[c], diag1[row-c+n], diag2[row+c] = true, true, true
            place(row + 1)
            cols[c], diag1[row-c+n], diag2[row+c] = false, false, false
        }
    }
    place(0)
    return count
}

// solveNQueens(8) → 92 solutions
```
:::

## Course summary 🎓

| Problem looks like... | Reach for |
|---|---|
| Fast lookup / "seen before?" / counting | Hash map / set |
| Sorted array, pairs, in-place changes | Two pointers |
| Contiguous subarray / substring | Sliding window |
| Nested matching, "next greater" | Stack |
| Levels, shortest path (unweighted) | BFS + queue |
| Explore everything, connected parts | DFS |
| Sorted data, "minimum value that works" | Binary search |
| "Top K", "next smallest" | Heap |
| Weighted shortest path | Dijkstra |
| Count ways / min / max with overlapping choices | Dynamic programming |
| Provably safe local choice | Greedy |
| All combinations / permutations / arrangements | Backtracking |

🎉 **Congratulations — you've finished the Data Structures & Algorithms course!** Keep practising: aim for 2–3 problems a week, and revisit lessons when a problem feels stuck.

## Exercises

1. **Gas station** (greedy): find the starting station to travel around a circular route, or -1.
2. **Letter combinations of a phone number** (backtracking): `"23"` → `["ad","ae","af","bd",...]`.
3. **Word search** (backtracking on a grid): does a word exist in a grid of letters, moving to adjacent cells?
4. **Sudoku solver** (backtracking with pruning).
