# Decorator များ

**Decorator** က function ရဲ့ ကိုယ်ပိုင် code ကို မပြင်ဘဲ function ကို အုပ်ပြီး အပြုအမူအသစ် ထပ်ထည့်ပေးပါတယ် — logging၊ အချိန်တိုင်းခြင်း၊ caching၊ ခွင့်ပြုချက် စစ်ခြင်း စတာတွေပါ။

## အယူအဆ

Closure ကို ပြန်သတိရပါ: function တစ်ခုက နောက် function တစ်ခုကို ပြန်ပေးနိုင်ပါတယ်။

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

`@` ရေးနည်းက အဲဒီအတိုင်းပဲ လုပ်ပေးပါတယ်:

```python
@shout
def greet(name):
    return f"hello {name}"
```

## ဘယ် function မှာမဆို သုံးလို့ရတဲ့ decorator

Wrapper က ဘယ် function နဲ့မဆို အလုပ်လုပ်အောင် `*args, **kwargs` ကို သုံးပါ။ အုပ်ထားတဲ့ function က သူ့နာမည်နဲ့ docstring ကို ဆက်ထိန်းထားနိုင်အောင် `functools.wraps` ကို သုံးပါ။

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

::: warning `@functools.wraps` ကို အမြဲ သုံးပါ
မသုံးရင် `slow_sum.__name__` က `"wrapper"` ဖြစ်သွားပြီး debugging tool တွေနဲ့ documentation တွေကို ရှုပ်ထွေးစေပါတယ်။
:::

## Argument ပါတဲ့ decorator များ

နောက်ထပ် အလွှာတစ်ထပ် ထည့်ပါ: **decorator ကို ပြန်ပေးတဲ့** function တစ်ခု။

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

## Decorator တွေကို အထပ်ထပ် သုံးခြင်း

Decorator တွေကို အောက်ကနေ အပေါ်ကို အစဉ်လိုက် သက်ရောက်စေပါတယ်:

```python
@timer
@retry(times=3)
def fetch_data():
    ...
# same as: fetch_data = timer(retry(times=3)(fetch_data))
```

## State ကို မှတ်ထားတဲ့ decorator များ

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

## တွေ့ရမယ့် built-in decorator များ

| Decorator | ရည်ရွယ်ချက် |
|---|---|
| `@functools.lru_cache` / `@functools.cache` | ရလဒ်တွေကို မှတ်ထားခြင်း (memoize) |
| `@property` | Method ကို attribute လို သုံးခြင်း (OOP course ကို ကြည့်ပါ) |
| `@staticmethod`, `@classmethod` | Instance မလိုတဲ့ method များ |
| `@dataclass` | Class အတွက် ထပ်ခါထပ်ခါ ရေးရမယ့် code ကို ထုတ်ပေးခြင်း (နောက်သင်ခန်းစာများ) |
| `@pytest.fixture` | Test setup |

Web framework တွေက decorator တွေကို အများကြီး သုံးပါတယ်၊ ဥပမာ FastAPI မှာ `@app.get("/users")`။

## လေ့ကျင့်ခန်းများ

1. Function နာမည်၊ သူ့ argument တွေနဲ့ return value ကို print ထုတ်ပေးတဲ့ `@log_calls` decorator ကို ရေးပါ။
2. ကိန်း argument တစ်ခုခုက အနုတ်ဖြစ်နေရင် `ValueError` ထုတ်တဲ့ `@require_positive` ကို ရေးပါ။
3. `seconds` စက္ကန့်အတွင်း function ကို `calls` ကြိမ်ထက် ပိုခေါ်ရင် error ထုတ်တဲ့ `@rate_limit(calls, seconds)` ကို ရေးပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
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

::: details အဖြေ ၂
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

::: details အဖြေ ၃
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
