# Files & Data Formats

## Reading and writing text files

Always open files with `with` — it closes the file automatically, even if an error happens.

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

::: tip Always pass `encoding="utf-8"`
Without it, the default encoding depends on the operating system, and Myanmar or emoji text can break on Windows.
:::

| Mode | Meaning |
|---|---|
| `"r"` | Read (default) |
| `"w"` | Write — **erases** the file first |
| `"a"` | Append to the end |
| `"x"` | Create — fails if the file exists |
| `"b"` | Binary, e.g. `"rb"` for images |

## pathlib — working with paths

`pathlib` is the modern way to handle file paths. It works on every OS.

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

JSON is the most common format for APIs and config files. It maps naturally to Python dicts and lists.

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
Keeps Myanmar and other non-English text readable in the file instead of `\u1019...` escapes.
:::

## CSV

CSV files are spreadsheets in plain text.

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

## Exercises

1. Write a program that counts the lines, words and characters in a text file (like the `wc` command).
2. Build a to-do list that is saved to `todos.json`, so the list is still there the next time the program runs.
3. Read a CSV of students and scores, then write a new CSV that adds a `grade` column.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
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

::: details Solution 2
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

::: details Solution 3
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
