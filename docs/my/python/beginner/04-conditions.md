# Condition များ

Condition တွေက program ကို ဆုံးဖြတ်ချက်ချနိုင်အောင် လုပ်ပေးပါတယ်။

## if / elif / else

```python
score = 72

if score >= 80:
    print("Grade A")
elif score >= 60:
    print("Grade B")
elif score >= 40:
    print("Grade C")
else:
    print("Fail")
```

::: warning Indentation က အရေးကြီးပါတယ်
Python က code တွေကို block အဖြစ် အုပ်စုဖွဲ့ဖို့ **indentation** (space ၄ ခု) ကို သုံးပါတယ်။ Indentation မှားနေရင် code က error တက်မယ်၊ ဒါမှမဟုတ် မှားတာကို လုပ်ပါလိမ့်မယ်။
:::

Python က condition တွေကို အပေါ်ကနေ အောက်ကို စစ်သွားပြီး `True` ဖြစ်တဲ့ **ပထမဆုံး** block ကိုပဲ run ပါတယ်။

## Condition တွေ ပေါင်းခြင်း

```python
age = 25
has_id = True

if age >= 18 and has_id:
    print("You may enter")

if not has_id:
    print("Please bring your ID")
```

## Truthy နဲ့ falsy value များ

Condition ထဲမှာ ဒီ value တွေကို `False` လို့ သတ်မှတ်ပါတယ်: `False`, `None`, `0`, `0.0`, `""`, `[]`, `{}`, `set()`။ ကျန်တာ အားလုံးက `True` ပါ။

```python
name = input("Name: ")
if name:                 # same as: if name != ""
    print(f"Hi {name}")
else:
    print("You didn't type a name")
```

## Conditional expression (ternary)

Value နှစ်ခုထဲက တစ်ခုကို ရွေးဖို့ အတိုကောက် ရေးနည်းပါ:

```python
age = 16
status = "adult" if age >= 18 else "minor"
print(status)   # minor
```

## match statement

`match` (Python 3.10+) က value တစ်ခုကို pattern အမျိုးမျိုးနဲ့ တိုက်စစ်ပါတယ်။ ရှည်လျားတဲ့ `elif` တန်းတွေထက် ပိုရှင်းပါတယ်။

```python
command = "stop"

match command:
    case "start":
        print("Starting...")
    case "stop" | "quit":
        print("Stopping...")
    case _:
        print("Unknown command")   # _ matches anything
```

`match` က data တွေကို ခွဲထုတ် (unpack) လို့လည်း ရပါတယ်:

```python
point = (0, 5)

match point:
    case (0, 0):
        print("Origin")
    case (0, y):
        print(f"On the Y axis at {y}")
    case (x, 0):
        print(f"On the X axis at {x}")
    case (x, y):
        print(f"Point at {x}, {y}")
```

## လေ့ကျင့်ခန်းများ

1. ကိန်းတစ်ခု တောင်းပြီး အပေါင်း၊ အနုတ် ဒါမှမဟုတ် သုည ဖြစ်မဖြစ်နဲ့ စုံ/မ ဖြစ်မဖြစ်ကို print ထုတ်ပါ။
2. ခုနှစ်တစ်ခု တောင်းပြီး **leap year** (ရက် ၃၆၆ ရက်ရှိတဲ့နှစ်) ဟုတ်မဟုတ် print ထုတ်ပါ။ (4 နဲ့ စားလို့ပြတ်ရမယ်၊ ဒါပေမဲ့ 100 နဲ့ စားလို့ပြတ်ရင် မဟုတ်ဘူး — 400 နဲ့ပါ စားလို့ပြတ်ရင်တော့ ဟုတ်တယ်။)
3. Calculator သေးသေးလေး တစ်ခု လုပ်ပါ: ကိန်းနှစ်ခုနဲ့ operator (`+ - * /`) ကို တောင်းပြီး `match` နဲ့ ရလဒ်ကို print ထုတ်ပါ။ သုညနဲ့ စားတာကို `if` နဲ့ ကိုင်တွယ်ပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```python
n = int(input("Number: "))

if n > 0:
    print("positive")
elif n < 0:
    print("negative")
else:
    print("zero")

print("even" if n % 2 == 0 else "odd")
```
:::

::: details အဖြေ ၂
```python
year = 2024

if (year % 4 == 0 and year % 100 != 0) or year % 400 == 0:
    print(f"{year} is a leap year")
else:
    print(f"{year} is not a leap year")

# 2024 → leap, 1900 → not leap, 2000 → leap
```
:::

::: details အဖြေ ၃
```python
a = float(input("First number: "))
op = "+"   # try input("Operator (+ - * /): ")
b = float(input("Second number: "))

match op:
    case "+":
        print(a + b)
    case "-":
        print(a - b)
    case "*":
        print(a * b)
    case "/":
        if b == 0:
            print("Cannot divide by zero")
        else:
            print(a / b)
    case _:
        print("Unknown operator")
```
:::
