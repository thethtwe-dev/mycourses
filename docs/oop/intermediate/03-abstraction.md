# Abstraction: Abstract Classes & Protocols

**Abstraction** means showing **what** something does and hiding **how** it does it. When you drive a car you use the steering wheel and pedals — you don't think about fuel injection.

In code, abstraction is usually expressed as a **contract**: "anything that is a `Storage` must have `save()` and `load()`."

## Abstract base classes (Python)

An **abstract base class** (ABC) defines methods that subclasses **must** implement. You can't create an object of the abstract class itself.

```python
from abc import ABC, abstractmethod

class Storage(ABC):
    @abstractmethod
    def save(self, key: str, value: str) -> None: ...

    @abstractmethod
    def load(self, key: str) -> str | None: ...

    # a normal method can use the abstract ones
    def save_many(self, items: dict[str, str]) -> None:
        for k, v in items.items():
            self.save(k, v)


class MemoryStorage(Storage):
    def __init__(self):
        self._data = {}

    def save(self, key, value):
        self._data[key] = value

    def load(self, key):
        return self._data.get(key)


# Storage()          # ❌ TypeError: Can't instantiate abstract class
s = MemoryStorage()
s.save_many({"a": "1", "b": "2"})
print(s.load("a"))   # 1
```

If `MemoryStorage` forgot to implement `load`, Python raises an error **as soon as you try to create one** — much earlier than calling the missing method.

## Protocols (Python) — structural typing

A `Protocol` describes the required methods **without inheritance**. Any class with matching methods fits, just like Go interfaces. Type checkers like mypy verify it.

```python
from typing import Protocol

class Storage(Protocol):
    def save(self, key: str, value: str) -> None: ...
    def load(self, key: str) -> str | None: ...


class FileStorage:                     # note: does NOT inherit from Storage
    def __init__(self, folder: str):
        self.folder = folder

    def save(self, key: str, value: str) -> None:
        with open(f"{self.folder}/{key}.txt", "w", encoding="utf-8") as f:
            f.write(value)

    def load(self, key: str) -> str | None:
        try:
            with open(f"{self.folder}/{key}.txt", encoding="utf-8") as f:
                return f.read()
        except FileNotFoundError:
            return None


def backup(src: Storage, dst: Storage, keys: list[str]) -> None:
    for k in keys:
        if (v := src.load(k)) is not None:
            dst.save(k, v)
```

### ABC or Protocol?

| ABC | Protocol |
|---|---|
| Subclasses **must inherit** explicitly | Any class with the right methods fits |
| Can share **implemented** helper methods | Only describes the shape |
| Checked when the object is created | Checked by the type checker (mypy) |
| Good for: frameworks, plugin base classes | Good for: dependencies, testing, third-party classes |

## Interfaces (Go)

Go's interfaces **are** protocols — always structural:

```go
type Storage interface {
    Save(key, value string) error
    Load(key string) (string, bool)
}

type MemoryStorage struct {
    data map[string]string
}

func NewMemoryStorage() *MemoryStorage {
    return &MemoryStorage{data: map[string]string{}}
}

func (m *MemoryStorage) Save(key, value string) error {
    m.data[key] = value
    return nil
}

func (m *MemoryStorage) Load(key string) (string, bool) {
    v, ok := m.data[key]
    return v, ok
}

// compile-time check that *MemoryStorage satisfies Storage
var _ Storage = (*MemoryStorage)(nil)
```

Since Go interfaces can't contain implemented methods, shared helpers are plain functions that accept the interface:

```go
func SaveMany(s Storage, items map[string]string) error {
    for k, v := range items {
        if err := s.Save(k, v); err != nil {
            return err
        }
    }
    return nil
}
```

## Why abstraction matters: swapping implementations

Code that depends on the **abstraction** works with any implementation:

```
                  ┌─────────────────────┐
  UserService ───▶│ Storage (interface) │
                  └──────────┬──────────┘
           ┌─────────────────┼─────────────────┐
     MemoryStorage      FileStorage     PostgresStorage
       (tests)            (dev)          (production)
```

In tests you pass a fast in-memory version; in production, the real database — **without changing `UserService`**.

## Levels of abstraction

Good abstraction also means each function works at **one level of detail**:

```python
# ❌ mixed levels — business rules and low-level details together
def register(email, password):
    if "@" not in email: ...
    hashed = hashlib.sha256(password.encode()).hexdigest()
    conn = sqlite3.connect("app.db")
    conn.execute("INSERT INTO users ...")

# ✅ one level — reads like a story
def register(email, password):
    validate_email(email)
    user = User(email, hash_password(password))
    user_repository.save(user)
    send_welcome_email(user)
```

