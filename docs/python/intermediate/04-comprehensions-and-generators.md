# Comprehensions & Generators

## List comprehensions

A comprehension builds a new list in one readable line.

```python
# loop version
squares = []
for n in range(10):
    squares.append(n * n)

# comprehension version
squares = [n * n for n in range(10)]
```

The pattern is: `[expression for item in iterable if condition]`

```python
evens = [n for n in range(20) if n % 2 == 0]
names = ["aung", "su", "kyaw"]
upper = [name.title() for name in names]       # ['Aung', 'Su', 'Kyaw']
lengths = [len(name) for name in names]        # [4, 2, 4]
```

With `if/else` (note: it goes **before** `for`):

```python
labels = ["even" if n % 2 == 0 else "odd" for n in range(5)]
```

Nested loops — flatten a 2D list:

```python
matrix = [[1, 2], [3, 4], [5, 6]]
flat = [x for row in matrix for x in row]   # [1, 2, 3, 4, 5, 6]
```

## Dict and set comprehensions

```python
names = ["aung", "su", "kyaw"]
name_lengths = {name: len(name) for name in names}   # {'aung': 4, 'su': 2, 'kyaw': 4}

prices = {"apple": 500, "mango": 1200, "lime": 100}
expensive = {k: v for k, v in prices.items() if v > 300}

unique_lengths = {len(name) for name in names}       # {2, 4}
```

::: tip Readability first
If a comprehension needs more than one `if` or two `for`s, a normal loop is usually clearer.
:::

## Generators

A list stores **all** values in memory. A **generator** produces values **one at a time**, only when asked. This saves memory for large or infinite sequences.

### Generator expressions

Use `()` instead of `[]`:

```python
total = sum(n * n for n in range(10_000_000))   # never builds a huge list
```

### Generator functions with `yield`

```python
def countdown(n):
    while n > 0:
        yield n          # pause here and hand back n
        n -= 1

for x in countdown(3):
    print(x)             # 3 2 1
```

Each `yield` pauses the function. The next loop iteration resumes it where it stopped.

```python
gen = countdown(2)
print(next(gen))   # 2
print(next(gen))   # 1
# next(gen)        # StopIteration — the generator is finished
```

### An infinite generator

```python
def fibonacci():
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b

from itertools import islice
print(list(islice(fibonacci(), 10)))   # [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
```

### Reading huge files

<!-- check: skip -->
```python
def error_lines(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            if "ERROR" in line:
                yield line.strip()

for line in error_lines("server.log"):
    print(line)
```

This works even on a 10 GB log file, because only one line is in memory at a time.

## List vs generator

| | List `[...]` | Generator `(...)` / `yield` |
|---|---|---|
| Memory | Stores everything | One item at a time |
| Reuse | Loop many times | Only **once** |
| Indexing `x[3]` | ✅ | ❌ |
| Best for | Small data you reuse | Big / streaming / infinite data |

## Exercises

1. Use a comprehension to get all words longer than 4 letters from a sentence, in lowercase.
2. Build a dict that maps each number 1–10 to `"prime"` or `"not prime"`.
3. Write a generator `chunks(items, size)` that yields lists of `size` items: `chunks([1,2,3,4,5], 2)` → `[1,2]`, `[3,4]`, `[5]`.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
```python
sentence = "Python Makes Programming Really Enjoyable"
long_words = [w.lower() for w in sentence.split() if len(w) > 4]
print(long_words)   # ['python', 'makes', 'programming', 'really', 'enjoyable']
```
:::

::: details Solution 2
```python
def is_prime(n):
    return n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))

labels = {n: "prime" if is_prime(n) else "not prime" for n in range(1, 11)}
print(labels)
```
:::

::: details Solution 3
```python
def chunks(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]

print(list(chunks([1, 2, 3, 4, 5], 2)))   # [[1, 2], [3, 4], [5]]
```
:::
