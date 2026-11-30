# SOLID Principles

**SOLID** is five design principles that make object-oriented code easier to understand, change and test. They were popularised by Robert C. Martin ("Uncle Bob").

| Letter | Principle | In one sentence |
|---|---|---|
| **S** | Single Responsibility | A type should have one reason to change |
| **O** | Open/Closed | Open for extension, closed for modification |
| **L** | Liskov Substitution | Subtypes must work wherever the parent type is expected |
| **I** | Interface Segregation | Many small interfaces beat one big one |
| **D** | Dependency Inversion | Depend on abstractions, not concrete details |

---

## S — Single Responsibility Principle

❌ One class doing everything:

```python
class Report:
    def __init__(self, data):
        self.data = data

    def calculate_totals(self): ...       # business logic
    def to_html(self): ...                # presentation
    def save_to_file(self, path): ...     # storage
    def email_to(self, address): ...      # delivery
```

A change to the email system, the HTML layout, or the totals formula all mean editing the same class.

✅ Split by responsibility:

::: code-group
```python [Python]
class Report:
    def __init__(self, data):
        self.data = data

    def totals(self):
        return sum(row["amount"] for row in self.data)

class HTMLRenderer:
    def render(self, report: Report) -> str:
        return f"<h1>Total: {report.totals()}</h1>"

class FileSaver:
    def save(self, content: str, path: str) -> None:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
```

```go [Go]
type Report struct{ Rows []Row }

func (r Report) Total() float64 {
    var t float64
    for _, row := range r.Rows {
        t += row.Amount
    }
    return t
}

type HTMLRenderer struct{}

func (HTMLRenderer) Render(r Report) string {
    return fmt.Sprintf("<h1>Total: %.2f</h1>", r.Total())
}

type FileSaver struct{}

func (FileSaver) Save(content, path string) error {
    return os.WriteFile(path, []byte(content), 0o644)
}
```
:::

---

## O — Open/Closed Principle

You should be able to **add** behaviour without **editing** existing, tested code.

❌ Every new discount means editing this function:

```python
def discount(customer_type, price):
    if customer_type == "regular":
        return price
    elif customer_type == "vip":
        return price * 0.8
    elif customer_type == "student":
        return price * 0.9
```

✅ Each discount is its own type; new ones are just new types:

::: code-group
```python [Python]
from typing import Protocol

class Discount(Protocol):
    def apply(self, price: float) -> float: ...

class NoDiscount:
    def apply(self, price): return price

class PercentOff:
    def __init__(self, percent): self.percent = percent
    def apply(self, price): return price * (1 - self.percent / 100)

class FixedOff:
    def __init__(self, amount): self.amount = amount
    def apply(self, price): return max(0, price - self.amount)

def checkout(price: float, discount: Discount) -> float:
    return discount.apply(price)       # never needs to change

print(checkout(10000, PercentOff(20)))   # 8000.0
```

```go [Go]
type Discount interface {
    Apply(price float64) float64
}

type NoDiscount struct{}
type PercentOff struct{ Percent float64 }
type FixedOff struct{ Amount float64 }

func (NoDiscount) Apply(p float64) float64   { return p }
func (d PercentOff) Apply(p float64) float64 { return p * (1 - d.Percent/100) }
func (d FixedOff) Apply(p float64) float64   { return max(0, p-d.Amount) }

func Checkout(price float64, d Discount) float64 {
    return d.Apply(price)   // never needs to change
}
```
:::

---

## L — Liskov Substitution Principle

If code works with a parent type, it must **keep working** when given any subtype. A subtype must not break the promises of its parent.

The classic broken example:

