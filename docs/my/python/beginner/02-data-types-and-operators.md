# Data Type နဲ့ Operator များ

## အဓိက data type များ

| Type | ဥပမာ | ရှင်းလင်းချက် |
|---|---|---|
| `int` | `42`, `-7` | ကိန်းပြည့် (အရွယ်အစား ကန့်သတ်ချက်မရှိ) |
| `float` | `3.14`, `-0.5` | ဒဿမကိန်း |
| `str` | `"hello"` | စာသား |
| `bool` | `True`, `False` | ဟုတ် / မဟုတ် value |
| `None` | `None` | "value မရှိ" |

```python
print(type(42))       # <class 'int'>
print(type(3.14))     # <class 'float'>
print(type("hi"))     # <class 'str'>
print(type(True))     # <class 'bool'>
print(type(None))     # <class 'NoneType'>
```

## သင်္ချာ operator များ

```python
a, b = 17, 5

print(a + b)    # 22   addition
print(a - b)    # 12   subtraction
print(a * b)    # 85   multiplication
print(a / b)    # 3.4  division (always returns float)
print(a // b)   # 3    floor division
print(a % b)    # 2    remainder (modulo)
print(a ** 2)   # 289  power
```

::: tip `%` က ဘယ်မှာ အသုံးဝင်လဲ?
`n % 2 == 0` က ကိန်းတစ်ခု စုံကိန်း ဟုတ်မဟုတ် စစ်ပါတယ်။ `n % 10` က နောက်ဆုံး ဂဏန်းကို ပေးပါတယ်။
:::

## Assignment အတိုကောက်များ

```python
score = 10
score += 5    # same as score = score + 5  → 15
score *= 2    # → 30
score -= 1    # → 29
```

## နှိုင်းယှဉ်တဲ့ operator များ

နှိုင်းယှဉ်ချက်တွေက `bool` ကို ပြန်ပေးပါတယ်။

```python
x = 10
print(x == 10)   # True   equal
print(x != 3)    # True   not equal
print(x > 5)     # True
print(x <= 9)    # False
print(1 < x < 20)  # True  — Python allows chained comparisons
```

## Logical operator များ

```python
age = 20
has_ticket = True

print(age >= 18 and has_ticket)   # True — both must be True
print(age < 13 or has_ticket)     # True — at least one True
print(not has_ticket)             # False
```

## Type ပြောင်းခြင်း

```python
int("42")       # 42
float("3.5")    # 3.5
str(100)        # "100"
int(3.99)       # 3   (cuts off the decimal, does not round)
round(3.99)     # 4
bool(0)         # False — 0, "", [], None are "falsy"
bool("hi")      # True
```

အဖြစ်များတဲ့ ကိစ္စတစ်ခု: `input()` က string ကို ပြန်ပေးတာမို့ တွက်ချက်မှု မလုပ်ခင် ပြောင်းပေးရပါတယ်။

```python
age = int(input("Your age: "))
print(f"Next year you will be {age + 1}")
```

::: warning သတိပြုရန်
`int("hello")` က `ValueError` ဖြစ်ပါတယ်။ Error တွေကို ဘယ်လိုကိုင်တွယ်ရမလဲဆိုတာ Intermediate အဆင့်မှာ သင်ရပါမယ်။
:::

## Floating-point ရဲ့ ထူးဆန်းချက်

```python
print(0.1 + 0.2)   # 0.30000000000000004
```

ကွန်ပျူတာက ဒဿမကိန်းတွေကို binary နဲ့ သိမ်းတာမို့ တချို့ value တွေက အတိအကျ မဖြစ်ပါဘူး။ ငွေကြေးအတွက်ဆိုရင် `decimal` module ကို သုံးပါ၊ ဒါမှမဟုတ် ပမာဏကို ပြားလိုမျိုး အသေးဆုံးယူနစ်နဲ့ `int` အနေနဲ့ သိမ်းပါ။

## လေ့ကျင့်ခန်းများ

1. User ဆီကနေ ကိန်းနှစ်ခု တောင်းပြီး ပေါင်းလဒ်၊ နုတ်လဒ်၊ မြှောက်လဒ်နဲ့ စားလဒ်ကို print ထုတ်ပါ။
2. စက္ကန့်အရေအတွက် တစ်ခု တောင်းပြီး `//` နဲ့ `%` ကိုသုံးကာ `H hours M minutes S seconds` ပုံစံနဲ့ ပြပါ။
3. Celsius အပူချိန်ကို တောင်းပြီး Fahrenheit ပြောင်းပါ: `F = C * 9 / 5 + 32`။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```python
a = float(input("First number: "))
b = float(input("Second number: "))

print("Sum:", a + b)
print("Difference:", a - b)
print("Product:", a * b)
if b != 0:
    print("Quotient:", a / b)
else:
    print("Quotient: cannot divide by zero")
```
:::

::: details အဖြေ ၂
```python
total = int(input("Seconds: "))
hours = total // 3600
minutes = (total % 3600) // 60
seconds = total % 60
print(f"{hours} hours {minutes} minutes {seconds} seconds")
# 3725 → 1 hours 2 minutes 5 seconds
```
:::

::: details အဖြေ ၃
```python
c = float(input("Temperature in °C: "))
f = c * 9 / 5 + 32
print(f"{c}°C = {f:.1f}°F")
```
:::
