# Web ဘယ်လို အလုပ်လုပ်လဲ

`https://example.com/products?page=2` ကို ရိုက်လိုက်တာနဲ့ စာမျက်နှာ မြင်ရတာကြားမှာ ဘာဖြစ်လဲ?

## Client နဲ့ server များ

- **Client** က request တွေ လုပ်ပါတယ်: browser၊ mobile app၊ `curl` ဒါမှမဟုတ် တခြား server တစ်ခု။
- **Server** က request တွေကို နားထောင်ပြီး response တွေ ပြန်ပို့ပါတယ်။

သူတို့က **HTTP** (HyperText Transfer Protocol) ကို သုံးပြီး ဆက်သွယ်ပါတယ်: client က **request** ပို့ပြီး server က **response** ပြန်ပို့ပါတယ်။ အပြန်အလှန် ဆက်သွယ်မှုတိုင်းက request တစ်ခု → response တစ်ခုပါ။

```
 client (browser / app)                         server (your API)
        │   GET /products?page=2                      │
        │ ──────────────────────────────────────────▶ │
        │                                             │  reads the database,
        │   200 OK + JSON list of products            │  builds a response
        │ ◀────────────────────────────────────────── │
```

## URL တစ်ခုရဲ့ ဖွဲ့စည်းပုံ

```
https://api.shop.example:443/v1/products/42?fields=name,price#reviews
└─┬─┘   └───────┬────────┘└┬┘└─────┬──────┘└───────┬─────────┘└──┬──┘
scheme        host       port     path           query       fragment
```

| အပိုင်း | အဓိပ္ပာယ် |
|---|---|
| **scheme** | `http` ဒါမှမဟုတ် `https` (encrypt လုပ်ထား) |
| **host** | server ရဲ့ domain နာမည် |
| **port** | server ပေါ်က ဘယ် "တံခါး" လဲ၊ default က http အတွက် 80၊ https အတွက် 443 |
| **path** | ဘယ် resource ကို လိုချင်လဲ |
| **query** | `&` နဲ့ ဆက်ထားတဲ့ `key=value` အတွဲ parameter အပိုများ |
| **fragment** | စာမျက်နှာထဲက နေရာတစ်ခု — server ဆီ ဘယ်တော့မှ မပို့ |

URL ထဲက အထူး character တွေကို **percent-encode** လုပ်ပါတယ်: space က `%20` ဖြစ်ပြီး မြန်မာစာက `%E1%80%99...` လို byte တွေ ဖြစ်သွားပါတယ်။

```python
from urllib.parse import urlparse, parse_qs, quote

u = urlparse("https://api.shop.example/v1/products/42?fields=name,price&lang=my")
print(u.scheme, u.netloc, u.path)        # https api.shop.example /v1/products/42
print(parse_qs(u.query))                 # {'fields': ['name,price'], 'lang': ['my']}
print(quote("မုန့်ဟင်းခါး"))               # %E1%80%99%E1%80%AF%E1%80%94...
```

## Request တစ်ခုရဲ့ ခရီး

1. **DNS lookup** — domain နာမည် `api.shop.example` ကို `203.0.113.10` လို IP address အဖြစ် ဘာသာပြန်ပါတယ် (ဖုန်းစာအုပ်ထဲမှာ နာမည်ရှာသလိုပါ)။
2. **TCP connection** — client က အဲဒီ IP ရဲ့ port 443 ကို ယုံကြည်ရတဲ့ connection တစ်ခု ဖွင့်ပါတယ်။
3. **TLS handshake** — `https` အတွက် client နဲ့ server က encryption key တွေကို သဘောတူပြီး server က **certificate** နဲ့ သူ့ identity ကို သက်သေပြပါတယ်။
4. **HTTP request** — client က request ကို ပို့ပါတယ်။
5. **Server အလုပ်** — server က ကိုယ့် code ကို run ပါတယ်: permission စစ်၊ database query လုပ်၊ JSON ဆောက်။
6. **HTTP response** — server က status၊ header နဲ့ body ကို ပြန်ပို့ပါတယ်။
7. Connection ကို နောက် request အတွက် **ဖွင့်ထားပြီး** ပြန်သုံးလေ့ ရှိပါတယ်။

အဆင့် ၁–၃ ကို ကိုယ်တိုင် ကြည့်လို့ ရပါတယ်:

```bash
nslookup example.com           # DNS: name → IP address
curl -v https://example.com    # -v shows the connection, TLS and HTTP details
```

## HTTP က stateless ပါ

Request တစ်ခုချင်းက သီးခြားလွတ်လပ်ပါတယ် — server က ယခင် request တွေကို အလိုအလျောက် မမှတ်ပါဘူး။ "ဒါ ဘယ်သူလဲ?" သိဖို့ client က request **တိုင်း** နဲ့အတူ တစ်ခုခု ပို့ပါတယ်: cookie၊ token ဒါမှမဟုတ် API key။ ဒါက [Authentication](../intermediate/02-authentication) ရဲ့ အကြောင်းအရာပါ။

