# SOLID Principle များ

**SOLID** ဆိုတာ object-oriented code ကို နားလည်ရ၊ ပြင်ရ၊ test လုပ်ရ ပိုလွယ်စေတဲ့ ဒီဇိုင်းမူ ငါးခုပါ။ Robert C. Martin ("Uncle Bob") က လူသိများအောင် လုပ်ခဲ့တာပါ။

| စာလုံး | Principle | တစ်ကြောင်းတည်းနဲ့ |
|---|---|---|
| **S** | Single Responsibility | Type တစ်ခုမှာ ပြောင်းရမယ့် အကြောင်းရင်း တစ်ခုပဲ ရှိသင့်တယ် |
| **O** | Open/Closed | ချဲ့ထွင်ဖို့ ပွင့်ထား၊ ပြင်ဆင်ဖို့ ပိတ်ထား |
| **L** | Liskov Substitution | Parent type ကို မျှော်လင့်တဲ့ နေရာတိုင်းမှာ subtype တွေ အလုပ်လုပ်ရမယ် |
| **I** | Interface Segregation | Interface ကြီးတစ်ခုထက် interface သေးသေး အများကြီးက ပိုကောင်းတယ် |
| **D** | Dependency Inversion | Concrete အသေးစိတ်ပေါ် မဟုတ်ဘဲ abstraction ပေါ် မှီခိုပါ |

---

## S — Single Responsibility Principle

❌ Class တစ်ခုတည်းက အကုန်လုပ်နေခြင်း:

```python
class Report:
    def __init__(self, data):
        self.data = data

    def calculate_totals(self): ...       # business logic
    def to_html(self): ...                # presentation
    def save_to_file(self, path): ...     # storage
    def email_to(self, address): ...      # delivery
```

Email စနစ်၊ HTML layout ဒါမှမဟုတ် စုစုပေါင်း တွက်နည်း ဘယ်ဟာပြောင်းပြောင်း class တစ်ခုတည်းကို ပြင်ရပါတယ်။

✅ တာဝန်အလိုက် ခွဲပါ:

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

ရှိပြီးသား၊ test လုပ်ပြီးသား code ကို **မပြင်ဘဲ** အပြုအမူ **ထပ်ထည့်** နိုင်ရပါမယ်။

❌ Discount အသစ်တိုင်းအတွက် ဒီ function ကို ပြင်ရတယ်:

```python
def discount(customer_type, price):
    if customer_type == "regular":
        return price
    elif customer_type == "vip":
        return price * 0.8
    elif customer_type == "student":
        return price * 0.9
```

✅ Discount တစ်ခုချင်းစီက ကိုယ်ပိုင် type ဖြစ်ပြီး အသစ်တွေက type အသစ်တွေ ဖြစ်ရုံပါပဲ:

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

Code က parent type နဲ့ အလုပ်လုပ်ရင် ဘယ် subtype ကို ပေးပေး **ဆက်အလုပ်လုပ်** ရပါမယ်။ Subtype က parent ရဲ့ ကတိတွေကို မချိုးဖောက်ရပါဘူး။

ဂန္ထဝင် မှားတဲ့ ဥပမာ:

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

သင်္ချာအရ စတုရန်းက ထောင့်မှန်စတုဂံ *ဖြစ်* ပေမဲ့ code မှာ `Square` က ခေါ်တဲ့သူတွေ `Rectangle` ဆီက မျှော်လင့်တဲ့ အပြုအမူကို **ချိုးဖောက်** ပါတယ်။ ပြင်နည်း: `Square` ကို `Rectangle` ကနေ အမွေမဆက်ခံပါစေနဲ့ — နှစ်ခုလုံးကို `area()` ပါတဲ့ `Shape` interface တစ်ခုတည်းကို implement လုပ်ခိုင်းပါ။

LSP ချိုးဖောက်မှုရဲ့ **သတိပေး လက္ခဏာများ**:
- Parent က ထောက်ပံ့တဲ့ အရာတစ်ခုအတွက် subclass method က `NotImplementedError` ထုတ်တယ်။
- ခေါ်တဲ့သူတွေမှာ `if isinstance(x, SpecialSubclass)` စစ်ဆေးမှုတွေ လိုလာတယ်။

---

## I — Interface Segregation Principle

Client တွေကို သူတို့ မသုံးတဲ့ method တွေပေါ် အတင်း မှီခိုခိုင်းသင့်ပါဘူး။

