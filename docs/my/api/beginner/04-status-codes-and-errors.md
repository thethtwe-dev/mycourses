# Status Code နဲ့ Error များ

Response တိုင်းက ဂဏန်း သုံးလုံးပါတဲ့ **status code** နဲ့ စပါတယ်။ Client တွေနဲ့ သူတို့ကို ရေးတဲ့ developer တွေက body ကို မဖတ်ခင်ကတည်းက ဘာဖြစ်ခဲ့လဲ သိဖို့ ဒါကို မှီခိုပါတယ်။

## အတန်း ငါးခု

| အပိုင်းအခြား | အတန်း | အဓိပ္ပာယ် |
|---|---|---|
| `1xx` | Informational | API တွေမှာ ရှား |
| `2xx` | **Success** | အလုပ်ဖြစ်တယ် |
| `3xx` | Redirection | တခြားနေရာမှာ ကြည့်ပါ |
| `4xx` | **Client error** | *ကိုယ်* (client) က တစ်ခုခု မှားလုပ်ခဲ့တယ် |
| `5xx` | **Server error** | *ကျွန်ုပ်တို့* (server) fail ဖြစ်ခဲ့တယ် |

4xx/5xx ခွဲခြားချက်က အရေးကြီးပါတယ်: 4xx က client ကို request ပြင်ဖို့ ပြောပြီး 5xx က "ကိုယ့်အပြစ် မဟုတ်ဘူး၊ နောက်မှ ပြန်ကြိုးစားကြည့်" လို့ ပြောကာ server developer တွေကို သတိပေးသင့်ပါတယ်။

## တကယ် သုံးရမယ့် code များ

### Success

| Code | ဘယ်အချိန် |
|---|---|
| `200 OK` | Body ပါတဲ့ ယေဘုယျ အောင်မြင်မှု (GET, PUT, PATCH) |
| `201 Created` | Resource တစ်ခု ဆောက်ပြီး (POST)။ `Location` header ထည့်ပါ။ |
| `202 Accepted` | နောက်မှ လုပ်ဆောင်ဖို့ လက်ခံပြီး (background job) |
| `204 No Content` | **Body မပါ** တဲ့ အောင်မြင်မှု (များသောအားဖြင့် DELETE) |

### Redirection

| Code | ဘယ်အချိန် |
|---|---|
| `301 Moved Permanently` / `308 Permanent Redirect` | URL က အမြဲတမ်း ပြောင်းသွားပြီ |
| `302 Found` / `307 Temporary Redirect` | ယာယီ တခြားနေရာမှာ (ဥပမာ URL shortener!) |
| `304 Not Modified` | Cache လုပ်ထားတဲ့ copy က မှန်နေဆဲ ([Caching](../intermediate/04-caching-rate-limits-idempotency) ကို ကြည့်ပါ) |

### Client error များ

| Code | ဘယ်အချိန် |
|---|---|
| `400 Bad Request` | ပုံစံမှားတဲ့ request: JSON မမှန်၊ type မှား |
| `401 Unauthorized` | Login မဝင်ရသေး / credential မပါ ဒါမှမဟုတ် မမှန် |
| `403 Forbidden` | Login ဝင်ထားပေမဲ့ ဒါကို လုပ်ခွင့် မရှိ |
| `404 Not Found` | Resource မရှိ (ဒါမှမဟုတ် ရှိမှန်း သိခွင့် မရှိ) |
| `405 Method Not Allowed` | ဥပမာ `GET` ပဲ ထောက်ပံ့တဲ့ URL ပေါ်မှာ `DELETE` |
| `409 Conflict` | လက်ရှိ state နဲ့ ပဋိပက္ခ: email ထပ်နေ၊ ပြင်ဆင်မှု ပဋိပက္ခ |
| `415 Unsupported Media Type` | `Content-Type` မှား |
| `422 Unprocessable Content` | ပုံစံမှန်ပေမဲ့ data မမှန် ("price က အပေါင်း ဖြစ်ရမယ်") |
| `429 Too Many Requests` | Rate limit ကျော် |

