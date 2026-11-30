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
Keeps Myanmar and other non-English text readable in the file instead of `မ...` escapes.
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
