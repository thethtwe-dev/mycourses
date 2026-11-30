# Binary Search

**Binary search** finds an item in a **sorted** array in **O(log n)** by repeatedly cutting the search range in half.

Looking for `23` in a sorted array:

```
[2, 5, 8, 12, 16, 23, 38, 56, 72, 91]      lo=0, hi=9

step 1: mid=4 → 16 < 23  → search right   lo=5, hi=9
step 2: mid=7 → 56 > 23  → search left    lo=5, hi=6
step 3: mid=5 → 23 == 23 → found ✅
```

3 checks instead of 6 for a linear scan.

With 1 billion sorted items, binary search needs at most **30** steps.

## The standard version

::: code-group
```python [Python]
def binary_search(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[mid] < target:
            lo = mid + 1          # target is on the right
        else:
            hi = mid - 1          # target is on the left
    return -1

print(binary_search([2, 5, 8, 12, 16, 23, 38], 23))   # 5
```

```go [Go]
func binarySearch(nums []int, target int) int {
    lo, hi := 0, len(nums)-1
    for lo <= hi {
        mid := lo + (hi-lo)/2 // avoids integer overflow
        switch {
        case nums[mid] == target:
            return mid
        case nums[mid] < target:
            lo = mid + 1
        default:
            hi = mid - 1
        }
    }
    return -1
}
```
:::

::: tip `lo + (hi - lo) / 2`
In languages with fixed-size integers (Go, Java, C), `(lo + hi) / 2` can overflow for huge arrays. Python integers never overflow, so both forms are fine there.
:::

## Built-in binary search

::: code-group
```python [Python]
import bisect

nums = [1, 3, 3, 3, 5, 8]
bisect.bisect_left(nums, 3)    # 1 — first index where 3 could go (first 3)
bisect.bisect_right(nums, 3)   # 4 — index after the last 3
bisect.insort(nums, 4)         # insert while keeping the list sorted
```

```go [Go]
nums := []int{1, 3, 3, 3, 5, 8}
i, found := slices.BinarySearch(nums, 3)   // 1 true — first position
j, _ := slices.BinarySearch(nums, 4)       // 4 false — where 4 would be inserted
fmt.Println(i, found, j)
```
:::

## Finding boundaries

A very common variant: find the **first** position where a condition becomes true.

```
condition:  F F F F T T T T
                    ↑ we want this index
```

::: code-group
```python [Python]
def first_true(lo, hi, condition):
    """Smallest x in [lo, hi] with condition(x) True, or hi + 1 if none."""
    while lo <= hi:
        mid = (lo + hi) // 2
        if condition(mid):
            hi = mid - 1      # mid might be the answer; look left for an earlier one
        else:
            lo = mid + 1
    return lo

nums = [1, 3, 3, 3, 5, 8]
first = first_true(0, len(nums) - 1, lambda i: nums[i] >= 3)        # 1
last = first_true(0, len(nums) - 1, lambda i: nums[i] > 3) - 1      # 3
print(first, last)
```

```go [Go]
// sort.Search does exactly this: smallest i in [0, n) where f(i) is true
nums := []int{1, 3, 3, 3, 5, 8}
first := sort.Search(len(nums), func(i int) bool { return nums[i] >= 3 })    // 1
last := sort.Search(len(nums), func(i int) bool { return nums[i] > 3 }) - 1  // 3
fmt.Println(first, last)
```
:::

## Binary search on the answer

Binary search isn't only for arrays. If the answer is a number, and you can check "is `x` big enough?" — where the answer goes `False False ... True True` — you can binary search **the answer itself**.

### Integer square root

::: code-group
```python [Python]
def isqrt(n):
    # largest x with x*x <= n
    lo, hi = 0, n
    while lo <= hi:
        mid = (lo + hi) // 2
        if mid * mid <= n:
            lo = mid + 1
        else:
            hi = mid - 1
    return hi

print(isqrt(50))   # 7
```

```go [Go]
func isqrt(n int) int {
    lo, hi := 0, n
    for lo <= hi {
        mid := lo + (hi-lo)/2
        if mid*mid <= n {
            lo = mid + 1
        } else {
            hi = mid - 1
        }
    }
    return hi
}
```
:::

### Shipping packages within D days

Packages (in order) have weights. What's the **minimum ship capacity** to ship everything within `days`?

- Capacity too small → needs too many days. Capacity big enough → works. That's `F F F T T T`.
- Range: from `max(weights)` (must fit the biggest package) to `sum(weights)` (everything in one day).

::: code-group
```python [Python]
def ship_within_days(weights, days):
    def can_ship(capacity):
        needed, load = 1, 0
        for w in weights:
            if load + w > capacity:
                needed += 1
                load = 0
            load += w
        return needed <= days

    lo, hi = max(weights), sum(weights)
    while lo < hi:
        mid = (lo + hi) // 2
        if can_ship(mid):
            hi = mid          # works — try smaller
        else:
            lo = mid + 1      # too small
    return lo

print(ship_within_days([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 5))   # 15
```

