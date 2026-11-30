# Comprehension နဲ့ Generator များ

## List comprehension

Comprehension က list အသစ်တစ်ခုကို ဖတ်ရလွယ်တဲ့ စာကြောင်းတစ်ကြောင်းတည်းနဲ့ ဆောက်ပေးပါတယ်။

```python
# loop version
squares = []
for n in range(10):
    squares.append(n * n)

# comprehension version
squares = [n * n for n in range(10)]
```

ပုံစံက: `[expression for item in iterable if condition]`

```python
evens = [n for n in range(20) if n % 2 == 0]
names = ["aung", "su", "kyaw"]
upper = [name.title() for name in names]       # ['Aung', 'Su', 'Kyaw']
lengths = [len(name) for name in names]        # [4, 2, 4]
```

`if/else` နဲ့ဆိုရင် (သတိ: `for` ရဲ့ **ရှေ့** မှာ ရေးရပါတယ်):

```python
labels = ["even" if n % 2 == 0 else "odd" for n in range(5)]
```

Loop ထပ် (nested loop) — 2D list ကို ပြားအောင် လုပ်ခြင်း:

```python
matrix = [[1, 2], [3, 4], [5, 6]]
flat = [x for row in matrix for x in row]   # [1, 2, 3, 4, 5, 6]
```

## Dict နဲ့ set comprehension

```python
names = ["aung", "su", "kyaw"]
name_lengths = {name: len(name) for name in names}   # {'aung': 4, 'su': 2, 'kyaw': 4}

prices = {"apple": 500, "mango": 1200, "lime": 100}
expensive = {k: v for k, v in prices.items() if v > 300}

unique_lengths = {len(name) for name in names}       # {2, 4}
```

::: tip ဖတ်ရလွယ်တာက အရင်
Comprehension တစ်ခုမှာ `if` တစ်ခုထက်ပို ဒါမှမဟုတ် `for` နှစ်ခုထက်ပို လိုလာရင် ရိုးရိုး loop က များသောအားဖြင့် ပိုရှင်းပါတယ်။
:::

## Generator များ

List က value **အားလုံး** ကို memory ထဲ သိမ်းထားပါတယ်။ **Generator** ကတော့ value တွေကို တောင်းမှ **တစ်ခုချင်း** ထုတ်ပေးပါတယ်။ ဒါကြောင့် အရမ်းကြီးတဲ့ ဒါမှမဟုတ် အဆုံးမရှိတဲ့ sequence တွေအတွက် memory သက်သာပါတယ်။

### Generator expression

`[]` အစား `()` ကို သုံးပါ:

```python
total = sum(n * n for n in range(10_000_000))   # never builds a huge list
```

### `yield` ပါတဲ့ generator function

```python
def countdown(n):
    while n > 0:
        yield n          # pause here and hand back n
        n -= 1

for x in countdown(3):
    print(x)             # 3 2 1
```

`yield` တစ်ခါတိုင်း function က ခဏရပ်ပါတယ်။ နောက် loop တစ်ပတ်မှာ ရပ်ခဲ့တဲ့နေရာကနေ ပြန်ဆက်ပါတယ်။

```python
gen = countdown(2)
print(next(gen))   # 2
print(next(gen))   # 1
# next(gen)        # StopIteration — the generator is finished
```

### အဆုံးမရှိတဲ့ generator

```python
def fibonacci():
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b

from itertools import islice
print(list(islice(fibonacci(), 10)))   # [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
```

### အရမ်းကြီးတဲ့ file တွေ ဖတ်ခြင်း

<!-- check: skip -->
```python
def error_lines(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            if "ERROR" in line:
                yield line.strip()

for line in error_lines("server.log"):
    print(line)
```

တစ်ကြိမ်မှာ စာကြောင်းတစ်ကြောင်းပဲ memory ထဲ ရှိတာမို့ 10 GB log file မှာတောင် အလုပ်လုပ်ပါတယ်။

## List နဲ့ generator နှိုင်းယှဉ်ချက်

| | List `[...]` | Generator `(...)` / `yield` |
|---|---|---|
| Memory | အားလုံးကို သိမ်းထားတယ် | တစ်ကြိမ် item တစ်ခု |
| ပြန်သုံးခြင်း | အကြိမ်ကြိမ် loop ပတ်လို့ရ | **တစ်ကြိမ်** ပဲ ရ |
| Indexing `x[3]` | ✅ | ❌ |
| အသင့်တော်ဆုံး | ပြန်သုံးမယ့် data အသေး | အကြီး / stream / အဆုံးမရှိ data |

## လေ့ကျင့်ခန်းများ

1. Comprehension ကိုသုံးပြီး စာကြောင်းတစ်ကြောင်းထဲက စာလုံး ၄ လုံးထက် ရှည်တဲ့ စကားလုံးတွေကို စာလုံးအသေးနဲ့ ယူပါ။
2. 1–10 ကိန်းတစ်ခုချင်းစီကို `"prime"` ဒါမှမဟုတ် `"not prime"` နဲ့ တွဲပေးတဲ့ dict တစ်ခု ဆောက်ပါ။
3. Item `size` ခုစီပါတဲ့ list တွေကို yield လုပ်ပေးတဲ့ generator `chunks(items, size)` ကို ရေးပါ: `chunks([1,2,3,4,5], 2)` → `[1,2]`, `[3,4]`, `[5]`။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```python
sentence = "Python Makes Programming Really Enjoyable"
long_words = [w.lower() for w in sentence.split() if len(w) > 4]
print(long_words)   # ['python', 'makes', 'programming', 'really', 'enjoyable']
```
:::

::: details အဖြေ ၂
```python
def is_prime(n):
    return n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))

labels = {n: "prime" if is_prime(n) else "not prime" for n in range(1, 11)}
print(labels)
```
:::

::: details အဖြေ ၃
```python
def chunks(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]

print(list(chunks([1, 2, 3, 4, 5], 2)))   # [[1, 2], [3, 4], [5]]
```
:::
