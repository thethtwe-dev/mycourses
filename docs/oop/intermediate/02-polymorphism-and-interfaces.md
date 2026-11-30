# Polymorphism & Interfaces

**Polymorphism** ("many forms") means code can work with **different types through the same interface**. You call `shape.area()` without caring whether it's a circle or a square — each type does the right thing.

## The idea

::: code-group
```python [Python]
import math

class Circle:
    def __init__(self, r):
        self.r = r

    def area(self):
        return math.pi * self.r ** 2


class Square:
    def __init__(self, side):
        self.side = side

    def area(self):
        return self.side ** 2


def total_area(shapes):
    return sum(s.area() for s in shapes)   # works for ANY shape

print(total_area([Circle(1), Square(2)]))   # 7.14...
```

```go [Go]
type Shape interface {
    Area() float64
}

type Circle struct{ R float64 }
type Square struct{ Side float64 }

func (c Circle) Area() float64 { return math.Pi * c.R * c.R }
func (s Square) Area() float64 { return s.Side * s.Side }

func TotalArea(shapes []Shape) float64 {
    total := 0.0
    for _, s := range shapes {
        total += s.Area()   // works for ANY Shape
    }
    return total
}

func main() {
    fmt.Println(TotalArea([]Shape{Circle{1}, Square{2}}))   // 7.14...
}
```
:::

`total_area` never changes when you add a `Triangle` — you just write a new type with an `area` method. This is the **Open/Closed Principle** in action (see SOLID).

## Without polymorphism

Compare with type-checking code:

```python
def area(shape):
    if shape["type"] == "circle":
        return 3.14 * shape["r"] ** 2
    elif shape["type"] == "square":
        return shape["side"] ** 2
    # every new shape means editing this function... and every other function like it
```

## Duck typing (Python)

> "If it walks like a duck and quacks like a duck, it's a duck."

Python doesn't check types in advance. **Any object with the right method works**, whatever its class:

```python
class Duck:
    def speak(self):
        return "Quack"

class Robot:
    def speak(self):
        return "Beep"

for thing in [Duck(), Robot()]:
    print(thing.speak())    # no common parent needed
```

## Implicit interfaces (Go)

Go interfaces are satisfied **automatically** — no `implements` keyword. It's duck typing, but checked by the compiler:

```go
type Speaker interface {
    Speak() string
}

type Duck struct{}
type Robot struct{}

func (Duck) Speak() string  { return "Quack" }
func (Robot) Speak() string { return "Beep" }

func main() {
    for _, s := range []Speaker{Duck{}, Robot{}} {
        fmt.Println(s.Speak())
    }
}
```

If `Robot` forgot the `Speak` method, the program **would not compile**. Python would only fail at runtime.

## Polymorphism through inheritance (Python)

Overriding a parent method is also polymorphism:

```python
class Notification:
    def __init__(self, to):
        self.to = to

    def send(self, message):
        raise NotImplementedError

class EmailNotification(Notification):
    def send(self, message):
        return f"📧 Email to {self.to}: {message}"

class SMSNotification(Notification):
    def send(self, message):
        return f"📱 SMS to {self.to}: {message}"

def broadcast(notifications, message):
    for n in notifications:
        print(n.send(message))

broadcast([EmailNotification("su@mail.com"), SMSNotification("09-123")], "Hello")
```

## A practical example: payment methods

::: code-group
```python [Python]
from typing import Protocol

class PaymentMethod(Protocol):
    def pay(self, amount: float) -> str: ...

class KBZPay:
    def __init__(self, phone: str):
        self.phone = phone

    def pay(self, amount: float) -> str:
        return f"Paid {amount:,.0f} MMK via KBZPay ({self.phone})"

class Card:
    def __init__(self, last4: str):
        self.last4 = last4

    def pay(self, amount: float) -> str:
        return f"Charged {amount:,.0f} MMK to card ****{self.last4}"

class Checkout:
    def __init__(self, method: PaymentMethod):
        self.method = method

    def complete(self, total: float) -> str:
        return self.method.pay(total)

print(Checkout(KBZPay("09-777")).complete(25000))
print(Checkout(Card("4242")).complete(25000))
```

