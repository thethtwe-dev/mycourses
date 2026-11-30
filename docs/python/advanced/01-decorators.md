# Decorators

A **decorator** wraps a function to add behaviour — logging, timing, caching, access checks — without changing the function's own code.

## The idea

Remember closures: a function can return another function.

```python
def shout(func):
    def wrapper(text):
        return func(text).upper() + "!"
    return wrapper

def greet(name):
    return f"hello {name}"

greet = shout(greet)      # wrap it
print(greet("aung"))      # HELLO AUNG!
```

The `@` syntax does the same thing:

```python
@shout
def greet(name):
    return f"hello {name}"
```

## A general-purpose decorator

Use `*args, **kwargs` so the wrapper works with any function, and `functools.wraps` so the wrapped function keeps its name and docstring.

```python
import functools
import time

def timer(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"{func.__name__} took {elapsed:.4f}s")
        return result
    return wrapper

@timer
def slow_sum(n):
    return sum(range(n))

slow_sum(10_000_000)   # slow_sum took 0.2154s
```

::: warning Always use `@functools.wraps`
Without it, `slow_sum.__name__` would be `"wrapper"`, which confuses debugging tools and documentation.
:::

## Decorators with arguments

Add one more layer: a function that **returns a decorator**.

```python
import functools

def retry(times):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    print(f"Attempt {attempt} failed: {e}")
            raise RuntimeError(f"{func.__name__} failed after {times} attempts")
        return wrapper
    return decorator

@retry(times=3)
def fetch_data():
    import random
    if random.random() < 0.7:
        raise ConnectionError("network down")
    return "data"
```

## Stacking decorators

Decorators are applied from the bottom up:

```python
@timer
@retry(times=3)
def fetch_data():
    ...
# same as: fetch_data = timer(retry(times=3)(fetch_data))
```

## Decorators that keep state

```python
import functools

def count_calls(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.calls += 1
        return func(*args, **kwargs)
    wrapper.calls = 0
    return wrapper

@count_calls
def hello():
    print("hi")

hello(); hello()
print(hello.calls)   # 2
```

## Built-in decorators you will meet

| Decorator | Purpose |
|---|---|
| `@functools.lru_cache` / `@functools.cache` | Memoize results |
| `@property` | Use a method like an attribute (see the OOP course) |
| `@staticmethod`, `@classmethod` | Methods that don't need an instance |
| `@dataclass` | Generate class boilerplate (next lessons) |
| `@pytest.fixture` | Test setup |

Web frameworks use decorators heavily, for example `@app.get("/users")` in FastAPI.

## Exercises

1. Write a `@log_calls` decorator that prints the function name, its arguments and its return value.
2. Write `@require_positive` that raises `ValueError` if any numeric argument is negative.
3. Write `@rate_limit(calls, seconds)` that raises an error if the function is called more than `calls` times within `seconds`.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
```python
import functools

def log_calls(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        params = [repr(a) for a in args] + [f"{k}={v!r}" for k, v in kwargs.items()]
        result = func(*args, **kwargs)
        print(f"{func.__name__}({', '.join(params)}) -> {result!r}")
        return result
    return wrapper

@log_calls
def add(a, b=0):
    return a + b

add(2, b=3)   # add(2, b=3) -> 5
```
:::

::: details Solution 2
```python
import functools

def require_positive(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        for value in [*args, *kwargs.values()]:
            if isinstance(value, (int, float)) and value < 0:
                raise ValueError(f"{func.__name__} got a negative value: {value}")
        return func(*args, **kwargs)
    return wrapper

@require_positive
def area(w, h):
    return w * h

print(area(3, 4))   # 12
try:
    area(3, -4)
except ValueError as e:
    print(e)        # area got a negative value: -4
```
:::

::: details Solution 3
```python
import functools
import time
from collections import deque

class RateLimitError(Exception):
    pass

def rate_limit(calls, seconds):
    def decorator(func):
        history = deque()           # timestamps of recent calls

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            now = time.monotonic()
            while history and now - history[0] > seconds:
                history.popleft()   # forget calls outside the window
            if len(history) >= calls:
                raise RateLimitError(f"max {calls} calls per {seconds}s")
            history.append(now)
            return func(*args, **kwargs)
        return wrapper
    return decorator

@rate_limit(calls=2, seconds=1)
def ping():
    return "pong"

print(ping(), ping())
try:
    ping()
except RateLimitError as e:
    print(e)        # max 2 calls per 1s
```
:::
