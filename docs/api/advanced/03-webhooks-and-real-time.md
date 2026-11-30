# Webhooks & Real-time APIs

In normal REST, the **client asks** and the server answers. But often the client wants to know **when something happens**: a payment succeeded, a delivery arrived, a new chat message came in.

## Polling — the simple way

The client asks repeatedly:

```
every 5 s:  GET /orders/1001  → {"status": "pending"}
            GET /orders/1001  → {"status": "pending"}
            GET /orders/1001  → {"status": "paid"} ✅
```

✅ Simple, works everywhere. ❌ Wasteful (most requests return "nothing new") and delayed by up to the polling interval. Fine for occasional checks; use the options below when you need speed or scale.

## Webhooks — server-to-server notifications

Instead of the client polling, the **API provider calls you**: you register a URL, and when an event happens, they send an HTTP `POST` to it.

```
 Payment provider                                   Your server
        │  POST https://shop.example/webhooks/payments     │
        │  {"type": "payment.succeeded", "order_id": 1001} │
        │ ───────────────────────────────────────────────▶ │  mark order 1001 as paid
        │                                  200 OK          │
        │ ◀─────────────────────────────────────────────── │
```

Stripe, GitHub, PayPal, Shopify, Slack and many Myanmar payment gateways work this way.

### Receiving webhooks safely

Your webhook URL is public — anyone could POST a fake `payment.succeeded`. Providers therefore **sign** each request with a shared secret (HMAC). You must verify the signature before trusting the body:

```python
import hashlib
import hmac
import json
import time

WEBHOOK_SECRET = b"whsec_shared_secret_from_the_provider"

def sign(body: bytes, timestamp: int, secret: bytes = WEBHOOK_SECRET) -> str:
    message = f"{timestamp}.".encode() + body          # include the time to stop replays
    return hmac.new(secret, message, hashlib.sha256).hexdigest()

def verify_webhook(body: bytes, timestamp: int, signature: str, tolerance: int = 300) -> dict:
    if abs(time.time() - timestamp) > tolerance:
        raise PermissionError("timestamp too old — possible replay")
    expected = sign(body, timestamp)
    if not hmac.compare_digest(expected, signature):
        raise PermissionError("invalid signature")
    return json.loads(body)

# --- what the provider sends ---
body = json.dumps({"id": "evt_1", "type": "payment.succeeded", "order_id": 1001}).encode()
ts = int(time.time())
sig = sign(body, ts)

# --- what your endpoint does ---
event = verify_webhook(body, ts, sig)
assert event["type"] == "payment.succeeded"

forged = body.replace(b"1001", b"9999")
try:
    verify_webhook(forged, ts, sig)
    raise AssertionError("forged body must be rejected")
except PermissionError as e:
    print("rejected:", e)                               # rejected: invalid signature
```

::: warning Verify the raw body
Compute the signature over the **exact bytes** you received — before parsing JSON. Re-serializing can change spaces or key order and break the signature.
:::

### Webhook best practices (receiver side)

1. **Verify the signature** and timestamp.
2. **Respond fast** (`200` within a few seconds) and do slow work in a background job — otherwise the provider times out and retries.
3. **Expect duplicates.** Providers retry on failure, so the same event may arrive twice. Store processed event IDs and skip repeats (idempotency again):

```python
processed_events: set[str] = set()
paid_orders: list[int] = []

def handle_event(event: dict) -> str:
    if event["id"] in processed_events:
        return "duplicate ignored"
    processed_events.add(event["id"])
    if event["type"] == "payment.succeeded":
        paid_orders.append(event["order_id"])
    return "processed"

assert handle_event(event) == "processed"
assert handle_event(event) == "duplicate ignored"
assert paid_orders == [1001]
```

