# Hash Table များ

**Hash table** က key → value အတွဲတွေကို ထည့်ခြင်း၊ ဖျက်ခြင်းနဲ့ ရှာခြင်း **ပျမ်းမျှ O(1)** နဲ့ သိမ်းပါတယ်။ Python ရဲ့ `dict` နဲ့ `set`၊ Go ရဲ့ `map` တွေက hash table တွေပါ။ နှေးတဲ့ code ကို မြန်အောင် လုပ်ဖို့ အအသုံးဝင်ဆုံး data structure ပါ။

## ဘယ်လို အလုပ်လုပ်လဲ

1. **Hash function** က key ကို ကိန်းတစ်ခုအဖြစ် ပြောင်းပါတယ်။
2. အဲဒီ ကိန်း (table အရွယ်အစားနဲ့ mod) က **bucket** တစ်ခုကို ရွေးပါတယ်။
3. Value ကို အဲဒီ bucket ထဲမှာ သိမ်းပါတယ်။

```
hash("apple") % 8 = 3        buckets
hash("mango") % 8 = 6        0: 
hash("kiwi")  % 8 = 3        1:
                             2:
                             3: ("apple", 500) → ("kiwi", 300)   ← collision: same bucket
                             4:
                             5:
                             6: ("mango", 1200)
                             7:
```

Key နှစ်ခုက bucket တစ်ခုတည်းထဲ ကျတာကို **collision** လို့ ခေါ်ပါတယ်။ Hash function ကောင်းတစ်ခုက key တွေကို ညီညီညာညာ ဖြန့်ပေးတာမို့ bucket တွေ တိုနေပြီး ရှာတာ O(1) ဖြစ်နေပါတယ်။ Table ပြည့်လွန်းလာရင် **အရွယ်အစား ပြောင်း** (နှစ်ဆ) ပြီး အားလုံးကို ပြန်ထည့်ပါတယ် — ကုန်ကျစရိတ်များပေမဲ့ ရှားတာမို့ ပျမ်းမျှက O(1) ဖြစ်နေဆဲပါ။

### သုညကနေ ဆောက်တဲ့ hash map သေးသေးလေး

::: code-group
```python [Python]
class HashMap:
    def __init__(self, capacity=8):
        self.buckets = [[] for _ in range(capacity)]
        self.size = 0

    def _bucket(self, key):
        return self.buckets[hash(key) % len(self.buckets)]

    def put(self, key, value):
        bucket = self._bucket(key)
        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket[i] = (key, value)     # update
                return
        bucket.append((key, value))
        self.size += 1
        if self.size > len(self.buckets) * 0.75:
            self._resize()

    def get(self, key, default=None):
        for k, v in self._bucket(key):
            if k == key:
                return v
        return default

    def _resize(self):
        old = [pair for b in self.buckets for pair in b]
        self.buckets = [[] for _ in range(len(self.buckets) * 2)]
        self.size = 0
        for k, v in old:
            self.put(k, v)
```

```go [Go]
type entry struct {
    key   string
    value int
}

type HashMap struct {
    buckets [][]entry
    size    int
}

func NewHashMap() *HashMap { return &HashMap{buckets: make([][]entry, 8)} }

func hashString(s string) uint {
    var h uint
    for _, c := range s {
        h = h*31 + uint(c)
    }
    return h
}

func (m *HashMap) index(key string) int {
    return int(hashString(key) % uint(len(m.buckets)))
}

func (m *HashMap) Put(key string, value int) {
    i := m.index(key)
    for j, e := range m.buckets[i] {
        if e.key == key {
            m.buckets[i][j].value = value
            return
        }
    }
    m.buckets[i] = append(m.buckets[i], entry{key, value})
    m.size++
    if float64(m.size) > float64(len(m.buckets))*0.75 {
        m.resize()
    }
}

func (m *HashMap) Get(key string) (int, bool) {
    for _, e := range m.buckets[m.index(key)] {
        if e.key == key {
            return e.value, true
        }
    }
    return 0, false
}

func (m *HashMap) resize() {
    old := m.buckets
    m.buckets = make([][]entry, len(old)*2)
    m.size = 0
    for _, b := range old {
        for _, e := range b {
            m.Put(e.key, e.value)
        }
    }
}
```
:::

တကယ့် code မှာတော့ built-in `dict` / `map` ကိုပဲ အမြဲ သုံးပါ — အများကြီး ပိုပြီး optimize လုပ်ထားပါတယ်။ တစ်ခါ ကိုယ်တိုင် ဆောက်ကြည့်တာက ဘာကြောင့် မြန်လဲ နားလည်ဖို့ ကူညီပါတယ်။

---

## ဂန္ထဝင် ပြဿနာများ

### Two Sum

