# What is OOP?

## Procedural style

In procedural code, data and the functions that use it are **separate**:

```python
account_owner = "Su"
account_balance = 0

def deposit(balance, amount):
    return balance + amount

account_balance = deposit(account_balance, 100)
```

That works for small programs. But with 50 accounts, plus loans, cards and customers, it becomes hard to know which function goes with which data — and easy for any code to put data into an invalid state (like a negative balance).

## Object-oriented style

OOP **bundles data and behaviour together** into objects:

::: code-group
```python [Python]
class BankAccount:
    def __init__(self, owner):
        self.owner = owner
        self.balance = 0

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be positive")
        self.balance += amount

acc = BankAccount("Su")
acc.deposit(100)
print(acc.balance)   # 100
```

```go [Go]
type BankAccount struct {
    Owner   string
    Balance float64
}

func (a *BankAccount) Deposit(amount float64) error {
    if amount <= 0 {
        return errors.New("amount must be positive")
    }
    a.Balance += amount
    return nil
}

func main() {
    acc := &BankAccount{Owner: "Su"}
    acc.Deposit(100)
    fmt.Println(acc.Balance)   // 100
}
```
:::

Now the account **knows how to deposit** into itself and enforces its own rules.

## Key vocabulary

| Term | Meaning | Example |
|---|---|---|
| **Class** / type | A blueprint | `BankAccount` |
| **Object** / instance | A thing built from the blueprint | Su's account, Aung's account |
| **Attribute** / field | Data stored in an object | `owner`, `balance` |
| **Method** | A function that belongs to an object | `deposit()` |

One class, many objects — like one cookie cutter making many cookies. Each cookie (object) has its own data.

## The four pillars of OOP

| Pillar | Idea | Lesson |
|---|---|---|
| **Encapsulation** | Hide internal details; protect data with methods | [Encapsulation](./03-encapsulation) |
| **Inheritance** | Build new types from existing ones | [Inheritance & Composition](../intermediate/01-inheritance-and-composition) |
| **Polymorphism** | Different types respond to the same method call in their own way | [Polymorphism & Interfaces](../intermediate/02-polymorphism-and-interfaces) |
| **Abstraction** | Expose *what* something does, hide *how* | [Abstraction](../intermediate/03-abstraction) |

## Is Go object-oriented?

The Go FAQ answers: *"Yes and no."* Go has:

- ✅ Types with methods
- ✅ Encapsulation (exported vs unexported names)
- ✅ Polymorphism (interfaces)
- ❌ No classes
- ❌ No inheritance — it uses **composition** (embedding) instead

Many experienced developers think Go's approach avoids the most common OOP problems (deep, fragile class hierarchies). You'll see why in the Intermediate level.

## Why learn OOP?

- **Modelling** — code maps naturally to real things: users, orders, enemies in a game.
- **Organisation** — related code lives together.
- **Safety** — objects protect their own data.
- **Reuse & extension** — add new types without rewriting old code.
- **Frameworks** — Django, NestJS, Spring, Unity and game engines are built on OOP ideas.

::: tip OOP isn't always the answer
A short script often needs only functions. Use objects when you have **data with rules and behaviour** that belong together.
:::

## Exercises

1. Think of an app you use daily (e.g. a food delivery app). List 4 objects it might have, with 2 attributes and 2 methods each.
2. Rewrite this procedural code as a class/struct with methods: a `rectangle` with `width`, `height`, `area()` and `perimeter()`.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1 — a food delivery app
| Object | Attributes | Methods |
|---|---|---|
| `Customer` | name, address | `place_order()`, `rate_rider()` |
| `Restaurant` | name, menu | `accept_order()`, `mark_ready()` |
| `Order` | items, status | `add_item()`, `total()` |
| `Rider` | name, location | `pick_up()`, `deliver()` |

There's no single right answer — what matters is grouping **data** with the **behaviour** that uses it.
:::

:::: details Solution 2
::: code-group
```python [Python]
class Rectangle:
    def __init__(self, width, height):
        self.width = width
        self.height = height

    def area(self):
        return self.width * self.height

    def perimeter(self):
        return 2 * (self.width + self.height)

r = Rectangle(3, 4)
assert r.area() == 12 and r.perimeter() == 14
```

```go [Go]
type Rectangle struct {
    Width, Height float64
}

func (r Rectangle) Area() float64      { return r.Width * r.Height }
func (r Rectangle) Perimeter() float64 { return 2 * (r.Width + r.Height) }

// Rectangle{3, 4}.Area() → 12
```
:::
::::
