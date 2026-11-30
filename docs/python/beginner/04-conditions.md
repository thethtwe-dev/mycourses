# Conditions

Conditions let your program make decisions.

## if / elif / else

```python
score = 72

if score >= 80:
    print("Grade A")
elif score >= 60:
    print("Grade B")
elif score >= 40:
    print("Grade C")
else:
    print("Fail")
```

::: warning Indentation matters
Python uses **indentation** (4 spaces) to group code into blocks. Code with the wrong indentation either fails or does the wrong thing.
:::

Python checks the conditions from top to bottom and runs **only the first** block that is `True`.

## Combining conditions

```python
age = 25
has_id = True

if age >= 18 and has_id:
    print("You may enter")

if not has_id:
    print("Please bring your ID")
```

## Truthy and falsy values

In a condition, these values count as `False`: `False`, `None`, `0`, `0.0`, `""`, `[]`, `{}`, `set()`. Everything else counts as `True`.

```python
name = input("Name: ")
if name:                 # same as: if name != ""
    print(f"Hi {name}")
else:
    print("You didn't type a name")
```

## Conditional expression (ternary)

A short form for choosing between two values:

```python
age = 16
status = "adult" if age >= 18 else "minor"
print(status)   # minor
```

## match statement

`match` (Python 3.10+) compares a value against several patterns. It is cleaner than a long `elif` chain.

```python
command = "stop"

match command:
    case "start":
        print("Starting...")
    case "stop" | "quit":
        print("Stopping...")
    case _:
        print("Unknown command")   # _ matches anything
```

`match` can also unpack data:

```python
point = (0, 5)

match point:
    case (0, 0):
        print("Origin")
    case (0, y):
        print(f"On the Y axis at {y}")
    case (x, 0):
        print(f"On the X axis at {x}")
    case (x, y):
        print(f"Point at {x}, {y}")
```

## Exercises

1. Ask for a number and print whether it is positive, negative, or zero, and whether it is even or odd.
2. Ask for a year and print whether it is a **leap year**. (Divisible by 4, except years divisible by 100 — unless also divisible by 400.)
3. Build a tiny calculator: ask for two numbers and an operator (`+ - * /`) and use `match` to print the result. Handle division by zero with an `if`.
