# Encapsulation

**Encapsulation** ဆိုတာ object တစ်ခုက ကိုယ့်အတွင်းပိုင်း data ကို သီးသန့်ထားပြီး ကိုယ်ပိုင် method တွေကနေပဲ ပြောင်းလဲခွင့်ပေးတာပါ။ ဒါက **invariant** တွေကို ကာကွယ်ပေးပါတယ် — "balance က ဘယ်တော့မှ အနုတ် မဖြစ်ရ" လို အမြဲမှန်နေရမယ့် စည်းမျဉ်းတွေပါ။

## ပြဿနာ

<!-- check: skip -->
```python
acc = BankAccount("Su")
acc.balance = -1_000_000   # 😱 any code can break the rules
```

## Data ကို ဖုံးကွယ်ခြင်း

::: code-group
```python [Python]
class BankAccount:
    def __init__(self, owner):
        self.owner = owner
        self._balance = 0          # _ = "internal, please don't touch"

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Deposit must be positive")
        self._balance += amount

    def withdraw(self, amount):
        if amount > self._balance:
            raise ValueError("Insufficient funds")
        self._balance -= amount

    def balance(self):
        return self._balance
```

```go [Go]
package bank

import "errors"

type Account struct {
    Owner   string   // exported: visible outside the package
    balance float64  // unexported: only package bank can touch it
}

func (a *Account) Deposit(amount float64) error {
    if amount <= 0 {
        return errors.New("deposit must be positive")
    }
    a.balance += amount
    return nil
}

func (a *Account) Withdraw(amount float64) error {
    if amount > a.balance {
        return errors.New("insufficient funds")
    }
    a.balance -= amount
    return nil
}

func (a *Account) Balance() float64 {
    return a.balance
}
```
:::

### "Private" ဘယ်လို အလုပ်လုပ်လဲ

| | Python | Go |
|---|---|---|
| Public | `name` | `Name` (စာလုံးအကြီး) |
| Private | `_name` — **ဓလေ့** သာ၊ မဖြစ်မနေ ကျင့်သုံးခိုင်းတာ မဟုတ်ပါ | `name` (စာလုံးအသေး) — package အပြင်ဘက်မှာ compiler က **မဖြစ်မနေ** ကျင့်သုံးပါတယ် |
| Name-mangled | `__name` → `_ClassName__name` ဖြစ်သွားပါတယ် | — |

::: info Python ရဲ့ အတွေးအခေါ်
"ဒီမှာ ရှိသူတိုင်းက သဘောတူညီထားတဲ့ လူကြီးတွေပါ။" Python က developer တွေက `_underscore` နာမည်တွေကို လေးစားလိမ့်မယ်လို့ ယုံကြည်ပါတယ်။ Go ကတော့ privacy ကို **package** အဆင့်မှာ မဖြစ်မနေ ကျင့်သုံးပါတယ်။
:::

## Property များ (Python)

`@property` က method ကို attribute လို သုံးလို့ရအောင် လုပ်ပေးပါတယ် — ဒါကြောင့် ရိုးရိုး attribute နဲ့ စပြီး နောက်မှ validation ထည့်လို့ ရပါတယ်၊ **သုံးနေတဲ့ code ကို မပြင်ရဘဲ** ပါ။

```python
class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price         # goes through the setter below

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        if value < 0:
            raise ValueError("Price cannot be negative")
        self._price = value

    @property
    def price_with_tax(self):      # computed, read-only
        return round(self._price * 1.05, 2)


p = Product("Tea", 1500)
p.price = 2000                     # setter runs validation
print(p.price_with_tax)            # 2100.0
# p.price = -5                     # ValueError
```

## Getter နဲ့ setter များ (Go)

Go မှာ property မရှိပါဘူး။ `Get` ရှေ့ဆက် **မပါဘဲ** နာမည်ပေးထားတဲ့ method တွေကို သုံးပါ:

```go
type Product struct {
    Name  string
    price float64
}

func (p *Product) Price() float64 { return p.price }

func (p *Product) SetPrice(v float64) error {
    if v < 0 {
        return errors.New("price cannot be negative")
    }
    p.price = v
    return nil
}
```

::: tip အရာအားလုံးအတွက် getter နဲ့ setter မထည့်ပါနဲ့
Field တစ်ခုမှာ စည်းမျဉ်း မရှိရင် public လုပ်လိုက်ပါ။ **Invariant** ရှိတဲ့ field တွေကိုပဲ encapsulate လုပ်ပါ။
:::

## Constructor ထဲမှာ validate လုပ်ပါ

Object တစ်ခုက **ဆောက်လိုက်တဲ့ အချိန်ကတည်းက မှန်ကန်** နေရပါမယ်။

::: code-group
```python [Python]
class Email:
    def __init__(self, address: str):
        if "@" not in address:
            raise ValueError(f"Invalid email: {address}")
        self._address = address.lower()

    @property
    def address(self):
        return self._address
```

```go [Go]
type Email struct {
    address string
}

func NewEmail(address string) (Email, error) {
    if !strings.Contains(address, "@") {
        return Email{}, fmt.Errorf("invalid email: %s", address)
    }
    return Email{address: strings.ToLower(address)}, nil
}

func (e Email) Address() string { return e.address }
```
:::

အခု program ထဲက `Email` **တိုင်း** မှန်ကန်ကြောင်း အာမခံပါတယ် — ထပ်စစ်စရာ ဘယ်တော့မှ မလိုတော့ပါဘူး။

## အတွင်းပိုင်း collection တွေကို အပြင်မပေါက်ပါစေနဲ့

