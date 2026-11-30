# Lambda နဲ့ Functional Tool များ

Python မှာ function တွေက **value** တွေပါ။ Variable ထဲ သိမ်းလို့ရတယ်၊ တခြား function တွေဆီ ပေးလို့ရတယ်၊ return ပြန်လို့လည်း ရပါတယ်။

```python
def shout(text):
    return text.upper() + "!"

say = shout           # no () — we pass the function itself
print(say("hello"))   # HELLO!

def apply(func, value):
    return func(value)

print(apply(len, "python"))   # 6
```

## Lambda function များ

`lambda` ဆိုတာ စာကြောင်းတစ်ကြောင်းတည်းနဲ့ ရေးတဲ့ နာမည်မဲ့ function သေးသေးလေးပါ:

```python
square = lambda x: x * x
print(square(5))   # 25
```

Lambda တွေကို တခြား function တွေဆီ ပေးတဲ့ argument တိုတိုလေးတွေအဖြစ် သုံးတာ အအသုံးဝင်ဆုံးပါ။

## Key နဲ့ စီခြင်း

`sorted()`, `min()` နဲ့ `max()` တို့က ဘာကို နှိုင်းယှဉ်ရမလဲ ဆုံးဖြတ်ပေးတဲ့ `key` function ကို လက်ခံပါတယ်။

```python
students = [
    {"name": "Aung", "score": 85},
    {"name": "Su", "score": 92},
    {"name": "Kyaw", "score": 78},
]

by_score = sorted(students, key=lambda s: s["score"], reverse=True)
best = max(students, key=lambda s: s["score"])
print(best["name"])   # Su

words = ["banana", "Kiwi", "apple"]
print(sorted(words, key=str.lower))   # ['apple', 'banana', 'Kiwi']
print(sorted(words, key=len))         # ['Kiwi', 'apple', 'banana']
```

Field အများကြီးနဲ့ စီချင်ရင် tuple ကို သုံးပါ:

```python
people = [("Su", 25), ("Aung", 30), ("Hla", 25)]
print(sorted(people, key=lambda p: (p[1], p[0])))
# [('Hla', 25), ('Su', 25), ('Aung', 30)]  — by age, then name
```

## map နဲ့ filter

```python
nums = [1, 2, 3, 4, 5]

doubled = list(map(lambda x: x * 2, nums))         # [2, 4, 6, 8, 10]
evens = list(filter(lambda x: x % 2 == 0, nums))   # [2, 4]
```

::: tip အကြံပြုချက်
Python မှာ comprehension တွေက `map`/`filter` ထက် များသောအားဖြင့် ဖတ်ရ ပိုလွယ်ပါတယ်:
```python
doubled = [x * 2 for x in nums]
evens = [x for x in nums if x % 2 == 0]
```
:::

## reduce

`reduce` က item အားလုံးကို value တစ်ခုတည်းအဖြစ် ပေါင်းစပ်ပေးပါတယ်:

```python
from functools import reduce

product = reduce(lambda acc, x: acc * x, [1, 2, 3, 4], 1)   # 24
```

အသုံးများတဲ့ ကိစ္စတွေအတွက် built-in တွေကို ပိုသုံးပါ: `sum()`, `max()`, `min()`, `any()`, `all()`။

```python
nums = [3, 8, 12]
print(any(n > 10 for n in nums))   # True  — at least one
print(all(n > 0 for n in nums))    # True  — every one
```

## Closure များ

Function တစ်ခုထဲမှာ ကြေညာထားတဲ့ function က အပြင်ဘက် variable တွေကို မှတ်ထားနိုင်ပါတယ်:

```python
def make_multiplier(factor):
    def multiply(x):
        return x * factor
    return multiply

double = make_multiplier(2)
triple = make_multiplier(3)
print(double(10), triple(10))   # 20 30
```

ဒီအယူအဆက Advanced အဆင့်မှာ သင်ရမယ့် **decorator** တွေရဲ့ အခြေခံပါ။

## အသုံးဝင်တဲ့ functools helper များ

```python
from functools import partial, lru_cache

# partial — pre-fill some arguments
int_from_binary = partial(int, base=2)
print(int_from_binary("1010"))   # 10

# lru_cache — remember results of expensive calls
@lru_cache(maxsize=None)
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)

print(fib(80))   # instant, thanks to caching
```

## လေ့ကျင့်ခန်းများ

1. Product list (`name`, `price`, `rating` ပါတဲ့ dict များ) ကို rating (မြင့် → နိမ့်) အလိုက်၊ ပြီးရင် price (နိမ့် → မြင့်) အလိုက် စီပါ။
2. `f(g(x))` ကို တွက်ပေးမယ့် function အသစ်ကို ပြန်ပေးတဲ့ `compose(f, g)` ကို ရေးပါ။
3. Function တစ်ခု ပြန်ပေးတဲ့ `make_counter()` ကို ရေးပါ။ အဲဒီ function ကို ခေါ်တိုင်း နောက်ကိန်း (1, 2, 3...) ကို ပြန်ပေးရပါမယ်။ အရိပ်အမြွက်: `nonlocal`။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```python
products = [
    {"name": "Tea", "price": 1500, "rating": 4.5},
    {"name": "Coffee", "price": 3000, "rating": 4.8},
    {"name": "Juice", "price": 2000, "rating": 4.5},
]
ordered = sorted(products, key=lambda p: (-p["rating"], p["price"]))
print([p["name"] for p in ordered])   # ['Coffee', 'Tea', 'Juice']
```
:::

::: details အဖြေ ၂
```python
def compose(f, g):
    return lambda x: f(g(x))

add_one = lambda x: x + 1
double = lambda x: x * 2
print(compose(add_one, double)(5))   # add_one(double(5)) = 11
print(compose(double, add_one)(5))   # double(add_one(5)) = 12
```
:::

::: details အဖြေ ၃
```python
def make_counter():
    count = 0
    def counter():
        nonlocal count      # modify the outer variable instead of creating a new one
        count += 1
        return count
    return counter

c = make_counter()
print(c(), c(), c())   # 1 2 3
```
:::
