# Array၊ Two Pointers နဲ့ Sliding Window

**Array** က item တွေကို ဆက်တိုက်ဖြစ်နေတဲ့ memory block တစ်ခုထဲမှာ သိမ်းပါတယ်။ ဒါကြောင့် `arr[i]` က O(1) ပါ: ကွန်ပျူတာက address ကို တိုက်ရိုက် တွက်ထုတ်လို့ပါ။

```
index:    0    1    2    3    4
        ┌────┬────┬────┬────┬────┐
        │ 10 │ 20 │ 30 │ 40 │ 50 │
        └────┴────┴────┴────┴────┘
```

ရှေ့ဆုံးမှာ ထည့်တာက O(n) ပါ၊ item တိုင်းကို ညာဘက် ရွှေ့ရလို့ပါ။ Python ရဲ့ `list` နဲ့ Go ရဲ့ slice တွေက **dynamic array** တွေပါ — အလိုအလျောက် ကြီးထွားပါတယ်။

Array ပြဿနာ အများစုကို brute force နဲ့ O(n²) မှာ ဖြေရှင်းလို့ ရပါတယ်။ Pattern နှစ်ခုက အများစုကို O(n) ဖြစ်အောင် ပြောင်းပေးပါတယ်။

---

## Pattern ၁: Two pointers

Loop ထပ်အစား တစ်ခုနဲ့တစ်ခု ဆီသို့ (ဒါမှမဟုတ် ဦးတည်ရာ တူတူ) ရွေ့တဲ့ index နှစ်ခုကို သုံးပါ။

### Array ကို နေရာမှာတင် ပြောင်းပြန်လှန်ခြင်း

::: code-group
```python [Python]
def reverse(arr):
    left, right = 0, len(arr) - 1
    while left < right:
        arr[left], arr[right] = arr[right], arr[left]
        left += 1
        right -= 1
```

```go [Go]
func reverse(arr []int) {
    for left, right := 0, len(arr)-1; left < right; left, right = left+1, right-1 {
        arr[left], arr[right] = arr[right], arr[left]
    }
}
```
:::

### **စီထားတဲ့** array ထဲမှာ ပေါင်းလဒ် target ရတဲ့ အတွဲ ရှာခြင်း

ပေါင်းလဒ် သေးလွန်းရင် `left` ကို ရှေ့တိုး၊ ကြီးလွန်းရင် `right` ကို နောက်ဆုတ်ပါ။

::: code-group
```python [Python]
def pair_sum_sorted(nums, target):
    left, right = 0, len(nums) - 1
    while left < right:
        s = nums[left] + nums[right]
        if s == target:
            return left, right
        if s < target:
            left += 1
        else:
            right -= 1
    return None

print(pair_sum_sorted([1, 3, 4, 6, 9, 11], 13))   # (2, 4) → 4 + 9
```

```go [Go]
func pairSumSorted(nums []int, target int) (int, int, bool) {
    left, right := 0, len(nums)-1
    for left < right {
        s := nums[left] + nums[right]
        switch {
        case s == target:
            return left, right, true
        case s < target:
            left++
        default:
            right--
        }
    }
    return 0, 0, false
}
```
:::

အတွဲတိုင်းကို စစ်တဲ့ O(n²) အစား O(n) time၊ O(1) space ပါ။

### စီထားတဲ့ array ထဲက ထပ်နေတာတွေကို ဖယ်ခြင်း (ဦးတည်ရာတူ pointer များ)

`write` က နောက် unique value ထည့်ရမယ့်နေရာကို မှတ်ပြီး `read` က ရှေ့ကို ရှာသွားပါတယ်။

::: code-group
```python [Python]
def remove_duplicates(nums):
    if not nums:
        return 0
    write = 1
    for read in range(1, len(nums)):
        if nums[read] != nums[read - 1]:
            nums[write] = nums[read]
            write += 1
    return write          # nums[:write] are the unique values

a = [1, 1, 2, 3, 3, 3, 4]
k = remove_duplicates(a)
print(a[:k])              # [1, 2, 3, 4]
```

```go [Go]
func removeDuplicates(nums []int) int {
    if len(nums) == 0 {
        return 0
    }
    write := 1
    for read := 1; read < len(nums); read++ {
        if nums[read] != nums[read-1] {
            nums[write] = nums[read]
            write++
        }
    }
    return write
}
```
:::

---

## Pattern ၂: Sliding window

