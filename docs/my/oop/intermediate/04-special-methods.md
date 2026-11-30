# Special Method နဲ့ Operator Overloading

`+`, `==`, `len()`, `print()` နဲ့ `for` loop လို built-in operation တွေက **special method** မှန်မှန် (Python ရဲ့ "dunder" method — **d**ouble **under**score) ဒါမှမဟုတ် **interface** မှန်မှန် (Go) ကို implement လုပ်ထားရင် ကိုယ်ပိုင် type တွေပေါ်မှာ အလုပ်လုပ်ပါတယ်။

## Vector type တစ်ခု

::: code-group
```python [Python]
import math

class Vector:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):                 # for developers / debugging
        return f"Vector({self.x}, {self.y})"

    def __str__(self):                  # for print()
        return f"({self.x}, {self.y})"

    def __add__(self, other):           # v1 + v2
        return Vector(self.x + other.x, self.y + other.y)

    def __sub__(self, other):           # v1 - v2
        return Vector(self.x - other.x, self.y - other.y)

    def __mul__(self, k):               # v * 3
        return Vector(self.x * k, self.y * k)

    __rmul__ = __mul__                  # 3 * v

    def __eq__(self, other):            # v1 == v2
        return isinstance(other, Vector) and (self.x, self.y) == (other.x, other.y)

    def __hash__(self):                 # usable in sets / as dict keys
        return hash((self.x, self.y))

    def __abs__(self):                  # abs(v)
        return math.hypot(self.x, self.y)

    def __bool__(self):                 # if v:
        return bool(self.x or self.y)


a = Vector(1, 2)
b = Vector(3, 4)
print(a + b)          # (4, 6)
print(b - a)          # (2, 2)
print(2 * a)          # (2, 4)
print(abs(b))         # 5.0
print(a == Vector(1, 2))   # True
```

```go [Go]
// Go has NO operator overloading — use clear method names instead
type Vector struct{ X, Y float64 }

func (v Vector) String() string {           // fmt.Stringer → used by Println
    return fmt.Sprintf("(%g, %g)", v.X, v.Y)
}

func (v Vector) Add(o Vector) Vector   { return Vector{v.X + o.X, v.Y + o.Y} }
func (v Vector) Sub(o Vector) Vector   { return Vector{v.X - o.X, v.Y - o.Y} }
func (v Vector) Scale(k float64) Vector { return Vector{v.X * k, v.Y * k} }
func (v Vector) Len() float64          { return math.Hypot(v.X, v.Y) }

func main() {
    a, b := Vector{1, 2}, Vector{3, 4}
    fmt.Println(a.Add(b))          // (4, 6)
    fmt.Println(b.Sub(a))          // (2, 2)
    fmt.Println(a.Scale(2))        // (2, 4)
    fmt.Println(b.Len())           // 5
    fmt.Println(a == Vector{1, 2}) // true — structs with comparable fields support ==
}
```
:::

::: info Go ရဲ့ ရွေးချယ်မှု
`a + b` က အမြဲ အဓိပ္ပာယ် တစ်ခုတည်း ဖြစ်စေဖို့ Go ကို ဒီဇိုင်းဆွဲသူတွေက operator overloading ကို ချန်ထားခဲ့ပါတယ်။ `Add` လို method နာမည်တွေက နည်းနည်း ပိုရှည်ပေမဲ့ ဘယ်တော့မှ အံ့အားသင့်စရာ မဖြစ်ပါဘူး။
:::

## အသုံးများတဲ့ Python special method များ

| Method | ဘာကြောင့် run လဲ |
|---|---|
| `__init__` | `Vector(1, 2)` |
| `__repr__`, `__str__` | `repr(v)`, `print(v)`, f-string များ |
| `__eq__`, `__lt__`, `__le__`... | `==`, `<`, `<=` |
| `__hash__` | `hash(v)`, set များ၊ dict key များ |
| `__add__`, `__sub__`, `__mul__`... | `+`, `-`, `*` |
| `__len__` | `len(x)` |
| `__getitem__`, `__setitem__` | `x[i]`, `x[i] = v` |
| `__contains__` | `item in x` |
| `__iter__` | `for item in x` |
| `__call__` | `x()` — object ကို function လို ခေါ်ခြင်း |
| `__enter__`, `__exit__` | `with x:` |

