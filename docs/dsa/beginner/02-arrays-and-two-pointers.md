# Arrays, Two Pointers & Sliding Window

An **array** stores items in one continuous block of memory. That's why `arr[i]` is O(1): the computer calculates the address directly.

```
index:    0    1    2    3    4
        ┌────┬────┬────┬────┬────┐
        │ 10 │ 20 │ 30 │ 40 │ 50 │
        └────┴────┴────┴────┴────┘
```

Inserting at the front is O(n) because every item must shift right. Python's `list` and Go's slice are **dynamic arrays** — they grow automatically.

Most array problems can be solved with brute force in O(n²). Two patterns turn many of them into O(n).

---

## Pattern 1: Two pointers

Use two indexes that move toward each other (or in the same direction) instead of nested loops.

### Reverse an array in place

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

### Pair with a target sum in a **sorted** array

If the sum is too small, move `left` up; if too big, move `right` down.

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

O(n) time, O(1) space — instead of O(n²) checking every pair.

### Remove duplicates from a sorted array (same-direction pointers)

`write` marks where the next unique value goes; `read` scans ahead.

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

## Pattern 2: Sliding window

For problems about a **contiguous** part of an array (subarray or substring), keep a "window" and slide it instead of recomputing from scratch.

### Maximum sum of k consecutive items (fixed window)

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

### Longest substring without repeating characters (variable window)

Grow the window on the right; when a character repeats, shrink from the left.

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

## Prefix sums

Answer "sum of `nums[i..j]`" in O(1) after an O(n) setup:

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

## When to use which

| Clue in the problem | Try |
|---|---|
| Sorted array, find a pair | Two pointers from both ends |
| Modify array in place, remove/move items | Two pointers, same direction |
| "Contiguous subarray/substring", "longest/shortest window" | Sliding window |
| Many "sum of range" queries | Prefix sums |

## Exercises

1. **Valid palindrome:** check if a string is a palindrome, ignoring non-letters and case. Use two pointers.
2. **Move zeroes:** move all `0`s to the end while keeping the order of other items, in place.
3. **Container with most water:** given heights, find two lines that hold the most water (two pointers from both ends).
4. **Minimum size subarray sum:** smallest length of a contiguous subarray whose sum ≥ target (variable sliding window).

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

:::: details Solution 1 — Valid palindrome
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
O(n) time, O(1) extra space.
::::

:::: details Solution 2 — Move zeroes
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

:::: details Solution 3 — Container with most water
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

:::: details Solution 4 — Minimum size subarray sum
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
Each index enters and leaves the window once → O(n).
::::
