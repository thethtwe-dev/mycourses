# Error ကိုင်တွယ်ခြင်း

Program run နေတုန်း ဖြစ်တဲ့ error တွေကို **exception** လို့ ခေါ်ပါတယ်။ မကိုင်တွယ်ရင် program က ရပ်သွား (crash) ပါတယ်။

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

### Exception အမျိုးမျိုးကို ဖမ်းခြင်း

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

### Error object ကို ယူခြင်း

```python
try:
    int("abc")
except ValueError as e:
    print(f"Error: {e}")   # Error: invalid literal for int() with base 10: 'abc'
```

## else နဲ့ finally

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

## Exception ထုတ်ခြင်း (raise)

Function က ကိုင်တွယ်လို့ မရတဲ့ အရာတစ်ခု ရလာရင် `raise` ကို သုံးပါ။

```python
def withdraw(balance, amount):
    if amount <= 0:
        raise ValueError("Amount must be positive")
    if amount > balance:
        raise ValueError("Insufficient funds")
    return balance - amount
```

## ကိုယ်ပိုင် exception များ

ကိုယ့် program နဲ့ သီးသန့်ဆိုင်တဲ့ error တွေအတွက် ကိုယ်ပိုင် exception class တွေ ဆောက်ပါ:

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

## ကောင်းမွန်တဲ့ အလေ့အကျင့်များ

::: danger အားလုံးကို တိတ်တိတ်လေး မဖမ်းပါနဲ့
```python
try:
    do_something()
except:          # ❌ hides ALL errors, even typos and Ctrl+C
    pass
```
:::

- မျှော်လင့်ထားတဲ့ exception **အတိအကျ** ကိုပဲ ဖမ်းပါ။
- `try` block ကို **သေးသေး** ထားပါ — fail ဖြစ်နိုင်တဲ့ စာကြောင်း(တွေ)ကိုပဲ ထည့်ပါ။
- ရိုးရိုး `if` နဲ့ ရတဲ့နေရာမှာ ပုံမှန် control flow အတွက် exception ကို မသုံးပါနဲ့။
- Error ကို သေချာ မကိုင်တွယ်နိုင်ရင် အပေါ်ကို ဆက်တက်သွားပါစေ (ဒါမှမဟုတ် `raise` နဲ့ ပြန်ထုတ်ပါ)။

## EAFP နဲ့ LBYL

Python ရေးဟန်က **EAFP** — "ခွင့်တောင်းတာထက် ခွင့်လွှတ်ခိုင်းတာက ပိုလွယ်တယ်" (Easier to Ask Forgiveness than Permission) ကို ပိုကြိုက်လေ့ရှိပါတယ်:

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

နှစ်မျိုးလုံး ရပါတယ်။ ကြိုစစ်ရတာ ကုန်ကျစရိတ်များတဲ့အခါ ဒါမှမဟုတ် race ဖြစ်နိုင်တဲ့အခါ (ဥပမာ စစ်ပြီးချိန်နဲ့ သုံးချိန်ကြားမှာ ဖျက်ခံရနိုင်တဲ့ file) EAFP က အသုံးဝင်ပါတယ်။

## လေ့ကျင့်ခန်းများ

1. User က integer မှန်မှန် ရိုက်ထည့်တဲ့အထိ ထပ်ခါထပ်ခါ မေးတဲ့ `get_int(prompt)` ကို ရေးပါ။
2. File တစ်ခုထဲက ကိန်းတစ်လုံးကို ဖတ်ပြီး `FileNotFoundError` နဲ့ `ValueError` ကို နားလည်လွယ်တဲ့ message တွေနဲ့ ကိုင်တွယ်တဲ့ function ရေးပါ။
3. ကိုယ်ပိုင် `InsufficientFundsError` နဲ့ `NegativeAmountError` တို့ပါတဲ့ `BankAccount` flow တစ်ခု ဆောက်ပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```python
def get_int(prompt):
    while True:
        text = input(prompt)
        try:
            return int(text)
        except ValueError:
            print(f"'{text}' is not a whole number, try again.")

age = get_int("Age: ")
```
:::

::: details အဖြေ ၂
```python
def read_number(path):
    try:
        with open(path, encoding="utf-8") as f:
            return float(f.read().strip())
    except FileNotFoundError:
        print(f"Can't find the file '{path}'.")
    except ValueError:
        print(f"The file '{path}' doesn't contain a number.")
    return None

print(read_number("missing.txt"))   # Can't find the file 'missing.txt'. → None
```
:::

::: details အဖြေ ၃
```python
class InsufficientFundsError(Exception):
    pass

class NegativeAmountError(Exception):
    pass

class BankAccount:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self.balance = balance

    def deposit(self, amount):
        if amount <= 0:
            raise NegativeAmountError("Deposit must be positive")
        self.balance += amount

    def withdraw(self, amount):
        if amount <= 0:
            raise NegativeAmountError("Withdrawal must be positive")
        if amount > self.balance:
            raise InsufficientFundsError(f"Balance is {self.balance}, can't withdraw {amount}")
        self.balance -= amount

acc = BankAccount("Su", 100)
for action, amount in [("withdraw", 500), ("deposit", -5), ("withdraw", 30)]:
    try:
        getattr(acc, action)(amount)
        print(f"{action} {amount}: ok, balance {acc.balance}")
    except (InsufficientFundsError, NegativeAmountError) as e:
        print(f"{action} {amount}: {e}")
```
:::
