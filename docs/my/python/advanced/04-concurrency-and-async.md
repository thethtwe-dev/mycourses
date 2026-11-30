# Concurrency နဲ့ async

Program တွေက network၊ disk ဒါမှမဟုတ် database ကို မကြာခဏ စောင့်နေရပါတယ်။ **Concurrency** က အဲဒီလို စောင့်နေတုန်း တခြားအလုပ်တွေ လုပ်နိုင်အောင် လုပ်ပေးပါတယ်။

## နှေးတာ နှစ်မျိုး

| အမျိုးအစား | ဥပမာ | အကောင်းဆုံး tool |
|---|---|---|
| **I/O-bound** — တစ်ခုခုကို စောင့်နေရတာ | Page download လုပ်ခြင်း၊ API ခေါ်ခြင်း၊ file ဖတ်ခြင်း | `asyncio` ဒါမှမဟုတ် thread |
| **CPU-bound** — တွက်ချက်မှု အကြီးအကျယ် လုပ်ရတာ | ပုံ processing၊ ကိန်းဂဏန်း တွက်ချက်ခြင်း | `multiprocessing` (process အများ) |

::: info GIL
ပုံမှန် CPython မှာ **Global Interpreter Lock** က တစ်ကြိမ်မှာ thread တစ်ခုကိုပဲ Python bytecode run ခွင့်ပေးပါတယ်။ Thread တွေက I/O အတွက် အထောက်အကူ ဖြစ်ပါသေးတယ် (စောင့်နေချိန်မှာ GIL ကို လွှတ်ပေးလို့ပါ)၊ ဒါပေမဲ့ CPU အလုပ်များတဲ့ ကိစ္စမှာတော့ မကူညီနိုင်ပါဘူး။ Python version အသစ်တွေမှာ GIL မပါတဲ့ "free-threaded" build ကို ရွေးချယ်လို့ ရပေမဲ့ ဒီနေ့ code အများစုက GIL ရှိတယ်လို့ပဲ ယူဆထားပါသေးတယ်။
:::

## concurrent.futures နဲ့ thread များ

```python
import time
from concurrent.futures import ThreadPoolExecutor

def download(url: str) -> str:
    time.sleep(1)                 # pretend network delay
    return f"done: {url}"

urls = [f"https://example.com/page{i}" for i in range(5)]

start = time.perf_counter()
with ThreadPoolExecutor(max_workers=5) as pool:
    results = list(pool.map(download, urls))
print(results)
print(f"{time.perf_counter() - start:.1f}s")   # ~1s instead of ~5s
```

## CPU အလုပ်များတဲ့ ကိစ္စအတွက် process များ

```python
from concurrent.futures import ProcessPoolExecutor

def count_primes(limit: int) -> int:
    count = 0
    for n in range(2, limit):
        if all(n % d for d in range(2, int(n ** 0.5) + 1)):
            count += 1
    return count

if __name__ == "__main__":        # required for multiprocessing on Windows/macOS
    with ProcessPoolExecutor() as pool:
        print(list(pool.map(count_primes, [50_000, 60_000, 70_000, 80_000])))
```

Process တစ်ခုချင်းစီမှာ ကိုယ်ပိုင် interpreter နဲ့ ကိုယ်ပိုင် GIL ရှိတာမို့ CPU core အများပေါ်မှာ တကယ် ပြိုင်တူ (parallel) run ပါတယ်။

## asyncio

`asyncio` က task အများကြီးကို **thread တစ်ခုတည်း** ထဲမှာ run ပါတယ်။ Task တစ်ခုချင်းစီက စောင့်နေရချိန်မှာ `await` နဲ့ ကိုယ့်ဘာသာ ခဏရပ်ပေးပြီး event loop က တခြား task ကို ပြောင်း run ပါတယ်။

```python
import asyncio

async def fetch(name: str, delay: float) -> str:
    print(f"start {name}")
    await asyncio.sleep(delay)     # waiting — other tasks run meanwhile
    print(f"end {name}")
    return name

async def main():
    results = await asyncio.gather(
        fetch("A", 2),
        fetch("B", 1),
        fetch("C", 1.5),
    )
    print(results)                 # ['A', 'B', 'C'] — in call order

asyncio.run(main())                # total ≈ 2s, not 4.5s
```

အဓိက စည်းမျဉ်းများ:

- `async def` က **coroutine function** ကို ကြေညာပါတယ်။
- `await` ကို `async def` ထဲမှာပဲ သုံးလို့ရပါတယ်။
- `fetch("A", 2)` ကို ခေါ်ရုံသက်သက်နဲ့ await မလုပ် ဒါမှမဟုတ် schedule မလုပ်မချင်း **ဘာမှ မဖြစ်ပါဘူး**။
- `time.sleep()` ဒါမှမဟုတ် `requests.get()` လို block လုပ်တဲ့ function တွေကို async code ထဲမှာ ဘယ်တော့မှ မခေါ်ပါနဲ့ — task အားလုံးကို ရပ်တန့်သွားစေပါတယ်။ Async version တွေ (`asyncio.sleep`, `httpx.AsyncClient`, `aiohttp`) ကို သုံးပါ။

