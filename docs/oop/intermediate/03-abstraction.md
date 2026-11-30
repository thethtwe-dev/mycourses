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
