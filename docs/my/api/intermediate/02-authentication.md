# Authentication နဲ့ Authorization

- **Authentication** (authn): *ကိုယ်ဘယ်သူလဲ?* — identity ကို သက်သေပြခြင်း (login)။
- **Authorization** (authz): *ကိုယ် ဘာလုပ်ခွင့် ရှိလဲ?* — permission တွေကို စစ်ခြင်း။

Request တစ်ခုကို အရင် authenticate လုပ်ပြီး (fail ဖြစ်ရင် → 401)၊ ပြီးမှ authorize လုပ်ပါတယ် (ခွင့်မပြုရင် → 403)။

## Password တွေ သိမ်းခြင်း

Password တွေကို plain text အနေနဲ့ ဘယ်တော့မှ မသိမ်းပါနဲ့ — MD5 ဒါမှမဟုတ် SHA-256 လို မြန်တဲ့ hash နဲ့လည်း ဘယ်တော့မှ မသိမ်းပါနဲ့။ Database ပေါက်ကြားသွားရင် တိုက်ခိုက်သူတွေက မြန်တဲ့ hash တွေကို တစ်စက္ကန့်ကို ဘီလီယံနဲ့ချီ ခန့်မှန်းကြည့်နိုင်ပါတယ်။

**နှေးပြီး salt ပါတဲ့** password hash ကို သုံးပါ: **argon2**, **bcrypt** ဒါမှမဟုတ် **scrypt**။

```python
import hashlib
import hmac
import os

def hash_password(password: str) -> str:
    salt = os.urandom(16)                                    # unique per user
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return salt.hex() + "$" + digest.hex()

def verify_password(password: str, stored: str) -> bool:
    salt_hex, digest_hex = stored.split("$")
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt_hex), n=2**14, r=8, p=1)
    return hmac.compare_digest(digest.hex(), digest_hex)     # constant-time comparison

stored = hash_password("correct horse battery staple")
assert verify_password("correct horse battery staple", stored)
assert not verify_password("wrong", stored)
assert hash_password("same") != hash_password("same")       # different salts → different hashes
```

- **Salt** က password တူတွေကို hash မတူအောင် လုပ်ပေးတာမို့ ကြိုတွက်ထားတဲ့ table တွေ အသုံးမဝင်တော့ပါဘူး။
- `hmac.compare_digest` က ပထမ character ကွဲကွဲ နောက်ဆုံး character ကွဲကွဲ အချိန်တူတူ ယူတာမို့ တိုက်ခိုက်သူတွေက အချိန်ကနေ ဘာမှ သင်ယူလို့ မရပါဘူး။
- တကယ့် project တွေမှာ library ကို သုံးပါ: `argon2-cffi` ဒါမှမဟုတ် `bcrypt` (Python)၊ `golang.org/x/crypto/bcrypt` ဒါမှမဟုတ် `argon2` (Go)။

## ရွေးချယ်မှု ၁: Session နဲ့ cookie များ

Website တွေအတွက် ဂန္ထဝင် ချဉ်းကပ်ပုံ:

1. User က email + password ကို `POST /login` ကို ပို့ပါတယ်။
2. Server က စစ်ပြီး database ဒါမှမဟုတ် Redis ထဲမှာ **session** (ကျပန်း ID → user ID) ဆောက်ပါတယ်။
3. Response: `Set-Cookie: session=8fa3…; HttpOnly; Secure; SameSite=Lax`။
4. Browser က request တိုင်းနဲ့ `Cookie: session=8fa3…` ကို အလိုအလျောက် ပို့ပါတယ်။
5. Logout = server ပေါ်က session ကို ဖျက်တာပါ။

| Cookie flag | ဘာကို ကာကွယ်လဲ |
|---|---|
| `HttpOnly` | JavaScript က ဖတ်လို့မရ → XSS နဲ့ ခိုးယူရ ပိုခက် |
| `Secure` | HTTPS ပေါ်ကနေပဲ ပို့ |
| `SameSite=Lax/Strict` | Cross-site request တွေမှာ မပို့ → CSRF ကို ကာကွယ်ဖို့ ကူညီ |