### Task group နဲ့ timeout များ

```python
import asyncio

async def main():
    async with asyncio.TaskGroup() as tg:      # Python 3.11+
        t1 = tg.create_task(fetch("A", 1))
        t2 = tg.create_task(fetch("B", 2))
    print(t1.result(), t2.result())

    try:
        async with asyncio.timeout(0.5):
            await fetch("slow", 5)
    except TimeoutError:
        print("Took too long")

asyncio.run(main())
```

`TaskGroup` ထဲက task တစ်ခု fail ဖြစ်ရင် ကျန်တဲ့ task တွေကို အလိုအလျောက် ဖျက်သိမ်း (cancel) ပါတယ်။

### တပြိုင်နက် run တာကို ကန့်သတ်ခြင်း

```python
async def main():
    sem = asyncio.Semaphore(3)             # at most 3 at once

    async def limited(i):
        async with sem:
            return await fetch(str(i), 1)

    await asyncio.gather(*(limited(i) for i in range(10)))
```

## Data ကို ဘေးကင်းစွာ မျှသုံးခြင်း

Thread တွေက data တစ်ခုတည်းကို ပြင်ကြရင် lock ကို သုံးပါ:

```python
import threading

counter = 0
lock = threading.Lock()

def increment():
    global counter
    for _ in range(100_000):
        with lock:
            counter += 1
```

ဒီထက်ပိုကောင်းတာက shared state ကို ရှောင်တာပါ။ Worker တစ်ခုချင်းစီကို ရလဒ် ပြန်ပေးခိုင်းပြီး နောက်ဆုံးမှ ရလဒ်တွေကို ပေါင်းပါ (`pool.map` လုပ်သလိုမျိုး)။

## လေ့ကျင့်ခန်းများ

1. `ThreadPoolExecutor` နဲ့ `requests` ကိုသုံးပြီး website ၁၀ ခုရဲ့ HTTP status ကို ပြိုင်တူ စစ်ပါ။
2. အဲဒါကို `asyncio` နဲ့ `httpx.AsyncClient` သုံးပြီး ပြန်ရေးပါ။ တစ်ကြိမ်မှာ request ၃ ခုထက် မပိုအောင် ကန့်သတ်ပါ။
3. ကိန်း ၄ လုံးအတွက် `count_primes` ကို တစ်ခုပြီးတစ်ခု တွက်တာနဲ့ `ProcessPoolExecutor` နဲ့ တွက်တာ ကြာချိန်ကို နှိုင်းယှဉ်ပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
<!-- check: skip -->
```python
from concurrent.futures import ThreadPoolExecutor
import requests

SITES = [
    "https://www.python.org", "https://go.dev", "https://github.com",
    "https://www.wikipedia.org", "https://www.google.com", "https://www.bbc.com",
    "https://stackoverflow.com", "https://www.mozilla.org", "https://pypi.org",
    "https://example.com",
]

def status(url):
    try:
        return url, requests.get(url, timeout=10).status_code
    except requests.RequestException as e:
        return url, f"error: {type(e).__name__}"

with ThreadPoolExecutor(max_workers=10) as pool:
    for url, code in pool.map(status, SITES):
        print(code, url)
```
:::

::: details အဖြေ ၂
<!-- check: skip -->
```python
import asyncio
import httpx   # pip install httpx

SITES = ["https://www.python.org", "https://go.dev", "https://github.com"]  # ...

async def status(client, sem, url):
    async with sem:                     # at most 3 requests at a time
        try:
            r = await client.get(url, timeout=10)
            return url, r.status_code
        except httpx.HTTPError as e:
            return url, f"error: {type(e).__name__}"

async def main():
    sem = asyncio.Semaphore(3)
    async with httpx.AsyncClient(follow_redirects=True) as client:
        results = await asyncio.gather(*(status(client, sem, u) for u in SITES))
    for url, code in results:
        print(code, url)

asyncio.run(main())
```
:::

::: details အဖြေ ၃
```python
import time
from concurrent.futures import ProcessPoolExecutor

def count_primes(limit):
    return sum(1 for n in range(2, limit)
               if all(n % d for d in range(2, int(n ** 0.5) + 1)))

if __name__ == "__main__":
    limits = [20_000, 30_000, 40_000, 50_000]

    start = time.perf_counter()
    sequential = [count_primes(n) for n in limits]
    t_seq = time.perf_counter() - start

    start = time.perf_counter()
    with ProcessPoolExecutor() as pool:
        parallel = list(pool.map(count_primes, limits))
    t_par = time.perf_counter() - start

    assert sequential == parallel
    print(f"sequential: {t_seq:.2f}s, processes: {t_par:.2f}s")
```

Core ၄ ခုပါတဲ့ စက်မှာ process version က များသောအားဖြင့် ၂–၄ ဆ ပိုမြန်ပါတယ်။ **Thread** နဲ့ဆိုရင်တော့ GIL ကြောင့် မမြန်လာပါဘူး။
:::
