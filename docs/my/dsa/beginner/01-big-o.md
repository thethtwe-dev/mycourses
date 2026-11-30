# Big-O: ထိရောက်မှုကို တိုင်းတာခြင်း

Algorithm တစ်ခုက နောက်တစ်ခုထက် "ပိုမြန်တယ်" လို့ ဘယ်လို ပြောမလဲ? အချိန်တိုင်းကြည့်ရုံနဲ့ မလုံလောက်ပါဘူး — ကွန်ပျူတာ၊ language နဲ့ input ပေါ် မူတည်လို့ပါ။ အဲဒီအစား ဒီလိုမေးပါတယ်:

> **Input အရွယ်အစား `n` ကြီးလာတာနဲ့အမျှ အဆင့် (step) အရေအတွက်က ဘယ်လို တိုးလာလဲ?**

ဒါကို **Big-O notation** က ဖော်ပြပါတယ်။

## ပထမဆုံး ဥပမာ

ကိန်းတစ်ခုက list ထဲမှာ ရှိမရှိ ရှာခြင်း:

::: code-group
```python [Python]
def contains(nums, target):
    for n in nums:          # in the worst case, checks every item
        if n == target:
            return True
    return False
```

```go [Go]
func contains(nums []int, target int) bool {
    for _, n := range nums { // in the worst case, checks every item
        if n == target {
            return true
        }
    }
    return false
}
```
:::

Item ၁၀ ခုဆိုရင် အများဆုံး ၁၀ ခါ စစ်ပါတယ်၊ item ၁,၀၀၀,၀၀၀ ဆိုရင် အများဆုံး ၁,၀၀၀,၀၀၀ ခါ။ အလုပ်က `n` နဲ့ **မျဉ်းဖြောင့်အတိုင်း (linearly)** တိုးတာမို့ **O(n)** ပါ။

## အဖြစ်များတဲ့ complexity များ

| Big-O | နာမည် | ဥပမာ | n = 1,000,000 → အဆင့် |
|---|---|---|---|
| **O(1)** | Constant | `arr[i]` ဖတ်ခြင်း၊ dict ရှာခြင်း | 1 |
| **O(log n)** | Logarithmic | Binary search | ~20 |
| **O(n)** | Linear | List တစ်ခုကို loop ပတ်ခြင်း | 1,000,000 |
| **O(n log n)** | Linearithmic | ကောင်းတဲ့ sorting (merge sort) | ~20,000,000 |
| **O(n²)** | Quadratic | List ပေါ်မှာ loop ထပ် | 1,000,000,000,000 |
| **O(2ⁿ)** | Exponential | Subset အားလုံး | စကြဝဠာထဲက အက်တမ်တွေထက် များတယ် |

အောက်ဆုံး အတန်းတွေ ဘယ်လောက် မြန်မြန် ပေါက်ကွဲသွားလဲ သတိပြုပါ။ O(n²) ကနေ O(n log n) ကို ပြောင်းလိုက်တာက "ထာဝရ run နေတယ်" နဲ့ "ချက်ချင်း" ကြားက ကွာခြားချက် ဖြစ်လေ့ရှိပါတယ်။

::: tip လက်တွေ့ စည်းမျဉ်း
ကွန်ပျူတာက ရိုးရှင်းတဲ့ operation **တစ်စက္ကန့်ကို သန်း ၁၀၀ လောက်** လုပ်ပါတယ်။ `n = 100,000` ဆိုရင် O(n²) algorithm က အဆင့် ဘီလီယံ ၁၀ (~100 s) လိုပါတယ် — နှေးလွန်းပါတယ်။ O(n log n) ကတော့ ~၁.၇ သန်းပဲ လိုပါတယ် (ချက်ချင်း)။
:::

## Big-O တွက်နည်း စည်းမျဉ်းများ

**၁။ Constant တွေကို ဖယ်ပါ။** O(2n) → O(n)။ O(500) → O(1)။

<!-- check: skip -->
```python
for x in nums: print(x)   # n
for x in nums: print(x)   # n   → total 2n → O(n)
```

**၂။ အကြီးဆုံး term ကိုပဲ ထားပါ။** O(n² + n) → O(n²)။ `n` အရမ်းကြီးတဲ့အခါ `n` က `n²` နဲ့ယှဉ်ရင် သေးသေးလေးပါ။

**၃။ Loop ထပ်တွေက မြှောက်ပါတယ်။**

::: code-group
```python [Python]
def has_duplicate(nums):          # O(n²)
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] == nums[j]:
                return True
    return False
```

```go [Go]
func hasDuplicate(nums []int) bool { // O(n²)
    for i := 0; i < len(nums); i++ {
        for j := i + 1; j < len(nums); j++ {
            if nums[i] == nums[j] {
                return true
            }
        }
    }
    return false
}
```
:::

**၄။ အဆင့်တိုင်း ထက်ဝက်ခွဲရင် → log n။**

```python
n = 1_000_000
steps = 0
while n > 1:
    n //= 2
    steps += 1
print(steps)   # 19 — log₂(1,000,000) ≈ 20
```

**၅။ Input မတူရင် စာလုံးမတူ သုံးပါ။** List `a` ကို loop ပတ်ပြီးမှ list `b` ကို ပတ်ရင် O(a + b)၊ ထပ်ပတ်ရင် O(a × b)။

