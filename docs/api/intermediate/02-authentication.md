# Authentication & Authorization

- **Authentication** (authn): *who are you?* — proving identity (login).
- **Authorization** (authz): *what are you allowed to do?* — checking permissions.

A request first gets authenticated (→ 401 if that fails), then authorized (→ 403 if not allowed).

## Storing passwords

Never store passwords as plain text — and never with a fast hash like MD5 or SHA-256 either. If the database leaks, attackers can try billions of guesses per second against fast hashes.

Use a **slow, salted** password hash: **argon2**, **bcrypt** or **scrypt**.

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

- The **salt** makes identical passwords produce different hashes, so precomputed tables are useless.
- `hmac.compare_digest` takes the same time whether the first or last character differs, so attackers can't learn anything from timing.
- In real projects use a library: `argon2-cffi` or `bcrypt` (Python), `golang.org/x/crypto/bcrypt` or `argon2` (Go).

## Option 1: Sessions and cookies

The classic approach for websites:

1. User posts email + password to `POST /login`.
2. Server verifies, creates a **session** (random ID → user ID) in a database or Redis.
3. Response: `Set-Cookie: session=8fa3…; HttpOnly; Secure; SameSite=Lax`.
4. The browser automatically sends `Cookie: session=8fa3…` with every request.
5. Logout = delete the session on the server.

| Cookie flag | Protects against |
|---|---|
| `HttpOnly` | JavaScript can't read it → stolen less easily via XSS |
| `Secure` | Only sent over HTTPS |
| `SameSite=Lax/Strict` | Not sent on cross-site requests → helps against CSRF |

✅ Easy to revoke. ✅ Best for browser apps on the same domain.

## Option 2: API keys

A long random secret identifying a **program** (not a person) — for server-to-server calls and public developer APIs:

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

API keys are long and random, so a fast hash like SHA-256 is fine here (unlike passwords). Store only the hash, show the key once, let users create several keys and revoke them individually.

## Option 3: Tokens (JWT)

A **JSON Web Token** is a signed, self-contained piece of data: `header.payload.signature`, each part Base64URL-encoded.

```
eyJhbGciOiJIUzI1NiJ9 . eyJzdWIiOiI3Iiwicm9sZSI6ImFkbWluIiwiZXhwIjoxNzQ4NzUwMDAwfQ . 3q2-7f...
      header                            payload ("claims")                         signature
```

The server signs the payload with a secret key. Later it can **verify** the token without a database lookup — if anyone changed the payload, the signature won't match.

Here's the core idea, implemented with the standard library (for learning — use a library like `PyJWT` or `golang-jwt` in real code):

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

::: warning JWTs are signed, not encrypted
Anyone can Base64-decode the payload and **read** it. Never put secrets or personal data in a JWT.
:::

✅ No session lookup → easy to scale, works across services and mobile apps.
❌ Hard to revoke before it expires → keep **access tokens short-lived** (5–15 minutes) and use a longer-lived **refresh token** (stored server-side, revocable) to get new ones.

## OAuth 2.0 and "Log in with Google"

**OAuth 2.0** lets a user give an app limited access to their account on another service *without sharing their password*. **OpenID Connect** adds "who is this user" on top — that's what "Sign in with Google/GitHub" uses.

Don't implement these protocols by hand: use your framework's library or a service such as Auth0, Clerk, Supabase Auth, Keycloak or Firebase Auth.

## Authorization

After you know **who** the user is, check **what** they may do — on **every** request, on the server:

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

Forgetting the **ownership** check ("is this *your* order?") is the #1 API security bug — see [API Security](../advanced/02-api-security).

## Which should I use?

| Situation | Use |
|---|---|
| A website and its own backend on the same domain | **Session cookies** |
| A mobile app or SPA talking to your API | Short-lived **access tokens** + refresh tokens (or cookies for SPAs on the same site) |
| Server-to-server / public developer API | **API keys** (or OAuth client credentials) |
| "Log in with Google/GitHub" | **OpenID Connect** via a library or auth service |

## Exercises

1. What status code do you return for: (a) an expired token, (b) a valid token whose user tries to delete someone else's comment?
2. Why is it bad to store `sha256(password)` in the database, but acceptable to store `sha256(api_key)`?
3. Using `make_token`/`verify_token` above, create a token that expires in 1 second, wait 2 seconds, and show that verification fails.
4. Add a `"products:delete"` permission that only admins have, and test `can()` for each role.

## Solutions

::: details Solution 1
(a) `401 Unauthorized` — the client must authenticate again (usually by using its refresh token). (b) `403 Forbidden` — authenticated, but not allowed.
:::

::: details Solution 2
Passwords are short and guessable; SHA-256 is designed to be **fast**, so an attacker with the leaked hashes can test billions of common passwords per second. API keys are 32+ random bytes — impossible to guess no matter how fast the hash — so a fast hash is enough, and it makes the per-request lookup cheap.
:::

::: details Solution 3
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

::: details Solution 4
```python
# admins already have "*"; nobody else gets the new permission
assert can("admin", "products:delete")
assert not can("staff", "products:delete")
assert not can("customer", "products:delete")
assert not can("unknown-role", "orders:create")
```
Because `admin` has the wildcard `"*"`, new permissions are automatically admin-only until you grant them to other roles — a safe default.
:::
