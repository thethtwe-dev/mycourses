# Testing with pytest

Tests are code that checks your code. With tests you can change things confidently — if something breaks, a test tells you right away.

## Setup

```bash
pip install pytest
```

## Your first test

<!-- check: file=calc.py -->
```python
# calc.py
def add(a, b):
    return a + b

def divide(a, b):
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b
```

<!-- check: file=test_calc.py -->
```python
# test_calc.py
import pytest
from calc import add, divide

def test_add():
    assert add(2, 3) == 5
    assert add(-1, 1) == 0

def test_divide():
    assert divide(10, 2) == 5

def test_divide_by_zero():
    with pytest.raises(ValueError):
        divide(1, 0)
```

Run all tests:

```bash
pytest
```

```
test_calc.py ...                       [100%]
3 passed in 0.01s
```

pytest finds files named `test_*.py` and functions named `test_*` automatically.

## How assert works

`assert condition` does nothing if the condition is `True`, and fails the test if it is `False`. pytest shows a detailed message explaining what was different:

```
>       assert add(2, 2) == 5
E       assert 4 == 5
```

## Parametrized tests

Run the same test with many inputs:

<!-- check: file=test_calc_param.py -->
```python
import pytest
from calc import add

@pytest.mark.parametrize("a, b, expected", [
    (1, 2, 3),
    (0, 0, 0),
    (-5, 5, 0),
    (2.5, 2.5, 5.0),
])
def test_add_many(a, b, expected):
    assert add(a, b) == expected
```

## Fixtures — reusable setup

<!-- check: file=test_cart.py -->
```python
import pytest

class Cart:
    def __init__(self):
        self.items = []
    def add(self, name, price):
        self.items.append((name, price))
    def total(self):
        return sum(price for _, price in self.items)

@pytest.fixture
def cart():
    c = Cart()
    c.add("apple", 500)
    c.add("mango", 1200)
    return c

def test_total(cart):
    assert cart.total() == 1700

def test_add_item(cart):
    cart.add("lime", 100)
    assert len(cart.items) == 3
```

Each test receives a **fresh** `cart`, so tests don't affect each other.

## Floating-point comparisons

```python
def test_float():
    assert 0.1 + 0.2 == pytest.approx(0.3)
```

## Useful commands

```bash
pytest -v                  # verbose: show each test name
pytest -k divide           # run only tests whose name contains "divide"
pytest -x                  # stop at the first failure
pytest --lf                # re-run only the tests that failed last time
```

## What makes a good test?

- **One idea per test** — the name says what it checks: `test_withdraw_more_than_balance_raises`.
- Test **edge cases**: empty input, zero, negative numbers, very large values.
- Tests should be **fast** and **independent** — no test should depend on another one running first.

::: tip Test-Driven Development (TDD)
Write a failing test first → write just enough code to make it pass → clean up the code. Repeat.
:::

## Exercises

1. Write tests for your `is_palindrome` function, including empty strings and mixed case.
2. Write a `BankAccount` class with `deposit` and `withdraw`, and tests that check balances and errors.
3. Try TDD: write tests for `fizzbuzz(n)` first, then implement it.
