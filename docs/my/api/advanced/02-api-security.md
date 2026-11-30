# API Security

API တွေက တိုက်ခိုက်သူတွေရဲ့ အကြိုက်ဆုံး ပစ်မှတ်ပါ: data ကို တိုက်ရိုက် ထုတ်ပြထားတယ်၊ script နဲ့ တိုက်ခိုက်ရ လွယ်တယ်၊ စစ်ဆေးမှု တစ်ခု ပျောက်ရုံနဲ့ user တိုင်းရဲ့ data ပေါက်ကြားနိုင်တယ်။ **OWASP API Security Top 10** က အဖြစ်အများဆုံး ပြဿနာတွေကို စာရင်းပြုစုထားပါတယ်။ သိကိုသိရမယ့် အရာတွေကို ပြင်နည်းတွေနဲ့ ဒီမှာ ပြထားပါတယ်။

## ၁။ Broken object-level authorization (BOLA) — API bug နံပါတ် ၁

Endpoint က login ဝင်ထားလား စစ်ပေမဲ့ object က **ကိုယ့်ဟာ** ဟုတ်မဟုတ် မစစ်ပါဘူး:

```
GET /api/orders/1001      → your order ✅
GET /api/orders/1002      → someone else's order 😱 — just by changing the number
```

**ပြင်နည်း:** ID ယူတဲ့ request **တိုင်း** မှာ ပိုင်ဆိုင်မှုကို စစ်ပါ — ဒါမှမဟုတ် user ကနေတဆင့် query လုပ်ပါ:

```python
ORDERS = {1001: {"id": 1001, "user_id": 7, "total": 25000},
          1002: {"id": 1002, "user_id": 8, "total": 9000}}

class NotFound(Exception):
    pass

def get_order_vulnerable(current_user_id: int, order_id: int):
    return ORDERS[order_id]                        # ❌ anyone can read any order

def get_order(current_user_id: int, order_id: int):
    order = ORDERS.get(order_id)
    if order is None or order["user_id"] != current_user_id:
        raise NotFound()                           # ✅ 404 — don't even reveal it exists
    return order

assert get_order(7, 1001)["total"] == 25000
try:
    get_order(7, 1002)
    raise AssertionError("must not see other users' orders")
except NotFound:
    pass
```

SQL မှာ အဘေးကင်းဆုံး အလေ့အကျင့်က user နဲ့ အမြဲ ကန့်သတ်တာပါ: `SELECT * FROM orders WHERE id = ? AND user_id = ?`။

ကျပန်း၊ ခန့်မှန်းလို့မရတဲ့ ID (UUID) တွေက ခန့်မှန်းရ ပိုခက်စေပေမဲ့ ပိုင်ဆိုင်မှု စစ်ဆေးချက်ကို **အစားမထိုးနိုင်ပါဘူး**။

## ၂။ Broken authentication

- အားနည်းတဲ့ ဒါမှမဟုတ် မြန်တဲ့ password hash → argon2/bcrypt/scrypt ကို သုံးပါ ([Authentication](../intermediate/02-authentication))
- `/login` မှာ rate limit မရှိ → တိုက်ခိုက်သူတွေက password ထောင်ပေါင်းများစွာ စမ်းနိုင်တယ်၊ rate limit နဲ့ lockout ထည့်ပါ
- Revoke လုပ်လို့မရတဲ့ သက်တမ်းရှည် token တွေ၊ URL ထဲက token တွေ (log တွေနဲ့ browser history ထဲ ရောက်သွားတယ်)
- Signature မစစ်ဘဲ JWT တွေကို လက်ခံတာ ဒါမှမဟုတ် `"alg": "none"` header ကို လက်ခံတာ — test ကောင်းကောင်း လုပ်ထားတဲ့ library ကို အမြဲ သုံးပြီး algorithm ကို ပုံသေ သတ်မှတ်ပါ

## ၃။ Data အလွန်အကျွံ ထုတ်ပြခြင်း / mass assignment

**အများကြီး ပြန်ပေးခြင်း:** database row တစ်ခုလုံးကို serialize လုပ်ရင် `password_hash`, `is_admin` ဒါမှမဟုတ် အတွင်းပိုင်း မှတ်စုတွေလို field တွေ ပေါက်ကြားပါတယ်။ ဘယ် field တွေ ထွက်မလဲ အတိအကျ စာရင်းပြုစုထားတဲ့ response model တွေကို သုံးပါ။

**အများကြီး လက်ခံခြင်း (mass assignment):** request body တစ်ခုလုံးကို database row ထဲ copy ကူးရင် user က `{"name": "Su", "is_admin": true}` ကို ပို့လို့ ရသွားပါတယ်။