### Server error များ

| Code | ဘယ်အချိန် |
|---|---|
| `500 Internal Server Error` | မမျှော်လင့်ထားတဲ့ bug ဒါမှမဟုတ် crash |
| `502 Bad Gateway` | Proxy က သူ့နောက်ကွယ်က app ဆီက response မကောင်းတာ ရ |
| `503 Service Unavailable` | ဝန်ပိနေ ဒါမှမဟုတ် ပြုပြင်ထိန်းသိမ်းဖို့ ပိတ်ထား |
| `504 Gateway Timeout` | Proxy က app ကို ကြာလွန်းစွာ စောင့်ခဲ့ |

::: tip 401 နဲ့ 403
**401** = "ကိုယ်ဘယ်သူလဲ?" (အရင် login ဝင်ပါ)။ **403** = "ကိုယ်ဘယ်သူလဲ သိတယ်၊ အဖြေကတော့ မရဘူး။"
:::

::: warning Error တွေအတွက် 200 ကို မပြန်ပါနဲ့
```json
HTTP/1.1 200 OK
{"success": false, "error": "user not found"}
```
Client၊ monitoring tool၊ cache နဲ့ retry logic အားလုံးက status code ကို ကြည့်ပါတယ်။ `404` အစစ်ကို ပြန်ပေးပါ။
:::

## တသမတ်တည်းဖြစ်တဲ့ error format

Error တွေက **စက်ဖတ်လို့ရ** (client စစ်နိုင်တဲ့ code) ပြီး **လူဖတ်လို့ရ** (developer နားလည်တဲ့ message) ဖြစ်သင့်ပါတယ်။ API တစ်ခုလုံးအတွက် format တစ်ခု ရွေးပါ။

ရိုးရှင်းတဲ့ format:

```json
{
  "error": {
    "code": "validation_failed",
    "message": "The request body has invalid fields.",
    "details": [
      { "field": "price", "message": "must be greater than 0" },
      { "field": "name",  "message": "is required" }
    ],
    "request_id": "req_8f2a1c"
  }
}
```

