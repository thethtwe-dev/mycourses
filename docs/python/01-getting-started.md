# 1. Getting Started with Python

## Installing Python

Download the latest version from [python.org](https://www.python.org/downloads/) and install it.

::: tip Windows users
During installation, don't forget to tick **"Add Python to PATH"**.
:::

Check that it installed correctly by running this in your terminal:

```bash
python3 --version
```

## Your first program

Create a file named `hello.py` and write:

```python
print("Hello, Python!")
```

Run it:

```bash
python3 hello.py
```

Output:

```
Hello, Python!
```

## Variables

A variable is a name that stores a piece of data. In Python you don't need to declare the type.

```python
name = "ThetHtwe"     # str (text)
age = 25              # int (whole number)
height = 5.8          # float (decimal number)
is_student = True     # bool (True / False)

print(f"My name is {name}. I am {age} years old.")
```

::: info f-strings
Put an `f` before a string, and any variable inside `{}` is replaced with its value.
:::

## Exercises

1. Store your name and your hometown in two variables and print them using an f-string.
2. Use the `type()` function to print the type of each variable.
