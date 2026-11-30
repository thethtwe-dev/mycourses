# Greedy နဲ့ Backtracking

ဆန့်ကျင်ဘက် ဗျူဟာ နှစ်ခု:

- **Greedy:** အဆင့်တိုင်းမှာ အကောင်းဆုံးလို့ ထင်ရတဲ့ ရွေးချယ်မှုကို လုပ်ပြီး နောက်ပြန် ဘယ်တော့မှ မကြည့်ပါဘူး။ မြန်ပါတယ် — ဒါပေမဲ့ ပြဿနာ တချို့အတွက်ပဲ မှန်ပါတယ်။
- **Backtracking:** ရွေးချယ်မှု တိုင်းကို စမ်းပြီး လမ်းဆုံးသွားရင် **ပြန်ဖျက်** ပါတယ်။ ရှာဖွေရေး ပြဿနာတွေအတွက် မှန်ပါတယ် — ဒါပေမဲ့ နှေးနိုင်ပါတယ်။

---

## Greedy algorithm များ

**ဒေသတွင်း အကောင်းဆုံး** ရွေးချယ်မှုက **တစ်ခုလုံးရဲ့ အကောင်းဆုံး** အဖြေရဲ့ အစိတ်အပိုင်း အမြဲ ဖြစ်နေရင် greedy algorithm က အလုပ်လုပ်ပါတယ်။ များသောအားဖြင့် အရင် **စီ** ဖို့ လိုပြီး greedy က မှန်ကြောင်း ကိုယ့်ကိုယ်ကို ယုံကြည်အောင် (ဒါမှမဟုတ် သက်သေပြ) လုပ်သင့်ပါတယ်။

### Interval scheduling: မထပ်တဲ့ အစည်းအဝေး အများဆုံး

အစည်းအဝေး အများဆုံး ဝင်နိုင်ဖို့ ဘယ်အစည်းအဝေးတွေ တက်သင့်လဲ?

**Greedy စည်းမျဉ်း:** **အစောဆုံး ပြီးတဲ့** အစည်းအဝေးကို အမြဲ ရွေးပါ — ကျန်တာတွေအတွက် နေရာ အများဆုံး ချန်ပေးလို့ပါ။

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

::: warning Greedy စည်းမျဉ်း တိုင်း အလုပ်မလုပ်ပါ
"**အတိုဆုံး** အစည်းအဝေးကို ရွေး" ဒါမှမဟုတ် "အရင် **စ** တဲ့ဟာကို ရွေး" နှစ်ခုလုံးက input တချို့မှာ fail ဖြစ်ပါတယ်။ Greedy စည်းမျဉ်းကို မယုံခင် ဆန့်ကျင်ဘက် ဥပမာ (counter-example) ရှာကြည့်ပါ။
:::

### Jump game

ကိန်းတိုင်းက အဲဒီနေရာကနေ ခုန်နိုင်တဲ့ အများဆုံး အရှည်ပါ။ နောက်ဆုံး index ကို ရောက်နိုင်လား?

**Greedy:** အခုထိ ရောက်နိုင်တဲ့ အဝေးဆုံး index ကို မှတ်ထားပါ။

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

### Greedy နဲ့ DP

ဒင်္ဂါး `[1, 3, 4]` နဲ့ ပမာဏ 6 ရှိတဲ့ coin change ကို သတိရပါ: greedy က ဒင်္ဂါး ၃ ခု ပေးပြီး DP က ၂ ခု ရှာတွေ့ပါတယ်။ Greedy က မှန်ကြောင်း သက်သေမပြနိုင်ရင် DP ကို သုံးပါ။

| Greedy အလုပ်လုပ်တယ် ✅ | Greedy fail ဖြစ်တယ် ❌ (DP သုံး) |
|---|---|
| Interval scheduling | စိတ်ကြိုက် ဒင်္ဂါးတွေနဲ့ coin change |
| Jump game (ရောက်နိုင်မှု) | 0/1 knapsack |
| Huffman coding၊ Dijkstra၊ minimum spanning tree | Longest increasing subsequence |

---

## Backtracking

Backtracking က အဖြေကို **တစ်ဆင့်ချင်း** တည်ဆောက်ပါတယ်။ အဆင့်တိုင်းမှာ ရွေးစရာ တိုင်းကို စမ်း၊ recurse လုပ်ပြီး နောက်တစ်ခု စမ်းဖို့ ရွေးချယ်မှုကို **ပြန်ဖျက်** ပါတယ်။

Template:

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

### Subset များ

`[1, 2, 3]` ရဲ့ subset အားလုံး — ကိန်းတိုင်းမှာ "ယူမလား" "ကျော်မလား" ဆုံးဖြတ်ပါ။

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

Subset `2ⁿ` ခု → O(n · 2ⁿ)။ Backtracking က သဘာဝအရ exponential ပါ၊ `n` သေးရင် (~၂၀ အထိ) အဆင်ပြေပါတယ်။

