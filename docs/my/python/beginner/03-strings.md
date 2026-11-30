# String များ

String ဆိုတာ စာလုံး (character) တွေ အစဉ်လိုက် စီထားတာပါ။ Single quote `'...'` ဒါမှမဟုတ် double quote `"..."` ကို သုံးနိုင်ပါတယ် — နှစ်ခုလုံး အတူတူပါပဲ။

```python
greeting = "Hello"
name = 'Python'
long_text = """This string
spans multiple
lines."""
```

## Indexing နဲ့ slicing

Character တစ်လုံးချင်းစီမှာ နေရာ (index) ရှိပြီး **0** ကနေ စပါတယ်။ အနှုတ် index တွေက နောက်ဆုံးကနေ ပြန်ရေတွက်ပါတယ်။

```
 P   y   t   h   o   n
 0   1   2   3   4   5
-6  -5  -4  -3  -2  -1
```

```python
word = "Python"
print(word[0])      # P
print(word[-1])     # n
print(word[0:3])    # Pyt   (start included, end excluded)
print(word[2:])     # thon
print(word[:2])     # Py
print(word[::-1])   # nohtyP  (reversed)
print(len(word))    # 6
```

::: warning String တွေကို ပြင်လို့မရပါ (immutable)
Character တစ်လုံးကို နေရာမှာတင် ပြောင်းလို့ မရပါဘူး: `word[0] = "J"` က error ဖြစ်ပါတယ်။ အဲဒီအစား string အသစ် ဆောက်ပါ: `"J" + word[1:]`။
:::

## ဆက်ခြင်းနဲ့ ထပ်ခြင်း

```python
first = "Thet"
last = "Htwe"
print(first + " " + last)   # Thet Htwe
print("ha" * 3)             # hahaha
```

## အသုံးဝင်တဲ့ string method များ

```python
text = "  Hello, World!  "

print(text.strip())          # "Hello, World!"   remove spaces at both ends
print(text.lower())          # "  hello, world!  "
print(text.upper())          # "  HELLO, WORLD!  "
print(text.replace("World", "Python"))
print("a,b,c".split(","))    # ['a', 'b', 'c']
print("-".join(["a", "b"]))  # a-b
print("hello".startswith("he"))   # True
print("hello".find("l"))     # 2   (index of first match, -1 if not found)
print("hello".count("l"))    # 2
print("abc123".isalnum())    # True
print("123".isdigit())       # True
```

## ပါဝင်မှု စစ်ခြင်း

```python
print("py" in "python")       # True
print("java" not in "python") # True
```

## f-string formatting

```python
price = 1234.5678
print(f"{price:.2f}")     # 1234.57   — 2 decimal places
print(f"{price:,.2f}")    # 1,234.57  — thousands separator
print(f"{42:05d}")        # 00042     — pad with zeros
print(f"{'left':<10}|")   # left      |
print(f"{'right':>10}|")  #      right|
print(f"{7 * 6 = }")      # 7 * 6 = 42  — handy for debugging
```

## Escape character များ

```python
print("Line 1\nLine 2")   # \n = new line
print("Tab\there")        # \t = tab
print("She said \"hi\"")  # \" = quote inside quotes
print(r"C:\new\folder")   # raw string: backslashes are not special
```

## လေ့ကျင့်ခန်းများ

1. User ရဲ့ နာမည်အပြည့်အစုံကို တောင်းပြီး စာလုံးအကြီး၊ စာလုံးအသေး၊ ပြီးတော့ ရှေ့နာမည်နဲ့ နောက်နာမည်ကို နေရာလဲပြီး print ထုတ်ပါ။
2. စကားလုံးတစ်ခုက **palindrome** (နောက်ကနေ ပြန်ဖတ်လည်း အတူတူ) ဟုတ်မဟုတ် စစ်ပါ။ ဥပမာ `level`, `racecar`။
3. User ရိုက်ထည့်တဲ့ စာကြောင်းထဲမှာ vowel (a, e, i, o, u) ဘယ်နှလုံး ပါလဲ ရေတွက်ပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```python
full_name = input("Full name: ").strip()   # e.g. "Aung Kyaw"
print(full_name.upper())
print(full_name.lower())

parts = full_name.split()
if len(parts) >= 2:
    swapped = parts[-1] + " " + " ".join(parts[:-1])
    print(swapped)                          # "Kyaw Aung"
```
:::

::: details အဖြေ ၂
```python
word = "racecar"
cleaned = word.lower()
if cleaned == cleaned[::-1]:
    print(f"{word} is a palindrome")
else:
    print(f"{word} is not a palindrome")
```
:::

::: details အဖြေ ၃
```python
sentence = "Python is a fun language"
count = 0
for ch in sentence.lower():
    if ch in "aeiou":
        count += 1
print(count)   # 8

# shorter, using a generator expression (Intermediate level):
print(sum(1 for ch in sentence.lower() if ch in "aeiou"))
```
:::