အတွင်းပိုင်း list ကို ပြန်ပေးလိုက်ရင် ခေါ်တဲ့သူတွေက ကိုယ်မသိဘဲ ပြင်သွားနိုင်ပါတယ်:

::: code-group
```python [Python]
class Team:
    def __init__(self):
        self._members = []

    def add(self, name):
        self._members.append(name)

    @property
    def members(self):
        return tuple(self._members)   # read-only copy
```

```go [Go]
type Team struct {
    members []string
}

func (t *Team) Add(name string) { t.members = append(t.members, name) }

func (t *Team) Members() []string {
    return slices.Clone(t.members)    // copy, so callers can't modify ours
}
```
:::

## လေ့ကျင့်ခန်းများ

1. Celsius ကို private သိမ်းထားပြီး −273.15 အောက် value တွေကို ငြင်းပယ်ကာ `fahrenheit` ကို တွက်ချက်ထားတဲ့ value အဖြစ် ပြပေးတဲ့ `Temperature` type တစ်ခု ဆောက်ပါ။
2. Item တွေကို `add_item(name, price, qty)` ကနေပဲ ထည့်လို့ရပြီး quantity က ≥ 1 ဖြစ်ရကာ `total` ကို တွက်ပေးတဲ့ `ShoppingCart` တစ်ခု ဆောက်ပါ။
3. Constructor က စာလုံး ၈ လုံးထက် တိုတဲ့ password တွေကို ငြင်းပယ်ပြီး မူရင်း password ကို ဘယ်တော့မှ မပြဘဲ `matches(text)` method တစ်ခုပဲ ပေးတဲ့ `Password` type တစ်ခု ဆောက်ပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

:::: details အဖြေ ၁
::: code-group
```python [Python]
class Temperature:
    ABSOLUTE_ZERO = -273.15

    def __init__(self, celsius):
        self.celsius = celsius            # goes through the setter

    @property
    def celsius(self):
        return self._celsius

    @celsius.setter
    def celsius(self, value):
        if value < self.ABSOLUTE_ZERO:
            raise ValueError("Below absolute zero")
        self._celsius = value

    @property
    def fahrenheit(self):
        return self._celsius * 9 / 5 + 32

t = Temperature(100)
assert t.fahrenheit == 212
try:
    Temperature(-300)
    raise AssertionError("should have failed")
except ValueError:
    pass
```

```go [Go]
type Temperature struct {
    celsius float64
}

func NewTemperature(c float64) (Temperature, error) {
    if c < -273.15 {
        return Temperature{}, errors.New("below absolute zero")
    }
    return Temperature{celsius: c}, nil
}

func (t Temperature) Celsius() float64    { return t.celsius }
func (t Temperature) Fahrenheit() float64 { return t.celsius*9/5 + 32 }
```
:::
::::

:::: details အဖြေ ၂
::: code-group
```python [Python]
class ShoppingCart:
    def __init__(self):
        self._items = []

    def add_item(self, name, price, qty=1):
        if qty < 1:
            raise ValueError("Quantity must be at least 1")
        if price < 0:
            raise ValueError("Price cannot be negative")
        self._items.append((name, price, qty))

    @property
    def items(self):
        return tuple(self._items)           # read-only view

    @property
    def total(self):
        return sum(price * qty for _, price, qty in self._items)

cart = ShoppingCart()
cart.add_item("Tea", 1500, 2)
cart.add_item("Cake", 2500)
assert cart.total == 5500
```

```go [Go]
type item struct {
    name  string
    price float64
    qty   int
}

type ShoppingCart struct {
    items []item
}

func (c *ShoppingCart) AddItem(name string, price float64, qty int) error {
    if qty < 1 {
        return errors.New("quantity must be at least 1")
    }
    c.items = append(c.items, item{name, price, qty})
    return nil
}

func (c *ShoppingCart) Total() float64 {
    total := 0.0
    for _, it := range c.items {
        total += it.price * float64(it.qty)
    }
    return total
}
```
:::
::::

:::: details အဖြေ ၃
::: code-group
```python [Python]
import hashlib
import hmac
import os

class Password:
    def __init__(self, raw: str):
        if len(raw) < 8:
            raise ValueError("Password must be at least 8 characters")
        self._salt = os.urandom(16)
        self._hash = self._digest(raw)       # never store the raw text

    def _digest(self, text):
        return hashlib.pbkdf2_hmac("sha256", text.encode(), self._salt, 100_000)

    def matches(self, text: str) -> bool:
        return hmac.compare_digest(self._digest(text), self._hash)

    def __repr__(self):
        return "Password(****)"              # don't leak it when printed

p = Password("correct horse")
assert p.matches("correct horse") and not p.matches("wrong")
```

```go [Go]
// uses golang.org/x/crypto/bcrypt in real projects; this is the idea
type Password struct {
    hash [32]byte
}

func NewPassword(raw string) (Password, error) {
    if len(raw) < 8 {
        return Password{}, errors.New("password must be at least 8 characters")
    }
    return Password{hash: sha256.Sum256([]byte(raw))}, nil
}

func (p Password) Matches(text string) bool {
    h := sha256.Sum256([]byte(text))
    return subtle.ConstantTimeCompare(h[:], p.hash[:]) == 1
}

func (Password) String() string { return "Password(****)" }
```
:::

Production မှာတော့ **bcrypt** ဒါမှမဟုတ် **argon2** လို နှေးတဲ့ password hash ကို သုံးပါ — ရိုးရိုး SHA-256 က မြန်လွန်းလို့ ခန့်မှန်းတိုက်ခိုက်မှုတွေကို မခံနိုင်ပါဘူး။
::::
