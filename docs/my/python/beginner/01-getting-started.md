# Python စတင်ခြင်း

## Python install လုပ်ခြင်း

[python.org](https://www.python.org/downloads/) ကနေ နောက်ဆုံး version ကို download လုပ်ပြီး install လုပ်ပါ။

::: tip Windows သုံးသူများ
Install လုပ်တဲ့အခါ **"Add Python to PATH"** ကို အမှန်ခြစ်ပေးပါ။
:::

မှန်မှန်ကန်ကန် install ဖြစ်မဖြစ် စစ်ကြည့်ပါ:

```bash
python3 --version
```

::: info python နဲ့ python3
macOS နဲ့ Linux မှာ command က များသောအားဖြင့် `python3` ပါ။ Windows မှာတော့ `python` ဒါမှမဟုတ် `py` ဖြစ်လေ့ရှိပါတယ်။
:::

## ပထမဆုံး program

`hello.py` ဆိုတဲ့ file တစ်ခု ဆောက်ပါ:

```python
print("Hello, Python!")
```

Run ကြည့်ပါ:

```bash
python3 hello.py
```

```
Hello, Python!
```

## Interactive shell (REPL)

File နာမည် မထည့်ဘဲ `python3` လို့ ရိုက်လိုက်ရင် interactive shell ပွင့်လာပါမယ်။ ရိုက်လိုက်တဲ့ စာကြောင်းတိုင်း ချက်ချင်း run ပါတယ်။ အမြန် စမ်းသပ်ကြည့်ဖို့ အရမ်းအဆင်ပြေပါတယ်:

```
>>> 2 + 3
5
>>> "hi" * 3
'hihihi'
>>> exit()
```

## Comment များ

`#` နောက်က စာတွေကို Python က လျစ်လျူရှုပါတယ်။ Code က ဘာကြောင့် ဒီလိုလုပ်ရသလဲ (*why*) ဆိုတာ ရှင်းပြဖို့ comment ကို သုံးပါ။

```python
# This is a comment
print("Comments are not executed")  # comment at the end of a line
```

## Variable များ

Variable ဆိုတာ value တစ်ခုကို သိမ်းထားတဲ့ နာမည်ပါ။ Type ကို Python က ကိုယ်တိုင် သိပါတယ်၊ ကြေညာပေးစရာ မလိုပါဘူး။

```python
name = "ThetHtwe"     # str   (text)
age = 25              # int   (whole number)
height = 5.8          # float (decimal number)
is_student = True     # bool  (True / False)

print(f"My name is {name}. I am {age} years old.")
```

::: info f-string
String ရှေ့မှာ `f` ထည့်လိုက်ရင် `{}` ထဲက expression တွေကို သူ့ value နဲ့ အစားထိုးပေးပါတယ်။
:::

### နာမည်ပေးတဲ့ စည်းမျဉ်းများ

- စာလုံး၊ ဂဏန်းနဲ့ `_` ကို သုံးနိုင်ပါတယ်။ ဒါပေမဲ့ ဂဏန်းနဲ့ မစရပါဘူး: `user_1` ✅ `1user` ❌
- စာလုံးအကြီးအသေး ကွဲပါတယ်: `age` နဲ့ `Age` က မတူပါဘူး
- Python မှာ `snake_case` ကို ဓလေ့အရ သုံးကြပါတယ်: `total_price`, `first_name`

## Input ဖတ်ခြင်း

`input()` က user ရိုက်ထည့်တဲ့ စာတစ်ကြောင်းကို ဖတ်ပါတယ်။ သူက အမြဲတမ်း **string** ကိုပဲ ပြန်ပေးပါတယ်။

```python
name = input("What is your name? ")
print(f"Hello, {name}!")
```

## လေ့ကျင့်ခန်းများ

1. ကိုယ့်နာမည်နဲ့ မွေးရပ်မြို့ကို variable နှစ်ခုမှာ သိမ်းပြီး f-string နဲ့ print ထုတ်ပါ။
2. `type()` ကိုသုံးပြီး variable တစ်ခုချင်းစီရဲ့ type ကို print ထုတ်ပါ။ ဥပမာ `print(type(age))`။
3. `input()` နဲ့ user ကြိုက်တဲ့ အစားအစာကို မေးပြီး `"I like <food> too!"` လို့ print ထုတ်ပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```python
name = "Su Su"
hometown = "Mandalay"
print(f"My name is {name} and I'm from {hometown}.")
```
:::

::: details အဖြေ ၂
```python
name = "Su Su"
age = 20
height = 5.4
is_student = True

print(type(name))        # <class 'str'>
print(type(age))         # <class 'int'>
print(type(height))      # <class 'float'>
print(type(is_student))  # <class 'bool'>
```
:::

::: details အဖြေ ၃
```python
food = input("What's your favourite food? ")
print(f"I like {food} too!")
```
:::
