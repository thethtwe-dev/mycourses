# Caching၊ Rate Limit နဲ့ Idempotency

API တွေကို မြန်၊ တရားမျှတပြီး ပြန်ကြိုးစားဖို့ ဘေးကင်းစေတဲ့ နည်းစနစ် သုံးခု။

## HTTP caching

အမြန်ဆုံး request က server ကို ဘယ်တော့မှ မရောက်တဲ့ request ပါ။ HTTP မှာ response header တွေနဲ့ ထိန်းချုပ်တဲ့ caching ပါပြီးသားပါ။

### Cache-Control

```http
Cache-Control: public, max-age=3600        any cache (browser, CDN) may store it for 1 hour
Cache-Control: private, max-age=60         only the user's browser, for 1 minute
Cache-Control: no-cache                    store it, but check with the server before using it
Cache-Control: no-store                    never store it (bank statements, personal data)
```

ပုံမှန် ရွေးချယ်မှုများ:

| Response | Cache-Control |
|---|---|
| Product catalogue | `public, max-age=300` |
| User ရဲ့ ကိုယ်ပိုင် profile | `private, no-cache` |
| ငွေပေးချေမှု ဒါမှမဟုတ် ကျန်းမာရေး data | `no-store` |
| Version ပါတဲ့ static file (`app.3f9a2c.js`) | `public, max-age=31536000, immutable` |

### ETag များ: "ပြောင်းသွားပြီလား?"

**ETag** ဆိုတာ response content ရဲ့ လက်ဗွေပါ။ Client က `If-None-Match` နဲ့ ပြန်ပို့ပါတယ်၊ ဘာမှ မပြောင်းရင် server က **body မပါဘဲ** `304 Not Modified` နဲ့ ဖြေပါတယ် — bandwidth သက်သာပါတယ်။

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

ETag တွေက **lost update** တွေကိုလည်း တားဆီးပါတယ်: client က `If-Match: "a1b2c3"` နဲ့ `PATCH` ကို ပို့ပြီး ကြားထဲမှာ တခြားသူက resource ကို ပြောင်းခဲ့ရင် server က `412 Precondition Failed` နဲ့ ငြင်းပယ်ပါတယ်။

### Server ဘက် caching

App ထဲမှာ ကုန်ကျစရိတ်များတဲ့ ရလဒ်တွေကို memory ဒါမှမဟုတ် **Redis** ထဲမှာ ခဏ သိမ်းပါ ("cache-aside"): cache ထဲ ရှာ၊ မရှိရင် တွက်၊ TTL နဲ့ သိမ်း၊ ပြန်ပေး။ ခက်တဲ့အပိုင်းက **invalidation** ပါ — data ပြောင်းတဲ့အခါ ဟောင်းနေတဲ့ entry တွေကို ဖျက်ခြင်း။

## Rate limiting

Rate limiting က API ကို အလွဲသုံးစားမှု၊ client တွေထဲက မတော်တဆ အဆုံးမရှိတဲ့ loop တွေနဲ့ customer တစ်ယောက်က resource တွေကို လက်ဝါးကြီးအုပ်တာကနေ ကာကွယ်ပါတယ်။

```http
HTTP/1.1 429 Too Many Requests
Retry-After: 30
RateLimit-Limit: 100
RateLimit-Remaining: 0
RateLimit-Reset: 30
```

### Token bucket algorithm

Client တစ်ယောက်ချင်းမှာ token `capacity` ခုအထိ ဆံ့တဲ့ ပုံးတစ်ခု ရှိပါတယ်၊ token တွေက တည်ငြိမ်တဲ့ နှုန်းနဲ့ ပြန်ဖြည့်ပါတယ်၊ request တစ်ခုက token တစ်ခု ယူပါတယ်။ ပုံးဗလာ → `429`။ ပျမ်းမျှနှုန်းကို ကျင့်သုံးရင်း ခဏတာ **burst** တွေကို ခွင့်ပြုပါတယ်။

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

Production မှာ API key / user / IP တစ်ခုချင်းအတွက် ပုံးတစ်ခု ထားပြီး server အားလုံး အရေအတွက် မျှသုံးနိုင်အောင် **Redis** ထဲမှာ သိမ်းပါ — ဒါမှမဟုတ် API gateway၊ Nginx ဒါမှမဟုတ် cloud service ကို လုပ်ခိုင်းပါ။

