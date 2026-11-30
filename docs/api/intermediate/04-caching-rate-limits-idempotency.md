# Caching, Rate Limits & Idempotency

Three techniques that make APIs fast, fair and safe to retry.

## HTTP caching

The fastest request is the one that never reaches your server. HTTP has caching built in, controlled by response headers.

### Cache-Control

```http
Cache-Control: public, max-age=3600        any cache (browser, CDN) may store it for 1 hour
Cache-Control: private, max-age=60         only the user's browser, for 1 minute
Cache-Control: no-cache                    store it, but check with the server before using it
Cache-Control: no-store                    never store it (bank statements, personal data)
```

Typical choices:

| Response | Cache-Control |
|---|---|
| Product catalogue | `public, max-age=300` |
| A user's own profile | `private, no-cache` |
| Payment or health data | `no-store` |
| Versioned static files (`app.3f9a2c.js`) | `public, max-age=31536000, immutable` |

### ETags: "has it changed?"

An **ETag** is a fingerprint of the response content. The client sends it back with `If-None-Match`; if nothing changed, the server answers `304 Not Modified` with **no body** — saving bandwidth.

```
1st request:   GET /products/42
               ← 200 OK   ETag: "a1b2c3"   {...full JSON...}

next request:  GET /products/42   If-None-Match: "a1b2c3"
               ← 304 Not Modified          (empty body — use your cached copy)
```

```python
import hashlib
import json

def etag_for(data) -> str:
    body = json.dumps(data, sort_keys=True).encode()
    return '"' + hashlib.sha256(body).hexdigest()[:16] + '"'

def get_product(product: dict, if_none_match: str | None):
    tag = etag_for(product)
    if if_none_match == tag:
        return 304, {"ETag": tag}, None
    return 200, {"ETag": tag, "Cache-Control": "no-cache"}, product

product = {"id": 42, "name": "Green Tea", "price": 1500}
status, headers, body = get_product(product, None)
assert status == 200
status, _, body = get_product(product, headers["ETag"])
assert status == 304 and body is None

product["price"] = 1800                  # data changed → new ETag → full response
assert get_product(product, headers["ETag"])[0] == 200
```

ETags also prevent **lost updates**: a client sends `PATCH` with `If-Match: "a1b2c3"`, and the server rejects it with `412 Precondition Failed` if someone else changed the resource in the meantime.

### Server-side caching

Inside your app, store expensive results in memory or **Redis** for a short time ("cache-aside"): look in the cache; if missing, compute, store with a TTL, return. The hard part is **invalidation** — deleting stale entries when the data changes.

## Rate limiting

Rate limiting protects your API from abuse, accidental infinite loops in clients, and one customer hogging resources.

```http
HTTP/1.1 429 Too Many Requests
Retry-After: 30
RateLimit-Limit: 100
RateLimit-Remaining: 0
RateLimit-Reset: 30
```

### The token bucket algorithm

Each client has a bucket holding up to `capacity` tokens; tokens refill at a steady rate; each request takes one token. Empty bucket → `429`. It allows short **bursts** while enforcing an average rate.

```python
import time

class TokenBucket:
    def __init__(self, capacity: int, refill_per_second: float, clock=time.monotonic):
        self.capacity = capacity
        self.rate = refill_per_second
        self.clock = clock
        self.tokens = float(capacity)
        self.updated = clock()

    def allow(self) -> bool:
        now = self.clock()
        self.tokens = min(self.capacity, self.tokens + (now - self.updated) * self.rate)
        self.updated = now
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        return False

now = [0.0]                                  # a fake clock so the example is predictable
bucket = TokenBucket(capacity=5, refill_per_second=1, clock=lambda: now[0])

results = [bucket.allow() for _ in range(7)]
print(results)            # [True, True, True, True, True, False, False] — burst of 5, then limited
now[0] += 2               # 2 seconds later: 2 new tokens
assert [bucket.allow() for _ in range(3)] == [True, True, False]
```

In production, keep one bucket per API key / user / IP, stored in **Redis** so all your servers share the counts — or let an API gateway, Nginx or a cloud service do it.

## Idempotency: safe retries

Networks fail. A mobile app sends `POST /payments`, the connection drops, and the app doesn't know whether the payment went through. If it retries, the customer might be **charged twice**.

The fix: the client generates a unique **idempotency key** for each logical operation and sends it with every attempt:

```http
POST /payments
Idempotency-Key: 5f1c9a2e-7b3d-4f8a-9c21-0e4d6b8a1f37
Content-Type: application/json

{"order_id": 1001, "amount": 25000}
```

The server stores the key with the result. If the same key arrives again, it returns the **saved response** instead of doing the work twice.

```python
import uuid

class PaymentService:
    def __init__(self):
        self.processed = {}       # idempotency key → saved response (use a DB/Redis with a TTL)
        self.charges = []

    def create_payment(self, key: str, order_id: int, amount: int):
        if key in self.processed:
            return self.processed[key]               # replay: same response, no new charge
        self.charges.append((order_id, amount))      # the real side effect
        response = (201, {"payment_id": len(self.charges), "order_id": order_id, "amount": amount})
        self.processed[key] = response
        return response

svc = PaymentService()
key = str(uuid.uuid4())
first = svc.create_payment(key, 1001, 25000)
retry = svc.create_payment(key, 1001, 25000)       # network retry
assert first == retry and len(svc.charges) == 1     # charged exactly once
```

Stripe, PayPal and most payment APIs work this way. In a real system, also store a hash of the request body and reject a reused key with a *different* body (`422`).

## Exercises

1. Choose a `Cache-Control` value for: (a) a list of countries, (b) `GET /me` (the logged-in user), (c) an image whose URL contains its content hash.
2. Using `TokenBucket` with capacity 3 and 0.5 tokens per second, how many of 10 requests made at the same instant succeed? How long until the next one is allowed?
3. Why is `PUT /users/7` naturally idempotent, but `POST /payments` isn't?
4. Extend `PaymentService` to reject a reused idempotency key when the amount differs.

## Solutions

::: details Solution 1
(a) `public, max-age=86400` — it rarely changes. (b) `private, no-cache` — personal and may change. (c) `public, max-age=31536000, immutable` — a new version gets a new URL anyway.
:::

::: details Solution 2
```python
t = [0.0]
b = TokenBucket(capacity=3, refill_per_second=0.5, clock=lambda: t[0])
assert sum(b.allow() for _ in range(10)) == 3
t[0] += 2                     # 0.5 tokens/s → one token after 2 seconds
assert b.allow()
```
3 succeed; the next is allowed after **2 seconds**.
:::

::: details Solution 3
`PUT` sets the resource to a given state — doing it twice leaves the same state. `POST /payments` performs a new action each time (a new charge), so repeating it has a different effect.
:::

::: details Solution 4
```python
class SafePaymentService(PaymentService):
    def __init__(self):
        super().__init__()
        self.request_for_key = {}

    def create_payment(self, key, order_id, amount):
        fingerprint = (order_id, amount)
        seen = self.request_for_key.setdefault(key, fingerprint)
        if seen != fingerprint:
            return 422, {"error": {"code": "idempotency_key_reused",
                                   "message": "This key was used with a different request."}}
        return super().create_payment(key, order_id, amount)

s = SafePaymentService()
k = str(uuid.uuid4())
assert s.create_payment(k, 1001, 25000)[0] == 201
assert s.create_payment(k, 1001, 99999)[0] == 422
assert len(s.charges) == 1
```
:::