```python
class Rectangle:
    def __init__(self, w, h):
        self.w, self.h = w, h
    def set_width(self, w): self.w = w
    def set_height(self, h): self.h = h
    def area(self): return self.w * self.h

class Square(Rectangle):
    def set_width(self, w):  self.w = self.h = w   # keeps it square...
    def set_height(self, h): self.w = self.h = h

def stretch(rect: Rectangle):
    rect.set_width(5)
    rect.set_height(2)
    assert rect.area() == 10     # ✅ for Rectangle, 💥 fails for Square (area is 4)
```

Mathematically a square *is* a rectangle, but in code `Square` **breaks** the behaviour callers expect from `Rectangle`. Fix: don't make `Square` inherit from `Rectangle` — make both implement a shared `Shape` interface with `area()`.

**Warning signs** of LSP violations:
- A subclass method raises `NotImplementedError` for something the parent supports.
- Callers need `if isinstance(x, SpecialSubclass)` checks.

---

## I — Interface Segregation Principle

Clients shouldn't be forced to depend on methods they don't use.

❌ One fat interface:

```go
type Worker interface {
    Work()
    Eat()
    Sleep()
}
// a Robot must implement Eat() and Sleep() even though it can't 🤖
```

✅ Small, focused interfaces, combined when needed:

::: code-group
```python [Python]
from typing import Protocol

class Workable(Protocol):
    def work(self) -> None: ...

class Eatable(Protocol):
    def eat(self) -> None: ...

class Human:
    def work(self): print("working")
    def eat(self): print("eating")

class Robot:
    def work(self): print("working 24/7")

def run_shift(workers: list[Workable]):
    for w in workers:
        w.work()

run_shift([Human(), Robot()])   # both fit Workable
```

```go [Go]
type Worker interface{ Work() }
type Eater interface{ Eat() }

type WorkerEater interface {   // compose small interfaces
    Worker
    Eater
}

type Human struct{}
type Robot struct{}

func (Human) Work() { fmt.Println("working") }
func (Human) Eat()  { fmt.Println("eating") }
func (Robot) Work() { fmt.Println("working 24/7") }

func RunShift(ws []Worker) {
    for _, w := range ws {
        w.Work()
    }
}
```
:::

Go's standard library is built this way: `io.Reader`, `io.Writer`, `io.Closer` — and `io.ReadWriteCloser` combines them.

---

## D — Dependency Inversion Principle

High-level code (business rules) shouldn't depend on low-level details (a specific database or email provider). Both should depend on an **abstraction**.

❌ Hard-wired dependency:

```python
class OrderService:
    def __init__(self):
        self.db = PostgresDatabase("prod-server")   # can't test without a real DB!
```

✅ Inject the dependency through the constructor (**dependency injection**):

::: code-group
```python [Python]
from typing import Protocol

class OrderRepository(Protocol):
    def save(self, order: dict) -> None: ...

class OrderService:
    def __init__(self, repo: OrderRepository):   # receives ANY repository
        self.repo = repo

    def place(self, order: dict) -> None:
        if not order.get("items"):
            raise ValueError("Order is empty")
        self.repo.save(order)

# in production
# service = OrderService(PostgresOrderRepository(conn))

# in tests
class FakeRepo:
    def __init__(self): self.saved = []
    def save(self, order): self.saved.append(order)

repo = FakeRepo()
OrderService(repo).place({"items": ["tea"]})
assert repo.saved == [{"items": ["tea"]}]
```

```go [Go]
type OrderRepository interface {
    Save(o Order) error
}

type OrderService struct {
    repo OrderRepository
}

func NewOrderService(repo OrderRepository) *OrderService {
    return &OrderService{repo: repo}
}

func (s *OrderService) Place(o Order) error {
    if len(o.Items) == 0 {
        return errors.New("order is empty")
    }
    return s.repo.Save(o)
}

// in tests
type fakeRepo struct{ saved []Order }

func (f *fakeRepo) Save(o Order) error {
    f.saved = append(f.saved, o)
    return nil
}
```
:::

---

## Don't overdo it