## Idempotency: ဘေးကင်းတဲ့ ပြန်ကြိုးစားမှုများ

Network တွေ fail ဖြစ်ပါတယ်။ Mobile app က `POST /payments` ကို ပို့ပြီး connection ပြတ်သွားကာ ငွေပေးချေမှု အောင်မအောင် app က မသိပါဘူး။ ပြန်ကြိုးစားရင် customer က **နှစ်ခါ ငွေဖြတ်ခံရ** နိုင်ပါတယ်။

ပြင်နည်း: client က logical လုပ်ဆောင်ချက် တစ်ခုချင်းအတွက် unique **idempotency key** တစ်ခု ထုတ်ပြီး ကြိုးစားမှု တိုင်းနဲ့ ပို့ပါတယ်:

```http
POST /payments
Idempotency-Key: 5f1c9a2e-7b3d-4f8a-9c21-0e4d6b8a1f37
Content-Type: application/json

{"order_id": 1001, "amount": 25000}
```

Server က key ကို ရလဒ်နဲ့ သိမ်းပါတယ်။ Key တူ ထပ်ရောက်လာရင် အလုပ်ကို နှစ်ခါ မလုပ်ဘဲ **သိမ်းထားတဲ့ response** ကို ပြန်ပေးပါတယ်။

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

Stripe၊ PayPal နဲ့ payment API အများစုက ဒီနည်းနဲ့ အလုပ်လုပ်ပါတယ်။ တကယ့်စနစ်မှာ request body ရဲ့ hash ကိုလည်း သိမ်းပြီး *မတူတဲ့* body နဲ့ ပြန်သုံးထားတဲ့ key ကို ငြင်းပယ်ပါ (`422`)။

## လေ့ကျင့်ခန်းများ

1. ဒါတွေအတွက် `Cache-Control` value ရွေးပါ: (a) နိုင်ငံစာရင်း၊ (b) `GET /me` (login ဝင်ထားတဲ့ user)၊ (c) URL ထဲမှာ content hash ပါတဲ့ ပုံ။
2. Capacity 3 နဲ့ တစ်စက္ကန့်ကို token 0.5 ရှိတဲ့ `TokenBucket` ကိုသုံးရင် တပြိုင်နက် လုပ်တဲ့ request ၁၀ ခုထဲက ဘယ်နှခု အောင်လဲ? နောက်တစ်ခုကို ခွင့်ပြုဖို့ ဘယ်လောက် ကြာလဲ?
3. `PUT /users/7` က ဘာကြောင့် သဘာဝအရ idempotent ဖြစ်ပြီး `POST /payments` က ဘာကြောင့် မဖြစ်လဲ?
4. ပမာဏ မတူရင် ပြန်သုံးထားတဲ့ idempotency key ကို ငြင်းပယ်အောင် `PaymentService` ကို ချဲ့ပါ။

## အဖြေများ

::: details အဖြေ ၁
(a) `public, max-age=86400` — ပြောင်းတာ ရှားတယ်။ (b) `private, no-cache` — ကိုယ်ရေးကိုယ်တာ ဖြစ်ပြီး ပြောင်းနိုင်တယ်။ (c) `public, max-age=31536000, immutable` — version အသစ်က ဘယ်လိုပဲ URL အသစ် ရတယ်။
:::

::: details အဖြေ ၂
```python
t = [0.0]
b = TokenBucket(capacity=3, refill_per_second=0.5, clock=lambda: t[0])
assert sum(b.allow() for _ in range(10)) == 3
t[0] += 2                     # 0.5 tokens/s → one token after 2 seconds
assert b.allow()
```
၃ ခု အောင်ပြီး နောက်တစ်ခုကို **၂ စက္ကန့်** ပြီးမှ ခွင့်ပြုပါတယ်။
:::

::: details အဖြေ ၃
`PUT` က resource ကို ပေးထားတဲ့ state အတိုင်း သတ်မှတ်ပါတယ် — နှစ်ခါလုပ်လည်း state တူတူပဲ ကျန်ပါတယ်။ `POST /payments` ကတော့ တစ်ခါတိုင်း action အသစ် (ငွေဖြတ်မှု အသစ်) လုပ်တာမို့ ထပ်လုပ်ရင် သက်ရောက်မှု ကွဲပါတယ်။
:::

::: details အဖြေ ၄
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
