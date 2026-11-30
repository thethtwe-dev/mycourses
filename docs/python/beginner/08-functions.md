# Functions

A function is a named, reusable block of code. Functions make programs shorter, clearer and easier to test.

## Defining and calling

```python
def greet(name):
    print(f"Hello, {name}!")

greet("Aung")   # Hello, Aung!
greet("Su")     # Hello, Su!
```

## Returning values

`return` sends a value back to the caller. A function without `return` returns `None`.

```python
def area(width, height):
    return width * height

result = area(4, 5)
print(result)   # 20
```

A function can return several values as a tuple:

```python
def min_max(numbers):
    return min(numbers), max(numbers)

low, high = min_max([4, 9, 1])
print(low, high)   # 1 9
```

## Default and keyword arguments

```python
def power(base, exponent=2):
    return base ** exponent

print(power(3))               # 9   — uses the default
print(power(2, 5))            # 32
print(power(exponent=3, base=2))  # 8 — keyword arguments, any order
```

::: danger Don't use a mutable default
```python
def add_item(item, items=[]):   # ❌ the same list is reused on every call!
    items.append(item)
    return items
```
Use `None` instead:
```python
def add_item(item, items=None):
    if items is None:
        items = []
    items.append(item)
    return items
```
:::

## *args and **kwargs

`*args` collects extra positional arguments into a tuple. `**kwargs` collects extra keyword arguments into a dict.

```python
def total(*numbers):
    return sum(numbers)

print(total(1, 2, 3, 4))   # 10

def profile(name, **details):
    print(name)
    for key, value in details.items():
        print(f"  {key}: {value}")

profile("Hla", city="Yangon", job="Developer")
```

You can also **unpack** when calling:

```python
nums = [1, 2, 3]
print(total(*nums))          # 6

info = {"city": "Mandalay"}
profile("Kyaw", **info)
```

## Scope

Variables created inside a function exist only inside that function.

```python
def demo():
    message = "inside"
    print(message)

demo()
# print(message)   # ❌ NameError — not visible outside
```

Prefer passing values in and returning results out, instead of changing global variables.

## Docstrings

Describe what a function does with a docstring — editors show it as help.

```python
def celsius_to_fahrenheit(c):
    """Convert a temperature from Celsius to Fahrenheit."""
    return c * 9 / 5 + 32

help(celsius_to_fahrenheit)
```

## Functions calling functions

Break big problems into small functions:

```python
def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True

def primes_up_to(limit):
    return [n for n in range(limit + 1) if is_prime(n)]

print(primes_up_to(30))   # [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
```

::: tip
`[n for n in ... if ...]` is a **list comprehension** — you will learn it properly in the Intermediate level.
:::

## Exercises

1. Write `is_palindrome(text)` that ignores spaces and capital letters (`"Never odd or even"` → `True`).
2. Write `factorial(n)` using a loop.
3. Write `stats(*numbers)` that returns the count, sum and average.
4. **Mini project:** a grade calculator with functions `get_scores()`, `average(scores)` and `letter_grade(avg)`.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
```python
def is_palindrome(text):
    cleaned = text.replace(" ", "").lower()
    return cleaned == cleaned[::-1]

print(is_palindrome("Never odd or even"))   # True
print(is_palindrome("Hello"))               # False
```
:::

::: details Solution 2
```python
def factorial(n):
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result

print(factorial(5))   # 120
print(factorial(0))   # 1
```
:::

::: details Solution 3
```python
def stats(*numbers):
    count = len(numbers)
    total = sum(numbers)
    average = total / count if count else 0
    return count, total, average

print(stats(4, 8, 15, 16, 23, 42))   # (6, 108, 18.0)
```
:::

::: details Solution 4
```python
def get_scores():
    scores = []
    while True:
        text = input("Score (or 'done'): ")
        if text == "done" or not text.isdigit():
            break
        scores.append(int(text))
    return scores

def average(scores):
    return sum(scores) / len(scores) if scores else 0

def letter_grade(avg):
    if avg >= 80:
        return "A"
    elif avg >= 65:
        return "B"
    elif avg >= 50:
        return "C"
    return "F"

scores = get_scores()
avg = average(scores)
print(f"Average: {avg:.1f} → grade {letter_grade(avg)}")
```
:::
