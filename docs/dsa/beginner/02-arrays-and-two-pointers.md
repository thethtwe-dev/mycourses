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
