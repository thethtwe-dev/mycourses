# Concurrency & async

Programs often wait — for the network, the disk, or a database. **Concurrency** lets your program do other work during that waiting.

## Two kinds of slow

| Kind | Example | Best tool |
|---|---|---|
| **I/O-bound** — waiting for something | Downloading pages, API calls, reading files | `asyncio` or threads |
| **CPU-bound** — doing heavy calculation | Image processing, number crunching | `multiprocessing` (multiple processes) |

::: info The GIL
In standard CPython, the **Global Interpreter Lock** lets only one thread run Python bytecode at a time. Threads still help with I/O (they release the GIL while waiting), but not with CPU-heavy work. Newer Python versions offer an optional "free-threaded" build without the GIL, but most code today still assumes it.
:::

## Threads with concurrent.futures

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

## Processes for CPU-heavy work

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

Each process has its own interpreter and its own GIL, so they really run in parallel on multiple CPU cores.

## asyncio

`asyncio` runs many tasks in **one thread**. Each task voluntarily pauses with `await` while it waits, and the event loop switches to another task.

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

Key rules:

- `async def` defines a **coroutine function**.
- `await` can only be used inside `async def`.
- Calling `fetch("A", 2)` alone does **nothing** until it is awaited or scheduled.
- Never call blocking functions like `time.sleep()` or `requests.get()` inside async code — they freeze every task. Use async versions (`asyncio.sleep`, `httpx.AsyncClient`, `aiohttp`).

### Task groups and timeouts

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

If one task in a `TaskGroup` fails, the others are cancelled automatically.

### Limiting concurrency

```python
async def main():
    sem = asyncio.Semaphore(3)             # at most 3 at once

    async def limited(i):
        async with sem:
            return await fetch(str(i), 1)

    await asyncio.gather(*(limited(i) for i in range(10)))
```

## Sharing data safely

When threads change the same data, use a lock:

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

Even better: avoid shared state. Let each worker return a result and combine the results at the end (like `pool.map` does).

## Exercises

1. Use `ThreadPoolExecutor` to check the HTTP status of 10 websites in parallel with `requests`.
2. Rewrite it with `asyncio` and `httpx.AsyncClient`, limiting to 3 requests at a time.
3. Compare the time to compute `count_primes` for four numbers sequentially vs with `ProcessPoolExecutor`.