✅ Revoke လုပ်ရ လွယ်။ ✅ Domain တူတူပေါ်က browser app တွေအတွက် အကောင်းဆုံး။

## ရွေးချယ်မှု ၂: API key များ

(လူ မဟုတ်ဘဲ) **program** တစ်ခုကို ခွဲခြားပေးတဲ့ ရှည်လျားတဲ့ ကျပန်း secret — server-to-server call တွေနဲ့ public developer API တွေအတွက်:

```http
GET /v1/weather?city=Yangon
Authorization: Bearer sk_live_7d9f3a...
```

```python
import secrets
import hashlib

def new_api_key() -> tuple[str, str]:
    key = "sk_live_" + secrets.token_urlsafe(32)          # show this to the user ONCE
    stored = hashlib.sha256(key.encode()).hexdigest()     # store only the hash
    return key, stored

key, stored = new_api_key()
assert hashlib.sha256(key.encode()).hexdigest() == stored
```

API key တွေက ရှည်ပြီး ကျပန်းဖြစ်တာမို့ ဒီမှာ SHA-256 လို မြန်တဲ့ hash က ရပါတယ် (password တွေနဲ့ မတူပါ)။ Hash ကိုပဲ သိမ်းပြီး key ကို တစ်ခါပဲ ပြကာ user တွေကို key အများကြီး ဆောက်ပြီး တစ်ခုချင်း revoke လုပ်ခွင့် ပေးပါ။

## ရွေးချယ်မှု ၃: Token များ (JWT)

**JSON Web Token** ဆိုတာ sign လုပ်ထားပြီး ကိုယ့်ဘာသာ ပြည့်စုံတဲ့ data အပိုင်းအစပါ: `header.payload.signature`၊ အပိုင်းတိုင်းက Base64URL-encoded ပါ။

```
eyJhbGciOiJIUzI1NiJ9 . eyJzdWIiOiI3Iiwicm9sZSI6ImFkbWluIiwiZXhwIjoxNzQ4NzUwMDAwfQ . 3q2-7f...
      header                            payload ("claims")                         signature
```

Server က payload ကို secret key နဲ့ sign လုပ်ပါတယ်။ နောက်ပိုင်း database ရှာစရာ မလိုဘဲ token ကို **verify** လုပ်နိုင်ပါတယ် — တစ်ယောက်ယောက်က payload ကို ပြောင်းခဲ့ရင် signature က မကိုက်တော့ပါဘူး။

အဓိက အယူအဆကို standard library နဲ့ implement လုပ်ထားတာပါ (သင်ယူဖို့အတွက် — တကယ့် code မှာ `PyJWT` ဒါမှမဟုတ် `golang-jwt` လို library ကို သုံးပါ):

```python
import base64
import hashlib
import hmac
import json
import time

SECRET = b"change-me-to-a-long-random-secret"

def b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()

def unb64(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))

def make_token(user_id: str, role: str, ttl_seconds: int = 900) -> str:
    header = b64(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    payload = b64(json.dumps({"sub": user_id, "role": role,
                              "exp": int(time.time()) + ttl_seconds}).encode())
    signature = b64(hmac.new(SECRET, f"{header}.{payload}".encode(), hashlib.sha256).digest())
    return f"{header}.{payload}.{signature}"

def verify_token(token: str) -> dict:
    header, payload, signature = token.split(".")
    expected = b64(hmac.new(SECRET, f"{header}.{payload}".encode(), hashlib.sha256).digest())
    if not hmac.compare_digest(signature, expected):
        raise PermissionError("bad signature")
    claims = json.loads(unb64(payload))
    if claims["exp"] < time.time():
        raise PermissionError("token expired")
    return claims

token = make_token("7", "customer")
assert verify_token(token)["sub"] == "7"

# tampering: change the role to admin without the secret
h, p, s = token.split(".")
forged_payload = b64(json.dumps({**json.loads(unb64(p)), "role": "admin"}).encode())
try:
    verify_token(f"{h}.{forged_payload}.{s}")
    raise AssertionError("forgery should fail")
except PermissionError as e:
    print("rejected:", e)          # rejected: bad signature
```

