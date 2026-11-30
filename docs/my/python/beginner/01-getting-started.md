# ၁။ Python စတင်ခြင်း

## Python install လုပ်ခြင်း

[python.org](https://www.python.org/downloads/) ကနေ နောက်ဆုံး version ကို download လုပ်ပြီး install လုပ်ပါ။

::: tip Windows သုံးသူများ
Install လုပ်တဲ့အခါ **"Add Python to PATH"** ကို အမှန်ခြစ်ပေးဖို့ မမေ့ပါနဲ့။
:::

Install ပြီးမပြီး terminal မှာ စစ်ကြည့်ပါ:

```bash
python3 --version
```

## ပထမဆုံး program

`hello.py` ဆိုတဲ့ file တစ်ခုဆောက်ပြီး ဒါကို ရေးပါ:

```python
print("မင်္ဂလာပါ Python!")
```

Run ကြည့်ပါ:

```bash
python3 hello.py
```

ရလဒ်:

```
မင်္ဂလာပါ Python!
```

## Variable များ

Variable ဆိုတာ data တွေကို သိမ်းထားတဲ့ နာမည်ပါ။ Python မှာ type ကို ကြေညာစရာမလိုပါဘူး။

```python
name = "ThetHtwe"     # str (စာသား)
age = 25              # int (ကိန်းပြည့်)
height = 5.8          # float (ဒဿမကိန်း)
is_student = True     # bool (True / False)

print(f"ကျွန်တော့်နာမည် {name} ပါ။ အသက် {age} နှစ်ပါ။")
```

::: info f-string
စာကြောင်းရှေ့မှာ `f` ထည့်ပြီး `{}` ထဲမှာ variable ထည့်ရင် အဲ့ဒီ value နဲ့ အစားထိုးပေးပါတယ်။
:::

## လေ့ကျင့်ခန်း

1. သင့်နာမည်နဲ့ မွေးရပ်မြို့ကို variable နှစ်ခုမှာ သိမ်းပြီး f-string နဲ့ print ထုတ်ပါ။
2. `type()` function ကိုသုံးပြီး variable တစ်ခုချင်းစီရဲ့ type ကို print ထုတ်ကြည့်ပါ။
