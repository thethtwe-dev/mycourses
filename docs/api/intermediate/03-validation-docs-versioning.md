# Validation, Documentation & Versioning

## Validate everything that comes in

**Never trust input.** Every value from a client — body, query string, headers, path — may be missing, the wrong type, too long, or malicious. Validate at the edge of your API, before it reaches business logic or the database.

Check:

- **Presence** — required fields exist
- **Type** — `quantity` is an integer, not `"2"` or `2.5`
- **Range / length** — `1 ≤ quantity ≤ 99`, `name` ≤ 100 characters
- **Format** — email, URL, date, enum values (`status ∈ {pending, paid}`)
- **Unknown fields** — reject them (or ignore them), so typos like `quanity` don't silently do nothing

### Declarative validation with Pydantic

Writing `if` checks by hand gets repetitive. **Pydantic** (used by FastAPI) lets you *declare* the shape and rules with type hints:

```python
# pip install pydantic   (installed automatically with fastapi)
from enum import Enum
from pydantic import BaseModel, ConfigDict, Field, ValidationError

class Size(str, Enum):
    small = "small"
    medium = "medium"
    large = "large"

class OrderItem(BaseModel):
    model_config = ConfigDict(extra="forbid")       # reject unknown fields

    product_id: int = Field(gt=0)
    quantity: int = Field(ge=1, le=99)
    size: Size = Size.medium
    note: str | None = Field(default=None, max_length=200)

item = OrderItem.model_validate({"product_id": 42, "quantity": 2, "size": "large"})
print(item)                 # product_id=42 quantity=2 size=<Size.large: 'large'> note=None

try:
    OrderItem.model_validate({"product_id": -1, "quantity": 500, "colour": "red"})
except ValidationError as e:
    for err in e.errors():
        print(err["loc"], err["msg"])
# ('product_id',) Input should be greater than 0
# ('quantity',) Input should be less than or equal to 99
# ('colour',) Extra inputs are not permitted
```

Go equivalents: the `go-playground/validator` package (`validate:"required,min=1,max=99"` struct tags), or simple hand-written `Validate() error` methods.

::: tip Validate on the server even if the frontend validates too
Frontend validation is for a nice user experience. Anyone can bypass it with `curl`. The server's validation is what protects your data.
:::

## Documenting your API: OpenAPI

**OpenAPI** (formerly Swagger) is the standard way to describe a REST API in a YAML or JSON file. From one description you get interactive documentation, client libraries in many languages, request validation and mock servers.

```yaml
openapi: 3.1.0
info:
  title: Tea Shop API
  version: 1.0.0
paths:
  /products/{id}:
    get:
      summary: Get one product
      parameters:
        - name: id
          in: path
          required: true
          schema:
            type: integer
      responses:
        '200':
          description: The product
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/Product'
        '404':
          description: No product with this id
components:
  schemas:
    Product:
      type: object
      required: [id, name, price]
      properties:
        id:
          type: integer
          example: 42
        name:
          type: string
          example: Green Tea
        price:
          type: integer
          description: Price in MMK
          example: 1500
```

Two ways to work:

- **Code-first:** write the code; the framework generates the spec. FastAPI does this automatically — open `/docs` on any FastAPI app (next level).
- **Design-first:** write the spec, review it with the frontend/mobile team, then implement. Great when several teams depend on the API.

Good docs also include: how to authenticate, a quick-start example, error codes, rate limits, and a changelog.

## Versioning: changing an API without breaking clients

Once mobile apps are installed on thousands of phones, you can't force everyone to update. Changes must not break existing clients.

### Safe (non-breaking) changes

- Adding a **new endpoint**
- Adding an **optional** request field
- Adding a **new field** to responses (clients should ignore fields they don't know)

### Breaking changes

- Removing or renaming a field or endpoint
- Changing a field's type (`"price": 1500` → `"price": "1500"`)
- Making an optional field required
- Changing the meaning of a status code or error code

### Strategies

| Style | Example | Notes |
|---|---|---|
| URL path | `/v1/products`, `/v2/products` | Most common; obvious and easy to route |
| Header | `Accept: application/vnd.shop.v2+json` | Clean URLs, less visible |
| Date-based | `Stripe-Version: 2025-06-01` | Each client pinned to the version it was built against |

Whatever you choose:

1. Avoid breaking changes as long as possible — add instead of change.
2. When you must break, release `/v2` and keep `/v1` running for a while.
3. Announce **deprecation**: docs, emails, and headers such as `Deprecation: true` and `Sunset: Sat, 01 Nov 2025 00:00:00 GMT`.
4. Watch the logs — only turn `v1` off when traffic has (nearly) stopped.

## Exercises

1. Write a Pydantic model `SignupRequest` with: `email` (must contain `@`), `password` (8–128 characters), `display_name` (optional, max 50), and no other fields allowed.
2. Which of these changes are breaking? (a) add `discount_price` to product responses (b) rename `price` to `price_mmk` (c) add an optional `?currency=` query parameter (d) start returning `404` instead of `200 []` for an empty search.
3. Add a `POST /products` operation to the OpenAPI example, with a request body using a `NewProduct` schema and a `201` response.

## Solutions

::: details Solution 1
```python
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

class SignupRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: str
    password: str = Field(min_length=8, max_length=128)
    display_name: str | None = Field(default=None, max_length=50)

    @field_validator("email")
    @classmethod
    def email_has_at(cls, v: str) -> str:
        if "@" not in v:
            raise ValueError("must be a valid email address")
        return v.lower()

ok = SignupRequest(email="Su@Example.com", password="correct horse")
assert ok.email == "su@example.com"
try:
    SignupRequest(email="nope", password="short", admin=True)
except ValidationError as e:
    assert len(e.errors()) == 3
```
(For production, Pydantic's `EmailStr` type — `pip install "pydantic[email]"` — validates emails properly.)
:::

::: details Solution 2
(a) not breaking — a new response field. (b) **breaking** — clients reading `price` get nothing. (c) not breaking — optional. (d) **breaking** — clients expecting `200` and an empty list will now treat it as an error.
:::

::: details Solution 3
```yaml
paths:
  /products:
    post:
      summary: Create a product
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/NewProduct'
      responses:
        '201':
          description: Created
          headers:
            Location:
              schema:
                type: string
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/Product'
        '422':
          description: Validation error
components:
  schemas:
    NewProduct:
      type: object
      required: [name, price]
      additionalProperties: false
      properties:
        name:
          type: string
          maxLength: 100
        price:
          type: integer
          minimum: 0
```
:::
