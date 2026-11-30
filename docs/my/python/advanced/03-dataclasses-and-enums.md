# Dataclass နဲ့ Enum များ

::: info ကြိုတင်သိထားရမယ့်အရာ
ဒီသင်ခန်းစာမှာ class တွေကို သုံးပါတယ်။ Class တွေနဲ့ မရင်းနှီးသေးရင် **OOP course** ရဲ့ Beginner အဆင့်ကို အရင်ဖတ်ပါ။
:::

## Dataclass များ

Data သိမ်းဖို့ အဓိကသုံးတဲ့ class တွေမှာ ထပ်ခါထပ်ခါ ရေးရတဲ့ code (boilerplate) အများကြီး လိုပါတယ်: `__init__`, `__repr__`, `__eq__`... `@dataclass` က အဲဒါတွေကို ကိုယ့်အစား ရေးပေးပါတယ်။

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

### Default list နဲ့ dict များ

Mutable default တွေအတွက် `field(default_factory=...)` ကို သုံးပါ:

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

### ပြင်လို့မရတဲ့ dataclass များ

`frozen=True` က instance တွေကို ဖတ်လို့ပဲ ရအောင် လုပ်ပေးပါတယ် (ပြီးတော့ hashable ဖြစ်လို့ dict key ဒါမှမဟုတ် set item အဖြစ် သုံးလို့ရပါတယ်):

```python
@dataclass(frozen=True)
class Point:
    x: float
    y: float

p = Point(1, 2)
# p.x = 5   # ❌ FrozenInstanceError
```

### `__post_init__` နဲ့ validation လုပ်ခြင်း

```python
@dataclass
class Account:
    owner: str
    balance: float = 0

    def __post_init__(self):
        if self.balance < 0:
            raise ValueError("Balance cannot be negative")
```

### တခြား အသုံးဝင်တဲ့ option များ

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

`slots=True` က memory ပိုနည်းနည်းသုံးပြီး attribute ကို ဝင်ယူတာ နည်းနည်း ပိုမြန်စေပါတယ်။

## Enum များ

**Enum** ဆိုတာ နာမည်ပေးထားတဲ့ value တွေရဲ့ ပုံသေ အစုအဝေးပါ။ စာလုံးပေါင်း မှားလွယ်တဲ့ `"pending"` လို "magic string" တွေအစား enum ကို သုံးပါ။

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

### Value ပါတဲ့ enum များ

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

### Enum နဲ့ match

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

## လေ့ကျင့်ခန်းများ

1. `@dataclass` class တွေဖြစ်တဲ့ `Book` နဲ့ `Member`၊ ပြီးတော့ `BookStatus` enum (`AVAILABLE`, `BORROWED`, `LOST`) တို့နဲ့ စာကြည့်တိုက်တစ်ခုကို model လုပ်ပါ။
2. `amount` နဲ့ `currency` ပါတဲ့ frozen `Money` dataclass တစ်ခုနဲ့ ငွေကြေးအမျိုးအစား မတူရင် ပေါင်းခွင့်မပေးတဲ့ `add` method ကို ရေးပါ။
3. `Product` dataclass တွေပါတဲ့ list ကို `asdict` နဲ့ `json.dumps` သုံးပြီး JSON ပြောင်းပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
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

::: details အဖြေ ၂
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

::: details အဖြေ ၃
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
