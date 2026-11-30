# Encapsulation

**Encapsulation** means an object keeps its internal data private and only allows changes through its own methods. This protects **invariants** — rules that must always be true, like "balance is never negative".

## The problem

<!-- check: skip -->
```python
acc = BankAccount("Su")
acc.balance = -1_000_000   # 😱 any code can break the rules
```

## Hiding data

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

### How "private" works

| | Python | Go |
|---|---|---|
| Public | `name` | `Name` (capital letter) |
| Private | `_name` — a **convention**, not enforced | `name` (lowercase) — **enforced** by the compiler outside the package |
| Name-mangled | `__name` → becomes `_ClassName__name` | — |

::: info Python's philosophy
"We're all consenting adults here." Python trusts developers to respect `_underscore` names. Go enforces privacy at the **package** level.
:::

## Properties (Python)

`@property` lets you use a method like an attribute — so you can start with a plain attribute and add validation later **without changing the code that uses it**.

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

## Getters and setters (Go)

Go has no properties. Use methods, named **without** a `Get` prefix:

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

::: tip Don't add getters and setters for everything
If a field has no rules, just make it public. Encapsulate the fields that have **invariants**.
:::

## Validate in the constructor

An object should be **valid from the moment it's created**.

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

Now **every** `Email` in your program is guaranteed to be valid — you never have to check again.

## Don't leak internal collections

Returning an internal list lets callers change it behind your back:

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

## Exercises

1. Build a `Temperature` type that stores Celsius privately, rejects values below −273.15, and exposes `fahrenheit` as a computed value.
2. Build a `ShoppingCart` where items can only be added through `add_item(name, price, qty)`, quantity must be ≥ 1, and `total` is computed.
3. Build a `Password` type whose constructor rejects passwords shorter than 8 characters and never exposes the raw password — only a `matches(text)` method.