```python
from pydantic import BaseModel, ConfigDict, ValidationError

class ProfileUpdate(BaseModel):          # what a user may change — nothing more
    model_config = ConfigDict(extra="forbid")
    display_name: str | None = None
    city: str | None = None

class PublicUser(BaseModel):             # what the API returns — nothing more
    id: int
    display_name: str

db_user = {"id": 7, "display_name": "Su", "city": "Mandalay",
           "password_hash": "scrypt$...", "is_admin": False}

try:
    ProfileUpdate.model_validate({"display_name": "Su Su", "is_admin": True})
    raise AssertionError("is_admin must be rejected")
except ValidationError:
    pass

out = PublicUser.model_validate(db_user).model_dump()
assert out == {"id": 7, "display_name": "Su"}       # no hash, no admin flag
```

## ၄။ Injection

SQL၊ shell command ဒါမှမဟုတ် file path တွေကို user input ဆက်ပြီး ဘယ်တော့မှ မဆောက်ပါနဲ့။

| Injection | ပြင်နည်း |
|---|---|
| SQL: `f"... WHERE name = '{q}'"` | Parameterized query (`?` / `$1`) |
| Shell: `os.system(f"convert {filename}")` | Argument list ပေးပါ: `subprocess.run(["convert", filename])`၊ user input နဲ့ `shell=True` ကို ဘယ်တော့မှ မသုံး |
| Path traversal: `name = "../../etc/passwd"` နဲ့ `open("uploads/" + name)` | File နာမည်တွေကို ကိုယ်တိုင် ထုတ်ပါ၊ ဒါမှမဟုတ် path ကို resolve လုပ်ပြီး folder ထဲမှာ ရှိနေဆဲလား စစ်ပါ |

```python
from pathlib import Path

UPLOADS = Path("uploads").resolve()

def safe_path(name: str) -> Path:
    p = (UPLOADS / name).resolve()
    if not p.is_relative_to(UPLOADS):
        raise PermissionError("path escapes the uploads folder")
    return p

assert safe_path("photo.jpg").name == "photo.jpg"
try:
    safe_path("../../etc/passwd")
    raise AssertionError("traversal must be blocked")
except PermissionError:
    pass
```

## ၅။ Rate limiting မရှိ / resource ကုန်ခမ်းခြင်း

ကန့်သတ်ချက် မရှိရင် client တစ်ခုက request သန်းနဲ့ချီ ပို့နိုင်တယ်၊ 10 GB file upload လုပ်နိုင်တယ်၊ ဒါမှမဟုတ် `?limit=1000000` ကို တောင်းနိုင်ပါတယ်။ ဒါတွေမှာ ကန့်သတ်ချက် ထားပါ: တစ်မိနစ်ကို request၊ page size၊ request body size၊ upload size၊ query ရှုပ်ထွေးမှုနဲ့ နှေးတဲ့ လုပ်ဆောင်ချက်တွေအတွက် timeout။ [Rate Limit](../intermediate/04-caching-rate-limits-idempotency) ကို ကြည့်ပါ။

## ၆။ Function-level authorization

"ခလုတ်ကို UI မှာ ဖုံးထားတယ်" ဆိုတာနဲ့ပဲ ကာကွယ်ထားတဲ့ admin endpoint တွေ။ တိုက်ခိုက်သူတွေက `DELETE /api/admin/users/5` ကို တိုက်ရိုက် ခေါ်ပါတယ်။ Endpoint **တိုင်း** က server ပေါ်မှာ role တွေကို စစ်ရပါမယ်။

## ၇။ Server-side request forgery (SSRF)

ကိုယ့် API က user ပေးတဲ့ URL ကို fetch လုပ်ပါတယ် (webhook URL၊ "URL ကနေ import"၊ ပုံ preview)။ တိုက်ခိုက်သူက `http://169.254.169.254/...` (credential ပါတဲ့ cloud metadata!) ဒါမှမဟုတ် `http://localhost:6379` (ကိုယ့် Redis) ကို ပေးပါတယ်။ ပြင်နည်း: `https` ကိုပဲ ခွင့်ပြု၊ hostname ကို resolve လုပ်ပြီး **private နဲ့ internal IP အပိုင်းအခြားတွေကို ပိတ်ပါ**၊ redirect တွေကို မျက်စိမှိတ် မလိုက်ပါနဲ့။

## CORS

Browser တွေက `https://evil.example` ပေါ်က JavaScript ကို `https://api.shop.example` ရဲ့ response တွေကို ဖတ်ခွင့် မပေးပါဘူး — ဒါက **same-origin policy** ပါ။ **CORS** header တွေက ကိုယ့် API ကို သီးသန့် တခြား origin တွေကို ခွင့်ပြုနိုင်အောင် လုပ်ပေးပါတယ်:

```http
Access-Control-Allow-Origin: https://shop.example
Access-Control-Allow-Methods: GET, POST, PATCH, DELETE
Access-Control-Allow-Headers: Authorization, Content-Type
```

