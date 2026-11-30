# Design Patterns

**Design patterns** are proven, named solutions to problems that come up again and again in software design. The classic catalogue is the 1994 book *Design Patterns* by the "Gang of Four", which groups them into three families:

| Family | Concerned with | Patterns in this lesson |
|---|---|---|
| **Creational** | How objects are created | Factory, Builder, Singleton |
| **Structural** | How objects are combined | Adapter, Decorator |
| **Behavioral** | How objects communicate | Strategy, Observer |

::: tip Learn the problem, not just the code
Each pattern below starts with the **problem** it solves. Use a pattern only when you actually have that problem.
:::

---

## Factory

**Problem:** code needs to create one of several related types, chosen at runtime (from config, user input, a file extension...).

::: code-group
```python [Python]
class PDFExporter:
    def export(self, data): return f"PDF with {len(data)} rows"

class CSVExporter:
    def export(self, data): return "\n".join(",".join(map(str, r)) for r in data)

class JSONExporter:
    def export(self, data):
        import json
        return json.dumps(data)

_EXPORTERS = {"pdf": PDFExporter, "csv": CSVExporter, "json": JSONExporter}

def create_exporter(fmt: str):
    try:
        return _EXPORTERS[fmt]()
    except KeyError:
        raise ValueError(f"Unknown format: {fmt}") from None

exporter = create_exporter("csv")
print(exporter.export([[1, "tea"], [2, "coffee"]]))
```

```go [Go]
type Exporter interface {
    Export(data [][]string) string
}

type CSVExporter struct{}
type JSONExporter struct{}

func (CSVExporter) Export(d [][]string) string {
    lines := make([]string, len(d))
    for i, row := range d {
        lines[i] = strings.Join(row, ",")
    }
    return strings.Join(lines, "\n")
}

func (JSONExporter) Export(d [][]string) string {
    b, _ := json.Marshal(d)
    return string(b)
}

func NewExporter(format string) (Exporter, error) {
    switch format {
    case "csv":
        return CSVExporter{}, nil
    case "json":
        return JSONExporter{}, nil
    default:
        return nil, fmt.Errorf("unknown format: %s", format)
    }
}
```
:::

---

## Builder

**Problem:** an object has many optional settings, and a constructor with 10 parameters is unreadable.

::: code-group
```python [Python]
# Python usually solves this with keyword arguments and defaults:
class HttpRequest:
    def __init__(self, url, method="GET", headers=None, body=None, timeout=30):
        self.url, self.method = url, method
        self.headers = headers or {}
        self.body, self.timeout = body, timeout

req = HttpRequest("https://api.example.com", method="POST", timeout=5)

# A fluent builder is still useful for step-by-step construction:
class QueryBuilder:
    def __init__(self, table):
        self._table, self._where, self._limit = table, [], None

    def where(self, cond):
        self._where.append(cond)
        return self                 # return self to allow chaining

    def limit(self, n):
        self._limit = n
        return self

    def build(self):
        sql = f"SELECT * FROM {self._table}"
        if self._where:
            sql += " WHERE " + " AND ".join(self._where)
        if self._limit:
            sql += f" LIMIT {self._limit}"
        return sql

print(QueryBuilder("users").where("age > 18").where("active = 1").limit(10).build())
```

```go [Go]
// Go idiom: "functional options"
type Server struct {
    host    string
    port    int
    timeout time.Duration
}

type Option func(*Server)

func WithPort(p int) Option              { return func(s *Server) { s.port = p } }
func WithTimeout(d time.Duration) Option { return func(s *Server) { s.timeout = d } }

func NewServer(host string, opts ...Option) *Server {
    s := &Server{host: host, port: 8080, timeout: 30 * time.Second} // defaults
    for _, opt := range opts {
        opt(s)
    }
    return s
}

srv := NewServer("localhost", WithPort(9000), WithTimeout(5*time.Second))
```
:::

---

## Singleton

**Problem:** exactly one instance should exist (e.g. a configuration object or connection pool).