Array ရဲ့ **ဆက်တိုက်** အပိုင်း (subarray ဒါမှမဟုတ် substring) အကြောင်း ပြဿနာတွေအတွက် "window" တစ်ခု ထားပြီး အစကနေ ပြန်မတွက်ဘဲ ရွှေ့သွားပါ။

### ဆက်တိုက် item k ခုရဲ့ အများဆုံး ပေါင်းလဒ် (ပုံသေ window)

```
[2, 1, 5, 1, 3, 2],  k = 3
 └──┬──┘                 sum = 8
    └──┬──┘              8 - 2 + 1 = 7
       └──┬──┘           7 - 1 + 3 = 9  ← max
          └──┬──┘        9 - 5 + 2 = 6
```

::: code-group
```python [Python]
def max_window_sum(nums, k):
    window = sum(nums[:k])
    best = window
    for i in range(k, len(nums)):
        window += nums[i] - nums[i - k]   # add the new, remove the old
        best = max(best, window)
    return best

print(max_window_sum([2, 1, 5, 1, 3, 2], 3))   # 9
```

```go [Go]
func maxWindowSum(nums []int, k int) int {
    window := 0
    for _, n := range nums[:k] {
        window += n
    }
    best := window
    for i := k; i < len(nums); i++ {
        window += nums[i] - nums[i-k]
        best = max(best, window)
    }
    return best
}
```
:::

### Character မထပ်တဲ့ အရှည်ဆုံး substring (ပြောင်းလဲနိုင်တဲ့ window)

Window ကို ညာဘက်မှာ ချဲ့ပါ၊ character ထပ်လာရင် ဘယ်ဘက်ကနေ ချုံ့ပါ။

::: code-group
```python [Python]
def longest_unique_substring(s):
    last_seen = {}            # char → last index
    left = best = 0
    for right, ch in enumerate(s):
        if ch in last_seen and last_seen[ch] >= left:
            left = last_seen[ch] + 1      # jump past the repeat
        last_seen[ch] = right
        best = max(best, right - left + 1)
    return best

print(longest_unique_substring("abcabcbb"))   # 3  ("abc")
print(longest_unique_substring("pwwkew"))     # 3  ("wke")
```

```go [Go]
func longestUniqueSubstring(s string) int {
    lastSeen := map[rune]int{}
    left, best := 0, 0
    runes := []rune(s)
    for right, ch := range runes {
        if i, ok := lastSeen[ch]; ok && i >= left {
            left = i + 1
        }
        lastSeen[ch] = right
        best = max(best, right-left+1)
    }
    return best
}
```
:::

---

## Prefix sum များ

O(n) setup ပြီးရင် "`nums[i..j]` ရဲ့ ပေါင်းလဒ်" ကို O(1) နဲ့ ဖြေပါ:

::: code-group
```python [Python]
nums = [3, 1, 4, 1, 5, 9]
prefix = [0]
for n in nums:
    prefix.append(prefix[-1] + n)   # prefix[i] = sum of first i items

def range_sum(i, j):                # inclusive
    return prefix[j + 1] - prefix[i]

print(range_sum(1, 3))              # 1 + 4 + 1 = 6
```

```go [Go]
nums := []int{3, 1, 4, 1, 5, 9}
prefix := make([]int, len(nums)+1)
for i, n := range nums {
    prefix[i+1] = prefix[i] + n
}
rangeSum := func(i, j int) int { return prefix[j+1] - prefix[i] }
fmt.Println(rangeSum(1, 3)) // 6
```
:::

## ဘယ်အချိန် ဘာသုံးမလဲ

| ပြဿနာထဲက အရိပ်အမြွက် | စမ်းကြည့်ရမှာ |
|---|---|
| စီထားတဲ့ array၊ အတွဲ ရှာရမယ် | အစွန်းနှစ်ဖက်ကနေ two pointers |
| Array ကို နေရာမှာတင် ပြင်၊ item ဖယ်/ရွှေ့ | ဦးတည်ရာတူ two pointers |
| "ဆက်တိုက် subarray/substring", "အရှည်ဆုံး/အတိုဆုံး window" | Sliding window |
| "အပိုင်းအခြား ပေါင်းလဒ်" query အများကြီး | Prefix sum |

## လေ့ကျင့်ခန်းများ

