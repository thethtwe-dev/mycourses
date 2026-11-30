# Dictionary နဲ့ Set များ

## Dictionary များ

Dictionary (`dict`) က **key → value** အတွဲတွေကို သိမ်းပါတယ်။ Key နဲ့ value ကို ရှာတာ အရမ်းမြန်ပါတယ်။

```python
student = {
    "name": "Su Su",
    "age": 20,
    "major": "Computer Science",
}

print(student["name"])           # Su Su
print(student.get("email"))      # None   — no error if missing
print(student.get("email", "-")) # -      — default value
```

::: warning သတိပြုရန်
Key မရှိရင် `student["email"]` က `KeyError` ဖြစ်ပါတယ်။ Key မရှိနိုင်တဲ့ အခြေအနေမှာ `.get()` ကို သုံးပါ။
:::

### ထည့်ခြင်း၊ ပြင်ခြင်းနဲ့ ဖယ်ခြင်း

```python
student["email"] = "su@example.com"   # add
student["age"] = 21                   # change
del student["major"]                  # remove
age = student.pop("age")              # remove and return the value
print("name" in student)              # True — checks keys
```

### Dictionary ကို loop ပတ်ခြင်း

```python
prices = {"apple": 500, "banana": 300, "mango": 1200}

for fruit in prices:                  # keys
    print(fruit)

for price in prices.values():         # values
    print(price)

for fruit, price in prices.items():   # both
    print(f"{fruit}: {price} MMK")
```

### Dictionary နဲ့ ရေတွက်ခြင်း

အရမ်းအသုံးများတဲ့ pattern တစ်ခုပါ:

```python
text = "banana"
counts = {}
for ch in text:
    counts[ch] = counts.get(ch, 0) + 1
print(counts)   # {'b': 1, 'a': 3, 'n': 2}
```

Python standard library မှာ ဒါအတွက် အတိုကောက် ရှိပါတယ်:

```python
from collections import Counter
print(Counter("banana"))              # Counter({'a': 3, 'n': 2, 'b': 1})
print(Counter("banana").most_common(1))  # [('a', 3)]
```

### အထပ်ထပ် data (nested data)

လက်တွေ့ data (API က ပြန်လာတဲ့ JSON လိုမျိုး) တွေက dictionary တွေပါတဲ့ list ဖြစ်လေ့ရှိပါတယ်:

```python
users = [
    {"name": "Aung", "skills": ["Python", "Go"]},
    {"name": "Hla", "skills": ["JavaScript"]},
]

for user in users:
    print(user["name"], "knows", ", ".join(user["skills"]))
```

::: info Key တွေက immutable ဖြစ်ရပါမယ်
String၊ ကိန်းနဲ့ tuple တွေကို key လုပ်လို့ ရပါတယ်။ List ကိုတော့ မရပါဘူး။
:::

## Set များ

Set က **အစဉ်မရှိ** ပြီး **မထပ်တဲ့** item တွေရဲ့ collection ပါ။

```python
tags = {"python", "go", "python"}
print(tags)          # {'python', 'go'} — duplicates removed

empty = set()        # NOT {} — that creates an empty dict
tags.add("rust")
tags.discard("go")   # no error if missing
print("rust" in tags)   # True — very fast check
```

List ထဲက ထပ်နေတာတွေကို ဖယ်ခြင်း:

```python
nums = [1, 2, 2, 3, 3, 3]
unique = list(set(nums))
```

### Set operation များ

```python
a = {1, 2, 3, 4}
b = {3, 4, 5}

print(a | b)   # {1, 2, 3, 4, 5}  union
print(a & b)   # {3, 4}           intersection
print(a - b)   # {1, 2}           difference
print(a ^ b)   # {1, 2, 5}        in one but not both
```

## ဘယ် collection ကို သုံးရမလဲ?

| လိုအပ်ချက် | သုံးရမှာ |
|---|---|
| အစဉ်လိုက်၊ ပြောင်းလဲနိုင်တဲ့ item များ | `list` |
| ပုံသေ value အုပ်စု | `tuple` |
| နာမည်/ID နဲ့ value ကို ရှာခြင်း | `dict` |
| မထပ်တဲ့ item များ၊ "ဒီထဲမှာ ရှိလား?" ကို မြန်မြန်စစ်ခြင်း | `set` |

## လေ့ကျင့်ခန်းများ

1. စာကြောင်းတစ်ကြောင်းထဲမှာ စကားလုံးတစ်လုံးချင်း ဘယ်နှခါ ပါလဲ ရေတွက်ပြီး အများဆုံး စကားလုံး ၃ လုံးကို print ထုတ်ပါ။
2. ဖုန်းစာအုပ် တစ်ခု လုပ်ပါ: user က နာမည်နဲ့ ဖုန်းနံပါတ် ထည့်နိုင်ရမယ်၊ နာမည်နဲ့ ရှာနိုင်ရမယ်၊ `q` နဲ့ ထွက်နိုင်ရမယ်။
3. ကျောင်းသား နာမည်စာရင်း နှစ်ခု (သင်္ချာ club နဲ့ ပန်းချီ club) ပေးထားရင် နှစ်ခုလုံးမှာ ပါတဲ့သူ၊ သင်္ချာမှာပဲ ပါတဲ့သူ၊ ပြီးတော့ စုစုပေါင်း လူအားလုံးကို print ထုတ်ပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```python
sentence = "the cat and the dog and the bird"
counts = {}
for word in sentence.lower().split():
    counts[word] = counts.get(word, 0) + 1

top3 = sorted(counts.items(), key=lambda kv: kv[1], reverse=True)[:3]
for word, n in top3:
    print(word, n)
# the 3
# and 2
# cat 1

# with the standard library:
from collections import Counter
print(Counter(sentence.split()).most_common(3))
```
:::

::: details အဖြေ ၂
```python
phone_book = {}

while True:
    command = input("(a)dd, (l)ookup, (q)uit: ").lower()
    if command == "q":
        break
    elif command == "a":
        name = input("Name: ")
        phone_book[name] = input("Number: ")
    elif command == "l":
        name = input("Name: ")
        print(phone_book.get(name, "Not found"))
    else:
        print("Unknown command")
```
:::

::: details အဖြေ ၃
```python
math_club = ["Aung", "Su", "Kyaw", "Hla"]
art_club = ["Su", "Mya", "Hla"]

math, art = set(math_club), set(art_club)
print("Both:", math & art)        # {'Su', 'Hla'}
print("Only math:", math - art)   # {'Aung', 'Kyaw'}
print("Everyone:", math | art)
```
:::