::: warning JWT တွေက sign လုပ်ထားတာပါ၊ encrypt လုပ်ထားတာ မဟုတ်ပါ
ဘယ်သူမဆို payload ကို Base64-decode လုပ်ပြီး **ဖတ်** နိုင်ပါတယ်။ JWT ထဲမှာ secret ဒါမှမဟုတ် ကိုယ်ရေးကိုယ်တာ data ကို ဘယ်တော့မှ မထည့်ပါနဲ့။
:::

✅ Session ရှာစရာ မလို → scale လုပ်ရလွယ်၊ service တွေနဲ့ mobile app တွေကြား အလုပ်လုပ်တယ်။
❌ သက်တမ်းမကုန်ခင် revoke လုပ်ရ ခက်တယ် → **access token တွေကို သက်တမ်းတို** (၅–၁၅ မိနစ်) ထားပြီး အသစ်ယူဖို့ သက်တမ်းပိုရှည်တဲ့ **refresh token** (server ဘက်မှာ သိမ်း၊ revoke လုပ်လို့ရ) ကို သုံးပါ။

## OAuth 2.0 နဲ့ "Log in with Google"

**OAuth 2.0** က user ကို *password မမျှဘဲ* တခြား service ပေါ်က သူ့ account ကို app တစ်ခုကို အကန့်အသတ်ရှိရှိ ဝင်ခွင့်ပေးနိုင်အောင် လုပ်ပေးပါတယ်။ **OpenID Connect** က အပေါ်မှာ "ဒီ user ဘယ်သူလဲ" ကို ထပ်ထည့်ပါတယ် — "Sign in with Google/GitHub" က ဒါကို သုံးပါတယ်။

ဒီ protocol တွေကို လက်နဲ့ implement မလုပ်ပါနဲ့: ကိုယ့် framework ရဲ့ library ဒါမှမဟုတ် Auth0၊ Clerk၊ Supabase Auth၊ Keycloak ဒါမှမဟုတ် Firebase Auth လို service ကို သုံးပါ။

## Authorization

User **ဘယ်သူလဲ** သိပြီးနောက် သူ **ဘာ** လုပ်ခွင့်ရှိလဲ စစ်ပါ — request **တိုင်း** မှာ၊ server ပေါ်မှာ:

```python
ROLE_PERMISSIONS = {
    "customer": {"orders:read_own", "orders:create"},
    "staff":    {"orders:read_own", "orders:create", "orders:read_all", "products:write"},
    "admin":    {"*"},
}

def can(role: str, permission: str) -> bool:
    perms = ROLE_PERMISSIONS.get(role, set())
    return "*" in perms or permission in perms

def get_order(user: dict, order: dict) -> dict:
    # role check AND ownership check
    if order["customer_id"] != user["id"] and not can(user["role"], "orders:read_all"):
        raise PermissionError("403 Forbidden")
    return order

order = {"id": 1001, "customer_id": "7"}
assert get_order({"id": "7", "role": "customer"}, order)
assert get_order({"id": "99", "role": "staff"}, order)
try:
    get_order({"id": "8", "role": "customer"}, order)
    raise AssertionError("should be forbidden")
except PermissionError:
    pass
```

**ပိုင်ဆိုင်မှု** စစ်ဆေးချက် ("ဒါ *ကိုယ့်* order လား?") မေ့တာက API security bug နံပါတ် ၁ ပါ — [API Security](../advanced/02-api-security) ကို ကြည့်ပါ။

## ဘယ်ဟာ သုံးသင့်လဲ?

