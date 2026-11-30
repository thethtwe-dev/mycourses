# Dataclasses & Enums

::: info Prerequisite
This lesson uses classes. If they are new to you, read the **OOP course** Beginner level first.
:::

## Dataclasses

Classes that mainly hold data need a lot of boilerplate: `__init__`, `__repr__`, `__eq__`... `@dataclass` writes it for you.

```python
from dataclasses import dataclass

@dataclass
class Product:
    name: str
    price: float
    quantity: int = 0

    def total(self) -> float:
        return self.price * self.quantity

p = Product("Coffee", 3500, 2)
print(p)              # Product(name='Coffee', price=3500, quantity=2)
print(p.total())      # 7000
print(p == Product("Coffee", 3500, 2))   # True — compares fields
```

### Default lists and dicts

Use `field(default_factory=...)` for mutable defaults:

```python
from dataclasses import dataclass, field

@dataclass
class Cart:
    owner: str
    items: list[Product] = field(default_factory=list)

    def add(self, product: Product) -> None:
        self.items.append(product)

    @property
    def total(self) -> float:
        return sum(item.total() for item in self.items)
```

### Immutable dataclasses

`frozen=True` makes instances read-only (and hashable, so they can be dict keys or set items):

```python
@dataclass(frozen=True)
class Point:
    x: float
    y: float

p = Point(1, 2)
# p.x = 5   # ❌ FrozenInstanceError
```

### Validation with `__post_init__`

```python
@dataclass
class Account:
    owner: str
    balance: float = 0

    def __post_init__(self):
        if self.balance < 0:
            raise ValueError("Balance cannot be negative")
```

### Other useful options

```python
from dataclasses import dataclass, asdict

@dataclass(order=True, slots=True)
class Version:
    major: int
    minor: int
    patch: int

print(Version(1, 2, 0) < Version(1, 10, 0))   # True — order=True adds <, >, ...
print(asdict(Version(1, 2, 3)))               # {'major': 1, 'minor': 2, 'patch': 3}
```

`slots=True` uses less memory and makes attribute access a bit faster.

## Enums

An **enum** is a fixed set of named values. Use it instead of "magic strings" like `"pending"` that are easy to mistype.

```python
from enum import Enum, auto

class Status(Enum):
    PENDING = auto()
    PAID = auto()
    SHIPPED = auto()
    CANCELLED = auto()

order_status = Status.PAID
print(order_status)          # Status.PAID
print(order_status.name)     # PAID

if order_status is Status.PAID:
    print("Ready to ship")

for s in Status:
    print(s.name)
```

### Enums with values

```python
from enum import Enum, StrEnum

class Color(Enum):
    RED = "#ff0000"
    GREEN = "#00ff00"

print(Color.RED.value)       # #ff0000
print(Color("#00ff00"))      # Color.GREEN — look up by value

class Role(StrEnum):         # members ARE strings — handy for JSON and databases
    ADMIN = "admin"
    USER = "user"

print(Role.ADMIN == "admin") # True
```

### Enums with match

```python
def next_step(status: Status) -> str:
    match status:
        case Status.PENDING:
            return "Wait for payment"
        case Status.PAID:
            return "Pack the order"
        case Status.SHIPPED:
            return "Track delivery"
        case Status.CANCELLED:
            return "Refund"
```

## Exercises

1. Model a library with `@dataclass` classes `Book` and `Member`, and a `BookStatus` enum (`AVAILABLE`, `BORROWED`, `LOST`).
2. Make a frozen `Money` dataclass with `amount` and `currency`, and an `add` method that refuses to add different currencies.
3. Convert a list of `Product` dataclasses to JSON using `asdict` and `json.dumps`.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
```python
from dataclasses import dataclass, field
from enum import Enum, auto

class BookStatus(Enum):
    AVAILABLE = auto()
    BORROWED = auto()
    LOST = auto()

@dataclass
class Book:
    title: str
    author: str
    status: BookStatus = BookStatus.AVAILABLE

@dataclass
class Member:
    name: str
    books: list[Book] = field(default_factory=list)

    def borrow(self, book: Book) -> None:
        if book.status is not BookStatus.AVAILABLE:
            raise ValueError(f"'{book.title}' is {book.status.name.lower()}")
        book.status = BookStatus.BORROWED
        self.books.append(book)

b = Book("Clean Code", "Robert C. Martin")
m = Member("Su")
m.borrow(b)
print(b.status)   # BookStatus.BORROWED
```
:::

::: details Solution 2
```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Money:
    amount: int        # store the smallest unit (e.g. kyat, cents) as int
    currency: str

    def add(self, other: "Money") -> "Money":
        if other.currency != self.currency:
            raise ValueError(f"Can't add {other.currency} to {self.currency}")
        return Money(self.amount + other.amount, self.currency)   # new object

print(Money(1000, "MMK").add(Money(500, "MMK")))   # Money(amount=1500, currency='MMK')
try:
    Money(10, "USD").add(Money(10, "MMK"))
except ValueError as e:
    print(e)
```
:::

::: details Solution 3
```python
import json
from dataclasses import dataclass, asdict

@dataclass
class Product:
    name: str
    price: float
    quantity: int = 0

products = [Product("Tea", 1500, 3), Product("Coffee", 3000)]
print(json.dumps([asdict(p) for p in products], indent=2))
```
:::
