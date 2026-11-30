# Iterator နဲ့ Context Manager များ

Python ရဲ့ `for` loop နဲ့ `with` statement နှစ်ခုလုံးက **protocol** တွေကနေ အလုပ်လုပ်ပါတယ် — ဘယ် object မဆို implement လုပ်လို့ရတဲ့ အထူး method တွေပါ။

## Iterator protocol

`for x in obj` လို့ ရေးလိုက်ရင် Python က နောက်ကွယ်မှာ ဒီလို လုပ်ပါတယ်:

<!-- check: skip -->
```python
it = iter(obj)          # calls obj.__iter__()
while True:
    try:
        x = next(it)    # calls it.__next__()
    except StopIteration:
        break
    # loop body uses x
```

- **Iterable** မှာ iterator ကို ပြန်ပေးတဲ့ `__iter__()` ရှိပါတယ်။
- **Iterator** မှာ နောက် value ကို ပြန်ပေးတဲ့ (ဒါမှမဟုတ် `StopIteration` ထုတ်တဲ့) `__next__()` ရှိပါတယ်။

### ကိုယ်ပိုင် iterator class

```python
class Countdown:
    def __init__(self, start):
        self.current = start

    def __iter__(self):
        return self

    def __next__(self):
        if self.current <= 0:
            raise StopIteration
        value = self.current
        self.current -= 1
        return value

for n in Countdown(3):
    print(n)   # 3 2 1
```

### ပိုလွယ်တဲ့ နည်း: generator

Generator function က protocol တစ်ခုလုံးကို ကိုယ့်အစား implement လုပ်ပေးပါတယ်:

```python
class Countdown:
    def __init__(self, start):
        self.start = start

    def __iter__(self):
        n = self.start
        while n > 0:
            yield n
            n -= 1
```

`for` loop တစ်ခါတိုင်း generator အသစ် ရတာမို့ ဒီ version ကို **အကြိမ်ကြိမ်** loop ပတ်လို့ ရပါတယ်။

## itertools — iterator စွမ်းအားများ

```python
from itertools import chain, count, groupby, product, combinations, permutations

list(chain([1, 2], [3]))             # [1, 2, 3]
list(combinations("ABC", 2))         # [('A','B'), ('A','C'), ('B','C')]
list(permutations("AB"))             # [('A','B'), ('B','A')]
list(product([0, 1], repeat=2))      # [(0,0), (0,1), (1,0), (1,1)]

for i in count(start=10, step=5):    # 10, 15, 20, ... forever
    if i > 25:
        break

words = ["apple", "avocado", "banana", "blueberry", "cherry"]
for letter, group in groupby(words, key=lambda w: w[0]):
    print(letter, list(group))
```

::: warning `groupby` ကို စီထားတဲ့ input ပေးရပါမယ်
Key တူပြီး **ဆက်တိုက်** ရှိနေတဲ့ item တွေကိုပဲ အုပ်စုဖွဲ့ပါတယ်။ အဲဒီ key နဲ့ပဲ အရင် စီထားပါ။
:::

## Context manager များ

`with` statement က error ဖြစ်ခဲ့ရင်တောင် ရှင်းလင်းခြင်း (cleanup) ကို အာမခံပါတယ် — file ပိတ်ခြင်း၊ lock လွှတ်ခြင်း၊ database transaction အဆုံးသတ်ခြင်း စတာတွေပါ။

<!-- check: skip -->
```python
with open("data.txt", encoding="utf-8") as f:
    data = f.read()
# file is closed here, even if read() raised an exception
```

### Class နဲ့ ရေးခြင်း

`__enter__` နဲ့ `__exit__` ကို implement လုပ်ပါ:

```python
import time

class Timer:
    def __enter__(self):
        self.start = time.perf_counter()
        return self                      # value bound by "as"

    def __exit__(self, exc_type, exc, tb):
        self.elapsed = time.perf_counter() - self.start
        print(f"Elapsed: {self.elapsed:.3f}s")
        return False                     # don't swallow exceptions

with Timer() as t:
    sum(range(5_000_000))
```

### `contextlib` နဲ့ ရေးခြင်း

များသောအားဖြင့် ပိုရိုးရှင်းပါတယ် — `yield` ရှေ့က code က setup၊ နောက်က code က cleanup ပါ:

```python
from contextlib import contextmanager
import os

@contextmanager
def change_dir(path):
    old = os.getcwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(old)          # always go back

with change_dir("/tmp"):
    print(os.getcwd())         # /tmp
print(os.getcwd())             # back to where we were
```

### အသုံးဝင်တဲ့ helper များ

```python
from contextlib import suppress

with suppress(FileNotFoundError):
    os.remove("maybe-missing.txt")    # no error if the file isn't there
```

## လေ့ကျင့်ခန်းများ

1. `__iter__` ထဲမှာ `yield` ကိုသုံးပြီး `range(start, stop, step)` လို အလုပ်လုပ်တဲ့ `Range` class ကို ရေးပါ။
2. File တစ်ခု ဆောက်ပြီး သူ့ path ကို yield လုပ်ပေးကာ ပြီးရင် ပြန်ဖျက်ပေးတဲ့ context manager `temporary_file(content)` ကို ရေးပါ။
3. `itertools.combinations` ကိုသုံးပြီး list တစ်ခုထဲက ပေါင်းလဒ်က target နဲ့ ညီတဲ့ အတွဲအားလုံးကို ရှာပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```python
class Range:
    def __init__(self, start, stop=None, step=1):
        if stop is None:                 # Range(5) means Range(0, 5)
            start, stop = 0, start
        if step == 0:
            raise ValueError("step must not be zero")
        self.start, self.stop, self.step = start, stop, step

    def __iter__(self):
        n = self.start
        while (n < self.stop) if self.step > 0 else (n > self.stop):
            yield n
            n += self.step

print(list(Range(5)))          # [0, 1, 2, 3, 4]
print(list(Range(2, 10, 3)))   # [2, 5, 8]
print(list(Range(5, 0, -2)))   # [5, 3, 1]
```
:::

::: details အဖြေ ၂
```python
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path

@contextmanager
def temporary_file(content):
    fd, name = tempfile.mkstemp(suffix=".txt")
    os.close(fd)
    path = Path(name)
    path.write_text(content, encoding="utf-8")
    try:
        yield path
    finally:
        path.unlink(missing_ok=True)   # always clean up

with temporary_file("hello") as p:
    print(p.read_text())   # hello
print(p.exists())          # False
```
:::

::: details အဖြေ ၃
```python
from itertools import combinations

def pairs_with_sum(nums, target):
    return [(a, b) for a, b in combinations(nums, 2) if a + b == target]

print(pairs_with_sum([1, 5, 3, 7, 4, 2], 8))   # [(1, 7), (5, 3)]
```

ဒါက အတွဲတိုင်းကို စစ်တာမို့ O(n²) ပါ။ Hash set ကိုသုံးတဲ့ O(n) နည်းလမ်းကို DSA course မှာ ပြထားပါတယ်။
:::
