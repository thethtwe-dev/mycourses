# Data Types & Operators

## Core data types

| Type | Example | Description |
|---|---|---|
| `int` | `42`, `-7` | Whole numbers (no size limit) |
| `float` | `3.14`, `-0.5` | Decimal numbers |
| `str` | `"hello"` | Text |
| `bool` | `True`, `False` | Yes / no values |
| `None` | `None` | "No value" |

```python
print(type(42))       # <class 'int'>
print(type(3.14))     # <class 'float'>
print(type("hi"))     # <class 'str'>
print(type(True))     # <class 'bool'>
print(type(None))     # <class 'NoneType'>
```

## Arithmetic operators

```python
a, b = 17, 5

print(a + b)    # 22   addition
print(a - b)    # 12   subtraction
print(a * b)    # 85   multiplication
print(a / b)    # 3.4  division (always returns float)
print(a // b)   # 3    floor division
print(a % b)    # 2    remainder (modulo)
print(a ** 2)   # 289  power
```

::: tip When is `%` useful?
`n % 2 == 0` checks whether a number is even. `n % 10` gives the last digit.
:::

## Assignment shortcuts

```python
score = 10
score += 5    # same as score = score + 5  → 15
score *= 2    # → 30
score -= 1    # → 29
```

## Comparison operators

Comparisons return a `bool`.

```python
x = 10
print(x == 10)   # True   equal
print(x != 3)    # True   not equal
print(x > 5)     # True
print(x <= 9)    # False
print(1 < x < 20)  # True  — Python allows chained comparisons
```

## Logical operators

```python
age = 20
has_ticket = True

print(age >= 18 and has_ticket)   # True — both must be True
print(age < 13 or has_ticket)     # True — at least one True
print(not has_ticket)             # False
```

## Type conversion

```python
int("42")       # 42
float("3.5")    # 3.5
str(100)        # "100"
int(3.99)       # 3   (cuts off the decimal, does not round)
round(3.99)     # 4
bool(0)         # False — 0, "", [], None are "falsy"
bool("hi")      # True
```

A common case: `input()` returns a string, so convert it before doing math.

```python
age = int(input("Your age: "))
print(f"Next year you will be {age + 1}")
```

::: warning
`int("hello")` raises a `ValueError`. You will learn how to handle errors in the Intermediate level.
:::

## Floating-point surprise

```python
print(0.1 + 0.2)   # 0.30000000000000004
```

Computers store decimals in binary, so some values are not exact. For money, use the `decimal` module or store amounts in cents as `int`.

## Exercises

1. Ask the user for two numbers and print their sum, difference, product and quotient.
2. Ask for a number of seconds and print it as `H hours M minutes S seconds` using `//` and `%`.
3. Ask for a temperature in Celsius and convert it to Fahrenheit: `F = C * 9 / 5 + 32`.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
```python
a = float(input("First number: "))
b = float(input("Second number: "))

print("Sum:", a + b)
print("Difference:", a - b)
print("Product:", a * b)
if b != 0:
    print("Quotient:", a / b)
else:
    print("Quotient: cannot divide by zero")
```
:::

::: details Solution 2
```python
total = int(input("Seconds: "))
hours = total // 3600
minutes = (total % 3600) // 60
seconds = total % 60
print(f"{hours} hours {minutes} minutes {seconds} seconds")
# 3725 → 1 hours 2 minutes 5 seconds
```
:::

::: details Solution 3
```python
c = float(input("Temperature in °C: "))
f = c * 9 / 5 + 32
print(f"{c}°C = {f:.1f}°F")
```
:::
