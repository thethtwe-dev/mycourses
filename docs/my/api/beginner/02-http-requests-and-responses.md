# HTTP Request နဲ့ Response များ

HTTP message တွေက အံ့သြစရာကောင်းလောက်အောင် ရိုးရှင်းတဲ့ text ပါ။ တစ်ခုကို ခွဲကြည့်ကြရအောင်။

## Request တစ်ခု

```http
POST /api/orders HTTP/1.1
Host: shop.example
Content-Type: application/json
Authorization: Bearer eyJhbGciOi...
Accept: application/json

{"product_id": 42, "quantity": 2}
```

1. **Request line:** method (`POST`)၊ path (`/api/orders`)၊ version
2. **Header များ:** အချက်အလက် အပိုပါတဲ့ `Name: value` အတွဲများ
3. **စာကြောင်းလွတ်** တစ်ကြောင်း
4. မဖြစ်မနေ မဟုတ်တဲ့ **body** — ပို့နေတဲ့ data

## Response တစ်ခု

```http
HTTP/1.1 201 Created
Content-Type: application/json
Location: /api/orders/1001
Date: Sun, 01 Jun 2025 03:30:00 GMT

{"id": 1001, "product_id": 42, "quantity": 2, "status": "pending"}
```

1. **Status line:** version၊ **status code** (`201`) နဲ့ အကြောင်းရင်း (`Created`)
2. **Header များ**
3. စာကြောင်းလွတ် တစ်ကြောင်း
4. **Body**

## HTTP method များ

Method က အဲဒီ URL မှာရှိတဲ့ resource နဲ့ **ဘာလုပ်ချင်လဲ** ပြောပါတယ်။

| Method | အဓိပ္ပာယ် | Body? | Safe | Idempotent |
|---|---|---|---|---|
| `GET` | Resource ကို ဖတ် | မပါ | ✅ | ✅ |
| `POST` | Resource ဆောက် / action တစ်ခု စတင် | ပါ | ❌ | ❌ |
| `PUT` | Resource ကို အပြည့်အစုံ အစားထိုး | ပါ | ❌ | ✅ |
| `PATCH` | Resource ရဲ့ တစ်စိတ်တစ်ပိုင်းကို ပြင် | ပါ | ❌ | များသောအားဖြင့် ❌ |
| `DELETE` | Resource ကို ဖျက် | ရှားရှားပါးပါး | ❌ | ✅ |
| `HEAD` | GET လိုပဲ၊ ဒါပေမဲ့ header တွေပဲ | မပါ | ✅ | ✅ |
| `OPTIONS` | ဘယ် method တွေ ခွင့်ပြုလဲ? (CORS က သုံး) | မပါ | ✅ | ✅ |

- **Safe** = server ပေါ်မှာ ဘာမှ မပြောင်းဘူး။ Browser နဲ့ crawler တွေက safe method တွေကို လွတ်လွတ်လပ်လပ် ခေါ်နိုင်ပါတယ် — ဒါကြောင့် `GET` ပေါ်မှာ data ကို ဘယ်တော့မှ မဖျက်ပါနဲ့!
- **Idempotent** = တစ်ခါလုပ်တာနဲ့ ၁၀ ခါလုပ်တာ သက်ရောက်မှု တူတယ်။ Order 5 ကို နှစ်ခါဖျက်ရင် ဖျက်ပြီးသားပဲ ဖြစ်နေပါတယ်၊ ဒါပေမဲ့ `POST /orders` နှစ်ခါက order **နှစ်ခု** ဆောက်ပါတယ်။ Network error ကြောင့် client က request ကို **ပြန်ကြိုးစား** တဲ့အခါ ဒါက အရေးကြီးပါတယ်။

## အရေးကြီးတဲ့ header များ

| Header | ဦးတည်ရာ | ရည်ရွယ်ချက် |
|---|---|---|
| `Host` | request | ဘယ် website လဲ (server တစ်ခုက အများကြီး host လုပ်နိုင်) |
| `Content-Type` | နှစ်ဖက်လုံး | Body ရဲ့ format: `application/json`, `text/html`, `multipart/form-data`... |
| `Accept` | request | Client ကိုင်တွယ်နိုင်တဲ့ format များ |
| `Authorization` | request | Credential၊ ဥပမာ `Bearer <token>` |
| `User-Agent` | request | ဘယ် program က ခေါ်နေလဲ |
| `Cookie` / `Set-Cookie` | request / response | Cookie များ |
| `Location` | response | အသစ်ဆောက်ထားတဲ့ resource ရဲ့ URL ဒါမှမဟုတ် redirect ပစ်မှတ် |
| `Cache-Control` | နှစ်ဖက်လုံး | Response ကို ဘယ်လောက်ကြာ cache လုပ်လို့ရလဲ |
| `Content-Length` | နှစ်ဖက်လုံး | Body အရွယ်အစား (byte) |