## Collection type တစ်ခု ဆောက်ခြင်း

::: code-group
```python [Python]
class Playlist:
    def __init__(self, name):
        self.name = name
        self._songs = []

    def add(self, song):
        self._songs.append(song)

    def __len__(self):
        return len(self._songs)

    def __getitem__(self, index):       # also enables slicing and for-loops
        return self._songs[index]

    def __contains__(self, song):
        return song in self._songs


p = Playlist("Chill")
p.add("Song A")
p.add("Song B")
print(len(p))          # 2
print(p[0])            # Song A
print("Song B" in p)   # True
for song in p:
    print(song)
```

```go [Go]
type Playlist struct {
    Name  string
    songs []string
}

func (p *Playlist) Add(song string) { p.songs = append(p.songs, song) }
func (p *Playlist) Len() int        { return len(p.songs) }
func (p *Playlist) At(i int) string { return p.songs[i] }
func (p *Playlist) Contains(song string) bool {
    return slices.Contains(p.songs, song)
}

// All returns an iterator so callers can use: for s := range p.All()  (Go 1.23+)
func (p *Playlist) All() iter.Seq[string] {
    return slices.Values(p.songs)
}
```
:::

## အစဉ်လိုက် နှိုင်းယှဉ်ခြင်းနဲ့ စီခြင်း

::: code-group
```python [Python]
from functools import total_ordering

@total_ordering                       # fills in <=, >, >= from __eq__ and __lt__
class Version:
    def __init__(self, major, minor):
        self.major, self.minor = major, minor

    def __eq__(self, other):
        return (self.major, self.minor) == (other.major, other.minor)

    def __lt__(self, other):
        return (self.major, self.minor) < (other.major, other.minor)

    def __repr__(self):
        return f"v{self.major}.{self.minor}"

print(sorted([Version(1, 10), Version(1, 2), Version(0, 9)]))
# [v0.9, v1.2, v1.10]
```

```go [Go]
type Version struct{ Major, Minor int }

func (v Version) Compare(o Version) int {
    if c := cmp.Compare(v.Major, o.Major); c != 0 {
        return c
    }
    return cmp.Compare(v.Minor, o.Minor)
}

func main() {
    vs := []Version{{1, 10}, {1, 2}, {0, 9}}
    slices.SortFunc(vs, Version.Compare)   // method expression as a function
    fmt.Println(vs)                         // [{0 9} {1 2} {1 10}]
}
```
:::

::: tip Python မှာ အတိုကောက်
`@dataclass(order=True)` က `__eq__`, `__lt__` နဲ့ ဆွေမျိုးတွေကို ကိုယ့်အစား ထုတ်ပေးပါတယ် — Python course ရဲ့ **Dataclass နဲ့ Enum များ** သင်ခန်းစာကို ကြည့်ပါ။
:::

## လေ့ကျင့်ခန်းများ

1. Amount နဲ့ currency ပါတဲ့ `Money` type တစ်ခု ဆောက်ပါ။ `+` (currency တူမှသာ)၊ `==`၊ `<` နဲ့ လှပတဲ့ `str()` ကို ထောက်ပံ့ပါ။ Go မှာ `Add`, `Equal`, `Less` နဲ့ `String` ကို ရေးပါ။
2. Python မှာ `m[i][j]`, `+` နဲ့ `*` (`@` အတွက် `__matmul__` နဲ့ matrix multiplication) ကို ထောက်ပံ့တဲ့ `Matrix` type တစ်ခု ဆောက်ပါ။
3. `len(deck)`, `deck[0]`, `random.choice(deck)` နဲ့ `for card in deck` ကို ထောက်ပံ့တဲ့ ဖဲထုပ် `Deck` တစ်ခု ဆောက်ပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