```go [Go]
type PaymentMethod interface {
    Pay(amount float64) string
}

type KBZPay struct{ Phone string }
type Card struct{ Last4 string }

func (k KBZPay) Pay(amount float64) string {
    return fmt.Sprintf("Paid %.0f MMK via KBZPay (%s)", amount, k.Phone)
}

func (c Card) Pay(amount float64) string {
    return fmt.Sprintf("Charged %.0f MMK to card ****%s", amount, c.Last4)
}

type Checkout struct {
    Method PaymentMethod
}

func (c Checkout) Complete(total float64) string {
    return c.Method.Pay(total)
}

func main() {
    fmt.Println(Checkout{KBZPay{"09-777"}}.Complete(25000))
    fmt.Println(Checkout{Card{"4242"}}.Complete(25000))
}
```
:::

`Checkout` doesn't know or care which payment method it has. Adding WavePay later means writing **one new type** — nothing else changes.

## Exercises

1. Add a `Triangle` to the shapes example (use Heron's formula) and check `total_area` still works without changes.
2. Create a `Logger` interface with `log(message)` and implement `ConsoleLogger`, `FileLogger` and a `MultiLogger` that forwards to several loggers.
3. Create an `Exporter` interface with `export(data) -> str` and implement `JSONExporter` and `CSVExporter` for a list of products.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

:::: details Solution 1
::: code-group
```python [Python]
import math

class Triangle:
    def __init__(self, a, b, c):
        self.a, self.b, self.c = a, b, c

    def area(self):                       # Heron's formula
        s = (self.a + self.b + self.c) / 2
        return math.sqrt(s * (s - self.a) * (s - self.b) * (s - self.c))

# total_area() from the lesson works without any change:
assert abs(total_area([Square(2), Triangle(3, 4, 5)]) - 10) < 1e-9
```

```go [Go]
type Triangle struct{ A, B, C float64 }

func (t Triangle) Area() float64 {
    s := (t.A + t.B + t.C) / 2
    return math.Sqrt(s * (s - t.A) * (s - t.B) * (s - t.C))
}

// TotalArea([]Shape{Square{2}, Triangle{3, 4, 5}}) → 10
```
:::
::::

:::: details Solution 2
::: code-group
```python [Python]
class ConsoleLogger:
    def log(self, message):
        print(f"[console] {message}")

class FileLogger:
    def __init__(self, path):
        self.path = path

    def log(self, message):
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(message + "\n")

class MultiLogger:
    def __init__(self, *loggers):
        self.loggers = loggers

    def log(self, message):
        for logger in self.loggers:
            logger.log(message)

class ListLogger:                         # handy for tests
    def __init__(self):
        self.messages = []
    def log(self, message):
        self.messages.append(message)

memory = ListLogger()
MultiLogger(ConsoleLogger(), memory).log("server started")
assert memory.messages == ["server started"]
```

```go [Go]
type Logger interface{ Log(msg string) }

type ConsoleLogger struct{}

func (ConsoleLogger) Log(msg string) { fmt.Println("[console]", msg) }

type FileLogger struct{ File *os.File }

func (f FileLogger) Log(msg string) { fmt.Fprintln(f.File, msg) }

type MultiLogger []Logger

func (m MultiLogger) Log(msg string) {
    for _, l := range m {
        l.Log(msg)
    }
}

// MultiLogger{ConsoleLogger{}, FileLogger{f}}.Log("server started")
```
:::
::::

:::: details Solution 3
::: code-group
```python [Python]
import csv
import io
import json

class JSONExporter:
    def export(self, data):
        return json.dumps(data, ensure_ascii=False)

class CSVExporter:
    def export(self, data):
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=list(data[0].keys()))
        writer.writeheader()
        writer.writerows(data)
        return buf.getvalue()

products = [{"name": "Tea", "price": 1500}, {"name": "Coffee", "price": 3000}]
for exporter in (JSONExporter(), CSVExporter()):
    print(exporter.export(products))
assert CSVExporter().export(products).splitlines()[0] == "name,price"
```

```go [Go]
type Product struct {
    Name  string  `json:"name"`
    Price float64 `json:"price"`
}

type Exporter interface {
    Export(ps []Product) (string, error)
}

type JSONExporter struct{}

func (JSONExporter) Export(ps []Product) (string, error) {
    b, err := json.Marshal(ps)
    return string(b), err
}

type CSVExporter struct{}

func (CSVExporter) Export(ps []Product) (string, error) {
    var sb strings.Builder
    sb.WriteString("name,price\n")
    for _, p := range ps {
        fmt.Fprintf(&sb, "%s,%g\n", p.Name, p.Price)
    }
    return sb.String(), nil
}
```
:::
::::