1. **Valid palindrome:** စာလုံးမဟုတ်တာတွေနဲ့ စာလုံးအကြီးအသေးကို ထည့်မတွက်ဘဲ string က palindrome ဟုတ်မဟုတ် စစ်ပါ။ Two pointers ကို သုံးပါ။
2. **Move zeroes:** တခြား item တွေရဲ့ အစဉ်ကို ထိန်းထားရင်း `0` အားလုံးကို နောက်ဆုံးကို နေရာမှာတင် ရွှေ့ပါ။
3. **Container with most water:** အမြင့်တွေ ပေးထားရင် ရေအများဆုံး ဆံ့တဲ့ မျဉ်းနှစ်ကြောင်းကို ရှာပါ (အစွန်းနှစ်ဖက်ကနေ two pointers)။
4. **Minimum size subarray sum:** ပေါင်းလဒ် ≥ target ဖြစ်တဲ့ ဆက်တိုက် subarray ရဲ့ အတိုဆုံး အရှည် (ပြောင်းလဲနိုင်တဲ့ sliding window)။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

:::: details အဖြေ ၁ — Valid palindrome
::: code-group
```python [Python]
def is_palindrome(s):
    left, right = 0, len(s) - 1
    while left < right:
        if not s[left].isalnum():
            left += 1
        elif not s[right].isalnum():
            right -= 1
        elif s[left].lower() != s[right].lower():
            return False
        else:
            left += 1
            right -= 1
    return True

assert is_palindrome("A man, a plan, a canal: Panama")
assert not is_palindrome("race a car")
```

```go [Go]
func isPalindrome(s string) bool {
    r := []rune(strings.ToLower(s))
    left, right := 0, len(r)-1
    for left < right {
        switch {
        case !unicode.IsLetter(r[left]) && !unicode.IsDigit(r[left]):
            left++
        case !unicode.IsLetter(r[right]) && !unicode.IsDigit(r[right]):
            right--
        case r[left] != r[right]:
            return false
        default:
            left++
            right--
        }
    }
    return true
}
```
:::
O(n) time၊ အပို space O(1)။
::::

:::: details အဖြေ ၂ — Move zeroes
::: code-group
```python [Python]
def move_zeroes(nums):
    write = 0
    for read in range(len(nums)):
        if nums[read] != 0:
            nums[write], nums[read] = nums[read], nums[write]
            write += 1

a = [0, 1, 0, 3, 12]
move_zeroes(a)
assert a == [1, 3, 12, 0, 0]
```

```go [Go]
func moveZeroes(nums []int) {
    write := 0
    for read := range nums {
        if nums[read] != 0 {
            nums[write], nums[read] = nums[read], nums[write]
            write++
        }
    }
}
```
:::
::::

:::: details အဖြေ ၃ — Container with most water
::: code-group
```python [Python]
def max_area(heights):
    left, right = 0, len(heights) - 1
    best = 0
    while left < right:
        h = min(heights[left], heights[right])
        best = max(best, h * (right - left))
        # move the shorter side — the taller one can't do better with a narrower width
        if heights[left] < heights[right]:
            left += 1
        else:
            right -= 1
    return best

assert max_area([1, 8, 6, 2, 5, 4, 8, 3, 7]) == 49
```

```go [Go]
func maxArea(heights []int) int {
    left, right, best := 0, len(heights)-1, 0
    for left < right {
        h := min(heights[left], heights[right])
        best = max(best, h*(right-left))
        if heights[left] < heights[right] {
            left++
        } else {
            right--
        }
    }
    return best
}
```
:::
::::

:::: details အဖြေ ၄ — Minimum size subarray sum
::: code-group
```python [Python]
def min_subarray_len(target, nums):
    left = total = 0
    best = float("inf")
    for right, n in enumerate(nums):
        total += n
        while total >= target:           # shrink while still valid
            best = min(best, right - left + 1)
            total -= nums[left]
            left += 1
    return 0 if best == float("inf") else best

assert min_subarray_len(7, [2, 3, 1, 2, 4, 3]) == 2   # [4, 3]
assert min_subarray_len(100, [1, 2, 3]) == 0
```

```go [Go]
func minSubarrayLen(target int, nums []int) int {
    left, total, best := 0, 0, math.MaxInt
    for right, n := range nums {
        total += n
        for total >= target {
            best = min(best, right-left+1)
            total -= nums[left]
            left++
        }
    }
    if best == math.MaxInt {
        return 0
    }
    return best
}
```
:::
Index တိုင်းက window ထဲ တစ်ခါဝင်ပြီး တစ်ခါထွက်ပါတယ် → O(n)။
::::
