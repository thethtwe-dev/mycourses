# Webhook နဲ့ Real-time API များ

ပုံမှန် REST မှာ **client က မေး** ပြီး server က ဖြေပါတယ်။ ဒါပေမဲ့ client က **တစ်ခုခု ဖြစ်တဲ့အခါ** သိချင်လေ့ ရှိပါတယ်: ငွေပေးချေမှု အောင်မြင်တယ်၊ ပစ္စည်းရောက်တယ်၊ chat message အသစ် ဝင်လာတယ်။

## Polling — ရိုးရှင်းတဲ့ နည်း

Client က ထပ်ခါထပ်ခါ မေးပါတယ်:

```
every 5 s:  GET /orders/1001  → {"status": "pending"}
            GET /orders/1001  → {"status": "pending"}
            GET /orders/1001  → {"status": "paid"} ✅
```

✅ ရိုးရှင်း၊ နေရာတိုင်းမှာ အလုပ်လုပ်တယ်။ ❌ ဖြုန်းတီးတယ် (request အများစုက "အသစ် ဘာမှ မရှိ" ပြန်ပေးတယ်) ပြီး polling ကြားကာလအထိ နောက်ကျနိုင်တယ်။ ရံဖန်ရံခါ စစ်ဖို့ အဆင်ပြေပါတယ်၊ အမြန်နှုန်း ဒါမှမဟုတ် scale လိုရင် အောက်က ရွေးချယ်မှုတွေကို သုံးပါ။

## Webhook များ — server-to-server အသိပေးချက်များ

Client က poll လုပ်မယ့်အစား **API provider က ကိုယ့်ကို ခေါ်ပါတယ်**: URL တစ်ခု register လုပ်ထားပြီး event တစ်ခု ဖြစ်တဲ့အခါ သူတို့က အဲဒီကို HTTP `POST` ပို့ပါတယ်။

```
 Payment provider                                   Your server
        │  POST https://shop.example/webhooks/payments     │
        │  {"type": "payment.succeeded", "order_id": 1001} │
        │ ───────────────────────────────────────────────▶ │  mark order 1001 as paid
        │                                  200 OK          │
        │ ◀─────────────────────────────────────────────── │
```

Stripe၊ GitHub၊ PayPal၊ Shopify၊ Slack နဲ့ မြန်မာ payment gateway အများအပြားက ဒီနည်းနဲ့ အလုပ်လုပ်ပါတယ်။

### Webhook တွေကို ဘေးကင်းစွာ လက်ခံခြင်း

ကိုယ့် webhook URL က public ပါ — ဘယ်သူမဆို `payment.succeeded` အတုကို POST လုပ်နိုင်ပါတယ်။ ဒါကြောင့် provider တွေက request တိုင်းကို မျှသုံးတဲ့ secret (HMAC) နဲ့ **sign** လုပ်ပါတယ်။ Body ကို မယုံခင် signature ကို verify လုပ်ရပါမယ်:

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

::: warning မူရင်း body ကို verify လုပ်ပါ
JSON ကို parse မလုပ်ခင် လက်ခံရရှိတဲ့ **byte အတိအကျ** ပေါ်မှာ signature ကို တွက်ပါ။ ပြန် serialize လုပ်ရင် space ဒါမှမဟုတ် key အစဉ် ပြောင်းသွားပြီး signature ပျက်နိုင်ပါတယ်။
:::

### Webhook အကောင်းဆုံး အလေ့အကျင့်များ (လက်ခံသူဘက်)