## ပြဿနာတူ၊ ပိုမြန်အောင်

အပေါ်က `has_duplicate` က O(n²) ပါ။ Set (O(1) ရှာခြင်း) ကို သုံးလိုက်ရင် O(n) ဖြစ်သွားပါတယ်:

::: code-group
```python [Python]
def has_duplicate(nums):          # O(n)
    seen = set()
    for n in nums:
        if n in seen:
            return True
        seen.add(n)
    return False
```

```go [Go]
func hasDuplicate(nums []int) bool { // O(n)
    seen := make(map[int]bool)
    for _, n := range nums {
        if seen[n] {
            return true
        }
        seen[n] = true
    }
    return false
}
```
:::

ဒါက ဒီ course တစ်ခုလုံးမှာ အအသုံးအများဆုံး လှည့်ကွက်ပါ: **memory နည်းနည်းနဲ့ အမြန်နှုန်း အများကြီးကို လဲယူပါ**။

## Space complexity

Big-O က **အပို memory** ကိုလည်း တိုင်းတာပါတယ်။ Set version က အပို space O(n) သုံးပြီး loop ထပ် version က O(1) သုံးပါတယ်။ တစ်ခုကို နောက်တစ်ခုနဲ့ လဲယူရတာ မကြာခဏ ဖြစ်ပါတယ်။

## အကောင်းဆုံး၊ ပျမ်းမျှနဲ့ အဆိုးဆုံး ကိစ္စ

ရှာနေတဲ့ value က ရှေ့ဆုံးမှာ ရှိရင် `contains()` က ချက်ချင်း တွေ့ပါတယ် (အကောင်းဆုံး O(1))၊ ဒါပေမဲ့ များသောအားဖြင့် **အဆိုးဆုံး ကိစ္စ** ကို ဂရုစိုက်ပါတယ် — အဲဒါက အာမခံချက် ဖြစ်လို့ပါ။

## အသုံးများတဲ့ operation တွေရဲ့ ကုန်ကျစရိတ်

| Operation | Python `list` / Go slice | Python `dict`/`set` / Go `map` |
|---|---|---|
| Index နဲ့ ယူခြင်း | O(1) | — |
| Value ရှာခြင်း | O(n) | ပျမ်းမျှ **O(1)** |
| နောက်ဆုံးမှာ ထည့်ခြင်း | Amortised O(1) | O(1) |
| ရှေ့ဆုံးမှာ ထည့်/ဖျက်ခြင်း | **O(n)** | — |
| Key နဲ့ ထည့်/ဖျက်ခြင်း | — | ပျမ်းမျှ O(1) |
| စီခြင်း | O(n log n) | — |

## လေ့ကျင့်ခန်းများ

တစ်ခုချင်းစီရဲ့ Big-O time complexity က ဘာလဲ?

1. Item `n` ခုပါတဲ့ list ကနေ အတွဲ `(i, j)` တိုင်းကို print ထုတ်ခြင်း။
2. ကိန်း `n` ရဲ့ ဂဏန်းတွေကို ပေါင်းခြင်း (ဥပမာ 4821 → 15)။
3. List `a` (အရွယ် m) ထဲက item တိုင်းအတွက် **set** `b` (အရွယ် k) ထဲမှာ ရှိမရှိ စစ်ခြင်း။
4. List နှစ်ခုလုံးမှာ ပါတဲ့ item တွေကို ရေတွက်တဲ့ `count_common(a, b)` ကို O(n²) ကနေ O(n) ဖြစ်အောင် ပြန်ရေးပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁–၃
1. **O(n²)** — အတွဲ n × n (ဒါမှမဟုတ် n(n−1)/2) ခု ရှိပြီး တစ်ခုချင်း print ထုတ်တာက O(1) ပါ။
2. **O(log n)** — အဆင့်တိုင်းမှာ ဂဏန်းတစ်လုံး ဖယ်ပါတယ် (`n //= 10`)၊ ကိန်း `n` မှာ ဂဏန်း log₁₀(n) လောက် ရှိပါတယ်။ (ဂဏန်းအရေအတွက် `d` နဲ့ ပြောရင် O(d) ပါ။)
3. **O(m)** — ရှာတာ m ခါ၊ set ထဲမှာ တစ်ခါကို ပျမ်းမျှ O(1)။ Set `b` ကို list ကနေ ဆောက်ရရင် O(k) ထပ်ပေါင်းလို့ O(m + k) ဖြစ်ပါတယ်။
:::

:::: details အဖြေ ၄
::: code-group
```python [Python]
def count_common_slow(a, b):          # O(n²): `in` on a list is O(n)
    return sum(1 for x in a if x in b)

def count_common(a, b):               # O(n): set lookups are O(1)
    b_set = set(b)
    return sum(1 for x in a if x in b_set)

assert count_common([1, 2, 3, 4], [3, 4, 5]) == count_common_slow([1, 2, 3, 4], [3, 4, 5]) == 2
```

```go [Go]
func countCommon(a, b []int) int {
    set := make(map[int]bool, len(b))
    for _, x := range b {
        set[x] = true
    }
    count := 0
    for _, x := range a {
        if set[x] {
            count++
        }
    }
    return count
}
```
:::
::::
