# Getting Started

## Installing Python

Download the latest version from [python.org](https://www.python.org/downloads/) and install it.

::: tip Windows users
During installation, tick **"Add Python to PATH"**.
:::

Check that it installed correctly:

```bash
python3 --version
```

::: info python vs python3
On macOS and Linux the command is usually `python3`. On Windows it is usually `python` or `py`.
:::

## Your first program

Create a file named `hello.py`:

```python
print("Hello, Python!")
```

Run it:

```bash
python3 hello.py
```

```
Hello, Python!
```

## The interactive shell (REPL)

Type `python3` with no file name to open an interactive shell. Every line runs immediately — great for quick experiments:

```
>>> 2 + 3
5
>>> "hi" * 3
'hihihi'
>>> exit()
```

## Comments

Anything after `#` is ignored by Python. Use comments to explain *why* the code does something.

```python
# This is a comment
print("Comments are not executed")  # comment at the end of a line
```

## Variables

A variable is a name that stores a value. Python figures out the type for you.

```python
name = "ThetHtwe"     # str   (text)
age = 25              # int   (whole number)
height = 5.8          # float (decimal number)
is_student = True     # bool  (True / False)

print(f"My name is {name}. I am {age} years old.")
```

::: info f-strings
Put `f` before a string and any expression inside `{}` is replaced with its value.
:::

### Naming rules

- Use letters, digits and `_`, but don't start with a digit: `user_1` ✅ `1user` ❌
- Names are case-sensitive: `age` and `Age` are different
- By convention, Python uses `snake_case`: `total_price`, `first_name`

## Reading input

`input()` reads a line of text typed by the user. It always returns a **string**.

```python
name = input("What is your name? ")
print(f"Hello, {name}!")
```

## Exercises

1. Store your name and your hometown in two variables and print them with an f-string.
2. Use `type()` to print the type of each variable, e.g. `print(type(age))`.
3. Ask the user for their favourite food with `input()` and print `"I like <food> too!"`.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
```python
name = "Su Su"
hometown = "Mandalay"
print(f"My name is {name} and I'm from {hometown}.")
```
:::

::: details Solution 2
```python
name = "Su Su"
age = 20
height = 5.4
is_student = True

print(type(name))        # <class 'str'>
print(type(age))         # <class 'int'>
print(type(height))      # <class 'float'>
print(type(is_student))  # <class 'bool'>
```
:::

::: details Solution 3
```python
food = input("What's your favourite food? ")
print(f"I like {food} too!")
```
:::
