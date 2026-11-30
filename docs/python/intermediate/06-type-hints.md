# Type Hints

Python is dynamically typed, but you can add **type hints** to describe what types your code expects. Python itself ignores them at runtime — but editors and tools like **mypy** use them to catch bugs before you run the code.

```python
def greet(name: str, times: int = 1) -> str:
    return ("Hello, " + name + "! ") * times
```

- `name: str` — the parameter should be a string
- `-> str` — the function returns a string

## Basic types

```python
age: int = 25
price: float = 9.99
name: str = "Su"
active: bool = True
```

## Collections

```python
scores: list[int] = [90, 85]
point: tuple[int, int] = (3, 4)
prices: dict[str, float] = {"apple": 0.5}
tags: set[str] = {"python", "go"}

# a tuple of any length
values: tuple[int, ...] = (1, 2, 3)
```

## Optional and union types

```python
def find_user(user_id: int) -> str | None:
    """Return the user's name, or None if not found."""
    users = {1: "Aung", 2: "Su"}
    return users.get(user_id)

def to_text(value: int | float) -> str:
    return f"{value:.2f}"
```

::: info Older syntax
In older code you will see `Optional[str]` and `Union[int, float]` from the `typing` module. `str | None` (Python 3.10+) means the same thing.
:::

## Callable

For parameters that are functions:

```python
from collections.abc import Callable

def apply_twice(func: Callable[[int], int], x: int) -> int:
    return func(func(x))
```

## Type aliases

Give long types a short name:

```python
type Matrix = list[list[float]]   # Python 3.12+

def transpose(m: Matrix) -> Matrix:
    return [list(row) for row in zip(*m)]
```

On older Python versions write `Matrix = list[list[float]]`.

## TypedDict — typed dictionaries

```python
from typing import TypedDict

class User(TypedDict):
    name: str
    age: int

def describe(user: User) -> str:
    return f"{user['name']} ({user['age']})"
```

## Checking types with mypy

```bash
pip install mypy
mypy main.py
```

<!-- check: error -->
```python
def add(a: int, b: int) -> int:
    return a + b

add("1", 2)   # mypy: Argument 1 to "add" has incompatible type "str"; expected "int"
```

::: tip When to use type hints
- Always on function parameters and return values in projects you will maintain.
- Not necessary for obvious local variables like `count = 0`.
- They also make your editor's autocomplete much smarter.
:::

## Exercises

1. Add type hints to the functions you wrote in the Functions lesson, then run `mypy` on the file.
2. Write `average(numbers: list[float]) -> float | None` that returns `None` for an empty list.
3. Define a `Product` `TypedDict` and write `total_price(cart: list[Product]) -> float`.