Stateless ဖြစ်တာက web server တွေကို **scale** လုပ်ရ လွယ်စေပါတယ်: တူညီတဲ့ server ၁၀ လုံးထဲက ဘယ်တစ်လုံးကမဆို ဘယ် request ကိုမဆို ဖြေနိုင်ပါတယ်။

## နေရာတိုင်းမှာ HTTPS

ရိုးရိုး HTTP က အရာအားလုံးကို — password တွေပါ — Wi-Fi တူတူသုံးတဲ့ ဘယ်သူမဆို ဖတ်လို့ရတဲ့ text အဖြစ် ပို့ပါတယ်။ **HTTPS** က TLS နဲ့ encrypt လုပ်ပါတယ်။ ဒီနေ့ site နဲ့ API တိုင်းက HTTPS ကို သုံးသင့်ပါတယ်၊ အခမဲ့ certificate တွေကို **Let's Encrypt** ကနေ ရပါတယ် (ဒါကို [Docker & Deployment](/my/docker/) course မှာ setup လုပ်ရပါမယ်)။

## HTTP version များ

| Version | အဓိက အယူအဆ |
|---|---|
| HTTP/1.1 (1997) | Text အခြေခံ၊ connection တစ်ခုမှာ တစ်ကြိမ် request တစ်ခု |
| HTTP/2 (2015) | Binary၊ connection တစ်ခုပေါ်မှာ request အများကြီး ပြိုင်တူ |
| HTTP/3 (2022) | QUIC (UDP) ပေါ်မှာ run တယ် — မတည်ငြိမ်တဲ့ mobile network တွေမှာ ပိုမြန် |

**အဓိပ္ပာယ်** — method၊ status code၊ header — က version အားလုံးမှာ တူတာမို့ ဒီ course ထဲက အရာအားလုံးက အားလုံးကို သက်ဆိုင်ပါတယ်။

## API ဆိုတာ ဘာလဲ?

**API** ဆိုတာ program တွေ တစ်ခုနဲ့တစ်ခု ဘယ်လို ဆက်သွယ်ရမလဲ ပြောတဲ့ စာချုပ်တစ်ခုပါ။ **Web API** ဆိုတာ HTML စာမျက်နှာတွေအစား data (များသောအားဖြင့် JSON) ပြန်ပေးတဲ့၊ request တွေကို လက်ခံတဲ့ URL အစုအဝေးပါ:

| Website | Web API |
|---|---|
| `GET /products` → လူတွေအတွက် HTML စာမျက်နှာ | `GET /api/products` → program တွေအတွက် JSON |

API တစ်ခုတည်းက web frontend၊ iOS app၊ Android app နဲ့ ပါတနာ ကုမ္ပဏီတွေကို ဝန်ဆောင်မှု ပေးနိုင်ပါတယ်။

## လေ့ကျင့်ခန်းများ

1. ဒီ URL ကို အပိုင်းတွေ ခွဲပါ: `http://localhost:8080/api/users/7/orders?status=paid&sort=-date`
2. `https://example.com` က ဘယ် port ကို သုံးလဲ၊ URL မှာ ဘာကြောင့် မမြင်ရလဲ?
3. HTTP က stateless ဖြစ်တာက server တွေကို scale လုပ်ရ ဘာကြောင့် ပိုလွယ်စေလဲ စာကြောင်း နှစ်ကြောင်းနဲ့ ရှင်းပြပါ။
4. Python ရဲ့ `urllib.parse` ကိုသုံးပြီး `{"q": "green tea", "page": 2}` အတွက် query string ဆောက်ပါ။

## အဖြေများ

::: details အဖြေ ၁
| အပိုင်း | Value |
|---|---|
| scheme | `http` |
| host | `localhost` |
| port | `8080` |
| path | `/api/users/7/orders` |
| query | `status=paid&sort=-date` (parameter နှစ်ခု၊ `-date` က ဓလေ့အရ "ရက်စွဲအလိုက်၊ ကြီးရာမှ ငယ်ရာ" လို့ ဆိုလိုပါတယ်) |
:::

::: details အဖြေ ၂
Port **443** — `https` ရဲ့ default ပါ။ Browser နဲ့ tool တွေက default port တွေ (http အတွက် `:80`၊ https အတွက် `:443`) ကို ချန်ထားပါတယ်။
:::

::: details အဖြေ ၃
ဘယ် request ကမှ server တစ်လုံးလုံးထဲမှာ သိမ်းထားတဲ့ memory ပေါ် မမှီခိုတာမို့ load balancer က request တစ်ခုချင်းကို **ဘယ်** server ကိုမဆို ပို့နိုင်ပြီး server တွေကို လွတ်လွတ်လပ်လပ် ထည့်တာ ဖယ်တာ လုပ်နိုင်ပါတယ်။ မျှသုံးတဲ့ state (session၊ data) တွေက server အားလုံး သုံးတဲ့ database ဒါမှမဟုတ် cache ထဲမှာ ရှိပါတယ်။
:::

::: details အဖြေ ၄
```python
from urllib.parse import urlencode

query = urlencode({"q": "green tea", "page": 2})
print(query)                                       # q=green+tea&page=2
assert query == "q=green+tea&page=2"
print("https://shop.example/search?" + query)
```
:::