4. **Expect out-of-order delivery** — `payment.refunded` might arrive before `payment.succeeded`. Check the current state (or fetch it from the provider's API) instead of blindly applying events.

### Sending webhooks (provider side)

If **your** API sends webhooks: sign every request, retry with exponential backoff (1 min, 5 min, 30 min, …), include an event id and type, log deliveries so customers can debug, and protect against SSRF when calling customer-provided URLs.

## Real-time to browsers and apps

Webhooks are for servers. For pushing updates to **browsers and mobile apps**:

| Technique | Direction | Good for |
|---|---|---|
| **Long polling** | server → client (simulated) | Simple fallback; server holds the request open until there's news |
| **Server-Sent Events (SSE)** | server → client | Live feeds, notifications, progress bars, streaming AI responses |
| **WebSockets** | both ways | Chat, multiplayer games, collaborative editing |

### Server-Sent Events

SSE is plain HTTP: the server keeps the response open and writes `data:` lines whenever something happens. Browsers support it natively with `EventSource`, and it reconnects automatically.

```http
HTTP/1.1 200 OK
Content-Type: text/event-stream

event: order_status
data: {"order_id": 1001, "status": "paid"}

event: order_status
data: {"order_id": 1001, "status": "shipped"}
```

<!-- check: file=sse_app.py -->
```python
# sse_app.py
import asyncio
import json

from fastapi import FastAPI
from fastapi.responses import StreamingResponse

app = FastAPI()

async def order_updates(order_id: int, delay: float = 1.0):
    for status in ["paid", "packed", "shipped"]:
        await asyncio.sleep(delay)                      # pretend to wait for real events
        payload = json.dumps({"order_id": order_id, "status": status})
        yield f"event: order_status\ndata: {payload}\n\n"

@app.get("/orders/{order_id}/events")
async def events(order_id: int, delay: float = 1.0):
    return StreamingResponse(order_updates(order_id, delay), media_type="text/event-stream")
```

<!-- check: file=test_sse_app.py -->
```python
# test_sse_app.py
from fastapi.testclient import TestClient
from sse_app import app

def test_stream_sends_three_updates():
    with TestClient(app).stream("GET", "/orders/1001/events", params={"delay": 0}) as r:
        assert r.headers["content-type"].startswith("text/event-stream")
        statuses = [line for line in r.iter_lines() if line.startswith("data:")]
    assert len(statuses) == 3 and '"shipped"' in statuses[-1]
```

In the browser:

```js
const source = new EventSource("/orders/1001/events");
source.addEventListener("order_status", (e) => {
  console.log(JSON.parse(e.data).status);   // paid, packed, shipped
});
```

### WebSockets

A WebSocket starts as an HTTP request that **upgrades** to a permanent two-way connection. Both sides can send messages at any time — ideal for chat. FastAPI (`@app.websocket`), Go (`github.com/coder/websocket`) and every frontend framework support it. Scaling WebSockets needs more care: connections are long-lived, and servers must share messages (e.g. via Redis pub/sub) so users connected to different servers can talk.

## Which to choose?

| Need | Choose |
|---|---|
| Another company's server should notify yours | **Webhooks** |
| Show live updates in a browser (one direction) | **SSE** |
| Two-way, low-latency interaction | **WebSockets** |
| Updates every few minutes are fine | **Polling** |

## Exercises

1. Why must a webhook receiver verify a signature, and why include a timestamp in what's signed?
2. A provider sends the same `payment.succeeded` event 3 times because your server responded slowly. What could go wrong without deduplication, and how do you prevent it?
3. Modify `verify_webhook` to accept **either** of two secrets (needed while rotating a secret).
4. Would you use SSE or WebSockets for: (a) a live football score page, (b) a two-player chess game, (c) showing upload progress?

## Solutions

::: details Solution 1
The webhook URL is public, so without a signature anyone could send fake events (e.g. "payment succeeded" for an unpaid order). Including the timestamp in the signed message, and rejecting old timestamps, stops attackers from **replaying** a genuine request they captured earlier.
:::

::: details Solution 2
The order could be fulfilled three times, the customer emailed three times, or loyalty points added three times. Store each processed event id (with a unique constraint in the database) and skip events you've already handled — and respond quickly, doing slow work in a background job.
:::

::: details Solution 3
```python
def verify_webhook_rotating(body: bytes, timestamp: int, signature: str,
                            secrets: list[bytes], tolerance: int = 300) -> dict:
    if abs(time.time() - timestamp) > tolerance:
        raise PermissionError("timestamp too old")
    if not any(hmac.compare_digest(sign(body, timestamp, s), signature) for s in secrets):
        raise PermissionError("invalid signature")
    return json.loads(body)

old, new = b"old-secret", b"new-secret"
ts = int(time.time())
for secret in (old, new):
    assert verify_webhook_rotating(body, ts, sign(body, ts, secret), [old, new])["order_id"] == 1001
```
:::

::: details Solution 4
(a) **SSE** — the server pushes scores, viewers don't send anything. (b) **WebSockets** — both players send moves with low latency. (c) **SSE** (or polling) — one-way progress updates.
:::
