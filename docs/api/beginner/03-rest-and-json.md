# REST & JSON

**REST** (REpresentational State Transfer) is a style for designing web APIs around **resources** — the "nouns" of your system — and the standard HTTP methods — the "verbs".

## Resources and URLs

A **resource** is anything you can name: a product, an order, a user, a comment. Each has a URL. **Collections** hold many resources:

| URL | Meaning |
|---|---|
| `/products` | the collection of all products |
| `/products/42` | product number 42 |
| `/users/7/orders` | the orders belonging to user 7 |

## CRUD with HTTP methods

The same URL does different things depending on the method:

| Operation | Method + URL | Success response |
|---|---|---|
| **List** products | `GET /products` | `200 OK` + array |
| **Read** one | `GET /products/42` | `200 OK` + object |
| **Create** | `POST /products` | `201 Created` + new object + `Location` header |
| **Replace** | `PUT /products/42` | `200 OK` + object |
| **Update part** | `PATCH /products/42` | `200 OK` + object |
| **Delete** | `DELETE /products/42` | `204 No Content` |

❌ Don't put verbs in URLs: `POST /createProduct`, `GET /getProducts`, `POST /products/42/delete`.
✅ Let the method be the verb: `POST /products`, `GET /products`, `DELETE /products/42`.

## JSON

**JSON** (JavaScript Object Notation) is the standard data format for APIs:

```json
{
  "id": 42,
  "name": "Green Tea",
  "price": 1500,
  "in_stock": true,
  "tags": ["drink", "hot"],
  "category": { "id": 1, "name": "Drinks" },
  "discount": null
}
```

| JSON type | Example | Python | Go |
|---|---|---|---|
| object | `{"a": 1}` | `dict` | `struct` / `map[string]any` |
| array | `[1, 2]` | `list` | slice |
| string | `"tea"` | `str` | `string` |
| number | `1500`, `3.5` | `int` / `float` | `int`, `float64` |
| boolean | `true` | `bool` | `bool` |
| null | `null` | `None` | `nil` / zero value |

Rules: keys must be **double-quoted** strings; no trailing commas; no comments.

::: code-group
```python [Python]
import json

product = {"id": 42, "name": "မုန့်ဟင်းခါး", "price": 2500, "discount": None}

text = json.dumps(product, ensure_ascii=False)   # Python → JSON text
print(text)    # {"id": 42, "name": "မုန့်ဟင်းခါး", "price": 2500, "discount": null}

back = json.loads(text)                          # JSON text → Python
assert back == product
```

```go [Go]
type Product struct {
    ID       int      `json:"id"`
    Name     string   `json:"name"`
    Price    int      `json:"price"`
    Discount *float64 `json:"discount"` // pointer → can be null
}

func main() {
    p := Product{ID: 42, Name: "မုန့်ဟင်းခါး", Price: 2500}
    data, _ := json.Marshal(p)
    fmt.Println(string(data)) // {"id":42,"name":"မုန့်ဟင်းခါး","price":2500,"discount":null}

    var back Product
    if err := json.Unmarshal(data, &back); err != nil {
        log.Fatal(err)
    }
}
```
:::

## Conventions for JSON APIs

Pick conventions and apply them **everywhere** — consistency matters more than which one you choose:

- **Field names:** `snake_case` (`created_at`) or `camelCase` (`createdAt`). Never mix.
- **Dates and times:** ISO 8601 strings in UTC: `"2025-06-01T03:30:00Z"`.
- **Money:** integers in the smallest unit (`1500` kyat, `1999` cents) or decimal strings (`"19.99"`) — never floats, which can't represent many decimals exactly.
- **IDs:** strings are more future-proof (you can switch to UUIDs later); numbers are fine for simple APIs.
- **Lists:** wrap them in an object so you can add metadata later without breaking clients:

```json
{
  "data": [ { "id": 1, "name": "Tea" }, { "id": 2, "name": "Coffee" } ],
  "next_cursor": "eyJpZCI6Mn0"
}
```

## The REST principles (briefly)

The original REST definition (Roy Fielding, 2000) includes constraints such as:

1. **Client–server** — UI and data storage are separated.
2. **Stateless** — each request carries everything needed to understand it.
3. **Cacheable** — responses say whether they can be cached.
4. **Uniform interface** — resources identified by URLs, manipulated through representations (JSON) and standard methods.

In practice, "REST API" usually means *"JSON over HTTP, organised around resources, using methods and status codes properly"*. That's what this course teaches.

::: info Other API styles
**GraphQL** lets the client ask for exactly the fields it needs in one query — popular for complex frontends. **gRPC** uses binary Protocol Buffers over HTTP/2 — fast, common between internal services. REST remains the most common style for public APIs, and the easiest to start with.
:::

## A complete example: the "tasks" resource

```
GET    /tasks                → 200 [{"id": 1, "title": "Buy tea", "done": false}, ...]
POST   /tasks                → 201 {"id": 3, "title": "Call Su", "done": false}
         body: {"title": "Call Su"}
GET    /tasks/3              → 200 {"id": 3, "title": "Call Su", "done": false}
PATCH  /tasks/3              → 200 {"id": 3, "title": "Call Su", "done": true}
         body: {"done": true}
DELETE /tasks/3              → 204 (no body)
GET    /tasks/3              → 404 {"error": "task not found"}
```

You built exactly this API in the Go course's [Todo REST API project](/go/advanced/04-project-rest-api).

## Exercises

1. Design the URLs and methods for a **library**: list books, add a book, see one book, update its title, remove it, and list the loans of one book.
2. Fix these endpoints: `GET /getAllUsers`, `POST /users/7/update`, `GET /deleteComment?id=5`.
3. Write the JSON for a blog post with an id, title, author (an object with id and name), tags, a publish time and an optional cover image that is missing.
4. Convert this Python dict to JSON and back, keeping the Myanmar text readable: `{"city": "ရန်ကုန်", "population": 5600000}`.

## Solutions

::: details Solution 1
```
GET    /books
POST   /books
GET    /books/{id}
PATCH  /books/{id}          body: {"title": "New title"}
DELETE /books/{id}
GET    /books/{id}/loans
```
:::

::: details Solution 2
- `GET /getAllUsers` → `GET /users`
- `POST /users/7/update` → `PATCH /users/7` (or `PUT` to replace everything)
- `GET /deleteComment?id=5` → `DELETE /comments/5` — and never change data with a GET!
:::

::: details Solution 3
```json
{
  "id": "post_812",
  "title": "Why I love Go",
  "author": { "id": "user_1", "name": "Thet" },
  "tags": ["go", "backend"],
  "published_at": "2025-03-01T02:30:00Z",
  "cover_image_url": null
}
```
:::

::: details Solution 4
```python
import json

city = {"city": "ရန်ကုန်", "population": 5600000}
text = json.dumps(city, ensure_ascii=False)
print(text)                     # {"city": "ရန်ကုန်", "population": 5600000}
assert json.loads(text) == city

print(json.dumps(city))         # without ensure_ascii=False: {"city": "ရန...", ...}
```
:::
