# Sorting Algorithms

Sorting is one of the most studied problems in computer science. Many other algorithms (binary search, two pointers, greedy algorithms) need sorted data first.

In real code, use the built-in sort — `sorted()` / `list.sort()` in Python (Timsort) and `slices.Sort` in Go (pattern-defeating quicksort). Both are O(n log n). We implement sorts ourselves to learn **techniques** — like divide and conquer — that appear everywhere.

## Overview

| Algorithm | Best | Average | Worst | Extra space | Stable? |
|---|---|---|---|---|---|
| Bubble sort | O(n) | O(n²) | O(n²) | O(1) | ✅ |
| Selection sort | O(n²) | O(n²) | O(n²) | O(1) | ❌ |
| Insertion sort | O(n) | O(n²) | O(n²) | O(1) | ✅ |
| **Merge sort** | O(n log n) | O(n log n) | O(n log n) | O(n) | ✅ |
| **Quick sort** | O(n log n) | O(n log n) | O(n²) | O(log n) | ❌ |
| Counting sort | O(n + k) | O(n + k) | O(n + k) | O(k) | ✅ |

**Stable** means equal items keep their original order — important when sorting by one field after another.

---

## Insertion sort

Like sorting playing cards in your hand: take the next card and slide it left into its correct place.

```
[5, 2, 4, 1]
[2, 5, 4, 1]   insert 2
[2, 4, 5, 1]   insert 4
[1, 2, 4, 5]   insert 1
```

::: code-group
```python [Python]
def insertion_sort(arr):
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1
        while j >= 0 and arr[j] > key:
            arr[j + 1] = arr[j]     # shift right
            j -= 1
        arr[j + 1] = key
    return arr
```

```go [Go]
func insertionSort(arr []int) {
    for i := 1; i < len(arr); i++ {
        key := arr[i]
        j := i - 1
        for j >= 0 && arr[j] > key {
            arr[j+1] = arr[j]
            j--
        }
        arr[j+1] = key
    }
}
```
:::

O(n²) in general, but **O(n) on nearly-sorted data** — so real-world sorts use it for small pieces.

---

## Merge sort — divide and conquer

1. **Divide** the array into two halves.
2. **Conquer:** sort each half recursively.
3. **Combine:** merge the two sorted halves.

```
            [38, 27, 43, 3, 9, 82, 10]
             ╱                      ╲
     [38, 27, 43, 3]          [9, 82, 10]
       ╱         ╲              ╱      ╲
   [38, 27]   [43, 3]        [9, 82]   [10]
    ╱   ╲      ╱   ╲          ╱   ╲
  [38] [27]  [43]  [3]      [9]  [82]
    ╲   ╱      ╲   ╱          ╲   ╱
   [27, 38]   [3, 43]        [9, 82]   [10]
       ╲         ╱              ╲      ╱
     [3, 27, 38, 43]          [9, 10, 82]
             ╲                      ╱
            [3, 9, 10, 27, 38, 43, 82]
```

::: code-group
```python [Python]
def merge_sort(arr):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return merge(left, right)

def merge(a, b):
    result = []
    i = j = 0
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:          # <= keeps it stable
            result.append(a[i]); i += 1
        else:
            result.append(b[j]); j += 1
    result.extend(a[i:])
    result.extend(b[j:])
    return result

print(merge_sort([38, 27, 43, 3, 9, 82, 10]))
```

```go [Go]
func mergeSort(arr []int) []int {
    if len(arr) <= 1 {
        return arr
    }
    mid := len(arr) / 2
    return merge(mergeSort(arr[:mid]), mergeSort(arr[mid:]))
}

func merge(a, b []int) []int {
    result := make([]int, 0, len(a)+len(b))
    i, j := 0, 0
    for i < len(a) && j < len(b) {
        if a[i] <= b[j] {
            result = append(result, a[i])
            i++
        } else {
            result = append(result, b[j])
            j++
        }
    }
    result = append(result, a[i:]...)
    return append(result, b[j:]...)
}
```
:::

**Why O(n log n)?** The array is halved **log n** times, and each level of merging touches all **n** items.

---

## Quick sort

1. Pick a **pivot**.
2. **Partition:** move smaller items to its left, larger to its right. Now the pivot is in its final place.
3. Recursively sort the left and right parts.

