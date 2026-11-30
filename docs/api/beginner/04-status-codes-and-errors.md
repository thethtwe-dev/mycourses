# Status Codes & Errors

Every response starts with a three-digit **status code**. Clients — and the developers writing them — rely on it to know what happened, before even reading the body.

## The five classes

| Range | Class | Meaning |
|---|---|---|
| `1xx` | Informational | Rare in APIs |
| `2xx` | **Success** | It worked |
| `3xx` | Redirection | Look somewhere else |
| `4xx` | **Client error** | *You* (the client) did something wrong |
| `5xx` | **Server error** | *We* (the server) failed |

The 4xx/5xx distinction matters: a 4xx tells the client to fix the request; a 5xx says "not your fault, maybe retry later" and should alert the server's developers.

## The codes you'll actually use

### Success

| Code | When |
|---|---|
| `200 OK` | General success with a body (GET, PUT, PATCH) |
| `201 Created` | A resource was created (POST). Include a `Location` header. |
| `202 Accepted` | Accepted for processing later (a background job) |
| `204 No Content` | Success with **no body** (typically DELETE) |

### Redirection

| Code | When |
|---|---|
| `301 Moved Permanently` / `308 Permanent Redirect` | The URL changed forever |
| `302 Found` / `307 Temporary Redirect` | Temporarily elsewhere (e.g. a URL shortener!) |
| `304 Not Modified` | Your cached copy is still valid (see [Caching](../intermediate/04-caching-rate-limits-idempotency)) |

### Client errors

| Code | When |
|---|---|
| `400 Bad Request` | Malformed request: invalid JSON, wrong types |
| `401 Unauthorized` | Not logged in / missing or invalid credentials |
| `403 Forbidden` | Logged in, but not allowed to do this |
| `404 Not Found` | The resource doesn't exist (or you may not know it exists) |
| `405 Method Not Allowed` | E.g. `DELETE` on a URL that only supports `GET` |
| `409 Conflict` | Conflicts with the current state: duplicate email, edit conflict |
| `415 Unsupported Media Type` | Wrong `Content-Type` |
| `422 Unprocessable Content` | Well-formed but invalid data ("price must be positive") |
| `429 Too Many Requests` | Rate limit exceeded |

### Server errors

| Code | When |
|---|---|
| `500 Internal Server Error` | An unexpected bug or crash |
| `502 Bad Gateway` | A proxy got a bad response from the app behind it |
| `503 Service Unavailable` | Overloaded or down for maintenance |
| `504 Gateway Timeout` | A proxy waited too long for the app |

::: tip 401 vs 403
**401** = "Who are you?" (log in first). **403** = "I know who you are, and the answer is no."
:::

::: warning Don't return 200 for errors
```json
HTTP/1.1 200 OK
{"success": false, "error": "user not found"}
```
Clients, monitoring tools, caches and retry logic all look at the status code. Return a real `404`.
:::

## A consistent error format

Errors should be **machine-readable** (a code the client can check) and **human-readable** (a message a developer understands). Pick one format for the whole API.

A simple format:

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

There's also a standard: **Problem Details** ([RFC 9457](https://www.rfc-editor.org/rfc/rfc9457)), with content type `application/problem+json`:

```json
{
  "type": "https://shop.example/errors/out-of-stock",
  "title": "Product out of stock",
  "status": 409,
  "detail": "Only 2 units of 'Wireless Mouse' are left, you asked for 5.",
  "instance": "/orders/1001"
}
```

### Error messages: helpful, but not too helpful

- ✅ Tell the client **what to fix**: "`quantity` must be between 1 and 99".
- ❌ Don't leak internals: stack traces, SQL errors, file paths, library versions. Log those on the server and include a `request_id` so you can find them.
- ❌ For login, don't say whether the email or the password was wrong — that tells attackers which emails have accounts. Say "Invalid email or password".

## Putting it together

A small, framework-free Python handler showing how status codes are chosen:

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

Notice the **order** of checks: parse → validate → find → business rules → act. Each failure gets the most specific code.

## Exercises

Which status code fits best?

1. The client sends `{"email": "su@example.com"}` to sign up, but that email already has an account.
2. A logged-in customer tries to view another customer's order.
3. The request has no `Authorization` header for an endpoint that requires it.
4. A file upload is accepted and will be virus-scanned in the background.
5. The database server is down.
6. The client sent `{"price": "cheap"}` where a number is required.
7. Write the error JSON (in the simple format above) for exercise 6.

## Solutions

::: details Solutions 1–6
1. `409 Conflict`
2. `403 Forbidden` — or `404 Not Found` if you don't want to reveal that the order exists (common for security)
3. `401 Unauthorized`
4. `202 Accepted`
5. `503 Service Unavailable` (or `500` if it's an unexpected crash)
6. `422 Unprocessable Content` (many APIs use `400 Bad Request` for all validation errors — also fine, if consistent)
:::

::: details Solution 7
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
