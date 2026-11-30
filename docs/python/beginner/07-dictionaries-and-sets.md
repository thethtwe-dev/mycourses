# Dictionaries & Sets

## Dictionaries

A dictionary (`dict`) stores **key → value** pairs. Looking up a value by its key is very fast.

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

::: warning
`student["email"]` raises a `KeyError` if the key does not exist. Use `.get()` when a key might be missing.
:::

### Adding, changing and removing

```python
student["email"] = "su@example.com"   # add
student["age"] = 21                   # change
del student["major"]                  # remove
age = student.pop("age")              # remove and return the value
print("name" in student)              # True — checks keys
```

### Looping over a dictionary

```python
prices = {"apple": 500, "banana": 300, "mango": 1200}

for fruit in prices:                  # keys
    print(fruit)

for price in prices.values():         # values
    print(price)

for fruit, price in prices.items():   # both
    print(f"{fruit}: {price} MMK")
```

### Counting with a dictionary

A very common pattern:

```python
text = "banana"
counts = {}
for ch in text:
    counts[ch] = counts.get(ch, 0) + 1
print(counts)   # {'b': 1, 'a': 3, 'n': 2}
```

Python has a shortcut for this in the standard library:

```python
from collections import Counter
print(Counter("banana"))              # Counter({'a': 3, 'n': 2, 'b': 1})
print(Counter("banana").most_common(1))  # [('a', 3)]
```

### Nested data

Real data (like JSON from an API) is often lists of dictionaries:

```python
users = [
    {"name": "Aung", "skills": ["Python", "Go"]},
    {"name": "Hla", "skills": ["JavaScript"]},
]

for user in users:
    print(user["name"], "knows", ", ".join(user["skills"]))
```

::: info Keys must be immutable
Strings, numbers and tuples can be keys. Lists cannot.
:::

## Sets

A set is an **unordered** collection of **unique** items.

```python
tags = {"python", "go", "python"}
print(tags)          # {'python', 'go'} — duplicates removed

empty = set()        # NOT {} — that creates an empty dict
tags.add("rust")
tags.discard("go")   # no error if missing
print("rust" in tags)   # True — very fast check
```

Remove duplicates from a list:

```python
nums = [1, 2, 2, 3, 3, 3]
unique = list(set(nums))
```

### Set operations

```python
a = {1, 2, 3, 4}
b = {3, 4, 5}

print(a | b)   # {1, 2, 3, 4, 5}  union
print(a & b)   # {3, 4}           intersection
print(a - b)   # {1, 2}           difference
print(a ^ b)   # {1, 2, 5}        in one but not both
```

## Which collection should I use?

| Need | Use |
|---|---|
| Ordered items, may change | `list` |
| Fixed group of values | `tuple` |
| Look up values by a name/ID | `dict` |
| Unique items, fast "is it in here?" | `set` |

## Exercises

1. Count how many times each word appears in a sentence and print the 3 most common words.
2. Build a phone book: let the user add names and numbers, look up a name, and quit with `q`.
3. Given two lists of student names (Math club and Art club), print who is in both, who is only in Math, and everyone in total.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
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

::: details Solution 2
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

::: details Solution 3
```python
math_club = ["Aung", "Su", "Kyaw", "Hla"]
art_club = ["Su", "Mya", "Hla"]

math, art = set(math_club), set(art_club)
print("Both:", math & art)        # {'Su', 'Hla'}
print("Only math:", math - art)   # {'Aung', 'Kyaw'}
print("Everyone:", math | art)
```
:::