Standard တစ်ခုလည်း ရှိပါတယ်: content type `application/problem+json` နဲ့ **Problem Details** ([RFC 9457](https://www.rfc-editor.org/rfc/rfc9457)):

```json
{
  "type": "https://shop.example/errors/out-of-stock",
  "title": "Product out of stock",
  "status": 409,
  "detail": "Only 2 units of 'Wireless Mouse' are left, you asked for 5.",
  "instance": "/orders/1001"
}
```

### Error message များ: အထောက်အကူ ဖြစ်ပါစေ၊ ဒါပေမဲ့ လွန်ကဲမနေပါစေနဲ့

- ✅ Client ကို **ဘာပြင်ရမလဲ** ပြောပါ: "`quantity` must be between 1 and 99"။
- ❌ အတွင်းပိုင်းတွေကို မပေါက်ကြားပါစေနဲ့: stack trace၊ SQL error၊ file path၊ library version။ အဲဒါတွေကို server ပေါ်မှာ log လုပ်ပြီး ပြန်ရှာနိုင်အောင် `request_id` တစ်ခု ထည့်ပါ။
- ❌ Login အတွက် email မှားလား password မှားလား မပြောပါနဲ့ — ဘယ် email တွေမှာ account ရှိလဲ တိုက်ခိုက်သူတွေကို ပြောပြသလို ဖြစ်ပါတယ်။ "Invalid email or password" လို့ ပြောပါ။

## ပေါင်းစပ်ကြည့်ခြင်း

Status code တွေကို ဘယ်လို ရွေးလဲ ပြတဲ့ framework မပါတဲ့ Python handler သေးသေးလေး တစ်ခု:

```python
import json

PRODUCTS = {42: {"id": 42, "name": "Green Tea", "price": 1500, "stock": 3}}

def error(status, code, message, details=None):
    body = {"error": {"code": code, "message": message}}
    if details:
        body["error"]["details"] = details
    return status, body

def create_order(raw_body: str):
    try:
        data = json.loads(raw_body)
    except json.JSONDecodeError:
        return error(400, "invalid_json", "Request body is not valid JSON.")

    problems = []
    if not isinstance(data.get("product_id"), int):
        problems.append({"field": "product_id", "message": "must be an integer"})
    qty = data.get("quantity")
    if not isinstance(qty, int) or not 1 <= qty <= 99:
        problems.append({"field": "quantity", "message": "must be an integer from 1 to 99"})
    if problems:
        return error(422, "validation_failed", "Invalid fields.", problems)

    product = PRODUCTS.get(data["product_id"])
    if product is None:
        return error(404, "product_not_found", f"No product with id {data['product_id']}.")
    if product["stock"] < qty:
        return error(409, "out_of_stock", f"Only {product['stock']} left.")

    product["stock"] -= qty
    return 201, {"id": 1001, "product_id": product["id"], "quantity": qty}

assert create_order("{oops")[0] == 400
assert create_order('{"product_id": 42, "quantity": 0}')[0] == 422
assert create_order('{"product_id": 7, "quantity": 1}')[0] == 404
assert create_order('{"product_id": 42, "quantity": 5}')[0] == 409
assert create_order('{"product_id": 42, "quantity": 2}') == (201, {"id": 1001, "product_id": 42, "quantity": 2})
print("all status codes as expected")
```

စစ်ဆေးမှုတွေရဲ့ **အစဉ်** ကို သတိပြုပါ: parse → validate → ရှာ → business စည်းမျဉ်း → လုပ်ဆောင်။ Failure တိုင်းက အတိကျဆုံး code ကို ရပါတယ်။

## လေ့ကျင့်ခန်းများ

ဘယ် status code က အကိုက်ညီဆုံးလဲ?

1. Client က signup လုပ်ဖို့ `{"email": "su@example.com"}` ကို ပို့ပေမဲ့ အဲဒီ email မှာ account ရှိပြီးသား။
2. Login ဝင်ထားတဲ့ customer က တခြား customer ရဲ့ order ကို ကြည့်ဖို့ ကြိုးစားတယ်။
3. လိုအပ်တဲ့ endpoint တစ်ခုအတွက် request မှာ `Authorization` header မပါ။
4. File upload ကို လက်ခံပြီး background မှာ virus စစ်ပါမယ်။
5. Database server ပိတ်နေတယ်။
6. Client က ကိန်းလိုတဲ့နေရာမှာ `{"price": "cheap"}` ကို ပို့တယ်။
7. လေ့ကျင့်ခန်း ၆ အတွက် error JSON (အပေါ်က ရိုးရှင်းတဲ့ format နဲ့) ရေးပါ။

## အဖြေများ

::: details အဖြေ ၁–၆
1. `409 Conflict`
2. `403 Forbidden` — ဒါမှမဟုတ် order ရှိမှန်း မပေါ်စေချင်ရင် `404 Not Found` (လုံခြုံရေးအတွက် အသုံးများ)
3. `401 Unauthorized`
4. `202 Accepted`
5. `503 Service Unavailable` (ဒါမှမဟုတ် မမျှော်လင့်ထားတဲ့ crash ဆိုရင် `500`)
6. `422 Unprocessable Content` (API အများအပြားက validation error အားလုံးအတွက် `400 Bad Request` ကို သုံးကြပါတယ် — တသမတ်တည်း ဖြစ်ရင် အဆင်ပြေပါတယ်)
:::

::: details အဖြေ ၇
```json
{
  "error": {
    "code": "validation_failed",
    "message": "The request body has invalid fields.",
    "details": [{ "field": "price", "message": "must be a number" }]
  }
}
```
:::
