# Lambdas & Functional Tools

In Python, functions are **values**. You can store them in variables, pass them to other functions, and return them.

```python
def shout(text):
    return text.upper() + "!"

say = shout           # no () — we pass the function itself
print(say("hello"))   # HELLO!

def apply(func, value):
    return func(value)

print(apply(len, "python"))   # 6
```

## Lambda functions

A `lambda` is a small anonymous function written in one line:

```python
square = lambda x: x * x
print(square(5))   # 25
```

Lambdas are most useful as short arguments to other functions.

## Sorting with a key

`sorted()`, `min()` and `max()` accept a `key` function that decides what to compare.

```python
students = [
    {"name": "Aung", "score": 85},
    {"name": "Su", "score": 92},
    {"name": "Kyaw", "score": 78},
]

by_score = sorted(students, key=lambda s: s["score"], reverse=True)
best = max(students, key=lambda s: s["score"])
print(best["name"])   # Su

words = ["banana", "Kiwi", "apple"]
print(sorted(words, key=str.lower))   # ['apple', 'banana', 'Kiwi']
print(sorted(words, key=len))         # ['Kiwi', 'apple', 'banana']
```

Sort by several fields with a tuple:

```python
people = [("Su", 25), ("Aung", 30), ("Hla", 25)]
print(sorted(people, key=lambda p: (p[1], p[0])))
# [('Hla', 25), ('Su', 25), ('Aung', 30)]  — by age, then name
```

## map and filter

```python
nums = [1, 2, 3, 4, 5]

doubled = list(map(lambda x: x * 2, nums))         # [2, 4, 6, 8, 10]
evens = list(filter(lambda x: x % 2 == 0, nums))   # [2, 4]
```

::: tip
In Python, comprehensions are usually more readable than `map`/`filter`:
```python
doubled = [x * 2 for x in nums]
evens = [x for x in nums if x % 2 == 0]
```
:::

## reduce

`reduce` combines all items into one value:

```python
from functools import reduce

product = reduce(lambda acc, x: acc * x, [1, 2, 3, 4], 1)   # 24
```

For common cases, prefer the built-ins: `sum()`, `max()`, `min()`, `any()`, `all()`.

```python
nums = [3, 8, 12]
print(any(n > 10 for n in nums))   # True  — at least one
print(all(n > 0 for n in nums))    # True  — every one
```

## Closures

A function defined inside another function can remember the outer variables:

```python
def make_multiplier(factor):
    def multiply(x):
        return x * factor
    return multiply

double = make_multiplier(2)
triple = make_multiplier(3)
print(double(10), triple(10))   # 20 30
```

This idea is the foundation for **decorators**, covered in the Advanced level.

## Useful functools helpers

```python
from functools import partial, lru_cache

# partial — pre-fill some arguments
int_from_binary = partial(int, base=2)
print(int_from_binary("1010"))   # 10

# lru_cache — remember results of expensive calls
@lru_cache(maxsize=None)
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)

print(fib(80))   # instant, thanks to caching
```

## Exercises

1. Sort a list of products (dicts with `name`, `price`, `rating`) by rating (high → low), then by price (low → high).
2. Write `compose(f, g)` that returns a new function computing `f(g(x))`.
3. Write `make_counter()` that returns a function; each call returns the next number (1, 2, 3...). Hint: `nonlocal`.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
```python
products = [
    {"name": "Tea", "price": 1500, "rating": 4.5},
    {"name": "Coffee", "price": 3000, "rating": 4.8},
    {"name": "Juice", "price": 2000, "rating": 4.5},
]
ordered = sorted(products, key=lambda p: (-p["rating"], p["price"]))
print([p["name"] for p in ordered])   # ['Coffee', 'Tea', 'Juice']
```
:::

::: details Solution 2
```python
def compose(f, g):
    return lambda x: f(g(x))

add_one = lambda x: x + 1
double = lambda x: x * 2
print(compose(add_one, double)(5))   # add_one(double(5)) = 11
print(compose(double, add_one)(5))   # double(add_one(5)) = 12
```
:::

::: details Solution 3
```python
def make_counter():
    count = 0
    def counter():
        nonlocal count      # modify the outer variable instead of creating a new one
        count += 1
        return count
    return counter

c = make_counter()
print(c(), c(), c())   # 1 2 3
```
:::