::: code-group
```python [Python]
# The simplest singleton in Python is a module — modules are only loaded once.
# config.py
settings = {"debug": False, "db_url": "sqlite:///app.db"}

# anywhere else
# from config import settings
```

```go [Go]
var (
    instance *Config
    once     sync.Once
)

func GetConfig() *Config {
    once.Do(func() {            // thread-safe, runs exactly once
        instance = loadConfig()
    })
    return instance
}
```
:::

::: warning Use sparingly
Singletons are **global state** in disguise: they make testing harder and hide dependencies. Usually it's better to create one instance in `main` and **pass it** to what needs it (dependency injection).
:::

---

## Adapter

**Problem:** you have a class with the wrong interface — for example a third-party library — and you want it to fit your interface.

::: code-group
```python [Python]
from typing import Protocol

class Notifier(Protocol):
    def send(self, to: str, message: str) -> None: ...

# third-party SDK with a different shape — we can't change it
class TwilioClient:
    def create_message(self, body, from_, to):
        print(f"[Twilio] {from_} → {to}: {body}")

class TwilioAdapter:
    def __init__(self, client: TwilioClient, sender: str):
        self.client, self.sender = client, sender

    def send(self, to, message):                 # our interface
        self.client.create_message(body=message, from_=self.sender, to=to)

notifier: Notifier = TwilioAdapter(TwilioClient(), "+95900000")
notifier.send("+95911111", "Your order shipped")
```

```go [Go]
type Notifier interface {
    Send(to, message string) error
}

// third-party type we can't change
type TwilioClient struct{}

func (TwilioClient) CreateMessage(body, from, to string) error {
    fmt.Printf("[Twilio] %s → %s: %s\n", from, to, body)
    return nil
}

type TwilioAdapter struct {
    client TwilioClient
    from   string
}

func (a TwilioAdapter) Send(to, message string) error {
    return a.client.CreateMessage(message, a.from, to)
}
```
:::

---

## Decorator (pattern)

**Problem:** add behaviour (logging, caching, retries) to an object **without changing its class**, by wrapping it in another object with the same interface.

::: code-group
```python [Python]
from typing import Protocol

class Notifier(Protocol):
    def send(self, to: str, message: str) -> None: ...

class EmailNotifier:
    def send(self, to, message):
        print(f"email to {to}: {message}")

class LoggingNotifier:                     # wraps ANY notifier
    def __init__(self, inner: Notifier):
        self.inner = inner

    def send(self, to, message):
        print(f"[log] sending to {to}")
        self.inner.send(to, message)

class UppercaseNotifier:
    def __init__(self, inner: Notifier):
        self.inner = inner

    def send(self, to, message):
        self.inner.send(to, message.upper())

n = LoggingNotifier(UppercaseNotifier(EmailNotifier()))   # stack them
n.send("su@mail.com", "hello")
```

```go [Go]
type EmailNotifier struct{}

func (EmailNotifier) Send(to, msg string) error {
    fmt.Printf("email to %s: %s\n", to, msg)
    return nil
}

type LoggingNotifier struct{ Inner Notifier }

func (l LoggingNotifier) Send(to, msg string) error {
    log.Printf("sending to %s", to)
    return l.Inner.Send(to, msg)
}

// stack them
var n Notifier = LoggingNotifier{Inner: EmailNotifier{}}
```
:::

HTTP **middleware** in Go and Python's `@decorator` syntax are both forms of this idea.

---

## Strategy

**Problem:** you need to switch between several algorithms at runtime (sorting, pricing, routing...).

You've already seen it: the `Discount` example in [SOLID](./01-solid-principles) **is** the Strategy pattern. In Python and Go, a strategy can even be a plain **function**:

::: code-group
```python [Python]
def by_price(p): return p["price"]
def by_rating(p): return -p["rating"]

def sort_products(products, strategy):
    return sorted(products, key=strategy)

products = [{"name": "A", "price": 300, "rating": 4.1},
            {"name": "B", "price": 100, "rating": 4.8}]
print(sort_products(products, by_rating)[0]["name"])   # B
```

