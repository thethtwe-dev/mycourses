# How the Web Works

What happens between typing `https://example.com/products?page=2` and seeing a page?

## Clients and servers

- A **client** makes requests: a browser, a mobile app, `curl`, or another server.
- A **server** listens for requests and sends back responses.

They talk using **HTTP** (HyperText Transfer Protocol): the client sends a **request**, the server sends a **response**. Every interaction is one request → one response.

```
 client (browser / app)                         server (your API)
        │   GET /products?page=2                      │
        │ ──────────────────────────────────────────▶ │
        │                                             │  reads the database,
        │   200 OK + JSON list of products            │  builds a response
        │ ◀────────────────────────────────────────── │
```

## Anatomy of a URL

```
https://api.shop.example:443/v1/products/42?fields=name,price#reviews
└─┬─┘   └───────┬────────┘└┬┘└─────┬──────┘└───────┬─────────┘└──┬──┘
scheme        host       port     path           query       fragment
```

| Part | Meaning |
|---|---|
| **scheme** | `http` or `https` (encrypted) |
| **host** | the server's domain name |
| **port** | which "door" on the server; defaults to 80 for http, 443 for https |
| **path** | which resource you want |
| **query** | extra parameters, `key=value` pairs joined by `&` |
| **fragment** | a position inside the page — never sent to the server |

Special characters in URLs are **percent-encoded**: a space becomes `%20`, and Myanmar text becomes bytes like `%E1%80%99...`.

```python
from urllib.parse import urlparse, parse_qs, quote

u = urlparse("https://api.shop.example/v1/products/42?fields=name,price&lang=my")
print(u.scheme, u.netloc, u.path)        # https api.shop.example /v1/products/42
print(parse_qs(u.query))                 # {'fields': ['name,price'], 'lang': ['my']}
print(quote("မုန့်ဟင်းခါး"))               # %E1%80%99%E1%80%AF%E1%80%94...
```

## The journey of a request

1. **DNS lookup** — the domain name `api.shop.example` is translated into an IP address like `203.0.113.10` (like looking up a name in a phone book).
2. **TCP connection** — the client opens a reliable connection to that IP on port 443.
3. **TLS handshake** — for `https`, client and server agree on encryption keys and the server proves its identity with a **certificate**.
4. **HTTP request** — the client sends the request.
5. **Server work** — the server runs your code: checks permissions, queries the database, builds JSON.
6. **HTTP response** — the server sends status, headers and body back.
7. The connection is often **kept open** and reused for the next request.

You can see steps 1–3 yourself:

```bash
nslookup example.com           # DNS: name → IP address
curl -v https://example.com    # -v shows the connection, TLS and HTTP details
```

## HTTP is stateless

Each request is independent — the server doesn't automatically remember previous requests. To know "who is this?", the client sends something with **every** request: a cookie, a token or an API key. That's the topic of [Authentication](../intermediate/02-authentication).

Statelessness is what makes web servers easy to **scale**: any of 10 identical servers can answer any request.

## HTTPS everywhere

Plain HTTP sends everything — including passwords — as readable text that anyone on the same Wi-Fi can see. **HTTPS** encrypts it with TLS. Today every site and API should use HTTPS; free certificates come from **Let's Encrypt** (you'll set this up in the [Docker & Deployment](/docker/) course).

## HTTP versions

| Version | Key idea |
|---|---|
| HTTP/1.1 (1997) | Text-based; one request at a time per connection |
| HTTP/2 (2015) | Binary; many requests in parallel on one connection |
| HTTP/3 (2022) | Runs over QUIC (UDP) — faster on unreliable mobile networks |

The **meaning** — methods, status codes, headers — is the same in all versions, so everything in this course applies to all of them.

## What is an API?

An **API** is a contract that says how programs talk to each other. A **web API** is a set of URLs that accept requests and return data (usually JSON) instead of HTML pages:

| Website | Web API |
|---|---|
| `GET /products` → HTML page for humans | `GET /api/products` → JSON for programs |

The same API can serve a web frontend, an iOS app, an Android app and partner companies.

## Exercises

1. Split this URL into its parts: `http://localhost:8080/api/users/7/orders?status=paid&sort=-date`
2. Which port does `https://example.com` use, and why don't you see it in the URL?
3. Explain in two sentences why HTTP being stateless makes servers easier to scale.
4. Use Python's `urllib.parse` to build the query string for `{"q": "green tea", "page": 2}`.

## Solutions

::: details Solution 1
| Part | Value |
|---|---|
| scheme | `http` |
| host | `localhost` |
| port | `8080` |
| path | `/api/users/7/orders` |
| query | `status=paid&sort=-date` (two parameters; `-date` conventionally means "by date, descending") |
:::

::: details Solution 2
Port **443** — the default for `https`. Browsers and tools leave out default ports (`:80` for http, `:443` for https).
:::

::: details Solution 3
Because no request depends on memory stored in a particular server, a load balancer can send each request to **any** server, and you can add or remove servers freely. Shared state (sessions, data) lives in a database or cache that all servers use.
:::

::: details Solution 4
```python
from urllib.parse import urlencode

query = urlencode({"q": "green tea", "page": 2})
print(query)                                       # q=green+tea&page=2
assert query == "q=green+tea&page=2"
print("https://shop.example/search?" + query)
```
:::