❌ ဝဖိုင့်တဲ့ interface တစ်ခု:

```go
type Worker interface {
    Work()
    Eat()
    Sleep()
}
// a Robot must implement Eat() and Sleep() even though it can't 🤖
```

✅ သေးငယ်ပြီး အာရုံစိုက်ထားတဲ့ interface တွေကို လိုအပ်ရင် ပေါင်းစပ်ပါ:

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

Go ရဲ့ standard library ကို ဒီနည်းနဲ့ တည်ဆောက်ထားပါတယ်: `io.Reader`, `io.Writer`, `io.Closer` — ပြီးတော့ `io.ReadWriteCloser` က သူတို့ကို ပေါင်းထားပါတယ်။

---

## D — Dependency Inversion Principle

အဆင့်မြင့် code (business စည်းမျဉ်းများ) က အဆင့်နိမ့် အသေးစိတ် (database တစ်ခု ဒါမှမဟုတ် email provider တစ်ခု) ပေါ် မမှီခိုသင့်ပါဘူး။ နှစ်ခုလုံးက **abstraction** ပေါ်မှာ မှီခိုသင့်ပါတယ်။

❌ ကြိုးချည်ထားတဲ့ dependency:

```python
class OrderService:
    def __init__(self):
        self.db = PostgresDatabase("prod-server")   # can't test without a real DB!
```

✅ Dependency ကို constructor ကနေ ထည့်ပေးပါ (**dependency injection**):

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

## အလွန်အကျွံ မလုပ်ပါနဲ့

SOLID က ဥပဒေ မဟုတ်ဘဲ **လမ်းညွှန်ချက်** အစုအဝေး ဖြစ်ပါတယ်။ စာကြောင်း ၅၀ ပါတဲ့ script တစ်ခုမှာ interface ငါးခု မလိုပါဘူး။ Code က ဒုက္ခပေးလာတဲ့အခါ ဒီမူတွေကို ကျင့်သုံးပါ: ပြောင်းလဲမှုတစ်ခုက နေရာတိုင်းကို ရိုက်ခတ်လာတဲ့အခါ၊ test ရေးရ ခက်လာတဲ့အခါ ဒါမှမဟုတ် `if/elif` တန်းတစ်ခုတည်းက နေရာအများကြီးမှာ ပေါ်လာတဲ့အခါပါ။

## လေ့ကျင့်ခန်းများ

1. ကိုယ့် project တစ်ခုခုထဲက ပြောင်းရမယ့် အကြောင်းရင်း တစ်ခုထက်ပိုရှိတဲ့ class တစ်ခုကို ရှာပါ။ ခွဲပါ။
2. `if carrier == ...` branch တွေ ပြည့်နေတဲ့ ပို့ဆောင်ခ တွက်တဲ့ function ကို Open/Closed Principle သုံးပြီး refactor လုပ်ပါ။
3. `Notifier` interface ကနေတဆင့် ကြိုဆိုစာ ပို့တဲ့ `UserService` တစ်ခု ရေးပါ။ Fake notifier နဲ့ test လုပ်ပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁ — ဘယ်လို ချဉ်းကပ်မလဲ
Method တစ်ခုချင်းစီအတွက် "ဒီ class ကို ပြင်ဖို့ **ဘယ်သူ** က တောင်းဆိုမလဲ?" လို့ မေးပါ။ အဖြေတွေက မတူတဲ့ လူ ဒါမှမဟုတ် အဖွဲ့တွေ ဖြစ်နေရင် (ဥပမာ အခွန်စည်းမျဉ်းအတွက် စာရင်းကိုင်၊ HTML output အတွက် designer၊ storage အတွက် ops team) အုပ်စုတစ်ခုချင်းစီရဲ့ code က ကိုယ်ပိုင် class ထဲမှာ ရှိသင့်ပါတယ်။

အလုပ်များလွန်းတဲ့ `User` class တစ်ခုအတွက် ပုံမှန် ခွဲပုံ:

| အရင် (class တစ်ခု) | ပြီးနောက် |
|---|---|
| `validate_email()` | `EmailValidator` |
| `hash_password()` | `PasswordHasher` |
| `save_to_db()` | `UserRepository` |
| `send_welcome_email()` | `WelcomeMailer` |
| `name`, `email` | `User` (data နဲ့ သူ့စည်းမျဉ်းတွေပဲ) |
:::

:::: details အဖြေ ၂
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

:::: details အဖြေ ၃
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
