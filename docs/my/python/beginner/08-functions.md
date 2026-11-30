# Function များ

Function ဆိုတာ နာမည်ပေးထားပြီး ပြန်သုံးလို့ရတဲ့ code block တစ်ခုပါ။ Function တွေက program ကို ပိုတိုစေ၊ ပိုရှင်းစေပြီး test လုပ်ရ ပိုလွယ်စေပါတယ်။

## ကြေညာခြင်းနဲ့ ခေါ်ခြင်း

```python
def greet(name):
    print(f"Hello, {name}!")

greet("Aung")   # Hello, Aung!
greet("Su")     # Hello, Su!
```

## Value ပြန်ပေးခြင်း

`return` က value ကို ခေါ်တဲ့သူဆီ ပြန်ပို့ပေးပါတယ်။ `return` မပါတဲ့ function က `None` ကို ပြန်ပေးပါတယ်။

```python
def area(width, height):
    return width * height

result = area(4, 5)
print(result)   # 20
```

Function တစ်ခုက value အများကြီးကို tuple အနေနဲ့ ပြန်ပေးနိုင်ပါတယ်:

```python
def min_max(numbers):
    return min(numbers), max(numbers)

low, high = min_max([4, 9, 1])
print(low, high)   # 1 9
```

## Default နဲ့ keyword argument များ

```python
def power(base, exponent=2):
    return base ** exponent

print(power(3))               # 9   — uses the default
print(power(2, 5))            # 32
print(power(exponent=3, base=2))  # 8 — keyword arguments, any order
```

::: danger Mutable default ကို မသုံးပါနဲ့
```python
def add_item(item, items=[]):   # ❌ the same list is reused on every call!
    items.append(item)
    return items
```
အဲဒီအစား `None` ကို သုံးပါ:
```python
def add_item(item, items=None):
    if items is None:
        items = []
    items.append(item)
    return items
```
:::

## *args နဲ့ **kwargs

`*args` က ပိုလာတဲ့ positional argument တွေကို tuple တစ်ခုထဲ စုပေးပါတယ်။ `**kwargs` က ပိုလာတဲ့ keyword argument တွေကို dict တစ်ခုထဲ စုပေးပါတယ်။

```python
def total(*numbers):
    return sum(numbers)

print(total(1, 2, 3, 4))   # 10

def profile(name, **details):
    print(name)
    for key, value in details.items():
        print(f"  {key}: {value}")

profile("Hla", city="Yangon", job="Developer")
```

ခေါ်တဲ့အခါမှာလည်း **unpack** လုပ်လို့ ရပါတယ်:

```python
nums = [1, 2, 3]
print(total(*nums))          # 6

info = {"city": "Mandalay"}
profile("Kyaw", **info)
```

## Scope

Function ထဲမှာ ဆောက်တဲ့ variable တွေက အဲဒီ function ထဲမှာပဲ ရှိပါတယ်။

```python
def demo():
    message = "inside"
    print(message)

demo()
# print(message)   # ❌ NameError — not visible outside
```

Global variable တွေကို ပြင်မယ့်အစား value တွေကို argument အနေနဲ့ ထည့်ပေးပြီး ရလဒ်ကို return ပြန်ယူတာက ပိုကောင်းပါတယ်။

## Docstring များ

Function က ဘာလုပ်လဲဆိုတာ docstring နဲ့ ရှင်းပြပါ — editor တွေက အဲဒါကို help အနေနဲ့ ပြပေးပါတယ်။

```python
def celsius_to_fahrenheit(c):
    """Convert a temperature from Celsius to Fahrenheit."""
    return c * 9 / 5 + 32

help(celsius_to_fahrenheit)
```

## Function က function ကို ခေါ်ခြင်း

ပြဿနာကြီးတွေကို function သေးသေးလေးတွေအဖြစ် ခွဲပါ:

```python
def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True

def primes_up_to(limit):
    return [n for n in range(limit + 1) if is_prime(n)]

print(primes_up_to(30))   # [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
```

::: tip မှတ်ချက်
`[n for n in ... if ...]` ကို **list comprehension** လို့ ခေါ်ပါတယ် — Intermediate အဆင့်မှာ သေချာ သင်ရပါမယ်။
:::

## လေ့ကျင့်ခန်းများ

1. Space နဲ့ စာလုံးအကြီးအသေးကို ထည့်မတွက်တဲ့ `is_palindrome(text)` ကို ရေးပါ (`"Never odd or even"` → `True`)။
2. Loop သုံးပြီး `factorial(n)` ကို ရေးပါ။
3. အရေအတွက်၊ ပေါင်းလဒ်နဲ့ ပျမ်းမျှကို ပြန်ပေးတဲ့ `stats(*numbers)` ကို ရေးပါ။
4. **Mini project:** `get_scores()`, `average(scores)` နဲ့ `letter_grade(avg)` function တွေပါတဲ့ အမှတ်တွက် program တစ်ခု ရေးပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```python
def is_palindrome(text):
    cleaned = text.replace(" ", "").lower()
    return cleaned == cleaned[::-1]

print(is_palindrome("Never odd or even"))   # True
print(is_palindrome("Hello"))               # False
```
:::

::: details အဖြေ ၂
```python
def factorial(n):
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result

print(factorial(5))   # 120
print(factorial(0))   # 1
```
:::

::: details အဖြေ ၃
```python
def stats(*numbers):
    count = len(numbers)
    total = sum(numbers)
    average = total / count if count else 0
    return count, total, average

print(stats(4, 8, 15, 16, 23, 42))   # (6, 108, 18.0)
```
:::

::: details အဖြေ ၄
```python
def get_scores():
    scores = []
    while True:
        text = input("Score (or 'done'): ")
        if text == "done" or not text.isdigit():
            break
        scores.append(int(text))
    return scores

def average(scores):
    return sum(scores) / len(scores) if scores else 0

def letter_grade(avg):
    if avg >= 80:
        return "A"
    elif avg >= 65:
        return "B"
    elif avg >= 50:
        return "C"
    return "F"

scores = get_scores()
avg = average(scores)
print(f"Average: {avg:.1f} → grade {letter_grade(avg)}")
```
:::
