# Dynamic Programming

**Dynamic programming (DP)** က ပြဿနာတစ်ခုကို **ထပ်နေတဲ့ subproblem** တွေအဖြစ် ခွဲပြီး subproblem တစ်ခုချင်းကို **တစ်ခါပဲ** ဖြေကာ အဖြေကို သိမ်းထားခြင်းဖြင့် ဖြေရှင်းပါတယ်။

ပြဿနာတစ်ခုမှာ ဒါတွေ ရှိရင် DP နဲ့ ကိုက်ပါတယ်:

1. **Optimal substructure** — အကောင်းဆုံး အဖြေကို ပိုသေးတဲ့ ပြဿနာတွေရဲ့ အကောင်းဆုံး အဖြေတွေကနေ တည်ဆောက်လို့ ရတယ်။
2. **Overlapping subproblems** — ပိုသေးတဲ့ ပြဿနာ တူတွေက ထပ်ခါထပ်ခါ ပေါ်လာတယ်။

[Recursion](../intermediate/01-recursion) သင်ခန်းစာထဲက Fibonacci မှာ မြင်ခဲ့ပြီးသားပါ: memoization က O(2ⁿ) ကို O(n) ဖြစ်အောင် ပြောင်းခဲ့ပါတယ်။

## ရေးဟန် နှစ်မျိုး

| Top-down (memoization) | Bottom-up (tabulation) |
|---|---|
| Recursion ရေးပြီး ရလဒ်တွေကို cache လုပ် | အသေးဆုံး ကိစ္စကနေ အပေါ်ကို table ဖြည့် |
| Recursive အတွေးကနေ ရေးရ ပိုလွယ် | Recursion ကန့်သတ်ချက် မရှိ၊ memory ပိုနည်းလေ့ရှိ |

## အဆင့် ၅ ဆင့် နည်းလမ်း

1. **State ကို သတ်မှတ်ပါ:** `dp[i]` (ဒါမှမဟုတ် `dp[i][j]`) က စကားလုံးနဲ့ ပြောရင် ဘာကို ဆိုလိုလဲ?
2. **Recurrence ကို ရှာပါ:** `dp[i]` က ပိုသေးတဲ့ state တွေပေါ် ဘယ်လို မှီခိုလဲ?
3. **Base case များ:** တိုက်ရိုက် သိတဲ့ အသေးဆုံး state တွေ။
4. **အစဉ်:** dependency တွေ အရင် အဆင်သင့် ဖြစ်အောင် state တွေကို တွက်ပါ။
5. **အဖြေ:** ဘယ် state က နောက်ဆုံး အဖြေကို ကိုင်ထားလဲ?

---

## ၁။ လှေကား တက်ခြင်း

တစ်ကြိမ်မှာ ၁ ထစ် ဒါမှမဟုတ် ၂ ထစ် တက်နိုင်ပါတယ်။ `n` ထစ်မြောက်ကို ရောက်ဖို့ မတူတဲ့ နည်းလမ်း ဘယ်နှမျိုး ရှိလဲ?

1. **State:** `dp[i]` = `i` ထစ်မြောက်ကို ရောက်ဖို့ နည်းလမ်း အရေအတွက်။
2. **Recurrence:** နောက်ဆုံး လှမ်းက ၁ ထစ် (`i-1` ကနေ) ဒါမှမဟုတ် ၂ ထစ် (`i-2` ကနေ): `dp[i] = dp[i-1] + dp[i-2]`။
3. **Base:** `dp[0] = 1`, `dp[1] = 1`။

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

O(n) time၊ O(1) space။

---

## ၂။ House robber

တန်းစီနေတဲ့ အိမ်တွေမှာ ငွေတွေ ရှိပါတယ်။ **ကပ်လျက်** အိမ်နှစ်လုံးကို မခိုးနိုင်ပါဘူး။ အများဆုံး ဘယ်လောက် ရနိုင်လဲ?

- **State:** `dp[i]` = အိမ် `0..i` ကို သုံးပြီး ရနိုင်တဲ့ အကောင်းဆုံး စုစုပေါင်း။
- **Recurrence:** အိမ် `i` ကို ကျော် (`dp[i-1]`) ဒါမှမဟုတ် ခိုး (`dp[i-2] + nums[i]`)။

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

## ၃။ Coin change

ဒင်္ဂါးတန်ဖိုးတွေနဲ့ ပမာဏ တစ်ခု ပေးထားရင် အဲဒီပမာဏ ရဖို့ **ဒင်္ဂါး အနည်းဆုံး** ကို ရှာပါ။

Greedy ("အကြီးဆုံး ဒင်္ဂါးကို အရင်ယူ") က fail ဖြစ်ပါတယ်: ဒင်္ဂါး `[1, 3, 4]` နဲ့ ပမာဏ `6` မှာ greedy က `4+1+1` (ဒင်္ဂါး ၃ ခု) ပေးပေမဲ့ `3+3` (ဒင်္ဂါး ၂ ခု) က အကောင်းဆုံးပါ။

- **State:** `dp[a]` = ပမာဏ `a` ရဖို့ ဒင်္ဂါး အနည်းဆုံး။
- **Recurrence:** `c ≤ a` ဖြစ်တဲ့ ဒင်္ဂါး `c` တိုင်းအတွက် `dp[a] = 1 + min(dp[a - c])`။
- **Base:** `dp[0] = 0`။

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

O(amount × coins)။

---

