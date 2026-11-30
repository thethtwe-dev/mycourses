# pytest နဲ့ Test ရေးခြင်း

Test ဆိုတာ ကိုယ့် code ကို စစ်ပေးတဲ့ code ပါ။ Test တွေရှိရင် ယုံကြည်စိတ်ချစွာ ပြင်လို့ရပါတယ် — တစ်ခုခု ပျက်သွားရင် test က ချက်ချင်း ပြောပြပါတယ်။

## Setup

```bash
pip install pytest
```

## ပထမဆုံး test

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

Test အားလုံးကို run ပါ:

```bash
pytest
```

```
test_calc.py ...                       [100%]
3 passed in 0.01s
```

pytest က `test_*.py` လို့ နာမည်ပေးထားတဲ့ file တွေနဲ့ `test_*` လို့ နာမည်ပေးထားတဲ့ function တွေကို အလိုအလျောက် ရှာတွေ့ပါတယ်။

## assert ဘယ်လိုအလုပ်လုပ်လဲ

`assert condition` က condition `True` ဖြစ်ရင် ဘာမှမလုပ်ပါဘူး၊ `False` ဖြစ်ရင်တော့ test ကို fail ဖြစ်စေပါတယ်။ ဘာက ကွာနေလဲဆိုတာ pytest က အသေးစိတ် ပြပေးပါတယ်:

```
>       assert add(2, 2) == 5
E       assert 4 == 5
```

## Parametrized test များ

Test တစ်ခုတည်းကို input အမျိုးမျိုးနဲ့ run ခြင်း:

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

## Fixture — ပြန်သုံးလို့ရတဲ့ setup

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

Test တစ်ခုချင်းစီက `cart` **အသစ်** ကို ရတာမို့ test တွေ တစ်ခုနဲ့တစ်ခု မထိခိုက်ပါဘူး။

## Floating-point နှိုင်းယှဉ်ခြင်း

```python
def test_float():
    assert 0.1 + 0.2 == pytest.approx(0.3)
```

## အသုံးဝင်တဲ့ command များ

```bash
pytest -v                  # verbose: show each test name
pytest -k divide           # run only tests whose name contains "divide"
pytest -x                  # stop at the first failure
pytest --lf                # re-run only the tests that failed last time
```

## Test ကောင်းတစ်ခုမှာ ဘာတွေရှိရမလဲ?

- **Test တစ်ခုမှာ အယူအဆ တစ်ခု** — ဘာကို စစ်လဲဆိုတာ နာမည်က ပြောပြရမယ်: `test_withdraw_more_than_balance_raises`။
- **Edge case** တွေကို စစ်ပါ: input ဗလာ၊ သုည၊ အနုတ်ကိန်း၊ အရမ်းကြီးတဲ့ value များ။
- Test တွေက **မြန်** ရမယ်၊ **သီးခြားလွတ်လပ်** ရမယ် — ဘယ် test မှ တခြား test က အရင် run ထားမှ အလုပ်လုပ်တာမျိုး မဖြစ်ရပါဘူး။

::: tip Test-Driven Development (TDD)
Fail ဖြစ်တဲ့ test ကို အရင်ရေး → pass ဖြစ်ရုံလောက် code ကို ရေး → code ကို သန့်ရှင်းအောင် ပြင်။ ထပ်ခါထပ်ခါ လုပ်ပါ။
:::

## လေ့ကျင့်ခန်းများ

1. `is_palindrome` function အတွက် string ဗလာနဲ့ စာလုံးအကြီးအသေး ရောနေတာတွေပါ ပါဝင်တဲ့ test တွေ ရေးပါ။
2. `deposit` နဲ့ `withdraw` ပါတဲ့ `BankAccount` class တစ်ခုနဲ့ balance တွေ၊ error တွေကို စစ်တဲ့ test တွေ ရေးပါ။
3. TDD ကို စမ်းကြည့်ပါ: `fizzbuzz(n)` အတွက် test တွေကို အရင်ရေးပြီးမှ function ကို ရေးပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
<!-- check: file=palindrome.py -->
```python
# palindrome.py
def is_palindrome(text: str) -> bool:
    cleaned = text.replace(" ", "").lower()
    return cleaned == cleaned[::-1]
```

<!-- check: file=test_palindrome.py -->
```python
# test_palindrome.py
import pytest
from palindrome import is_palindrome

@pytest.mark.parametrize("text, expected", [
    ("", True),
    ("a", True),
    ("racecar", True),
    ("Level", True),
    ("Never odd or even", True),
    ("hello", False),
])
def test_is_palindrome(text, expected):
    assert is_palindrome(text) == expected
```
:::

::: details အဖြေ ၂
<!-- check: file=bank.py -->
```python
# bank.py
class InsufficientFundsError(Exception):
    pass

class BankAccount:
    def __init__(self, balance: float = 0):
        self.balance = balance

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Deposit must be positive")
        self.balance += amount

    def withdraw(self, amount: float) -> None:
        if amount > self.balance:
            raise InsufficientFundsError("Not enough money")
        self.balance -= amount
```

<!-- check: file=test_bank.py -->
```python
# test_bank.py
import pytest
from bank import BankAccount, InsufficientFundsError

@pytest.fixture
def account():
    return BankAccount(100)

def test_deposit_increases_balance(account):
    account.deposit(50)
    assert account.balance == 150

def test_negative_deposit_raises(account):
    with pytest.raises(ValueError):
        account.deposit(-10)

def test_withdraw_decreases_balance(account):
    account.withdraw(30)
    assert account.balance == 70

def test_overdraw_raises_and_keeps_balance(account):
    with pytest.raises(InsufficientFundsError):
        account.withdraw(500)
    assert account.balance == 100
```
:::

::: details အဖြေ ၃
အဆင့် ၁ — test တွေကို အရင်ရေးပါ (`fizzbuzz` မရှိသေးတာမို့ fail ဖြစ်ပါလိမ့်မယ်):

<!-- check: file=test_fizzbuzz.py -->
```python
# test_fizzbuzz.py
import pytest
from fizzbuzz import fizzbuzz

@pytest.mark.parametrize("n, expected", [
    (1, "1"), (2, "2"), (3, "Fizz"), (5, "Buzz"),
    (6, "Fizz"), (10, "Buzz"), (15, "FizzBuzz"), (30, "FizzBuzz"),
])
def test_fizzbuzz(n, expected):
    assert fizzbuzz(n) == expected
```

အဆင့် ၂ — pass ဖြစ်ရုံလောက် code ကို ရေးပါ:

<!-- check: file=fizzbuzz.py -->
```python
# fizzbuzz.py
def fizzbuzz(n: int) -> str:
    if n % 15 == 0:
        return "FizzBuzz"
    if n % 3 == 0:
        return "Fizz"
    if n % 5 == 0:
        return "Buzz"
    return str(n)
```
:::
