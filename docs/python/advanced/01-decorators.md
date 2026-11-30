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
