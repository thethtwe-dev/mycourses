# Abstraction: Abstract Class နဲ့ Protocol များ

**Abstraction** ဆိုတာ တစ်ခုခုက **ဘာ** လုပ်လဲကို ပြပြီး **ဘယ်လို** လုပ်လဲကို ဖုံးကွယ်ထားတာပါ။ ကားမောင်းတဲ့အခါ စတီယာရင်နဲ့ ခြေနင်းတွေကို သုံးပါတယ် — fuel injection အကြောင်း မစဉ်းစားပါဘူး။

Code မှာ abstraction ကို များသောအားဖြင့် **စာချုပ် (contract)** အနေနဲ့ ဖော်ပြပါတယ်: "`Storage` ဖြစ်တဲ့ ဘယ်အရာမဆို `save()` နဲ့ `load()` ရှိရမယ်။"

## Abstract base class များ (Python)

**Abstract base class** (ABC) က subclass တွေ **မဖြစ်မနေ** implement လုပ်ရမယ့် method တွေကို သတ်မှတ်ပါတယ်။ Abstract class ကိုယ်တိုင်ရဲ့ object ကို ဆောက်လို့ မရပါဘူး။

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

`MemoryStorage` က `load` ကို implement လုပ်ဖို့ မေ့သွားရင် **object ဆောက်ဖို့ ကြိုးစားတာနဲ့ ချက်ချင်း** Python က error ထုတ်ပါတယ် — ပျောက်နေတဲ့ method ကို ခေါ်တဲ့အချိန်ထက် အများကြီး စောပါတယ်။

## Protocol များ (Python) — structural typing

`Protocol` က လိုအပ်တဲ့ method တွေကို **inheritance မပါဘဲ** ဖော်ပြပါတယ်။ Go interface တွေလိုပဲ method ကိုက်ညီတဲ့ ဘယ် class မဆို ကိုက်ပါတယ်။ mypy လို type checker တွေက စစ်ပေးပါတယ်။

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

### ABC လား Protocol လား?

| ABC | Protocol |
|---|---|
| Subclass တွေက ရှင်းရှင်းလင်းလင်း **အမွေဆက်ခံ ရမယ်** | Method မှန်ရှိတဲ့ ဘယ် class မဆို ကိုက်တယ် |
| **Implement လုပ်ပြီးသား** helper method တွေ မျှပေးနိုင်တယ် | ပုံသဏ္ဌာန်ကိုပဲ ဖော်ပြတယ် |
| Object ဆောက်တဲ့အချိန်မှာ စစ်တယ် | Type checker (mypy) က စစ်တယ် |
| သင့်တော်တာ: framework၊ plugin base class | သင့်တော်တာ: dependency၊ testing၊ third-party class |

## Interface များ (Go)

Go ရဲ့ interface တွေက protocol တွေ **ပါပဲ** — အမြဲ structural ပါ:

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

Go interface တွေမှာ implement လုပ်ပြီးသား method မပါနိုင်တာမို့ မျှသုံးတဲ့ helper တွေက interface ကို လက်ခံတဲ့ ရိုးရိုး function တွေ ဖြစ်ပါတယ်:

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

## Abstraction ဘာကြောင့် အရေးကြီးလဲ: implementation တွေကို လဲလှယ်ခြင်း

**Abstraction** ပေါ်မှာ မှီခိုတဲ့ code က ဘယ် implementation နဲ့မဆို အလုပ်လုပ်ပါတယ်:

```
                  ┌─────────────────────┐
  UserService ───▶│ Storage (interface) │
                  └──────────┬──────────┘
           ┌─────────────────┼─────────────────┐
     MemoryStorage      FileStorage     PostgresStorage
       (tests)            (dev)          (production)
```

Test တွေမှာ မြန်တဲ့ in-memory version ကို ပေးပြီး production မှာ database အစစ်ကို ပေးပါတယ် — **`UserService` ကို မပြင်ရဘဲ** ပါ။

## Abstraction အဆင့်များ

Abstraction ကောင်းတယ်ဆိုတာ function တစ်ခုချင်းစီက **အသေးစိတ် အဆင့်တစ်ဆင့်တည်း** မှာ အလုပ်လုပ်တာကိုလည်း ဆိုလိုပါတယ်:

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

## လေ့ကျင့်ခန်းများ

1. Abstract `area()` နဲ့ `perimeter()` ပါပြီး နှစ်ခုလုံးကို သုံးတဲ့ concrete `describe()` ပါတဲ့ abstract `Shape` ABC တစ်ခု ဆောက်ပါ။
2. `get` နဲ့ `set` ပါတဲ့ `Cache` protocol/interface တစ်ခု သတ်မှတ်ပြီး in-memory version တစ်ခုနဲ့ N စက္ကန့်ကြာရင် key တွေကို မေ့သွားတဲ့ "expiring" version တစ်ခု implement လုပ်ပါ။
3. `Sender` interface ပေါ် မှီခိုတဲ့ `NotificationService` တစ်ခု ရေးပြီး message တွေကို list ထဲ မှတ်ထားတဲ့ fake sender နဲ့ test လုပ်ပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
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

:::: details အဖြေ ၂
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

:::: details အဖြေ ၃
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
