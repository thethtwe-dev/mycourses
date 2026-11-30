# Type Hint များ

Python က dynamically typed language ဖြစ်ပေမဲ့ code က ဘယ် type တွေကို မျှော်လင့်ထားလဲဆိုတာ ဖော်ပြဖို့ **type hint** တွေ ထည့်လို့ ရပါတယ်။ Run နေချိန်မှာ Python ကိုယ်တိုင်က သူတို့ကို လျစ်လျူရှုပါတယ် — ဒါပေမဲ့ editor တွေနဲ့ **mypy** လို tool တွေက code မ run ခင်ကတည်းက bug တွေကို ဖမ်းဖို့ သုံးပါတယ်။

```python
def greet(name: str, times: int = 1) -> str:
    return ("Hello, " + name + "! ") * times
```

- `name: str` — parameter က string ဖြစ်သင့်တယ်
- `-> str` — function က string ကို ပြန်ပေးတယ်

## အခြေခံ type များ

```python
age: int = 25
price: float = 9.99
name: str = "Su"
active: bool = True
```

## Collection များ

```python
scores: list[int] = [90, 85]
point: tuple[int, int] = (3, 4)
prices: dict[str, float] = {"apple": 0.5}
tags: set[str] = {"python", "go"}

# a tuple of any length
values: tuple[int, ...] = (1, 2, 3)
```

## Optional နဲ့ union type များ

```python
def find_user(user_id: int) -> str | None:
    """Return the user's name, or None if not found."""
    users = {1: "Aung", 2: "Su"}
    return users.get(user_id)

def to_text(value: int | float) -> str:
    return f"{value:.2f}"
```

::: info ရေးဟန်အဟောင်း
Code အဟောင်းတွေမှာ `typing` module က `Optional[str]` နဲ့ `Union[int, float]` ကို တွေ့ရပါလိမ့်မယ်။ `str | None` (Python 3.10+) နဲ့ အဓိပ္ပာယ် အတူတူပါပဲ။
:::

## Callable

Function ဖြစ်တဲ့ parameter တွေအတွက်:

```python
from collections.abc import Callable

def apply_twice(func: Callable[[int], int], x: int) -> int:
    return func(func(x))
```

## Type alias များ

ရှည်လျားတဲ့ type တွေကို နာမည်တိုတို ပေးပါ:

```python
type Matrix = list[list[float]]   # Python 3.12+

def transpose(m: Matrix) -> Matrix:
    return [list(row) for row in zip(*m)]
```

Python version အဟောင်းတွေမှာ `Matrix = list[list[float]]` လို့ ရေးပါ။

## TypedDict — type သတ်မှတ်ထားတဲ့ dictionary များ

```python
from typing import TypedDict

class User(TypedDict):
    name: str
    age: int

def describe(user: User) -> str:
    return f"{user['name']} ({user['age']})"
```

## mypy နဲ့ type စစ်ခြင်း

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

::: tip Type hint ကို ဘယ်အချိန် သုံးမလဲ
- ကိုယ်ဆက်ထိန်းသိမ်းမယ့် project တွေမှာ function parameter နဲ့ return value တွေကို အမြဲ ထည့်ပါ။
- `count = 0` လို ရှင်းနေတဲ့ local variable တွေအတွက်တော့ မလိုပါဘူး။
- သူတို့က editor ရဲ့ autocomplete ကိုလည်း အများကြီး ပိုတော်စေပါတယ်။
:::

## လေ့ကျင့်ခန်းများ

1. Function သင်ခန်းစာမှာ ရေးခဲ့တဲ့ function တွေကို type hint ထည့်ပြီး အဲဒီ file ပေါ်မှာ `mypy` ကို run ပါ။
2. List ဗလာဆိုရင် `None` ပြန်ပေးတဲ့ `average(numbers: list[float]) -> float | None` ကို ရေးပါ။
3. `Product` `TypedDict` တစ်ခု သတ်မှတ်ပြီး `total_price(cart: list[Product]) -> float` ကို ရေးပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```python
def is_palindrome(text: str) -> bool:
    cleaned = text.replace(" ", "").lower()
    return cleaned == cleaned[::-1]

def factorial(n: int) -> int:
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result

def stats(*numbers: float) -> tuple[int, float, float]:
    count = len(numbers)
    total = sum(numbers)
    return count, total, total / count if count else 0.0
```

```bash
pip install mypy
mypy functions.py
# Success: no issues found in 1 source file
```
:::

::: details အဖြေ ၂
```python
def average(numbers: list[float]) -> float | None:
    if not numbers:
        return None
    return sum(numbers) / len(numbers)

print(average([1, 2, 3]))   # 2.0
print(average([]))          # None
```
:::

::: details အဖြေ ၃
```python
from typing import TypedDict

class Product(TypedDict):
    name: str
    price: float
    quantity: int

def total_price(cart: list[Product]) -> float:
    return sum(item["price"] * item["quantity"] for item in cart)

cart: list[Product] = [
    {"name": "Tea", "price": 1500, "quantity": 2},
    {"name": "Cake", "price": 2500, "quantity": 1},
]
print(total_price(cart))   # 5500
```
:::
