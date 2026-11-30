# Error Handling

Errors that happen while a program runs are called **exceptions**. If you don't handle them, the program crashes.

<!-- check: error -->
```python
int("abc")       # ValueError
10 / 0           # ZeroDivisionError
[1, 2][5]        # IndexError
{"a": 1}["b"]    # KeyError
open("nope.txt") # FileNotFoundError
```

## try / except

```python
try:
    age = int(input("Age: "))
    print(f"Next year: {age + 1}")
except ValueError:
    print("Please type a number.")
```

### Catching several exceptions

```python
def safe_divide(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        print("Cannot divide by zero")
    except TypeError:
        print("Both values must be numbers")
    return None
```

### Getting the error object

```python
try:
    int("abc")
except ValueError as e:
    print(f"Error: {e}")   # Error: invalid literal for int() with base 10: 'abc'
```

## else and finally

```python
try:
    f = open("data.txt")
except FileNotFoundError:
    print("File not found")
else:
    # runs only if NO exception happened
    print(f.read())
    f.close()
finally:
    # ALWAYS runs — good for cleanup
    print("Done")
```

## Raising exceptions

Use `raise` when your function receives something it cannot handle.

```python
def withdraw(balance, amount):
    if amount <= 0:
        raise ValueError("Amount must be positive")
    if amount > balance:
        raise ValueError("Insufficient funds")
    return balance - amount
```

## Custom exceptions

Create your own exception classes for errors specific to your program:

```python
class InsufficientFundsError(Exception):
    """Raised when an account does not have enough money."""

def withdraw(balance, amount):
    if amount > balance:
        raise InsufficientFundsError(f"Need {amount}, have {balance}")
    return balance - amount

try:
    withdraw(100, 500)
except InsufficientFundsError as e:
    print(e)
```

## Good practices

::: danger Don't catch everything silently
```python
try:
    do_something()
except:          # ❌ hides ALL errors, even typos and Ctrl+C
    pass
```
:::

- Catch the **specific** exception you expect.
- Keep the `try` block **small** — only the line(s) that can fail.
- Don't use exceptions for normal control flow when a simple `if` works.
- If you can't handle an error properly, let it propagate (or re-raise with `raise`).

## EAFP vs LBYL

Python style often prefers **EAFP** — "Easier to Ask Forgiveness than Permission":

<!-- check: skip -->
```python
# LBYL — Look Before You Leap
if "email" in user:
    send(user["email"])

# EAFP — just try it
try:
    send(user["email"])
except KeyError:
    print("No email")
```

Both are fine. EAFP is useful when checking first is expensive or racy (e.g. files that might be deleted between the check and the use).

## Exercises

1. Write `get_int(prompt)` that keeps asking until the user enters a valid integer.
2. Write a function that reads a number from a file and handles `FileNotFoundError` and `ValueError` with friendly messages.
3. Create a `BankAccount` flow with a custom `InsufficientFundsError` and a `NegativeAmountError`.
