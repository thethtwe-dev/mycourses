# List နဲ့ Tuple များ

## List များ

List ဆိုတာ **အစဉ်လိုက်** ရှိပြီး **ပြင်လို့ရတဲ့** collection ပါ။ ဘယ် type ကိုမဆို ထည့်ထားလို့ ရပါတယ်။

```python
numbers = [10, 20, 30]
mixed = [1, "two", 3.0, True]
empty = []
```

Indexing နဲ့ slicing က string နဲ့ အတူတူပါပဲ:

```python
fruits = ["apple", "banana", "mango", "orange"]
print(fruits[0])     # apple
print(fruits[-1])    # orange
print(fruits[1:3])   # ['banana', 'mango']
print(len(fruits))   # 4
```

### List ကို ပြင်ခြင်း

```python
fruits = ["apple", "banana"]

fruits.append("mango")        # add to the end   → ['apple', 'banana', 'mango']
fruits.insert(0, "kiwi")      # add at index 0   → ['kiwi', 'apple', 'banana', 'mango']
fruits[1] = "grape"           # replace          → ['kiwi', 'grape', 'banana', 'mango']
fruits.remove("banana")       # remove by value  → ['kiwi', 'grape', 'mango']
last = fruits.pop()           # remove last, returns 'mango'
fruits.extend(["lime", "fig"])  # add many
```

### ရှာခြင်းနဲ့ စီခြင်း

```python
nums = [5, 2, 9, 1]
print(9 in nums)          # True
print(nums.index(9))      # 2
print(min(nums), max(nums), sum(nums))  # 1 9 17

nums.sort()               # sorts in place → [1, 2, 5, 9]
nums.sort(reverse=True)   # → [9, 5, 2, 1]

original = [3, 1, 2]
ordered = sorted(original)   # returns a NEW list, original unchanged
```

### Copy ကူးခြင်း — အမှားများတတ်တဲ့ ထောင်ချောက်

```python
a = [1, 2, 3]
b = a          # b points to the SAME list
b.append(4)
print(a)       # [1, 2, 3, 4]  😮

c = a.copy()   # a real copy (or a[:] or list(a))
c.append(5)
print(a)       # [1, 2, 3, 4]  ✅ unchanged
```

::: info ဘာကြောင့် ဒီလိုဖြစ်တာလဲ?
Python မှာ variable တွေက **object ကို ညွှန်ပြထားတဲ့ နာမည်** တွေပါ။ `b = a` က list အသစ် မဆောက်ပါဘူး၊ list တစ်ခုတည်းကို နာမည် နောက်တစ်ခု ပေးလိုက်တာပါ။
:::

### List ထဲမှာ list

```python
grid = [
    [1, 2, 3],
    [4, 5, 6],
]
print(grid[1][2])   # 6
```

## Tuple များ

Tuple က list နဲ့ ဆင်ပေမဲ့ **ပြင်လို့ မရပါဘူး** (immutable)။ ကွင်း `()` ကို သုံးပါတယ်။

```python
point = (3, 4)
rgb = (255, 128, 0)
single = (5,)        # a one-item tuple needs a comma

print(point[0])      # 3
# point[0] = 10      # ❌ TypeError
```

အတူတူ တွဲနေပြီး မပြောင်းလဲသင့်တဲ့ data တွေအတွက် tuple ကို သုံးပါ: coordinate၊ RGB အရောင်၊ database row စတာတွေပါ။

### Unpacking (ခွဲထုတ်ခြင်း)

```python
x, y = point
print(x, y)          # 3 4

a, b = 1, 2
a, b = b, a          # swap values in one line
print(a, b)          # 2 1

first, *rest = [1, 2, 3, 4]
print(first, rest)   # 1 [2, 3, 4]
```

## List နဲ့ tuple နှိုင်းယှဉ်ချက်

| | List | Tuple |
|---|---|---|
| ရေးပုံ | `[1, 2]` | `(1, 2)` |
| ပြင်လို့ရလား | ✅ ရ | ❌ မရ |
| သုံးသင့်တာ | တိုးလိုက်လျော့လိုက် ဖြစ်တဲ့ collection | ပုံသေ value အုပ်စု |
| dict key လုပ်လို့ရလား | ❌ | ✅ |

## လေ့ကျင့်ခန်းများ

1. User ဆီက ကိန်း ၅ လုံး တောင်းပြီး list ထဲ သိမ်းပါ။ ပြီးရင် အကြီးဆုံး၊ အငယ်ဆုံးနဲ့ ပျမ်းမျှကို print ထုတ်ပါ။
2. `[3, 1, 3, 2, 1]` ထဲက ထပ်နေတာတွေကို မူလအစဉ်အတိုင်း ထိန်းပြီး ဖယ်ပါ။
3. Function မသုံးဘဲ list ကို `k` နေရာ လှည့်ပေးတဲ့ program ရေးပါ: `[1,2,3,4,5]`, `k=2` → `[4,5,1,2,3]`။ (အရိပ်အမြွက်: slicing။)

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```python
numbers = []
for i in range(5):
    numbers.append(float(input(f"Number {i + 1}: ")))

print("Largest:", max(numbers))
print("Smallest:", min(numbers))
print("Average:", sum(numbers) / len(numbers))
```
:::

::: details အဖြေ ၂
```python
items = [3, 1, 3, 2, 1]
unique = []
for x in items:
    if x not in unique:
        unique.append(x)
print(unique)   # [3, 1, 2]
```

`set(items)` ကလည်း ထပ်နေတာတွေကို ဖယ်ပေးပါတယ်၊ ဒါပေမဲ့ အစဉ်ကို မထိန်းပါဘူး။ အစဉ်ကို ထိန်းပေးတဲ့ လှလှပပ နည်းလမ်းတစ်ခုက `list(dict.fromkeys(items))` ပါ။
:::

::: details အဖြေ ၃
```python
nums = [1, 2, 3, 4, 5]
k = 2
k = k % len(nums)            # handles k bigger than the list
rotated = nums[-k:] + nums[:-k]
print(rotated)               # [4, 5, 1, 2, 3]
```
:::