### Permutation များ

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

Target ပေါင်းလဒ် ရတဲ့ candidate (ပြန်သုံးလို့ရ) ပေါင်းစပ်မှု အားလုံးကို ရှာပါ။ Target ကို ကျော်နေပြီဖြစ်တဲ့ branch တွေကို **ဖြတ်ပစ် (prune)** ပါ — backtracking ကို လက်တွေ့သုံးလို့ရအောင် လုပ်ပေးတာ ဒါပါပဲ။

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

`n × n` စစ်တုရင်ခုံပေါ်မှာ တစ်ခုနဲ့တစ်ခု မတိုက်ခိုက်နိုင်အောင် queen `n` ခုကို ချပါ။ စစ်ဆေးမှု တိုင်း O(1) ဖြစ်အောင် သုံးပြီးသား column နဲ့ ထောင့်ဖြတ်တွေကို set တွေထဲ မှတ်ထားပါ။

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

## Course အနှစ်ချုပ် 🎓

| ပြဿနာက ဒီလိုပုံပေါ်ရင်... | သုံးရမှာ |
|---|---|
| မြန်မြန်ရှာ / "အရင်က မြင်ဖူးလား?" / ရေတွက် | Hash map / set |
| စီထားတဲ့ array၊ အတွဲ၊ နေရာမှာတင် ပြင် | Two pointers |
| ဆက်တိုက် subarray / substring | Sliding window |
| အထပ်ထပ် ကိုက်ညီမှု၊ "နောက်ထပ် ပိုကြီးတာ" | Stack |
| Level များ၊ အတိုဆုံး လမ်းကြောင်း (weight မရှိ) | BFS + queue |
| အားလုံး စူးစမ်း၊ ချိတ်ဆက်နေတဲ့ အပိုင်းများ | DFS |
| စီထားတဲ့ data၊ "အလုပ်ဖြစ်တဲ့ အနည်းဆုံး value" | Binary search |
| "Top K", "နောက်ထပ် အငယ်ဆုံး" | Heap |
| Weight ပါတဲ့ အတိုဆုံး လမ်းကြောင်း | Dijkstra |
| ထပ်နေတဲ့ ရွေးချယ်မှုတွေနဲ့ နည်းလမ်း ရေတွက် / min / max | Dynamic programming |
| ဘေးကင်းကြောင်း သက်သေပြနိုင်တဲ့ ဒေသတွင်း ရွေးချယ်မှု | Greedy |
| ပေါင်းစပ်မှု / permutation / စီစဉ်မှု အားလုံး | Backtracking |

🎉 **ဂုဏ်ယူပါတယ် — Data Structures & Algorithms course ကို ပြီးဆုံးသွားပါပြီ!** ဆက်လေ့ကျင့်ပါ: တစ်ပတ်ကို ပြဿနာ ၂–၃ ပုဒ် ရည်မှန်းပြီး ပြဿနာတစ်ခုမှာ ပိတ်မိနေသလို ခံစားရရင် သင်ခန်းစာတွေကို ပြန်ကြည့်ပါ။

## လေ့ကျင့်ခန်းများ

1. **Gas station** (greedy): စက်ဝိုင်းပုံ လမ်းကြောင်းကို တစ်ပတ်ပတ်နိုင်မယ့် စတင်ရမယ့် ဆိုင်ကို ရှာပါ၊ မရှိရင် -1။
2. **ဖုန်းနံပါတ်ရဲ့ စာလုံး ပေါင်းစပ်မှုများ** (backtracking): `"23"` → `["ad","ae","af","bd",...]`။
3. **Word search** (grid ပေါ်မှာ backtracking): ကပ်လျက် cell တွေကို ရွှေ့သွားပြီး စာလုံး grid ထဲမှာ စကားလုံးတစ်လုံး ရှိလား?
4. **Sudoku solver** (pruning ပါတဲ့ backtracking)။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

:::: details အဖြေ ၁ — Gas station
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
O(n)။ Greedy အမြင်: ဆိုင် `i` မှာ ဆီကုန်သွားရင် `start` နဲ့ `i` ကြားက ဘယ်ဆိုင်ကမှလည်း စတင်ရမယ့် နေရာ မဖြစ်နိုင်ပါဘူး။
::::

:::: details အဖြေ ၂ — ဖုန်းနံပါတ်ရဲ့ စာလုံး ပေါင်းစပ်မှုများ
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

:::: details အဖြေ ၃ — Word search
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

:::: details အဖြေ ၄ — Sudoku solver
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
Pruning (စည်းမျဉ်းကို ချိုးဖောက်ပြီးသား value တွေကို ကျော်ခြင်း) က ဒါကို မြန်စေပါတယ်: ပုံမှန် puzzle တစ်ခုကို ပေါင်းစပ်မှု 9⁵¹ ခု စမ်းမယ့်အစား millisecond အနည်းငယ်နဲ့ ဖြေရှင်းပါတယ်။
::::
