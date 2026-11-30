# Loop များ

Loop တွေက code block တစ်ခုကို ထပ်ခါထပ်ခါ run ပေးပါတယ်။

## for loop

`for` loop က sequence တစ်ခုထဲက item တစ်ခုချင်းစီကို လှည့်ပတ်သွားပါတယ်။

```python
for fruit in ["apple", "banana", "mango"]:
    print(fruit)

for char in "abc":
    print(char)
```

## range()

`range()` က ကိန်းတွေ အစဉ်လိုက် ထုတ်ပေးပါတယ်။

```python
for i in range(5):          # 0 1 2 3 4
    print(i)

for i in range(2, 6):       # 2 3 4 5
    print(i)

for i in range(10, 0, -2):  # 10 8 6 4 2
    print(i)
```

## enumerate() — index နဲ့ value တွဲယူခြင်း

```python
colors = ["red", "green", "blue"]
for index, color in enumerate(colors, start=1):
    print(f"{index}. {color}")
```

## zip() — list နှစ်ခုကို တပြိုင်နက် loop ပတ်ခြင်း

```python
names = ["Aung", "Su", "Kyaw"]
scores = [85, 92, 78]
for name, score in zip(names, scores):
    print(f"{name}: {score}")
```

## while loop

`while` loop က condition `True` ဖြစ်နေ **သရွေ့** ထပ်ခါထပ်ခါ run ပါတယ်။

```python
count = 3
while count > 0:
    print(count)
    count -= 1
print("Lift off! 🚀")
```

::: warning အဆုံးမရှိတဲ့ loop
Condition က ဘယ်တော့မှ `False` မဖြစ်ရင် loop က ထာဝရ run နေပါလိမ့်မယ်။ ရပ်ချင်ရင် `Ctrl + C` နှိပ်ပါ။
:::

## break နဲ့ continue

- `break` က loop ထဲကနေ ချက်ချင်း ထွက်ပါတယ်။
- `continue` က ကျန်တာကို ကျော်ပြီး နောက်တစ်ပတ်ကို သွားပါတယ်။

```python
for n in range(1, 11):
    if n % 2 == 0:
        continue        # skip even numbers
    if n > 7:
        break           # stop after 7
    print(n)            # 1 3 5 7
```

အသုံးများတဲ့ pattern တစ်ခု — input မှန်တဲ့အထိ ထပ်ခါထပ်ခါ မေးခြင်း:

```python
while True:
    answer = input("Type 'yes' to continue: ")
    if answer == "yes":
        break
    print("Try again.")
```

## for ... else

`else` block က loop ကို `break` **မပါဘဲ** အဆုံးထိ ပတ်ပြီးမှသာ run ပါတယ်။

```python
numbers = [3, 7, 11]
for n in numbers:
    if n % 2 == 0:
        print("Found an even number")
        break
else:
    print("No even numbers")
```

## Loop ထဲမှာ loop (nested loop)

```python
for row in range(1, 4):
    for col in range(1, 4):
        print(row * col, end="\t")
    print()
```

```
1	2	3
2	4	6
3	6	9
```

## လေ့ကျင့်ခန်းများ

1. 1 ကနေ 100 အထိ ကိန်းအားလုံးရဲ့ ပေါင်းလဒ်ကို print ထုတ်ပါ။
2. **FizzBuzz:** 1 ကနေ 50 အထိ print ထုတ်ပါ။ ဒါပေမဲ့ 3 ရဲ့ ဆတိုးကိန်းဆိုရင် `Fizz`၊ 5 ရဲ့ ဆတိုးကိန်းဆိုရင် `Buzz`၊ နှစ်ခုလုံးရဲ့ ဆတိုးကိန်းဆိုရင် `FizzBuzz` လို့ ထုတ်ပါ။
3. ဂဏန်းခန့်မှန်းတဲ့ game တစ်ခု ရေးပါ: `import random; secret = random.randint(1, 100)` နဲ့ လျှို့ဝှက်ကိန်း ရွေးပြီး user မှန်အောင် ခန့်မှန်းတဲ့အထိ မေးပါ။ တစ်ကြိမ်ချင်း "too high" ဒါမှမဟုတ် "too low" လို့ ပြပါ။
4. အမြင့် `n` ရှိတဲ့ `*` တြိဂံ (right triangle) ကို print ထုတ်ပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```python
total = 0
for n in range(1, 101):
    total += n
print(total)          # 5050

print(sum(range(1, 101)))   # the built-in way
```
:::

::: details အဖြေ ၂
```python
for n in range(1, 51):
    if n % 15 == 0:          # check "both" first!
        print("FizzBuzz")
    elif n % 3 == 0:
        print("Fizz")
    elif n % 5 == 0:
        print("Buzz")
    else:
        print(n)
```
:::

::: details အဖြေ ၃
<!-- check: skip -->
```python
import random

secret = random.randint(1, 100)
tries = 0

while True:
    guess = int(input("Your guess (1-100): "))
    tries += 1
    if guess < secret:
        print("Too low")
    elif guess > secret:
        print("Too high")
    else:
        print(f"Correct! You needed {tries} tries.")
        break
```
:::

::: details အဖြေ ၄
```python
n = 4
for i in range(1, n + 1):
    print("*" * i)
# *
# **
# ***
# ****
```
:::