```go [Go]
func shipWithinDays(weights []int, days int) int {
    canShip := func(capacity int) bool {
        needed, load := 1, 0
        for _, w := range weights {
            if load+w > capacity {
                needed++
                load = 0
            }
            load += w
        }
        return needed <= days
    }

    lo, hi := slices.Max(weights), 0
    for _, w := range weights {
        hi += w
    }
    for lo < hi {
        mid := lo + (hi-lo)/2
        if canShip(mid) {
            hi = mid
        } else {
            lo = mid + 1
        }
    }
    return lo
}
```
:::

This pattern solves many "minimise the maximum" / "maximise the minimum" problems.

## Common bugs

- Using it on **unsorted** data.
- Infinite loops from `lo = mid` instead of `lo = mid + 1`.
- Off-by-one errors in `<` vs `<=`. Pick one template and stick to it.

## Exercises

1. **Search insert position:** return the index where `target` is, or where it would be inserted.
2. **Search in a rotated sorted array:** `[4,5,6,7,0,1,2]`, find `0` in O(log n).
3. **Find peak element:** an element bigger than its neighbours, in O(log n).
4. **Koko eating bananas:** minimum eating speed to finish all piles within `h` hours (binary search on the answer).

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

:::: details Solution 1 — Search insert position
::: code-group
```python [Python]
def search_insert(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return lo                     # first index with nums[i] >= target

assert search_insert([1, 3, 5, 6], 5) == 2
assert search_insert([1, 3, 5, 6], 2) == 1
assert search_insert([1, 3, 5, 6], 7) == 4
```

```go [Go]
func searchInsert(nums []int, target int) int {
    i, _ := slices.BinarySearch(nums, target) // already does exactly this
    return i
}
```
:::
::::

:::: details Solution 2 — Search in a rotated sorted array
::: code-group
```python [Python]
def search_rotated(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[lo] <= nums[mid]:                 # left half is sorted
            if nums[lo] <= target < nums[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        else:                                     # right half is sorted
            if nums[mid] < target <= nums[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1

assert search_rotated([4, 5, 6, 7, 0, 1, 2], 0) == 4
assert search_rotated([4, 5, 6, 7, 0, 1, 2], 3) == -1
```

```go [Go]
func searchRotated(nums []int, target int) int {
    lo, hi := 0, len(nums)-1
    for lo <= hi {
        mid := lo + (hi-lo)/2
        if nums[mid] == target {
            return mid
        }
        if nums[lo] <= nums[mid] {
            if nums[lo] <= target && target < nums[mid] {
                hi = mid - 1
            } else {
                lo = mid + 1
            }
        } else {
            if nums[mid] < target && target <= nums[hi] {
                lo = mid + 1
            } else {
                hi = mid - 1
            }
        }
    }
    return -1
}
```
:::
The key insight: at least one half around `mid` is always sorted, so we can tell whether the target is inside it.
::::

:::: details Solution 3 — Find peak element
::: code-group
```python [Python]
def find_peak(nums):
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] < nums[mid + 1]:
            lo = mid + 1            # going uphill → a peak is to the right
        else:
            hi = mid                # going downhill → a peak is here or to the left
    return lo

i = find_peak([1, 2, 1, 3, 5, 6, 4])
assert i in (1, 5)
```

```go [Go]
func findPeak(nums []int) int {
    lo, hi := 0, len(nums)-1
    for lo < hi {
        mid := lo + (hi-lo)/2
        if nums[mid] < nums[mid+1] {
            lo = mid + 1
        } else {
            hi = mid
        }
    }
    return lo
}
```
:::
::::

:::: details Solution 4 — Koko eating bananas
::: code-group
```python [Python]
def min_eating_speed(piles, h):
    def hours_needed(speed):
        return sum((p + speed - 1) // speed for p in piles)   # ceil(p / speed)

    lo, hi = 1, max(piles)
    while lo < hi:
        mid = (lo + hi) // 2
        if hours_needed(mid) <= h:
            hi = mid                 # fast enough — try slower
        else:
            lo = mid + 1
    return lo

assert min_eating_speed([3, 6, 7, 11], 8) == 4
assert min_eating_speed([30, 11, 23, 4, 20], 5) == 30
```

```go [Go]
func minEatingSpeed(piles []int, h int) int {
    hours := func(speed int) int {
        total := 0
        for _, p := range piles {
            total += (p + speed - 1) / speed
        }
        return total
    }
    lo, hi := 1, slices.Max(piles)
    for lo < hi {
        mid := lo + (hi-lo)/2
        if hours(mid) <= h {
            hi = mid
        } else {
            lo = mid + 1
        }
    }
    return lo
}
```
:::
::::