```go [Go]
type Product struct {
    Name   string
    Price  float64
    Rating float64
}

type SortStrategy func(a, b Product) int

var ByPrice SortStrategy = func(a, b Product) int { return cmp.Compare(a.Price, b.Price) }
var ByRating SortStrategy = func(a, b Product) int { return cmp.Compare(b.Rating, a.Rating) }

func SortProducts(ps []Product, strategy SortStrategy) {
    slices.SortFunc(ps, strategy)
}
```
:::

---

## Observer

**Problem:** when something happens in one object, several other objects need to react — without the first object knowing who they are.

::: code-group
```python [Python]
from collections import defaultdict

class EventBus:
    def __init__(self):
        self._subscribers = defaultdict(list)

    def subscribe(self, event, handler):
        self._subscribers[event].append(handler)

    def publish(self, event, data):
        for handler in self._subscribers[event]:
            handler(data)


bus = EventBus()
bus.subscribe("order_placed", lambda o: print(f"📧 email receipt for #{o['id']}"))
bus.subscribe("order_placed", lambda o: print(f"📦 notify warehouse for #{o['id']}"))
bus.subscribe("order_placed", lambda o: print(f"📊 analytics +{o['total']}"))

bus.publish("order_placed", {"id": 42, "total": 25000})
```

```go [Go]
type Handler func(data any)

type EventBus struct {
    mu   sync.RWMutex
    subs map[string][]Handler
}

func NewEventBus() *EventBus {
    return &EventBus{subs: make(map[string][]Handler)}
}

func (b *EventBus) Subscribe(event string, h Handler) {
    b.mu.Lock()
    defer b.mu.Unlock()
    b.subs[event] = append(b.subs[event], h)
}

func (b *EventBus) Publish(event string, data any) {
    b.mu.RLock()
    handlers := b.subs[event]
    b.mu.RUnlock()
    for _, h := range handlers {
        h(data)
    }
}
```
:::

The order code just publishes `order_placed`. Adding SMS notifications later means one new `subscribe` call — the order code never changes.

---

## Summary

| Pattern | Use when you need to... |
|---|---|
| Factory | Choose which type to create at runtime |
| Builder / Options | Create objects with many optional settings |
| Singleton | Guarantee one instance (prefer passing it explicitly) |
| Adapter | Make an incompatible interface fit yours |
| Decorator | Add behaviour by wrapping, without changing the original |
| Strategy | Swap algorithms at runtime |
| Observer | Let many objects react to an event |

## Exercises

1. Build a `ShapeFactory` that creates shapes from strings like `"circle 5"` or `"rect 3 4"`.
2. Write a `CachingRepository` decorator that wraps any repository and caches `get(id)` results.
3. Add an Observer-based event system to a small game: when a player levels up, update the UI, play a sound and save progress — as three separate subscribers.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

:::: details Solution 1
::: code-group
```python [Python]
import math

class Circle:
    def __init__(self, r): self.r = r
    def area(self): return math.pi * self.r ** 2

class Rect:
    def __init__(self, w, h): self.w, self.h = w, h
    def area(self): return self.w * self.h

class ShapeFactory:
    _makers = {"circle": (Circle, 1), "rect": (Rect, 2)}

    @classmethod
    def create(cls, spec: str):
        kind, *args = spec.split()
        try:
            maker, n_args = cls._makers[kind]
        except KeyError:
            raise ValueError(f"Unknown shape: {kind}") from None
        if len(args) != n_args:
            raise ValueError(f"{kind} needs {n_args} number(s)")
        return maker(*map(float, args))

assert ShapeFactory.create("rect 3 4").area() == 12
assert round(ShapeFactory.create("circle 1").area(), 2) == 3.14
```