::: code-group
```python [Python]
import random

def quick_sort(arr, lo=0, hi=None):
    if hi is None:
        hi = len(arr) - 1
    if lo < hi:
        p = partition(arr, lo, hi)
        quick_sort(arr, lo, p - 1)
        quick_sort(arr, p + 1, hi)
    return arr

def partition(arr, lo, hi):
    r = random.randint(lo, hi)              # random pivot avoids the worst case
    arr[r], arr[hi] = arr[hi], arr[r]
    pivot = arr[hi]
    i = lo
    for j in range(lo, hi):
        if arr[j] < pivot:
            arr[i], arr[j] = arr[j], arr[i]
            i += 1
    arr[i], arr[hi] = arr[hi], arr[i]       # put pivot in place
    return i
```

```go [Go]
func quickSort(arr []int, lo, hi int) {
    if lo < hi {
        p := partition(arr, lo, hi)
        quickSort(arr, lo, p-1)
        quickSort(arr, p+1, hi)
    }
}

func partition(arr []int, lo, hi int) int {
    r := lo + rand.IntN(hi-lo+1) // math/rand/v2
    arr[r], arr[hi] = arr[hi], arr[r]
    pivot := arr[hi]
    i := lo
    for j := lo; j < hi; j++ {
        if arr[j] < pivot {
            arr[i], arr[j] = arr[j], arr[i]
            i++
        }
    }
    arr[i], arr[hi] = arr[hi], arr[i]
    return i
}

// quickSort(nums, 0, len(nums)-1)
```
:::

Quick sort sorts **in place** and is usually faster than merge sort in practice. Its worst case, O(n²), happens when the pivot is always the smallest or largest item (e.g. always picking the first item of an already-sorted array) — a random pivot makes this extremely unlikely.

---

## Counting sort — beating O(n log n)

Comparison-based sorts can't beat O(n log n). But if values are **small integers** in a known range `0..k`, just count them:

::: code-group
```python [Python]
def counting_sort(arr, max_value):
    counts = [0] * (max_value + 1)
    for x in arr:
        counts[x] += 1
    result = []
    for value, c in enumerate(counts):
        result.extend([value] * c)
    return result

print(counting_sort([3, 0, 2, 3, 1, 0], 3))   # [0, 0, 1, 2, 3, 3]
```

```go [Go]
func countingSort(arr []int, maxValue int) []int {
    counts := make([]int, maxValue+1)
    for _, x := range arr {
        counts[x]++
    }
    result := make([]int, 0, len(arr))
    for value, c := range counts {
        for range c {
            result = append(result, value)
        }
    }
    return result
}
```
:::

Great for exam scores (0–100), ages, or characters.

---

## Sorting by custom keys (real-world usage)

::: code-group
```python [Python]
students = [("Su", 90), ("Aung", 85), ("Hla", 90)]

# by score descending, then name ascending
students.sort(key=lambda s: (-s[1], s[0]))
print(students)   # [('Hla', 90), ('Su', 90), ('Aung', 85)]
```

```go [Go]
type Student struct {
    Name  string
    Score int
}

students := []Student{{"Su", 90}, {"Aung", 85}, {"Hla", 90}}
slices.SortFunc(students, func(a, b Student) int {
    if c := cmp.Compare(b.Score, a.Score); c != 0 { // score desc
        return c
    }
    return cmp.Compare(a.Name, b.Name) // name asc
})
```
:::

## Exercises

1. Implement **selection sort** (repeatedly pick the smallest remaining item).
2. **Sort colours:** sort an array of only `0`, `1`, `2` in one pass with three pointers (Dutch National Flag).
3. **Merge intervals:** given `[[1,3],[2,6],[8,10]]`, merge overlapping ones → `[[1,6],[8,10]]`. (Sort first!)
4. **Kth largest element:** find it in O(n) average time using quick sort's `partition` (Quickselect).
5. Count the number of **inversions** (pairs `i < j` with `a[i] > a[j]`) in O(n log n) by modifying merge sort.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

:::: details Solution 1 — Selection sort
::: code-group
```python [Python]
def selection_sort(arr):
    for i in range(len(arr)):
        smallest = i
        for j in range(i + 1, len(arr)):
            if arr[j] < arr[smallest]:
                smallest = j
        arr[i], arr[smallest] = arr[smallest], arr[i]
    return arr

assert selection_sort([64, 25, 12, 22, 11]) == [11, 12, 22, 25, 64]
```

```go [Go]
func selectionSort(arr []int) {
    for i := range arr {
        smallest := i
        for j := i + 1; j < len(arr); j++ {
            if arr[j] < arr[smallest] {
                smallest = j
            }
        }
        arr[i], arr[smallest] = arr[smallest], arr[i]
    }
}
```
:::
Always O(n²) comparisons, but only O(n) swaps.
::::

