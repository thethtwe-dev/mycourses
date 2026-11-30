# HTTP Requests & Responses

HTTP messages are surprisingly simple text. Let's take one apart.

## A request

```http
POST /api/orders HTTP/1.1
Host: shop.example
Content-Type: application/json
Authorization: Bearer eyJhbGciOi...
Accept: application/json

{"product_id": 42, "quantity": 2}
```

1. **Request line:** method (`POST`), path (`/api/orders`), version
2. **Headers:** `Name: value` pairs with extra information
3. A **blank line**
4. An optional **body** — the data being sent

## A response

```http
HTTP/1.1 201 Created
Content-Type: application/json
Location: /api/orders/1001
Date: Sun, 01 Jun 2025 03:30:00 GMT

{"id": 1001, "product_id": 42, "quantity": 2, "status": "pending"}
```

1. **Status line:** version, **status code** (`201`) and reason (`Created`)
2. **Headers**
3. A blank line
4. The **body**

## HTTP methods

The method says **what you want to do** with the resource at that URL.

| Method | Meaning | Body? | Safe | Idempotent |
|---|---|---|---|---|
| `GET` | Read a resource | no | ✅ | ✅ |
| `POST` | Create a resource / trigger an action | yes | ❌ | ❌ |
| `PUT` | Replace a resource completely | yes | ❌ | ✅ |
| `PATCH` | Change part of a resource | yes | ❌ | usually ❌ |
| `DELETE` | Delete a resource | rarely | ❌ | ✅ |
| `HEAD` | Like GET, but headers only | no | ✅ | ✅ |
| `OPTIONS` | Which methods are allowed? (used by CORS) | no | ✅ | ✅ |

- **Safe** = doesn't change anything on the server. Browsers and crawlers may call safe methods freely — so never delete data on a `GET`!
- **Idempotent** = doing it once or 10 times has the same effect. Deleting order 5 twice leaves it deleted; but `POST /orders` twice creates **two** orders. This matters when a network error makes a client **retry** a request.

## Important headers

| Header | Direction | Purpose |
|---|---|---|
| `Host` | request | Which website (one server can host many) |
| `Content-Type` | both | Format of the body: `application/json`, `text/html`, `multipart/form-data`... |
| `Accept` | request | Formats the client can handle |
| `Authorization` | request | Credentials, e.g. `Bearer <token>` |
| `User-Agent` | request | Which program is calling |
| `Cookie` / `Set-Cookie` | request / response | Cookies |
| `Location` | response | URL of a newly created resource, or a redirect target |
| `Cache-Control` | both | How long the response may be cached |
| `Content-Length` | both | Body size in bytes |

Custom headers are fine too (e.g. `X-Request-ID` for tracing a request through your logs).

## Talking HTTP with curl

`curl` is the Swiss-army knife for testing APIs from the terminal:

```bash
curl https://httpbin.org/get                          # GET, prints the body
curl -i https://httpbin.org/get                       # -i: include response headers
curl -X POST https://httpbin.org/post \
     -H "Content-Type: application/json" \
     -d '{"product_id": 42, "quantity": 2}'          # POST JSON
curl -X DELETE https://httpbin.org/delete
curl -H "Authorization: Bearer abc123" https://httpbin.org/bearer
curl -s https://httpbin.org/json | python3 -m json.tool    # pretty-print JSON
```

