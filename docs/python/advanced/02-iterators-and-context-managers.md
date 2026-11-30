# Iterators & Context Managers

Python's `for` loop and `with` statement both work through **protocols** — special methods that any object can implement.

## The iterator protocol

When you write `for x in obj`, Python does this behind the scenes:

<!-- check: skip -->
```python
it = iter(obj)          # calls obj.__iter__()
while True:
    try:
        x = next(it)    # calls it.__next__()
    except StopIteration:
        break
    # loop body uses x
```

- An **iterable** has `__iter__()` that returns an iterator.
- An **iterator** has `__next__()` that returns the next value or raises `StopIteration`.

### A custom iterator class

```python
class Countdown:
    def __init__(self, start):
        self.current = start

    def __iter__(self):
        return self

    def __next__(self):
        if self.current <= 0:
            raise StopIteration
        value = self.current
        self.current -= 1
        return value

for n in Countdown(3):
    print(n)   # 3 2 1
```

### The easier way: generators

A generator function implements the whole protocol for you:

```python
class Countdown:
    def __init__(self, start):
        self.start = start

    def __iter__(self):
        n = self.start
        while n > 0:
            yield n
            n -= 1
```

This version can also be looped over **many times**, because each `for` loop gets a fresh generator.

## itertools — iterator superpowers

```python
from itertools import chain, count, groupby, product, combinations, permutations

list(chain([1, 2], [3]))             # [1, 2, 3]
list(combinations("ABC", 2))         # [('A','B'), ('A','C'), ('B','C')]
list(permutations("AB"))             # [('A','B'), ('B','A')]
list(product([0, 1], repeat=2))      # [(0,0), (0,1), (1,0), (1,1)]

for i in count(start=10, step=5):    # 10, 15, 20, ... forever
    if i > 25:
        break

words = ["apple", "avocado", "banana", "blueberry", "cherry"]
for letter, group in groupby(words, key=lambda w: w[0]):
    print(letter, list(group))
```

::: warning `groupby` needs sorted input
It only groups **consecutive** items with the same key. Sort by the same key first.
:::

## Context managers

The `with` statement guarantees cleanup — closing files, releasing locks, ending database transactions — even if an error happens.

<!-- check: skip -->
```python
with open("data.txt", encoding="utf-8") as f:
    data = f.read()
# file is closed here, even if read() raised an exception
```

### Writing one with a class

Implement `__enter__` and `__exit__`:

```python
import time

class Timer:
    def __enter__(self):
        self.start = time.perf_counter()
        return self                      # value bound by "as"

    def __exit__(self, exc_type, exc, tb):
        self.elapsed = time.perf_counter() - self.start
        print(f"Elapsed: {self.elapsed:.3f}s")
        return False                     # don't swallow exceptions

with Timer() as t:
    sum(range(5_000_000))
```

### Writing one with `contextlib`

Usually simpler — code before `yield` is the setup, code after is the cleanup:

```python
from contextlib import contextmanager
import os

@contextmanager
def change_dir(path):
    old = os.getcwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(old)          # always go back

with change_dir("/tmp"):
    print(os.getcwd())         # /tmp
print(os.getcwd())             # back to where we were
```

### Handy helpers

```python
from contextlib import suppress

with suppress(FileNotFoundError):
    os.remove("maybe-missing.txt")    # no error if the file isn't there
```

## Exercises

1. Write a `Range` class that behaves like `range(start, stop, step)` using `__iter__` with `yield`.
2. Write a context manager `temporary_file(content)` that creates a file, yields its path, and deletes it afterwards.
3. Use `itertools.combinations` to find all pairs in a list whose sum equals a target.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
```python
class Range:
    def __init__(self, start, stop=None, step=1):
        if stop is None:                 # Range(5) means Range(0, 5)
            start, stop = 0, start
        if step == 0:
            raise ValueError("step must not be zero")
        self.start, self.stop, self.step = start, stop, step

    def __iter__(self):
        n = self.start
        while (n < self.stop) if self.step > 0 else (n > self.stop):
            yield n
            n += self.step

print(list(Range(5)))          # [0, 1, 2, 3, 4]
print(list(Range(2, 10, 3)))   # [2, 5, 8]
print(list(Range(5, 0, -2)))   # [5, 3, 1]
```
:::

::: details Solution 2
```python
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path

@contextmanager
def temporary_file(content):
    fd, name = tempfile.mkstemp(suffix=".txt")
    os.close(fd)
    path = Path(name)
    path.write_text(content, encoding="utf-8")
    try:
        yield path
    finally:
        path.unlink(missing_ok=True)   # always clean up

with temporary_file("hello") as p:
    print(p.read_text())   # hello
print(p.exists())          # False
```
:::

::: details Solution 3
```python
from itertools import combinations

def pairs_with_sum(nums, target):
    return [(a, b) for a, b in combinations(nums, 2) if a + b == target]

print(pairs_with_sum([1, 5, 3, 7, 4, 2], 8))   # [(1, 7), (5, 3)]
```

This checks every pair, so it's O(n²). The DSA course shows an O(n) solution with a hash set.
:::