## ၄။ Longest common subsequence (2D DP)

String နှစ်ခုလုံးမှာ **အစဉ်အတိုင်း** ပေါ်တဲ့ (ကပ်လျက် ဖြစ်စရာမလို) အရှည်ဆုံး character sequence ပါ။ File တွေကို နှိုင်းယှဉ်ဖို့ `diff` နဲ့ `git` က သုံးပါတယ်။

`"abcde"` နဲ့ `"ace"` → `"ace"` (အရှည် 3)။

- **State:** `dp[i][j]` = `a[:i]` နဲ့ `b[:j]` ရဲ့ LCS အရှည်။
- **Recurrence:**
  - `a[i-1] == b[j-1]` ဆိုရင်: `dp[i][j] = dp[i-1][j-1] + 1`
  - မဟုတ်ရင်: `dp[i][j] = max(dp[i-1][j], dp[i][j-1])`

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

## ၅။ 0/1 Knapsack

Item တွေမှာ **အလေးချိန်** နဲ့ **တန်ဖိုး** ရှိပါတယ်။ အိတ်က အလေးချိန် `W` အထိပဲ ဆံ့ပါတယ်။ Item တစ်ခုချင်းကို **တစ်ခါပဲ** ယူလို့ရပါတယ်။ တန်ဖိုးကို အများဆုံး ဖြစ်အောင် လုပ်ပါ။

- **State:** `dp[w]` = အခုထိ မြင်ခဲ့တဲ့ item တွေကို သုံးပြီး ဆံ့နိုင်စွမ်း `w` နဲ့ ရနိုင်တဲ့ အကောင်းဆုံး တန်ဖိုး။
- Item တစ်ခုချင်းအတွက် ဆံ့နိုင်စွမ်းကို **အောက်ကို** loop ပတ်ပါ၊ ဒါမှ item တစ်ခုကို အများဆုံး တစ်ခါပဲ သုံးမှာပါ။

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

## ၆။ Longest increasing subsequence

`[10, 9, 2, 5, 3, 7, 101, 18]` → `[2, 3, 7, 18]`၊ အရှည် 4။

- **State:** `dp[i]` = `i` မှာ **ဆုံးတဲ့** အရှည်ဆုံး တိုးတက်နေတဲ့ subsequence ရဲ့ အရှည်။
- **Recurrence:** `nums[j] < nums[i]` ဖြစ်တဲ့ `j < i` အားလုံးအတွက် `dp[i] = 1 + max(dp[j])`။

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

O(n²)။ (Binary search သုံးတဲ့ လိမ္မာပါးနပ်တဲ့ O(n log n) version ရှိပါတယ် — ဒီသင်ခန်းစာ ပြီးရင် စမ်းကြည့်ပါ။)

## DP ပြဿနာတွေကို မှတ်မိခြင်း

**"နည်းလမ်း အရေအတွက်"**, **"အနည်းဆုံး/အများဆုံး"**, **"အရှည်ဆုံး/အတိုဆုံး"**, **"ရောက်နိုင်/လုပ်နိုင်လား"** လို စကားလုံးတွေကို ရှာပါ — greedy ရွေးချယ်မှုတွေ fail ဖြစ်နိုင်တဲ့ အဆင့်တိုင်းမှာ ရွေးချယ်စရာတွေနဲ့ တွဲနေရင်ပါ။

## လေ့ကျင့်ခန်းများ

1. **Min cost climbing stairs:** ထစ်တိုင်းမှာ ကုန်ကျစရိတ် ရှိပါတယ်၊ ၁ ထစ် ဒါမှမဟုတ် ၂ ထစ် တက်နိုင်ပါတယ်။ စုစုပေါင်း ကုန်ကျစရိတ်ကို အနည်းဆုံး ဖြစ်အောင် လုပ်ပါ။
2. **Unique paths:** `m × n` grid ရဲ့ ဘယ်ဘက်အပေါ်ကနေ ညာဘက်အောက်ကို ညာ/အောက် ပဲ ရွှေ့ပြီး သွားနည်း ဘယ်နှမျိုး ရှိလဲ?
3. **Edit distance:** စကားလုံးတစ်လုံးကို နောက်တစ်လုံး ဖြစ်အောင် ထည့်/ဖျက်/အစားထိုး operation အနည်းဆုံး (2D DP)။
4. **Word break:** string ကို dictionary စကားလုံးတွေအဖြစ် ခွဲလို့ရလား? (`"leetcode"`, `["leet", "code"]` → true)
5. **Partition equal subset sum:** array ကို ပေါင်းလဒ်တူတဲ့ အပိုင်းနှစ်ပိုင်း ခွဲလို့ရလား? (Knapsack ပုံစံကွဲ။)

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

:::: details အဖြေ ၁ — Min cost climbing stairs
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

:::: details အဖြေ ၂ — Unique paths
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
`dp[i][j] = dp[i-1][j] + dp[i][j-1]` ကို memory O(n) ပဲ သုံးအောင် row တစ်ခုတည်းမှာ ထားပါတယ်။
::::

:::: details အဖြေ ၃ — Edit distance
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
စာလုံးပေါင်း စစ်တဲ့ tool တွေနဲ့ DNA နှိုင်းယှဉ်တဲ့ tool တွေက ဒါကို သုံးပါတယ် (Levenshtein distance)။
::::

:::: details အဖြေ ၄ — Word break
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

:::: details အဖြေ ၅ — Partition equal subset sum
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