[httpbin.org](https://httpbin.org) echoes your request back — perfect for experiments. GUI alternatives: **Postman**, **Bruno**, **Insomnia**, or the "REST Client" extension for VS Code.

## Making requests from code

<!-- check: skip-python -->
::: code-group
```python [Python]
# pip install httpx   (or the classic `requests` library — almost the same API)
import httpx

r = httpx.get("https://httpbin.org/get", params={"q": "tea"}, timeout=10)
print(r.status_code)                 # 200
print(r.headers["content-type"])     # application/json
print(r.json()["args"])              # {'q': 'tea'}

r = httpx.post("https://httpbin.org/post", json={"quantity": 2}, timeout=10)
r.raise_for_status()                 # raises an exception for 4xx/5xx
print(r.json()["json"])              # {'quantity': 2}
```

```go [Go]
client := &http.Client{Timeout: 10 * time.Second} // always set a timeout!

resp, err := client.Get("https://httpbin.org/get?q=tea")
if err != nil {
    log.Fatal(err)
}
defer resp.Body.Close()
fmt.Println(resp.StatusCode, resp.Header.Get("Content-Type"))

body, _ := json.Marshal(map[string]int{"quantity": 2})
resp2, err := client.Post("https://httpbin.org/post", "application/json", bytes.NewReader(body))
if err != nil {
    log.Fatal(err)
}
defer resp2.Body.Close()
var result map[string]any
json.NewDecoder(resp2.Body).Decode(&result)
fmt.Println(result["json"])
```
:::

::: warning Always set a timeout
Without a timeout, a slow or broken server can make your program wait **forever**. Go's `http.DefaultClient` has no timeout; Python's `requests` doesn't either unless you pass `timeout=`.
:::

## A tiny server, to see both sides

Python's standard library can run a minimal HTTP server — useful to see the raw request a client sends:

```python
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import Request, urlopen

class EchoHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers["Content-Length"])
        data = json.loads(self.rfile.read(length))
        body = json.dumps({"you_sent": data, "path": self.path}).encode()
        self.send_response(201)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):     # keep the output quiet
        pass

server = HTTPServer(("127.0.0.1", 0), EchoHandler)      # port 0 = pick a free port
port = server.server_address[1]
threading.Thread(target=server.serve_forever, daemon=True).start()

req = Request(f"http://127.0.0.1:{port}/api/orders",
              data=json.dumps({"product_id": 42}).encode(),
              headers={"Content-Type": "application/json"}, method="POST")
with urlopen(req) as resp:
    print(resp.status, resp.headers["Content-Type"])     # 201 application/json
    print(json.loads(resp.read()))                       # {'you_sent': {'product_id': 42}, 'path': '/api/orders'}
server.shutdown()
```

Real APIs use frameworks (FastAPI, Flask, Django in Python; `net/http`, Gin, Echo in Go) that do this parsing for you — but underneath, it's exactly this.

## Exercises

1. For each, which method fits best? (a) read a user's profile (b) upload a new photo (c) change only the user's display name (d) remove a comment (e) replace a whole settings document.
2. Which of these are idempotent: `GET /orders/5`, `POST /orders`, `DELETE /orders/5`, `PUT /users/7`?
3. Write the raw HTTP request (request line, headers, body) for creating a product `{"name": "Tea", "price": 1500}` at `/api/products` on host `shop.example`.
4. Extend the tiny server above with a `do_GET` that returns `{"status": "ok"}` for `/health`, and test it.

## Solutions

::: details Solution 1
(a) `GET` (b) `POST` (c) `PATCH` (d) `DELETE` (e) `PUT`
:::

::: details Solution 2
`GET /orders/5` ✅, `DELETE /orders/5` ✅, `PUT /users/7` ✅ — repeating them gives the same result. `POST /orders` ❌ — each call creates another order.
:::

::: details Solution 3
```http
POST /api/products HTTP/1.1
Host: shop.example
Content-Type: application/json
Content-Length: 31

{"name": "Tea", "price": 1500}
```
:::

::: details Solution 4
```python
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import urlopen

class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            status, payload = 200, {"status": "ok"}
        else:
            status, payload = 404, {"error": "not found"}
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass

server = HTTPServer(("127.0.0.1", 0), HealthHandler)
threading.Thread(target=server.serve_forever, daemon=True).start()
with urlopen(f"http://127.0.0.1:{server.server_address[1]}/health") as r:
    assert r.status == 200 and json.loads(r.read()) == {"status": "ok"}
server.shutdown()
print("health check works")
```
:::
