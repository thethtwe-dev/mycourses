# Sorting Algorithm များ

Sorting က computer science မှာ အလေ့လာခံရဆုံး ပြဿနာတွေထဲက တစ်ခုပါ။ တခြား algorithm အများကြီး (binary search၊ two pointers၊ greedy algorithm) က စီထားတဲ့ data ကို အရင် လိုပါတယ်။

တကယ့် code မှာ built-in sort ကို သုံးပါ — Python မှာ `sorted()` / `list.sort()` (Timsort) နဲ့ Go မှာ `slices.Sort` (pattern-defeating quicksort)။ နှစ်ခုလုံး O(n log n) ပါ။ Sort တွေကို ကိုယ်တိုင် implement လုပ်တာက နေရာတိုင်းမှာ ပေါ်တဲ့ divide and conquer လို **နည်းစနစ်** တွေကို သင်ဖို့ပါ။

## ခြုံငုံသုံးသပ်ချက်

| Algorithm | အကောင်းဆုံး | ပျမ်းမျှ | အဆိုးဆုံး | အပို space | Stable လား? |
|---|---|---|---|---|---|
| Bubble sort | O(n) | O(n²) | O(n²) | O(1) | ✅ |
| Selection sort | O(n²) | O(n²) | O(n²) | O(1) | ❌ |
| Insertion sort | O(n) | O(n²) | O(n²) | O(1) | ✅ |
| **Merge sort** | O(n log n) | O(n log n) | O(n log n) | O(n) | ✅ |
| **Quick sort** | O(n log n) | O(n log n) | O(n²) | O(log n) | ❌ |
| Counting sort | O(n + k) | O(n + k) | O(n + k) | O(k) | ✅ |

**Stable** ဆိုတာ တူညီတဲ့ item တွေက မူလအစဉ်ကို ထိန်းထားတာပါ — field တစ်ခုပြီး တစ်ခု စီတဲ့အခါ အရေးကြီးပါတယ်။

---

## Insertion sort

လက်ထဲက ဖဲချပ်တွေကို စီသလိုပါပဲ: နောက်ဖဲတစ်ချပ်ကို ယူပြီး ဘယ်ဘက်ကို ရွှေ့ကာ မှန်ကန်တဲ့ နေရာမှာ ထည့်ပါ။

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

ယေဘုယျအားဖြင့် O(n²) ဖြစ်ပေမဲ့ **နီးပါး စီပြီးသား data မှာ O(n)** ပါ — ဒါကြောင့် လက်တွေ့ sort တွေက အပိုင်းသေးလေးတွေအတွက် သူ့ကို သုံးပါတယ်။

---

## Merge sort — divide and conquer

1. **ခွဲ** ပါ: array ကို ထက်ဝက်စီ ခွဲပါ။
2. **အနိုင်ယူ** ပါ: ထက်ဝက်တစ်ခုချင်းစီကို recursive စီပါ။
3. **ပေါင်း** ပါ: စီပြီးသား ထက်ဝက်နှစ်ခုကို merge လုပ်ပါ။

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

**ဘာကြောင့် O(n log n) လဲ?** Array ကို **log n** ကြိမ် ထက်ဝက်ခွဲပြီး merge အဆင့်တိုင်းက item **n** ခုလုံးကို ထိပါတယ်။

---

## Quick sort

1. **Pivot** တစ်ခု ရွေးပါ။
2. **Partition:** ပိုသေးတဲ့ item တွေကို သူ့ဘယ်ဘက်၊ ပိုကြီးတာတွေကို ညာဘက် ရွှေ့ပါ။ အခု pivot က သူ့နောက်ဆုံး နေရာမှာ ရှိနေပါပြီ။
3. ဘယ်နဲ့ ညာ အပိုင်းတွေကို recursive စီပါ။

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

Quick sort က **နေရာမှာတင်** စီပြီး လက်တွေ့မှာ merge sort ထက် များသောအားဖြင့် ပိုမြန်ပါတယ်။ သူ့ရဲ့ အဆိုးဆုံးကိစ္စ O(n²) က pivot က အမြဲ အငယ်ဆုံး ဒါမှမဟုတ် အကြီးဆုံး item ဖြစ်နေတဲ့အခါ (ဥပမာ စီပြီးသား array ရဲ့ ပထမ item ကို အမြဲ ရွေးတဲ့အခါ) ဖြစ်ပါတယ် — ကျပန်း pivot က ဒါကို ဖြစ်ဖို့ အရမ်းခက်အောင် လုပ်ပေးပါတယ်။

---

## Counting sort — O(n log n) ကို ကျော်ခြင်း

နှိုင်းယှဉ်ပြီး စီတဲ့ sort တွေက O(n log n) ကို မကျော်နိုင်ပါဘူး။ ဒါပေမဲ့ value တွေက သိထားတဲ့ အပိုင်းအခြား `0..k` ထဲက **ကိန်းပြည့်ငယ်** တွေဆိုရင် ရေတွက်လိုက်ရုံပါပဲ:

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

စာမေးပွဲ အမှတ် (0–100)၊ အသက် ဒါမှမဟုတ် character တွေအတွက် အကောင်းဆုံးပါ။

---

## ကိုယ်ပိုင် key နဲ့ စီခြင်း (လက်တွေ့ အသုံးပြုပုံ)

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

## လေ့ကျင့်ခန်းများ

1. **Selection sort** ကို implement လုပ်ပါ (ကျန်နေတဲ့ item တွေထဲက အငယ်ဆုံးကို ထပ်ခါထပ်ခါ ရွေးပါ)။
2. **Sort colours:** `0`, `1`, `2` ပဲပါတဲ့ array ကို pointer သုံးခုနဲ့ တစ်ပတ်တည်းနဲ့ စီပါ (Dutch National Flag)။
3. **Merge intervals:** `[[1,3],[2,6],[8,10]]` ပေးထားရင် ထပ်နေတာတွေကို ပေါင်းပါ → `[[1,6],[8,10]]`။ (အရင်စီပါ!)
4. **Kth largest element:** quick sort ရဲ့ `partition` (Quickselect) ကိုသုံးပြီး ပျမ်းမျှ O(n) အချိန်နဲ့ ရှာပါ။
5. Merge sort ကို ပြုပြင်ပြီး **inversion** (`a[i] > a[j]` ဖြစ်တဲ့ `i < j` အတွဲ) အရေအတွက်ကို O(n log n) နဲ့ ရေတွက်ပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

:::: details အဖြေ ၁ — Selection sort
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
နှိုင်းယှဉ်မှု O(n²) အမြဲ လိုပေမဲ့ swap O(n) ပဲ လုပ်ပါတယ်။
::::

:::: details အဖြေ ၂ — Sort colours (Dutch National Flag)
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

:::: details အဖြေ ၃ — Merge intervals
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
Sort အတွက် O(n log n)၊ merge ပတ်တာက O(n)။
::::

:::: details အဖြေ ၄ — Kth largest (Quickselect)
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
Quick sort နဲ့ မတူဘဲ တစ်ဖက်တည်းကိုပဲ recurse လုပ်ပါတယ်: n + n/2 + n/4 + … ≈ 2n → **ပျမ်းမျှ O(n)**။
::::

:::: details အဖြေ ၅ — Inversion ရေတွက်ခြင်း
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
