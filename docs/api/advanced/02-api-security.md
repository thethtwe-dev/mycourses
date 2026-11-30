# API Security

APIs are a favourite target for attackers: they expose data directly, they're easy to script against, and one missing check can leak every user's data. The **OWASP API Security Top 10** lists the most common problems. Here are the ones you must know, with fixes.

## 1. Broken object-level authorization (BOLA) — the #1 API bug

The endpoint checks that you're logged in, but not that the object is **yours**:

```
GET /api/orders/1001      → your order ✅
GET /api/orders/1002      → someone else's order 😱 — just by changing the number
```

**Fix:** check ownership on **every** request that takes an ID — or query through the user:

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

In SQL, the safest habit is to always scope by the user: `SELECT * FROM orders WHERE id = ? AND user_id = ?`.

Random, unguessable IDs (UUIDs) make guessing harder, but **they are not a replacement** for the ownership check.

## 2. Broken authentication

- Weak or fast password hashes → use argon2/bcrypt/scrypt ([Authentication](../intermediate/02-authentication))
- No rate limit on `/login` → attackers can try thousands of passwords; add rate limits and lockouts
- Long-lived tokens that can't be revoked; tokens in URLs (they end up in logs and browser history)
- Accepting JWTs without checking the signature, or accepting the `"alg": "none"` header — always use a well-tested library and pin the algorithm

## 3. Excessive data exposure / mass assignment

**Returning too much:** serializing the whole database row leaks fields like `password_hash`, `is_admin` or internal notes. Use explicit response models that list exactly which fields go out.

**Accepting too much (mass assignment):** copying the whole request body into the database row lets a user send `{"name": "Su", "is_admin": true}`.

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

## 4. Injection

Never build SQL, shell commands or file paths by concatenating user input.

| Injection | Fix |
|---|---|
| SQL: `f"... WHERE name = '{q}'"` | Parameterized queries (`?` / `$1`) |
| Shell: `os.system(f"convert {filename}")` | Pass argument lists: `subprocess.run(["convert", filename])`, never `shell=True` with user input |
| Path traversal: `open("uploads/" + name)` with `name = "../../etc/passwd"` | Generate filenames yourself, or resolve and check the path stays inside the folder |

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

## 5. No rate limiting / resource exhaustion

Without limits, one client can send millions of requests, upload a 10 GB file, or ask for `?limit=1000000`. Set limits on: requests per minute, page size, request body size, upload size, query complexity and timeouts for slow operations. See [Rate Limits](../intermediate/04-caching-rate-limits-idempotency).

## 6. Function-level authorization

Admin endpoints protected only by "the button is hidden in the UI". Attackers call `DELETE /api/admin/users/5` directly. **Every** endpoint must check roles on the server.

## 7. Server-side request forgery (SSRF)

Your API fetches a URL that the user provides (a webhook URL, "import from URL", image previews). An attacker gives `http://169.254.169.254/...` (cloud metadata, with credentials!) or `http://localhost:6379` (your Redis). Fix: allow only `https`, resolve the hostname and **block private and internal IP ranges**, and don't follow redirects blindly.

## CORS

Browsers block JavaScript on `https://evil.example` from reading responses from `https://api.shop.example` — the **same-origin policy**. **CORS** headers let your API allow specific other origins:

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

CORS is a **browser** protection, not access control: `curl` ignores it completely. It never replaces authentication.

## Security headers and HTTPS

- Serve **only** over HTTPS, and send `Strict-Transport-Security: max-age=31536000; includeSubDomains`.
- For JSON APIs: `Content-Type: application/json` and `X-Content-Type-Options: nosniff`.

## Secrets and logging

- Keep secrets in environment variables or a secret manager — never in code or Git.
- Don't log passwords, tokens, full card numbers or personal data. Log a `request_id`, user id, method, path, status and duration.
- Return generic 500 errors; keep the stack trace in your logs.

## A security checklist for every endpoint

- [ ] Authenticated? (unless intentionally public)
- [ ] Authorized — role **and** ownership?
- [ ] Input validated (types, ranges, lengths, unknown fields rejected)?
- [ ] Output limited to the fields the caller may see?
- [ ] Database access parameterized?
- [ ] Rate limited and size limited?
- [ ] Errors that don't leak internals?

## Exercises

1. Find the vulnerability: `GET /api/invoices/{id}/pdf` checks that the user is logged in, then returns the invoice PDF.
2. A signup endpoint saves `User(**request.json())`. What can go wrong, and how do you fix it?
3. Write `get_comment_for_edit(user, comment_id)` that allows editing only by the comment's author **or** a moderator, returning 404 to everyone else.

## Solutions

::: details Solution 1
**BOLA**: any logged-in user can download any invoice by changing the id. Fix: load the invoice with `WHERE id = ? AND customer_id = ?` (or check ownership after loading) and return 404 if it doesn't belong to the user.
:::

::: details Solution 2
**Mass assignment**: a client can send `"is_admin": true`, `"balance": 999999` or `"email_verified": true`. Fix: accept a dedicated `SignupRequest` model with only `email`, `password` and `display_name` (with `extra="forbid"`), and set every other field on the server.
:::

::: details Solution 3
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