:::: details အဖြေ ၁
::: code-group
```python [Python]
from functools import total_ordering

@total_ordering
class Money:
    def __init__(self, amount: int, currency: str):
        self.amount, self.currency = amount, currency

    def _check(self, other):
        if not isinstance(other, Money) or other.currency != self.currency:
            raise ValueError("Currencies must match")

    def __add__(self, other):
        self._check(other)
        return Money(self.amount + other.amount, self.currency)

    def __eq__(self, other):
        return isinstance(other, Money) and (self.amount, self.currency) == (other.amount, other.currency)

    def __hash__(self):
        return hash((self.amount, self.currency))

    def __lt__(self, other):
        self._check(other)
        return self.amount < other.amount

    def __str__(self):
        return f"{self.amount:,} {self.currency}"

a, b = Money(1500, "MMK"), Money(2500, "MMK")
assert str(a + b) == "4,000 MMK" and a < b and a == Money(1500, "MMK")
```

```go [Go]
type Money struct {
    Amount   int64
    Currency string
}

func (m Money) Add(o Money) (Money, error) {
    if m.Currency != o.Currency {
        return Money{}, errors.New("currencies must match")
    }
    return Money{m.Amount + o.Amount, m.Currency}, nil
}

func (m Money) Equal(o Money) bool { return m == o }
func (m Money) Less(o Money) bool  { return m.Currency == o.Currency && m.Amount < o.Amount }
func (m Money) String() string     { return fmt.Sprintf("%d %s", m.Amount, m.Currency) }
```
:::
::::

::: details အဖြေ ၂
```python
class Matrix:
    def __init__(self, rows):
        self.rows = [list(r) for r in rows]

    @property
    def shape(self):
        return len(self.rows), len(self.rows[0])

    def __getitem__(self, i):            # m[i] returns a row, so m[i][j] works
        return self.rows[i]

    def __add__(self, other):
        if self.shape != other.shape:
            raise ValueError("Shapes must match")
        return Matrix([[a + b for a, b in zip(r1, r2)] for r1, r2 in zip(self.rows, other.rows)])

    def __matmul__(self, other):         # m1 @ m2
        n, m = self.shape
        m2, p = other.shape
        if m != m2:
            raise ValueError("Inner dimensions must match")
        cols = list(zip(*other.rows))
        return Matrix([[sum(a * b for a, b in zip(row, col)) for col in cols] for row in self.rows])

    def __eq__(self, other):
        return isinstance(other, Matrix) and self.rows == other.rows

    def __repr__(self):
        return f"Matrix({self.rows})"

A = Matrix([[1, 2], [3, 4]])
B = Matrix([[5, 6], [7, 8]])
assert A[1][0] == 3
assert A + B == Matrix([[6, 8], [10, 12]])
assert A @ B == Matrix([[19, 22], [43, 50]])
```
:::

::: details အဖြေ ၃
```python
import random
from collections import namedtuple

Card = namedtuple("Card", ["rank", "suit"])

class Deck:
    ranks = [str(n) for n in range(2, 11)] + list("JQKA")
    suits = "♠ ♥ ♦ ♣".split()

    def __init__(self):
        self._cards = [Card(r, s) for s in self.suits for r in self.ranks]

    def __len__(self):
        return len(self._cards)

    def __getitem__(self, position):   # enables indexing, slicing, for-loops and random.choice
        return self._cards[position]

deck = Deck()
assert len(deck) == 52
assert deck[0] == Card("2", "♠")
assert random.choice(deck) in list(deck)
print(deck[:3])
```

`__len__` နဲ့ `__getitem__` နှစ်ခုတည်း implement လုပ်လိုက်ရုံနဲ့ `Deck` က built-in sequence လို အလုပ်လုပ်ပါတယ် — ဒါက Python special method တွေရဲ့ စွမ်းအားပါ။
:::