1. **Signature** နဲ့ timestamp ကို **verify လုပ်ပါ**။
2. **မြန်မြန် ဖြေပါ** (စက္ကန့်အနည်းငယ်အတွင်း `200`) ပြီး နှေးတဲ့အလုပ်ကို background job မှာ လုပ်ပါ — မဟုတ်ရင် provider က timeout ဖြစ်ပြီး ပြန်ကြိုးစားပါလိမ့်မယ်။
3. **ထပ်နေတာတွေကို မျှော်လင့်ပါ။** Provider တွေက fail ဖြစ်ရင် ပြန်ကြိုးစားတာမို့ event တစ်ခုတည်း နှစ်ခါ ရောက်လာနိုင်ပါတယ်။ လုပ်ဆောင်ပြီးသား event ID တွေကို သိမ်းပြီး ထပ်လာတာတွေကို ကျော်ပါ (idempotency ပြန်လာပြီ):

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

4. **အစဉ်မမှန် ရောက်လာတာကို မျှော်လင့်ပါ** — `payment.refunded` က `payment.succeeded` ထက် အရင် ရောက်လာနိုင်ပါတယ်။ Event တွေကို မျက်စိမှိတ် apply မလုပ်ဘဲ လက်ရှိ state ကို စစ်ပါ (ဒါမှမဟုတ် provider ရဲ့ API ကနေ ယူပါ)။

### Webhook တွေ ပို့ခြင်း (provider ဘက်)

**ကိုယ့်** API က webhook တွေ ပို့ရင်: request တိုင်းကို sign လုပ်၊ exponential backoff (1 မိနစ်၊ 5 မိနစ်၊ 30 မိနစ်၊ …) နဲ့ ပြန်ကြိုးစား၊ event id နဲ့ type ထည့်၊ customer တွေ debug လုပ်နိုင်အောင် ပို့ဆောင်မှုတွေကို log လုပ်ပြီး customer ပေးတဲ့ URL တွေကို ခေါ်တဲ့အခါ SSRF ကို ကာကွယ်ပါ။

## Browser နဲ့ app တွေဆီ real-time

Webhook တွေက server တွေအတွက်ပါ။ Update တွေကို **browser နဲ့ mobile app** တွေဆီ push လုပ်ဖို့:

| နည်းစနစ် | ဦးတည်ရာ | သင့်တော်တာ |
|---|---|---|
| **Long polling** | server → client (simulate) | ရိုးရှင်းတဲ့ အရန်၊ သတင်းရှိတဲ့အထိ server က request ကို ဖွင့်ထား |
| **Server-Sent Events (SSE)** | server → client | Live feed၊ အသိပေးချက်၊ progress bar၊ AI response stream |
| **WebSocket** | နှစ်ဖက်လုံး | Chat၊ multiplayer game၊ ပူးပေါင်းတည်းဖြတ်ခြင်း |

### Server-Sent Events

SSE က ရိုးရိုး HTTP ပါ: server က response ကို ဖွင့်ထားပြီး တစ်ခုခု ဖြစ်တိုင်း `data:` စာကြောင်းတွေ ရေးပါတယ်။ Browser တွေက `EventSource` နဲ့ မူလကတည်းက ထောက်ပံ့ပြီး အလိုအလျောက် ပြန်ချိတ်ပါတယ်။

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

Browser ထဲမှာ:

```js
const source = new EventSource("/orders/1001/events");
source.addEventListener("order_status", (e) => {
  console.log(JSON.parse(e.data).status);   // paid, packed, shipped
});
```

### WebSocket များ

WebSocket က အမြဲတမ်း နှစ်ဖက်သွား connection အဖြစ် **upgrade** လုပ်တဲ့ HTTP request တစ်ခုအနေနဲ့ စပါတယ်။ နှစ်ဖက်လုံးက ဘယ်အချိန်မဆို message ပို့နိုင်ပါတယ် — chat အတွက် အကောင်းဆုံးပါ။ FastAPI (`@app.websocket`)၊ Go (`github.com/coder/websocket`) နဲ့ frontend framework တိုင်းက ထောက်ပံ့ပါတယ်။ WebSocket တွေကို scale လုပ်ရတာ ပိုဂရုစိုက်ရပါတယ်: connection တွေက သက်တမ်းရှည်ပြီး မတူတဲ့ server တွေနဲ့ ချိတ်ထားတဲ့ user တွေ ဆက်သွယ်နိုင်အောင် server တွေက message တွေကို မျှသုံးရပါတယ် (ဥပမာ Redis pub/sub နဲ့)။