<!-- check: skip -->
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://shop.example"],     # ❌ not ["*"] when using cookies/credentials
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
    allow_credentials=True,
)
```

CORS က access control မဟုတ်ဘဲ **browser** ရဲ့ ကာကွယ်မှုပါ: `curl` က လုံးဝ လျစ်လျူရှုပါတယ်။ Authentication ကို ဘယ်တော့မှ အစားမထိုးပါဘူး။

## Security header နဲ့ HTTPS

- HTTPS ပေါ်ကနေ **သာ** ဝန်ဆောင်မှုပေးပြီး `Strict-Transport-Security: max-age=31536000; includeSubDomains` ကို ပို့ပါ။
- JSON API တွေအတွက်: `Content-Type: application/json` နဲ့ `X-Content-Type-Options: nosniff`။

## Secret နဲ့ logging

- Secret တွေကို environment variable ဒါမှမဟုတ် secret manager ထဲမှာ ထားပါ — code ဒါမှမဟုတ် Git ထဲ ဘယ်တော့မှ မထားပါနဲ့။
- Password၊ token၊ ကတ်နံပါတ် အပြည့် ဒါမှမဟုတ် ကိုယ်ရေးကိုယ်တာ data တွေကို log မလုပ်ပါနဲ့။ `request_id`၊ user id၊ method၊ path၊ status နဲ့ ကြာချိန်ကို log လုပ်ပါ။
- ယေဘုယျ 500 error တွေကို ပြန်ပေးပြီး stack trace ကို log ထဲမှာ ထားပါ။

## Endpoint တိုင်းအတွက် security စစ်ဆေးစာရင်း

- [ ] Authenticate လုပ်ထားလား? (ရည်ရွယ်ချက်ရှိရှိ public မဟုတ်ရင်)
- [ ] Authorize လုပ်ထားလား — role **နဲ့** ပိုင်ဆိုင်မှု?
- [ ] Input ကို validate လုပ်ထားလား (type၊ အပိုင်းအခြား၊ အရှည်၊ မသိတဲ့ field ငြင်းပယ်)?
- [ ] Output ကို ခေါ်သူ မြင်ခွင့်ရှိတဲ့ field တွေမှာ ကန့်သတ်ထားလား?
- [ ] Database ဝင်ရောက်မှုကို parameterize လုပ်ထားလား?
- [ ] Rate limit နဲ့ size limit ရှိလား?
- [ ] အတွင်းပိုင်းကို မပေါက်ကြားစေတဲ့ error တွေလား?

## လေ့ကျင့်ခန်းများ

1. Vulnerability ကို ရှာပါ: `GET /api/invoices/{id}/pdf` က user login ဝင်ထားလား စစ်ပြီး invoice PDF ကို ပြန်ပေးပါတယ်။
2. Signup endpoint တစ်ခုက `User(**request.json())` ကို သိမ်းပါတယ်။ ဘာမှားနိုင်လဲ၊ ဘယ်လို ပြင်မလဲ?
3. Comment ရေးသူ **ဒါမှမဟုတ်** moderator ကိုပဲ ပြင်ခွင့်ပေးပြီး ကျန်တဲ့သူတိုင်းကို 404 ပြန်ပေးတဲ့ `get_comment_for_edit(user, comment_id)` ကို ရေးပါ။

## အဖြေများ

::: details အဖြေ ၁
**BOLA**: login ဝင်ထားတဲ့ ဘယ် user မဆို id ကို ပြောင်းပြီး ဘယ် invoice ကိုမဆို download လုပ်နိုင်ပါတယ်။ ပြင်နည်း: invoice ကို `WHERE id = ? AND customer_id = ?` နဲ့ load လုပ်ပါ (ဒါမှမဟုတ် load ပြီးမှ ပိုင်ဆိုင်မှု စစ်ပါ)၊ user နဲ့ မသက်ဆိုင်ရင် 404 ပြန်ပေးပါ။
:::

::: details အဖြေ ၂
**Mass assignment**: client က `"is_admin": true`, `"balance": 999999` ဒါမှမဟုတ် `"email_verified": true` ကို ပို့နိုင်ပါတယ်။ ပြင်နည်း: `email`, `password` နဲ့ `display_name` ပဲပါတဲ့ (`extra="forbid"` နဲ့) သီးသန့် `SignupRequest` model ကို လက်ခံပြီး ကျန်တဲ့ field တိုင်းကို server ပေါ်မှာ သတ်မှတ်ပါ။
:::

::: details အဖြေ ၃
```python
COMMENTS = {5: {"id": 5, "author_id": 7, "body": "Nice!"}}

def get_comment_for_edit(user: dict, comment_id: int) -> dict:
    comment = COMMENTS.get(comment_id)
    allowed = comment is not None and (
        comment["author_id"] == user["id"] or user.get("role") == "moderator"
    )
    if not allowed:
        raise NotFound()
    return comment

assert get_comment_for_edit({"id": 7}, 5)["body"] == "Nice!"
assert get_comment_for_edit({"id": 99, "role": "moderator"}, 5)
for user in ({"id": 8}, {"id": 8, "role": "customer"}):
    try:
        get_comment_for_edit(user, 5)
        raise AssertionError("must be denied")
    except NotFound:
        pass
```
:::