```go [Go]
type Shape interface{ Area() float64 }

type Circle struct{ R float64 }
type Rect struct{ W, H float64 }

func (c Circle) Area() float64 { return math.Pi * c.R * c.R }
func (r Rect) Area() float64   { return r.W * r.H }

func NewShape(spec string) (Shape, error) {
    f := strings.Fields(spec)
    if len(f) == 0 {
        return nil, errors.New("empty spec")
    }
    nums := make([]float64, len(f)-1)
    for i, s := range f[1:] {
        n, err := strconv.ParseFloat(s, 64)
        if err != nil {
            return nil, err
        }
        nums[i] = n
    }
    switch {
    case f[0] == "circle" && len(nums) == 1:
        return Circle{nums[0]}, nil
    case f[0] == "rect" && len(nums) == 2:
        return Rect{nums[0], nums[1]}, nil
    }
    return nil, fmt.Errorf("bad shape spec %q", spec)
}
```
:::
::::

:::: details Solution 2
::: code-group
```python [Python]
class UserRepository:
    def __init__(self):
        self.db_calls = 0
    def get(self, user_id):
        self.db_calls += 1               # pretend this is a slow database query
        return {"id": user_id, "name": f"user{user_id}"}

class CachingRepository:
    def __init__(self, inner):
        self.inner = inner
        self._cache = {}

    def get(self, user_id):
        if user_id not in self._cache:
            self._cache[user_id] = self.inner.get(user_id)
        return self._cache[user_id]

    def __getattr__(self, name):         # forward everything else to the wrapped repo
        return getattr(self.inner, name)

repo = UserRepository()
cached = CachingRepository(repo)
cached.get(1); cached.get(1); cached.get(2)
assert repo.db_calls == 2
```

```go [Go]
type User struct {
    ID   int
    Name string
}

type Repository interface {
    Get(id int) (User, error)
}

type CachingRepository struct {
    inner Repository
    mu    sync.Mutex
    cache map[int]User
}

func NewCachingRepository(inner Repository) *CachingRepository {
    return &CachingRepository{inner: inner, cache: map[int]User{}}
}

func (c *CachingRepository) Get(id int) (User, error) {
    c.mu.Lock()
    defer c.mu.Unlock()
    if u, ok := c.cache[id]; ok {
        return u, nil
    }
    u, err := c.inner.Get(id)
    if err == nil {
        c.cache[id] = u
    }
    return u, err
}
```
:::
::::

:::: details Solution 3
::: code-group
```python [Python]
from collections import defaultdict

class EventBus:
    def __init__(self):
        self._subs = defaultdict(list)
    def subscribe(self, event, handler):
        self._subs[event].append(handler)
    def publish(self, event, **data):
        for handler in self._subs[event]:
            handler(**data)

class Player:
    def __init__(self, name, bus):
        self.name, self.level, self.xp, self.bus = name, 1, 0, bus

    def gain_xp(self, amount):
        self.xp += amount
        while self.xp >= 100:
            self.xp -= 100
            self.level += 1
            self.bus.publish("level_up", player=self)

log = []
bus = EventBus()
bus.subscribe("level_up", lambda player: log.append(f"UI: level {player.level}!"))
bus.subscribe("level_up", lambda player: log.append("Sound: fanfare.wav"))
bus.subscribe("level_up", lambda player: log.append(f"Save: {player.name} L{player.level}"))

Player("Aung", bus).gain_xp(150)
assert log == ["UI: level 2!", "Sound: fanfare.wav", "Save: Aung L2"]
```

```go [Go]
type Player struct {
    Name      string
    Level, XP int
}

type LevelUpHandler func(p *Player)

type Game struct {
    onLevelUp []LevelUpHandler
}

func (g *Game) OnLevelUp(h LevelUpHandler) { g.onLevelUp = append(g.onLevelUp, h) }

func (g *Game) GainXP(p *Player, amount int) {
    p.XP += amount
    for p.XP >= 100 {
        p.XP -= 100
        p.Level++
        for _, h := range g.onLevelUp {
            h(p)
        }
    }
}

func setup() *Game {
    g := &Game{}
    g.OnLevelUp(func(p *Player) { fmt.Println("UI: level", p.Level) })
    g.OnLevelUp(func(p *Player) { fmt.Println("Sound: fanfare.wav") })
    g.OnLevelUp(func(p *Player) { fmt.Println("Save:", p.Name, p.Level) })
    return g
}
```
:::
::::