## ဘယ်ဟာ ရွေးမလဲ?

| လိုအပ်ချက် | ရွေးရမှာ |
|---|---|
| တခြားကုမ္ပဏီရဲ့ server က ကိုယ့် server ကို အသိပေးရမယ် | **Webhook** |
| Browser မှာ live update ပြ (ဦးတည်ရာ တစ်ဖက်) | **SSE** |
| နှစ်ဖက်သွား၊ latency နည်းတဲ့ အပြန်အလှန် | **WebSocket** |
| မိနစ်အနည်းငယ်တိုင်း update ဖြစ်ရင် ရပြီ | **Polling** |

## လေ့ကျင့်ခန်းများ

1. Webhook လက်ခံသူက signature ကို ဘာကြောင့် verify လုပ်ရလဲ၊ sign လုပ်တဲ့အထဲမှာ timestamp ကို ဘာကြောင့် ထည့်လဲ?
2. ကိုယ့် server က နှေးနှေး ဖြေခဲ့လို့ provider က `payment.succeeded` event တူကို ၃ ခါ ပို့ပါတယ်။ Deduplication မရှိရင် ဘာမှားနိုင်လဲ၊ ဘယ်လို ကာကွယ်မလဲ?
3. Secret နှစ်ခုထဲက **တစ်ခုခု** ကို လက်ခံအောင် `verify_webhook` ကို ပြင်ပါ (secret လှည့်ပြောင်းနေတုန်း လိုအပ်ပါတယ်)။
4. ဒါတွေအတွက် SSE ဒါမှမဟုတ် WebSocket ဘယ်ဟာ သုံးမလဲ: (a) live ဘောလုံးရမှတ် စာမျက်နှာ၊ (b) ကစားသမား နှစ်ယောက် စစ်တုရင် game၊ (c) upload progress ပြခြင်း?

## အဖြေများ

::: details အဖြေ ၁
Webhook URL က public ဖြစ်တာမို့ signature မရှိရင် ဘယ်သူမဆို event အတုတွေ ပို့နိုင်ပါတယ် (ဥပမာ ငွေမပေးရသေးတဲ့ order အတွက် "payment succeeded")။ Sign လုပ်တဲ့ message ထဲမှာ timestamp ထည့်ပြီး timestamp ဟောင်းတွေကို ငြင်းပယ်တာက တိုက်ခိုက်သူတွေ အရင်က ဖမ်းယူထားတဲ့ request အစစ်ကို **ပြန်ပို့ (replay)** တာကို တားဆီးပါတယ်။
:::

::: details အဖြေ ၂
Order ကို သုံးခါ ဖြည့်ဆည်းမိတာ၊ customer ကို email သုံးခါ ပို့မိတာ ဒါမှမဟုတ် loyalty point သုံးခါ ထည့်မိတာ ဖြစ်နိုင်ပါတယ်။ လုပ်ဆောင်ပြီးသား event id တစ်ခုချင်းကို (database မှာ unique constraint နဲ့) သိမ်းပြီး ကိုင်တွယ်ပြီးသား event တွေကို ကျော်ပါ — ပြီးတော့ မြန်မြန် ဖြေပြီး နှေးတဲ့ အလုပ်ကို background job မှာ လုပ်ပါ။
:::

::: details အဖြေ ၃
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

::: details အဖြေ ၄
(a) **SSE** — server က ရမှတ်တွေကို push လုပ်ပြီး ကြည့်သူတွေက ဘာမှ မပို့ပါဘူး။ (b) **WebSocket** — ကစားသမား နှစ်ယောက်လုံးက latency နည်းနည်းနဲ့ ရွှေ့ကွက်တွေ ပို့ပါတယ်။ (c) **SSE** (ဒါမှမဟုတ် polling) — တစ်ဖက်သွား progress update များ။
:::