## Exercises

1. Create an abstract `Shape` ABC with abstract `area()` and `perimeter()` and a concrete `describe()` that uses both.
2. Define a `Cache` protocol/interface with `get` and `set`, implement an in-memory version and an "expiring" version that forgets keys after N seconds.
3. Write a `NotificationService` that depends on a `Sender` interface, and test it with a fake sender that records messages in a list.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
```python
from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self) -> float: ...

    @abstractmethod
    def perimeter(self) -> float: ...

    def describe(self) -> str:            # concrete method built on the abstract ones
        return f"{type(self).__name__}: area={self.area():.2f}, perimeter={self.perimeter():.2f}"

class Rectangle(Shape):
    def __init__(self, w, h):
        self.w, self.h = w, h
    def area(self):
        return self.w * self.h
    def perimeter(self):
        return 2 * (self.w + self.h)

assert Rectangle(3, 4).describe() == "Rectangle: area=12.00, perimeter=14.00"
```
:::

:::: details Solution 2
::: code-group
```python [Python]
import time
from typing import Any, Protocol

class Cache(Protocol):
    def get(self, key: str) -> Any | None: ...
    def set(self, key: str, value: Any) -> None: ...

class MemoryCache:
    def __init__(self):
        self._data = {}
    def get(self, key):
        return self._data.get(key)
    def set(self, key, value):
        self._data[key] = value

class ExpiringCache:
    def __init__(self, ttl_seconds: float, clock=time.monotonic):
        self.ttl = ttl_seconds
        self.clock = clock                # injectable → easy to test
        self._data = {}

    def set(self, key, value):
        self._data[key] = (value, self.clock() + self.ttl)

    def get(self, key):
        item = self._data.get(key)
        if item is None:
            return None
        value, expires = item
        if self.clock() >= expires:
            del self._data[key]
            return None
        return value

now = [0.0]
c = ExpiringCache(10, clock=lambda: now[0])
c.set("token", "abc")
assert c.get("token") == "abc"
now[0] = 11                               # time travel
assert c.get("token") is None
```

```go [Go]
type Cache interface {
    Get(key string) (string, bool)
    Set(key, value string)
}

type entry struct {
    value   string
    expires time.Time
}

type ExpiringCache struct {
    mu   sync.Mutex
    ttl  time.Duration
    data map[string]entry
    now  func() time.Time // injectable clock
}

func NewExpiringCache(ttl time.Duration) *ExpiringCache {
    return &ExpiringCache{ttl: ttl, data: map[string]entry{}, now: time.Now}
}

func (c *ExpiringCache) Set(key, value string) {
    c.mu.Lock()
    defer c.mu.Unlock()
    c.data[key] = entry{value, c.now().Add(c.ttl)}
}

func (c *ExpiringCache) Get(key string) (string, bool) {
    c.mu.Lock()
    defer c.mu.Unlock()
    e, ok := c.data[key]
    if !ok || !c.now().Before(e.expires) {
        delete(c.data, key)
        return "", false
    }
    return e.value, true
}
```
:::
::::

:::: details Solution 3
::: code-group
```python [Python]
from typing import Protocol

class Sender(Protocol):
    def send(self, to: str, message: str) -> None: ...

class NotificationService:
    def __init__(self, sender: Sender):
        self.sender = sender

    def welcome(self, user_email: str) -> None:
        self.sender.send(user_email, "Welcome aboard! 🎉")

class FakeSender:
    def __init__(self):
        self.sent = []
    def send(self, to, message):
        self.sent.append((to, message))

fake = FakeSender()
NotificationService(fake).welcome("su@example.com")
assert fake.sent == [("su@example.com", "Welcome aboard! 🎉")]
```

```go [Go]
type Sender interface {
    Send(to, message string) error
}

type NotificationService struct{ sender Sender }

func (s NotificationService) Welcome(email string) error {
    return s.sender.Send(email, "Welcome aboard! 🎉")
}

// in notification_test.go
type fakeSender struct{ sent []string }

func (f *fakeSender) Send(to, msg string) error {
    f.sent = append(f.sent, to+": "+msg)
    return nil
}

func TestWelcome(t *testing.T) {
    fake := &fakeSender{}
    NotificationService{fake}.Welcome("su@example.com")
    if len(fake.sent) != 1 {
        t.Fatalf("sent %d messages; want 1", len(fake.sent))
    }
}
```
:::
::::
