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

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

:::: details Solution 1 — Gas station
::: code-group
```python [Python]
def can_complete_circuit(gas, cost):
    if sum(gas) < sum(cost):
        return -1                       # not enough fuel in total → impossible
    start = tank = 0
    for i in range(len(gas)):
        tank += gas[i] - cost[i]
        if tank < 0:                    # can't reach i+1 from `start` (or anywhere in between)
            start = i + 1
            tank = 0
    return start

assert can_complete_circuit([1, 2, 3, 4, 5], [3, 4, 5, 1, 2]) == 3
assert can_complete_circuit([2, 3, 4], [3, 4, 3]) == -1
```

```go [Go]
func canCompleteCircuit(gas, cost []int) int {
    total, tank, start := 0, 0, 0
    for i := range gas {
        diff := gas[i] - cost[i]
        total += diff
        tank += diff
        if tank < 0 {
            start, tank = i+1, 0
        }
    }
    if total < 0 {
        return -1
    }
    return start
}
```
:::
O(n). The greedy insight: if you run out of fuel at station `i`, no station between `start` and `i` can be a valid start either.
::::

:::: details Solution 2 — Letter combinations of a phone number
::: code-group
```python [Python]
KEYS = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl",
        "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}

def letter_combinations(digits):
    if not digits:
        return []
    result, path = [], []

    def backtrack(i):
        if i == len(digits):
            result.append("".join(path))
            return
        for ch in KEYS[digits[i]]:
            path.append(ch)
            backtrack(i + 1)
            path.pop()

    backtrack(0)
    return result

assert letter_combinations("23") == ["ad", "ae", "af", "bd", "be", "bf", "cd", "ce", "cf"]
```

```go [Go]
func letterCombinations(digits string) []string {
    keys := map[byte]string{'2': "abc", '3': "def", '4': "ghi", '5': "jkl",
        '6': "mno", '7': "pqrs", '8': "tuv", '9': "wxyz"}
    if digits == "" {
        return nil
    }
    var result []string
    path := make([]byte, 0, len(digits))
    var backtrack func(i int)
    backtrack = func(i int) {
        if i == len(digits) {
            result = append(result, string(path))
            return
        }
        for _, ch := range []byte(keys[digits[i]]) {
            path = append(path, ch)
            backtrack(i + 1)
            path = path[:len(path)-1]
        }
    }
    backtrack(0)
    return result
}
```
:::
::::

:::: details Solution 3 — Word search
::: code-group
```python [Python]
def exist(board, word):
    rows, cols = len(board), len(board[0])

    def dfs(r, c, i):
        if i == len(word):
            return True
        if not (0 <= r < rows and 0 <= c < cols) or board[r][c] != word[i]:
            return False
        board[r][c] = "#"                       # mark as used on this path
        found = (dfs(r + 1, c, i + 1) or dfs(r - 1, c, i + 1) or
                 dfs(r, c + 1, i + 1) or dfs(r, c - 1, i + 1))
        board[r][c] = word[i]                   # undo (backtrack)
        return found

    return any(dfs(r, c, 0) for r in range(rows) for c in range(cols))

board = [list("ABCE"), list("SFCS"), list("ADEE")]
assert exist(board, "ABCCED")
assert exist(board, "SEE")
assert not exist(board, "ABCB")
```

```go [Go]
func exist(board [][]byte, word string) bool {
    rows, cols := len(board), len(board[0])
    var dfs func(r, c, i int) bool
    dfs = func(r, c, i int) bool {
        if i == len(word) {
            return true
        }
        if r < 0 || r >= rows || c < 0 || c >= cols || board[r][c] != word[i] {
            return false
        }
        board[r][c] = '#'
        found := dfs(r+1, c, i+1) || dfs(r-1, c, i+1) || dfs(r, c+1, i+1) || dfs(r, c-1, i+1)
        board[r][c] = word[i]
        return found
    }
    for r := range rows {
        for c := range cols {
            if dfs(r, c, 0) {
                return true
            }
        }
    }
    return false
}
```
:::
::::

:::: details Solution 4 — Sudoku solver
::: code-group
```python [Python]
def solve_sudoku(board):
    """board: 9×9 list of lists, 0 = empty. Solves in place; returns True if solved."""
    rows = [set() for _ in range(9)]
    cols = [set() for _ in range(9)]
    boxes = [set() for _ in range(9)]
    empty = []
    for r in range(9):
        for c in range(9):
            v = board[r][c]
            if v:
                rows[r].add(v); cols[c].add(v); boxes[r // 3 * 3 + c // 3].add(v)
            else:
                empty.append((r, c))

    def backtrack(k):
        if k == len(empty):
            return True
        r, c = empty[k]
        b = r // 3 * 3 + c // 3
        for v in range(1, 10):
            if v in rows[r] or v in cols[c] or v in boxes[b]:
                continue                        # prune: breaks a rule already
            board[r][c] = v
            rows[r].add(v); cols[c].add(v); boxes[b].add(v)
            if backtrack(k + 1):
                return True
            rows[r].remove(v); cols[c].remove(v); boxes[b].remove(v)
        board[r][c] = 0
        return False

    return backtrack(0)

puzzle = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9],
]
assert solve_sudoku(puzzle)
assert all(sorted(row) == list(range(1, 10)) for row in puzzle)
assert puzzle[0] == [5, 3, 4, 6, 7, 8, 9, 1, 2]
```

```go [Go]
func solveSudoku(b *[9][9]int) bool {
    for r := range 9 {
        for c := range 9 {
            if b[r][c] != 0 {
                continue
            }
            for v := 1; v <= 9; v++ {
                if canPlace(b, r, c, v) {
                    b[r][c] = v
                    if solveSudoku(b) {
                        return true
                    }
                    b[r][c] = 0 // backtrack
                }
            }
            return false // no value fits this cell
        }
    }
    return true // no empty cells left
}

func canPlace(b *[9][9]int, r, c, v int) bool {
    br, bc := r/3*3, c/3*3
    for i := range 9 {
        if b[r][i] == v || b[i][c] == v || b[br+i/3][bc+i%3] == v {
            return false
        }
    }
    return true
}
```
:::
Pruning (skipping values that already break a rule) is what makes this fast: a typical puzzle is solved in milliseconds instead of trying 9⁵¹ combinations.
::::
