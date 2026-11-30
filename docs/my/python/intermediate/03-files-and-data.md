# File နဲ့ Data Format များ

## Text file ဖတ်ခြင်းနဲ့ ရေးခြင်း

File တွေကို အမြဲ `with` နဲ့ ဖွင့်ပါ — error ဖြစ်ခဲ့ရင်တောင် file ကို အလိုအလျောက် ပိတ်ပေးပါတယ်။

```python
# write (creates or overwrites)
with open("notes.txt", "w", encoding="utf-8") as f:
    f.write("First line\n")
    f.write("Second line\n")

# append
with open("notes.txt", "a", encoding="utf-8") as f:
    f.write("Third line\n")

# read everything
with open("notes.txt", encoding="utf-8") as f:
    content = f.read()

# read line by line (memory-friendly for big files)
with open("notes.txt", encoding="utf-8") as f:
    for line in f:
        print(line.strip())
```

::: tip `encoding="utf-8"` ကို အမြဲ ထည့်ပါ
မထည့်ရင် default encoding က operating system ပေါ် မူတည်ပြီး Windows မှာ မြန်မာစာ ဒါမှမဟုတ် emoji တွေ ပျက်သွားနိုင်ပါတယ်။
:::

| Mode | အဓိပ္ပာယ် |
|---|---|
| `"r"` | ဖတ်ခြင်း (default) |
| `"w"` | ရေးခြင်း — file ကို အရင် **ဖျက်ပစ်** ပါတယ် |
| `"a"` | နောက်ဆုံးမှာ ဆက်ထည့်ခြင်း |
| `"x"` | ဆောက်ခြင်း — file ရှိပြီးသားဆိုရင် fail ဖြစ်ပါတယ် |
| `"b"` | Binary၊ ဥပမာ ပုံတွေအတွက် `"rb"` |

## pathlib — path တွေနဲ့ အလုပ်လုပ်ခြင်း

`pathlib` က file path တွေကို ကိုင်တွယ်တဲ့ ခေတ်မီနည်းလမ်းပါ။ OS တိုင်းမှာ အလုပ်လုပ်ပါတယ်။

```python
from pathlib import Path

data_dir = Path("data")
data_dir.mkdir(exist_ok=True)

file = data_dir / "hello.txt"      # joins paths with /
file.write_text("Hi!", encoding="utf-8")
print(file.read_text(encoding="utf-8"))

print(file.name)      # hello.txt
print(file.suffix)    # .txt
print(file.exists())  # True

for p in Path(".").glob("*.py"):   # all .py files in this folder
    print(p)
```

## JSON

JSON က API တွေနဲ့ config file တွေမှာ အသုံးအများဆုံး format ပါ။ Python ရဲ့ dict နဲ့ list တွေနဲ့ သဘာဝကျကျ ကိုက်ညီပါတယ်။

```python
import json

user = {"name": "Aung", "age": 25, "skills": ["Python", "Go"]}

# Python → JSON string
text = json.dumps(user, indent=2)

# save to file
with open("user.json", "w", encoding="utf-8") as f:
    json.dump(user, f, indent=2, ensure_ascii=False)

# load from file
with open("user.json", encoding="utf-8") as f:
    loaded = json.load(f)
print(loaded["skills"])
```

::: info `ensure_ascii=False`
မြန်မာစာနဲ့ တခြား English မဟုတ်တဲ့ စာတွေကို `မ...` လို escape တွေအဖြစ် မပြောင်းဘဲ file ထဲမှာ ဖတ်လို့ရအောင် ထားပေးပါတယ်။
:::

## CSV

CSV file တွေက plain text နဲ့ ရေးထားတဲ့ spreadsheet တွေပါ။

```python
import csv

rows = [
    {"name": "Aung", "score": 85},
    {"name": "Su", "score": 92},
]

with open("scores.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["name", "score"])
    writer.writeheader()
    writer.writerows(rows)

with open("scores.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        print(row["name"], int(row["score"]))   # values are read as strings
```

## လေ့ကျင့်ခန်းများ

1. Text file တစ်ခုထဲက စာကြောင်း၊ စကားလုံးနဲ့ character အရေအတွက်ကို ရေတွက်တဲ့ program ရေးပါ (`wc` command လိုမျိုး)။
2. `todos.json` ထဲ သိမ်းထားတဲ့ to-do list တစ်ခု လုပ်ပါ။ ဒါမှ နောက်တစ်ခါ program run တဲ့အခါ list က ရှိနေဦးမှာပါ။
3. ကျောင်းသားနဲ့ အမှတ်တွေပါတဲ့ CSV ကို ဖတ်ပြီး `grade` column ထပ်ထည့်ထားတဲ့ CSV အသစ်တစ်ခု ရေးပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```python
from pathlib import Path

def wc(path):
    text = Path(path).read_text(encoding="utf-8")
    return len(text.splitlines()), len(text.split()), len(text)

Path("sample.txt").write_text("hello world\nsecond line here\n", encoding="utf-8")
lines, words, chars = wc("sample.txt")
print(f"{lines} lines, {words} words, {chars} characters")   # 2 lines, 5 words, 29 characters
```
:::

::: details အဖြေ ၂
```python
import json
from pathlib import Path

TODO_FILE = Path("todos.json")

def load():
    if TODO_FILE.exists():
        return json.loads(TODO_FILE.read_text(encoding="utf-8"))
    return []

def save(todos):
    TODO_FILE.write_text(json.dumps(todos, indent=2, ensure_ascii=False), encoding="utf-8")

todos = load()
while True:
    cmd = input("(a)dd, (l)ist, (q)uit: ")
    if cmd == "q":
        break
    if cmd == "a":
        todos.append(input("Task: "))
        save(todos)
    elif cmd == "l":
        for i, t in enumerate(todos, 1):
            print(f"{i}. {t}")
```
:::

::: details အဖြေ ၃
```python
import csv

# create a sample input file
with open("students.csv", "w", newline="", encoding="utf-8") as f:
    f.write("name,score\nAung,85\nSu,92\nKyaw,58\n")

def grade(score):
    return "A" if score >= 80 else "B" if score >= 65 else "C" if score >= 50 else "F"

with open("students.csv", newline="", encoding="utf-8") as src, \
     open("graded.csv", "w", newline="", encoding="utf-8") as dst:
    reader = csv.DictReader(src)
    writer = csv.DictWriter(dst, fieldnames=reader.fieldnames + ["grade"])
    writer.writeheader()
    for row in reader:
        row["grade"] = grade(int(row["score"]))
        writer.writerow(row)

print(open("graded.csv", encoding="utf-8").read())
```
:::