SOLID is a set of **guidelines**, not laws. A 50-line script doesn't need five interfaces. Apply these principles when code starts to hurt: when changes ripple everywhere, when tests are hard to write, or when the same `if/elif` chain appears in many places.

## Exercises

1. Find a class in one of your projects that has more than one reason to change. Split it.
2. Refactor a shipping-cost function full of `if carrier == ...` branches using the Open/Closed Principle.
3. Write a `UserService` that sends a welcome message through a `Notifier` interface. Test it with a fake notifier.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1 — how to approach it
Ask "**who** would ask me to change this class?" for each method. If the answers are different people or teams (e.g. the accountant for tax rules, the designer for HTML output, the ops team for storage), each group's code belongs in its own class.

Typical split for a `User` class that does too much:

| Before (one class) | After |
|---|---|
| `validate_email()` | `EmailValidator` |
| `hash_password()` | `PasswordHasher` |
| `save_to_db()` | `UserRepository` |
| `send_welcome_email()` | `WelcomeMailer` |
| `name`, `email` | `User` (just the data and its rules) |
:::

:::: details Solution 2
::: code-group
```python [Python]
from typing import Protocol

# ❌ before
def shipping_cost_v1(carrier, weight_kg):
    if carrier == "post":
        return 2000 + 500 * weight_kg
    elif carrier == "express":
        return 5000 + 800 * weight_kg
    elif carrier == "pickup":
        return 0
    raise ValueError(carrier)

# ✅ after — add a carrier by adding a class, not by editing a function
class Carrier(Protocol):
    def cost(self, weight_kg: float) -> float: ...

class Post:
    def cost(self, weight_kg): return 2000 + 500 * weight_kg

class Express:
    def cost(self, weight_kg): return 5000 + 800 * weight_kg

class Pickup:
    def cost(self, weight_kg): return 0

CARRIERS: dict[str, Carrier] = {"post": Post(), "express": Express(), "pickup": Pickup()}

def shipping_cost(carrier: str, weight_kg: float) -> float:
    return CARRIERS[carrier].cost(weight_kg)

assert shipping_cost("express", 2) == shipping_cost_v1("express", 2) == 6600
```

```go [Go]
type Carrier interface {
    Cost(weightKg float64) float64
}

type Post struct{}
type Express struct{}
type Pickup struct{}

func (Post) Cost(w float64) float64    { return 2000 + 500*w }
func (Express) Cost(w float64) float64 { return 5000 + 800*w }
func (Pickup) Cost(float64) float64    { return 0 }

var carriers = map[string]Carrier{"post": Post{}, "express": Express{}, "pickup": Pickup{}}

func ShippingCost(name string, w float64) (float64, error) {
    c, ok := carriers[name]
    if !ok {
        return 0, fmt.Errorf("unknown carrier %q", name)
    }
    return c.Cost(w), nil
}
```
:::
::::

:::: details Solution 3
::: code-group
```python [Python]
from typing import Protocol

class Notifier(Protocol):
    def notify(self, to: str, message: str) -> None: ...

class UserService:
    def __init__(self, notifier: Notifier):
        self.notifier = notifier
        self.users = []

    def register(self, email: str) -> None:
        self.users.append(email)
        self.notifier.notify(email, "Welcome!")

class FakeNotifier:
    def __init__(self):
        self.calls = []
    def notify(self, to, message):
        self.calls.append((to, message))

fake = FakeNotifier()
UserService(fake).register("su@example.com")
assert fake.calls == [("su@example.com", "Welcome!")]
```

```go [Go]
type Notifier interface {
    Notify(to, message string) error
}

type UserService struct {
    notifier Notifier
    users    []string
}

func (s *UserService) Register(email string) error {
    s.users = append(s.users, email)
    return s.notifier.Notify(email, "Welcome!")
}

type fakeNotifier struct{ calls []string }

func (f *fakeNotifier) Notify(to, msg string) error {
    f.calls = append(f.calls, to)
    return nil
}
```
:::
::::
