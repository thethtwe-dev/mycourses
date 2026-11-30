# Binary Search

**Binary search** က **စီထားတဲ့** array ထဲက item တစ်ခုကို ရှာရမယ့် အပိုင်းအခြားကို ထပ်ခါထပ်ခါ ထက်ဝက်ခွဲပြီး **O(log n)** နဲ့ ရှာပါတယ်။

စီထားတဲ့ array ထဲမှာ `23` ကို ရှာခြင်း:

```
[2, 5, 8, 12, 16, 23, 38, 56, 72, 91]      lo=0, hi=9

step 1: mid=4 → 16 < 23  → search right   lo=5, hi=9
step 2: mid=7 → 56 > 23  → search left    lo=5, hi=6
step 3: mid=5 → 23 == 23 → found ✅
```

တစ်ခုချင်း လိုက်စစ်ရင် ၆ ခါ လိုမယ့်အစား ၃ ခါပဲ စစ်ရပါတယ်။

စီထားတဲ့ item ဘီလီယံ ၁ ခုမှာ binary search က အများဆုံး **၃၀** လှမ်းပဲ လိုပါတယ်။

## Standard version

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
အရွယ်အစား ပုံသေ integer တွေပါတဲ့ language တွေ (Go, Java, C) မှာ array အရမ်းကြီးရင် `(lo + hi) / 2` က overflow ဖြစ်နိုင်ပါတယ်။ Python integer တွေကတော့ ဘယ်တော့မှ overflow မဖြစ်တာမို့ ပုံစံနှစ်မျိုးလုံး ရပါတယ်။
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

## နယ်နိမိတ်တွေကို ရှာခြင်း

အရမ်းအသုံးများတဲ့ ပုံစံကွဲ: condition တစ်ခု true ဖြစ်လာတဲ့ **ပထမဆုံး** နေရာကို ရှာခြင်း။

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

## အဖြေပေါ်မှာ binary search လုပ်ခြင်း

Binary search က array တွေအတွက်တင် မဟုတ်ပါဘူး။ အဖြေက ကိန်းတစ်ခု ဖြစ်ပြီး "`x` က လုံလောက်အောင် ကြီးလား?" ကို စစ်နိုင်ရင် — အဖြေက `False False ... True True` ဆိုပြီး သွားရင် — **အဖြေကိုယ်တိုင်** ကို binary search လုပ်လို့ ရပါတယ်။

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

### D ရက်အတွင်း ပစ္စည်းထုပ်တွေ ပို့ခြင်း

ပစ္စည်းထုပ်တွေ (အစဉ်လိုက်) မှာ အလေးချိန်တွေ ရှိပါတယ်။ `days` ရက်အတွင်း အားလုံးပို့ဖို့ **သင်္ဘောရဲ့ အနည်းဆုံး ဝန်တင်နိုင်စွမ်း** က ဘယ်လောက်လဲ?

- ဝန်တင်နိုင်စွမ်း သေးလွန်းရင် → ရက်အများကြီး လိုတယ်။ လုံလောက်ရင် → ရတယ်။ ဒါက `F F F T T T` ပါ။
- အပိုင်းအခြား: `max(weights)` (အကြီးဆုံး ထုပ် ဆံ့ရမယ်) ကနေ `sum(weights)` (အားလုံး တစ်ရက်တည်း) အထိ။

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

ဒီ pattern က "အများဆုံးကို အနည်းဆုံး ဖြစ်အောင်" / "အနည်းဆုံးကို အများဆုံး ဖြစ်အောင်" ပြဿနာ အများကြီးကို ဖြေရှင်းပေးပါတယ်။

## အဖြစ်များတဲ့ bug များ

- **မစီထားတဲ့** data ပေါ်မှာ သုံးခြင်း။
- `lo = mid + 1` အစား `lo = mid` ကြောင့် အဆုံးမရှိတဲ့ loop ဖြစ်ခြင်း။
- `<` နဲ့ `<=` မှာ တစ်လုံးလွဲ (off-by-one) အမှားများ။ Template တစ်ခု ရွေးပြီး အဲဒါကိုပဲ ကိုင်စွဲပါ။

## လေ့ကျင့်ခန်းများ

1. **Search insert position:** `target` ရှိတဲ့ index ဒါမှမဟုတ် ထည့်ရမယ့် index ကို ပြန်ပေးပါ။
2. **လှည့်ထားတဲ့ စီပြီးသား array ထဲမှာ ရှာခြင်း:** `[4,5,6,7,0,1,2]` ထဲမှာ `0` ကို O(log n) နဲ့ ရှာပါ။
3. **Peak element ရှာခြင်း:** ဘေးနှစ်ဖက်ထက် ကြီးတဲ့ element ကို O(log n) နဲ့ ရှာပါ။
4. **Koko eating bananas:** `h` နာရီအတွင်း ငှက်ပျောပုံ အားလုံးကို စားပြီးဖို့ အနည်းဆုံး စားနှုန်း (အဖြေပေါ်မှာ binary search)။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

:::: details အဖြေ ၁ — Search insert position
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

:::: details အဖြေ ၂ — လှည့်ထားတဲ့ စီပြီးသား array ထဲမှာ ရှာခြင်း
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
အဓိက အမြင်: `mid` ပတ်လည်က ထက်ဝက်နှစ်ခုထဲက အနည်းဆုံး တစ်ခုက အမြဲ စီပြီးသား ဖြစ်နေတာမို့ target က အဲဒီထဲမှာ ရှိမရှိ ပြောနိုင်ပါတယ်။
::::

:::: details အဖြေ ၃ — Peak element ရှာခြင်း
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

:::: details အဖြေ ၄ — Koko eating bananas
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