| အခြေအနေ | သုံးရမှာ |
|---|---|
| Website နဲ့ သူ့ကိုယ်ပိုင် backend က domain တူတူပေါ်မှာ | **Session cookie** |
| Mobile app ဒါမှမဟုတ် SPA က ကိုယ့် API နဲ့ ဆက်သွယ် | သက်တမ်းတို **access token** + refresh token (ဒါမှမဟုတ် site တူပေါ်က SPA တွေအတွက် cookie) |
| Server-to-server / public developer API | **API key** (ဒါမှမဟုတ် OAuth client credential) |
| "Log in with Google/GitHub" | Library ဒါမှမဟုတ် auth service ကနေ **OpenID Connect** |

## လေ့ကျင့်ခန်းများ

1. ဒါတွေအတွက် ဘယ် status code ပြန်ပေးမလဲ: (a) သက်တမ်းကုန်နေတဲ့ token၊ (b) user က တခြားသူရဲ့ comment ကို ဖျက်ဖို့ ကြိုးစားနေတဲ့ မှန်ကန်တဲ့ token?
2. `sha256(password)` ကို database ထဲ သိမ်းတာ ဘာကြောင့် မကောင်းဘဲ `sha256(api_key)` ကို သိမ်းတာက ဘာကြောင့် လက်ခံနိုင်လဲ?
3. အပေါ်က `make_token`/`verify_token` ကိုသုံးပြီး ၁ စက္ကန့်နဲ့ သက်တမ်းကုန်တဲ့ token တစ်ခု ဆောက်ကာ ၂ စက္ကန့် စောင့်ပြီး verify လုပ်တာ fail ဖြစ်ကြောင်း ပြပါ။
4. Admin တွေမှာပဲ ရှိတဲ့ `"products:delete"` permission တစ်ခု ထည့်ပြီး role တစ်ခုချင်းအတွက် `can()` ကို test လုပ်ပါ။

## အဖြေများ

::: details အဖြေ ၁
(a) `401 Unauthorized` — client က ထပ် authenticate လုပ်ရပါမယ် (များသောအားဖြင့် refresh token သုံးပြီး)။ (b) `403 Forbidden` — authenticate လုပ်ပြီးပေမဲ့ ခွင့်မပြုပါ။
:::

::: details အဖြေ ၂
Password တွေက တိုပြီး ခန့်မှန်းလွယ်ပါတယ်၊ SHA-256 ကို **မြန်** အောင် ဒီဇိုင်းထုတ်ထားတာမို့ ပေါက်ကြားတဲ့ hash တွေရှိတဲ့ တိုက်ခိုက်သူက အသုံးများတဲ့ password ဘီလီယံနဲ့ချီကို တစ်စက္ကန့်ကို စမ်းနိုင်ပါတယ်။ API key တွေကတော့ ကျပန်း byte ၃၂+ ဖြစ်တာမို့ hash ဘယ်လောက်မြန်မြန် ခန့်မှန်းလို့ မရပါဘူး — ဒါကြောင့် မြန်တဲ့ hash နဲ့ လုံလောက်ပြီး request တစ်ခုချင်းရဲ့ ရှာဖွေမှုကို သက်သာစေပါတယ်။
:::

::: details အဖြေ ၃
```python
short = make_token("7", "customer", ttl_seconds=1)
time.sleep(2)
try:
    verify_token(short)
    raise AssertionError("should have expired")
except PermissionError as e:
    print(e)          # token expired
```
:::

::: details အဖြေ ၄
```python
# admins already have "*"; nobody else gets the new permission
assert can("admin", "products:delete")
assert not can("staff", "products:delete")
assert not can("customer", "products:delete")
assert not can("unknown-role", "orders:create")
```
`admin` မှာ wildcard `"*"` ရှိတာမို့ permission အသစ်တွေက တခြား role တွေကို မပေးမချင်း admin သီးသန့် အလိုအလျောက် ဖြစ်ပါတယ် — ဘေးကင်းတဲ့ default ပါ။
:::