ပေါင်းလဒ် `target` ရတဲ့ index နှစ်ခုကို ရှာပါ။ ကိန်းတစ်ခုချင်းစီအတွက် လိုအပ်တဲ့ "အဖော်" က `target - num` ပါ။ မြင်ခဲ့ပြီးသားတွေကို hash map ထဲ သိမ်းပါ။

::: code-group
```python [Python]
def two_sum(nums, target):
    seen = {}                       # value → index
    for i, num in enumerate(nums):
        need = target - num
        if need in seen:
            return seen[need], i
        seen[num] = i
    return None

print(two_sum([2, 7, 11, 15], 9))   # (0, 1)
```

```go [Go]
func twoSum(nums []int, target int) (int, int, bool) {
    seen := map[int]int{} // value → index
    for i, num := range nums {
        if j, ok := seen[target-num]; ok {
            return j, i, true
        }
        seen[num] = i
    }
    return 0, 0, false
}
```
:::

O(n²) အစား O(n)။

### Valid anagram

String နှစ်ခုမှာ စာလုံးအရေအတွက်တွေ တူရင် anagram ပါ (`"listen"` / `"silent"`)။

::: code-group
```python [Python]
from collections import Counter

def is_anagram(a, b):
    return Counter(a) == Counter(b)
```

```go [Go]
func isAnagram(a, b string) bool {
    if len(a) != len(b) {
        return false
    }
    count := map[rune]int{}
    for _, c := range a {
        count[c]++
    }
    for _, c := range b {
        count[c]--
        if count[c] < 0 {
            return false
        }
    }
    return true
}
```
:::

### Anagram တွေကို အုပ်စုဖွဲ့ခြင်း

Anagram ဖြစ်တဲ့ စကားလုံးတွေမှာ **စီထားတဲ့ စာလုံးတွေ** တူပါတယ် — အဲဒါကို key အဖြစ် သုံးပါ။

::: code-group
```python [Python]
from collections import defaultdict

def group_anagrams(words):
    groups = defaultdict(list)
    for w in words:
        groups["".join(sorted(w))].append(w)
    return list(groups.values())

print(group_anagrams(["eat", "tea", "tan", "ate", "nat", "bat"]))
# [['eat', 'tea', 'ate'], ['tan', 'nat'], ['bat']]
```

```go [Go]
func groupAnagrams(words []string) [][]string {
    groups := map[string][]string{}
    for _, w := range words {
        r := []rune(w)
        slices.Sort(r)
        key := string(r)
        groups[key] = append(groups[key], w)
    }
    result := make([][]string, 0, len(groups))
    for _, g := range groups {
        result = append(result, g)
    }
    return result
}
```
:::

### အရှည်ဆုံး ဆက်တိုက် sequence

အားလုံးကို set ထဲ ထည့်ပါ။ Sequence တစ်ခုရဲ့ **အစ** ဖြစ်တဲ့ ကိန်းတွေ (`n - 1` က set ထဲမှာ မရှိ) ကနေပဲ ရေတွက်ပါ။ ကိန်းတိုင်းကို အများဆုံး နှစ်ခါပဲ ရောက်တာမို့ → O(n)။

::: code-group
```python [Python]
def longest_consecutive(nums):
    s = set(nums)
    best = 0
    for n in s:
        if n - 1 not in s:              # start of a run
            length = 1
            while n + length in s:
                length += 1
            best = max(best, length)
    return best

print(longest_consecutive([100, 4, 200, 1, 3, 2]))   # 4 (1,2,3,4)
```

```go [Go]
func longestConsecutive(nums []int) int {
    set := map[int]bool{}
    for _, n := range nums {
        set[n] = true
    }
    best := 0
    for n := range set {
        if !set[n-1] {
            length := 1
            for set[n+length] {
                length++
            }
            best = max(best, length)
        }
    }
    return best
}
```
:::

## Hash table ကို ဘယ်အချိန် သုံးမလဲ

- "ဒါကို အရင်က မြင်ဖူးလား?" → **set**
- "X က ဘယ်နှခါ ပေါ်လဲ?" → **counter map**
- "အတွဲ/အဖော် ရှာ" → **value → index map**
- "Property တူတာတွေကို အုပ်စုဖွဲ့" → **key → list map**

::: warning Key တွေက hashable / comparable ဖြစ်ရမယ်
Python: key တွေက immutable ဖြစ်ရမယ် (`str`, `int`, `tuple` — `list` မဟုတ်)။ Go: key တွေကို `==` နဲ့ နှိုင်းယှဉ်လို့ ရရမယ် (slice ဒါမှမဟုတ် map မဟုတ်)။
:::

## လေ့ကျင့်ခန်းများ