:::: details Solution 2 — Sort colours (Dutch National Flag)
::: code-group
```python [Python]
def sort_colors(nums):
    low, mid, high = 0, 0, len(nums) - 1
    # [0, low) = 0s, [low, mid) = 1s, (high, end] = 2s
    while mid <= high:
        if nums[mid] == 0:
            nums[low], nums[mid] = nums[mid], nums[low]
            low += 1
            mid += 1
        elif nums[mid] == 1:
            mid += 1
        else:
            nums[mid], nums[high] = nums[high], nums[mid]
            high -= 1                     # don't move mid: the swapped-in value is unchecked

a = [2, 0, 2, 1, 1, 0]
sort_colors(a)
assert a == [0, 0, 1, 1, 2, 2]
```

```go [Go]
func sortColors(nums []int) {
    low, mid, high := 0, 0, len(nums)-1
    for mid <= high {
        switch nums[mid] {
        case 0:
            nums[low], nums[mid] = nums[mid], nums[low]
            low++
            mid++
        case 1:
            mid++
        default:
            nums[mid], nums[high] = nums[high], nums[mid]
            high--
        }
    }
}
```
:::
::::

:::: details Solution 3 — Merge intervals
::: code-group
```python [Python]
def merge_intervals(intervals):
    intervals.sort(key=lambda iv: iv[0])
    merged = []
    for start, end in intervals:
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)   # overlap → extend
        else:
            merged.append([start, end])
    return merged

assert merge_intervals([[1, 3], [2, 6], [8, 10], [15, 18]]) == [[1, 6], [8, 10], [15, 18]]
assert merge_intervals([[1, 4], [4, 5]]) == [[1, 5]]
```

```go [Go]
func mergeIntervals(ivs [][2]int) [][2]int {
    slices.SortFunc(ivs, func(a, b [2]int) int { return a[0] - b[0] })
    var merged [][2]int
    for _, iv := range ivs {
        if n := len(merged); n > 0 && iv[0] <= merged[n-1][1] {
            merged[n-1][1] = max(merged[n-1][1], iv[1])
        } else {
            merged = append(merged, iv)
        }
    }
    return merged
}
```
:::
O(n log n) for the sort; the merge pass is O(n).
::::

:::: details Solution 4 — Kth largest (Quickselect)
::: code-group
```python [Python]
import random

def kth_largest(nums, k):
    target = len(nums) - k               # index it would have in sorted order
    lo, hi = 0, len(nums) - 1
    while True:
        p = partition(nums, lo, hi)      # partition() from the lesson
        if p == target:
            return nums[p]
        if p < target:
            lo = p + 1                   # only search ONE side
        else:
            hi = p - 1

assert kth_largest([3, 2, 1, 5, 6, 4], 2) == 5
assert kth_largest([3, 2, 3, 1, 2, 4, 5, 5, 6], 4) == 4
```

```go [Go]
func kthLargest(nums []int, k int) int {
    target := len(nums) - k
    lo, hi := 0, len(nums)-1
    for {
        p := partition(nums, lo, hi)
        switch {
        case p == target:
            return nums[p]
        case p < target:
            lo = p + 1
        default:
            hi = p - 1
        }
    }
}
```
:::
Unlike quick sort, we recurse into only one side: n + n/2 + n/4 + … ≈ 2n → **O(n) average**.
::::

:::: details Solution 5 — Count inversions
::: code-group
```python [Python]
def count_inversions(arr):
    def sort(a):
        if len(a) <= 1:
            return a, 0
        mid = len(a) // 2
        left, x = sort(a[:mid])
        right, y = sort(a[mid:])
        merged, i, j, inv = [], 0, 0, x + y
        while i < len(left) and j < len(right):
            if left[i] <= right[j]:
                merged.append(left[i]); i += 1
            else:
                merged.append(right[j]); j += 1
                inv += len(left) - i     # right[j] is smaller than ALL remaining left items
        merged += left[i:] + right[j:]
        return merged, inv
    return sort(arr)[1]

assert count_inversions([2, 4, 1, 3, 5]) == 3   # (2,1) (4,1) (4,3)
assert count_inversions([5, 4, 3, 2, 1]) == 10
```

```go [Go]
func countInversions(a []int) ([]int, int) {
    if len(a) <= 1 {
        return a, 0
    }
    mid := len(a) / 2
    left, x := countInversions(a[:mid])
    right, y := countInversions(a[mid:])
    merged := make([]int, 0, len(a))
    inv, i, j := x+y, 0, 0
    for i < len(left) && j < len(right) {
        if left[i] <= right[j] {
            merged = append(merged, left[i])
            i++
        } else {
            merged = append(merged, right[j])
            j++
            inv += len(left) - i
        }
    }
    merged = append(merged, left[i:]...)
    return append(merged, right[j:]...), inv
}
```
:::
::::