ကိုယ်ပိုင် header တွေလည်း ရပါတယ် (ဥပမာ log တွေထဲမှာ request တစ်ခုကို လိုက်ကြည့်ဖို့ `X-Request-ID`)။

## curl နဲ့ HTTP ပြောခြင်း

`curl` က terminal ကနေ API တွေကို test လုပ်ဖို့ Swiss-army knife ပါ:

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

[httpbin.org](https://httpbin.org) က ကိုယ့် request ကို ပြန်ပြောပြပါတယ် — စမ်းသပ်ဖို့ အကောင်းဆုံးပါ။ GUI အစားထိုးများ: **Postman**, **Bruno**, **Insomnia** ဒါမှမဟုတ် VS Code အတွက် "REST Client" extension။

## Code ကနေ request လုပ်ခြင်း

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

::: warning Timeout ကို အမြဲ ထားပါ
Timeout မရှိရင် နှေးတဲ့ ဒါမှမဟုတ် ပျက်နေတဲ့ server က ကိုယ့် program ကို **ထာဝရ** စောင့်ခိုင်းနိုင်ပါတယ်။ Go ရဲ့ `http.DefaultClient` မှာ timeout မရှိပါဘူး၊ Python ရဲ့ `requests` ကလည်း `timeout=` မပေးရင် မရှိပါဘူး။
:::

## နှစ်ဖက်လုံး မြင်ရအောင် server သေးသေးလေး တစ်ခု

Python ရဲ့ standard library က အနည်းဆုံး HTTP server တစ်ခု run နိုင်ပါတယ် — client ပို့တဲ့ မူရင်း request ကို မြင်ဖို့ အသုံးဝင်ပါတယ်:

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

တကယ့် API တွေက ဒီ parsing ကို ကိုယ့်အစား လုပ်ပေးတဲ့ framework တွေ (Python မှာ FastAPI, Flask, Django၊ Go မှာ `net/http`, Gin, Echo) ကို သုံးပါတယ် — ဒါပေမဲ့ အောက်ခြေမှာ ဒါအတိအကျ ပါပဲ။

## လေ့ကျင့်ခန်းများ

1. တစ်ခုချင်းအတွက် ဘယ် method က အကိုက်ညီဆုံးလဲ? (a) user ရဲ့ profile ကို ဖတ် (b) ဓာတ်ပုံအသစ် upload (c) user ရဲ့ ပြသနာမည်ကိုပဲ ပြောင်း (d) comment တစ်ခု ဖယ် (e) setting document တစ်ခုလုံးကို အစားထိုး။
2. ဒီထဲက ဘယ်ဟာတွေက idempotent လဲ: `GET /orders/5`, `POST /orders`, `DELETE /orders/5`, `PUT /users/7`?
3. Host `shop.example` ပေါ်က `/api/products` မှာ product `{"name": "Tea", "price": 1500}` ဆောက်ဖို့ မူရင်း HTTP request (request line၊ header၊ body) ကို ရေးပါ။
4. အပေါ်က server သေးသေးလေးကို `/health` အတွက် `{"status": "ok"}` ပြန်ပေးတဲ့ `do_GET` နဲ့ ချဲ့ပြီး test လုပ်ပါ။

## အဖြေများ

::: details အဖြေ ၁
(a) `GET` (b) `POST` (c) `PATCH` (d) `DELETE` (e) `PUT`
:::

::: details အဖြေ ၂
`GET /orders/5` ✅, `DELETE /orders/5` ✅, `PUT /users/7` ✅ — ထပ်လုပ်ရင် ရလဒ် တူပါတယ်။ `POST /orders` ❌ — ခေါ်တိုင်း order နောက်တစ်ခု ဆောက်ပါတယ်။
:::

::: details အဖြေ ၃
```http
POST /api/products HTTP/1.1
Host: shop.example
Content-Type: application/json
Content-Length: 31

{"name": "Tea", "price": 1500}
```
:::

::: details အဖြေ ၄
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