1. **ပထမဆုံး unique character:** string ထဲမှာ ထပ်မနေတဲ့ ပထမဆုံး character ရဲ့ index ကို ပြန်ပေးပါ။
2. **k အတွင်း ထပ်နေတာ ရှိလား:** `nums[i] == nums[j]` နဲ့ `|i - j| ≤ k` ဖြစ်တဲ့ `i ≠ j` ရှိလား?
3. **ပေါင်းလဒ် k ရတဲ့ subarray:** ပေါင်းလဒ် `k` ရတဲ့ ဆက်တိုက် subarray တွေကို ရေတွက်ပါ။ (အရိပ်အမြွက်: prefix sum + prefix sum တစ်ခုချင်း ဘယ်နှခါ ပေါ်ခဲ့လဲ မှတ်ထားတဲ့ map။)
4. **Isomorphic string များ:** `s` ရဲ့ စာလုံးတွေကို အစားထိုးပြီး `t` ရနိုင်လား? (`"egg"`, `"add"` → true)

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

:::: details အဖြေ ၁ — ပထမဆုံး unique character
::: code-group
```python [Python]
from collections import Counter

def first_unique(s):
    counts = Counter(s)
    for i, ch in enumerate(s):
        if counts[ch] == 1:
            return i
    return -1

assert first_unique("leetcode") == 0
assert first_unique("loveleetcode") == 2
assert first_unique("aabb") == -1
```

```go [Go]
func firstUnique(s string) int {
    counts := map[rune]int{}
    for _, ch := range s {
        counts[ch]++
    }
    for i, ch := range s {
        if counts[ch] == 1 {
            return i
        }
    }
    return -1
}
```
:::
::::

:::: details အဖြေ ၂ — k အတွင်း ထပ်နေတာ ရှိလား
::: code-group
```python [Python]
def contains_nearby_duplicate(nums, k):
    last = {}                            # value → last index seen
    for i, n in enumerate(nums):
        if n in last and i - last[n] <= k:
            return True
        last[n] = i
    return False

assert contains_nearby_duplicate([1, 2, 3, 1], 3)
assert not contains_nearby_duplicate([1, 2, 3, 1, 2, 3], 2)
```

```go [Go]
func containsNearbyDuplicate(nums []int, k int) bool {
    last := map[int]int{}
    for i, n := range nums {
        if j, ok := last[n]; ok && i-j <= k {
            return true
        }
        last[n] = i
    }
    return false
}
```
:::
::::

:::: details အဖြေ ၃ — ပေါင်းလဒ် k ရတဲ့ subarray
::: code-group
```python [Python]
from collections import defaultdict

def subarray_sum(nums, k):
    seen = defaultdict(int)
    seen[0] = 1                          # the empty prefix
    prefix = count = 0
    for n in nums:
        prefix += n
        count += seen[prefix - k]        # earlier prefixes that make a sum of k
        seen[prefix] += 1
    return count

assert subarray_sum([1, 1, 1], 2) == 2
assert subarray_sum([1, 2, 3], 3) == 2   # [1,2] and [3]
assert subarray_sum([1, -1, 0], 0) == 3
```

```go [Go]
func subarraySum(nums []int, k int) int {
    seen := map[int]int{0: 1}
    prefix, count := 0, 0
    for _, n := range nums {
        prefix += n
        count += seen[prefix-k]
        seen[prefix]++
    }
    return count
}
```
:::
`prefix[j] - prefix[i] == k` ဆိုရင် သူတို့ကြားက subarray ရဲ့ ပေါင်းလဒ်က `k` ပါ။ O(n) ပါ — sliding window နဲ့ မတူဘဲ အနုတ်ကိန်းတွေနဲ့လည်း အလုပ်လုပ်ပါတယ်။
::::

:::: details အဖြေ ၄ — Isomorphic string များ
::: code-group
```python [Python]
def is_isomorphic(s, t):
    if len(s) != len(t):
        return False
    s_to_t, t_to_s = {}, {}
    for a, b in zip(s, t):
        if s_to_t.setdefault(a, b) != b or t_to_s.setdefault(b, a) != a:
            return False
    return True

assert is_isomorphic("egg", "add")
assert not is_isomorphic("foo", "bar")
assert not is_isomorphic("badc", "baba")   # needs the reverse map too
```

```go [Go]
func isIsomorphic(s, t string) bool {
    if len(s) != len(t) {
        return false
    }
    st, ts := map[byte]byte{}, map[byte]byte{}
    for i := 0; i < len(s); i++ {
        a, b := s[i], t[i]
        if x, ok := st[a]; ok && x != b {
            return false
        }
        if y, ok := ts[b]; ok && y != a {
            return false
        }
        st[a], ts[b] = b, a
    }
    return true
}
```
:::
::::
