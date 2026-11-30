# Validation၊ Documentation နဲ့ Versioning

## ဝင်လာသမျှကို validate လုပ်ပါ

**Input ကို ဘယ်တော့မှ မယုံပါနဲ့။** Client ဆီက value တိုင်း — body၊ query string၊ header၊ path — က ပျောက်နေတာ၊ type မှားတာ၊ ရှည်လွန်းတာ ဒါမှမဟုတ် အန္တရာယ်ရှိတာ ဖြစ်နိုင်ပါတယ်။ Business logic ဒါမှမဟုတ် database ကို မရောက်ခင် API ရဲ့ အစွန်းမှာ validate လုပ်ပါ။

စစ်ရမှာ:

- **ရှိမရှိ** — လိုအပ်တဲ့ field တွေ ရှိတယ်
- **Type** — `quantity` က `"2"` ဒါမှမဟုတ် `2.5` မဟုတ်ဘဲ integer ဖြစ်တယ်
- **အပိုင်းအခြား / အရှည်** — `1 ≤ quantity ≤ 99`၊ `name` ≤ character ၁၀၀
- **Format** — email၊ URL၊ ရက်စွဲ၊ enum value (`status ∈ {pending, paid}`)
- **မသိတဲ့ field များ** — `quanity` လို စာလုံးပေါင်းမှားတာတွေက ဘာမှမပြောဘဲ ဘာမှ မလုပ်သွားအောင် ငြင်းပယ်ပါ (ဒါမှမဟုတ် လျစ်လျူရှုပါ)

### Pydantic နဲ့ declarative validation

`if` စစ်ဆေးမှုတွေကို လက်နဲ့ ရေးတာ ထပ်ခါထပ်ခါ ဖြစ်လာပါတယ်။ **Pydantic** (FastAPI က သုံး) က type hint တွေနဲ့ ပုံသဏ္ဌာန်နဲ့ စည်းမျဉ်းတွေကို *ကြေညာ* ခွင့်ပေးပါတယ်:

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

Go မှာ ညီမျှတာများ: `go-playground/validator` package (`validate:"required,min=1,max=99"` struct tag များ) ဒါမှမဟုတ် လက်နဲ့ရေးထားတဲ့ ရိုးရှင်းတဲ့ `Validate() error` method များ။

::: tip Frontend က validate လုပ်ရင်တောင် server ပေါ်မှာ validate လုပ်ပါ
Frontend validation က user experience ကောင်းဖို့ပါ။ ဘယ်သူမဆို `curl` နဲ့ ကျော်လို့ ရပါတယ်။ ကိုယ့် data ကို ကာကွယ်တာက server ရဲ့ validation ပါ။
:::

## API ကို document ရေးခြင်း: OpenAPI

**OpenAPI** (အရင်က Swagger) ဆိုတာ REST API တစ်ခုကို YAML ဒါမှမဟုတ် JSON file တစ်ခုထဲမှာ ဖော်ပြတဲ့ standard နည်းလမ်းပါ။ ဖော်ပြချက် တစ်ခုတည်းကနေ interactive documentation၊ language အမျိုးမျိုးအတွက် client library၊ request validation နဲ့ mock server တွေ ရပါတယ်။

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

အလုပ်လုပ်နည်း နှစ်မျိုး:

- **Code-first:** code ကို ရေး၊ framework က spec ကို ထုတ်ပေးတယ်။ FastAPI က ဒါကို အလိုအလျောက် လုပ်ပါတယ် — ဘယ် FastAPI app မှာမဆို `/docs` ကို ဖွင့်ကြည့်ပါ (နောက်အဆင့်)။
- **Design-first:** spec ကို ရေး၊ frontend/mobile အဖွဲ့နဲ့ review လုပ်၊ ပြီးမှ implement လုပ်။ အဖွဲ့ အများကြီးက API ပေါ် မှီခိုတဲ့အခါ ကောင်းပါတယ်။

Docs ကောင်းတွေမှာ ဒါတွေလည်း ပါပါတယ်: ဘယ်လို authenticate လုပ်ရမလဲ၊ quick-start ဥပမာ၊ error code များ၊ rate limit များနဲ့ changelog။

## Versioning: client တွေကို မပျက်စေဘဲ API ကို ပြောင်းခြင်း

Mobile app တွေက ဖုန်းထောင်ပေါင်းများစွာပေါ်မှာ install လုပ်ပြီးတာနဲ့ လူတိုင်းကို update လုပ်ဖို့ အတင်းအကျပ် မလုပ်နိုင်တော့ပါဘူး။ ပြောင်းလဲမှုတွေက ရှိပြီးသား client တွေကို မပျက်စေရပါဘူး။

### ဘေးကင်းတဲ့ (non-breaking) ပြောင်းလဲမှုများ

- **Endpoint အသစ်** ထည့်ခြင်း
- **Optional** request field ထည့်ခြင်း
- Response တွေထဲ **field အသစ်** ထည့်ခြင်း (client တွေက မသိတဲ့ field တွေကို လျစ်လျူရှုသင့်ပါတယ်)

### Breaking ပြောင်းလဲမှုများ

- Field ဒါမှမဟုတ် endpoint ကို ဖယ်ခြင်း ဒါမှမဟုတ် နာမည်ပြောင်းခြင်း
- Field ရဲ့ type ကို ပြောင်းခြင်း (`"price": 1500` → `"price": "1500"`)
- Optional field ကို required ဖြစ်အောင် လုပ်ခြင်း
- Status code ဒါမှမဟုတ် error code ရဲ့ အဓိပ္ပာယ်ကို ပြောင်းခြင်း

### ဗျူဟာများ

| ပုံစံ | ဥပမာ | မှတ်ချက် |
|---|---|---|
| URL path | `/v1/products`, `/v2/products` | အအသုံးအများဆုံး၊ ထင်ရှားပြီး route လုပ်ရလွယ် |
| Header | `Accept: application/vnd.shop.v2+json` | URL သန့်ရှင်း၊ မြင်ရ နည်း |
| ရက်စွဲအခြေခံ | `Stripe-Version: 2025-06-01` | Client တစ်ခုချင်းကို သူတည်ဆောက်ခဲ့တဲ့ version မှာ ချိတ်ထား |

ဘာပဲရွေးရွေး:

1. Breaking ပြောင်းလဲမှုတွေကို တတ်နိုင်သမျှ ရှောင်ပါ — ပြောင်းမယ့်အစား ထည့်ပါ။
2. မဖြစ်မနေ ချိုးဖျက်ရရင် `/v2` ကို ထုတ်ပြီး `/v1` ကို အချိန်တစ်ခု ဆက် run ထားပါ။
3. **Deprecation** ကို ကြေညာပါ: docs၊ email နဲ့ `Deprecation: true` နဲ့ `Sunset: Sat, 01 Nov 2025 00:00:00 GMT` လို header များ။
4. Log တွေကို စောင့်ကြည့်ပါ — traffic (နီးပါး) ရပ်သွားမှသာ `v1` ကို ပိတ်ပါ။

## လေ့ကျင့်ခန်းများ

1. ဒါတွေပါတဲ့ Pydantic model `SignupRequest` ရေးပါ: `email` (`@` ပါရမယ်)၊ `password` (character ၈–၁၂၈)၊ `display_name` (optional၊ အများဆုံး ၅၀)၊ တခြား field ခွင့်မပြု။
2. ဒီပြောင်းလဲမှုတွေထဲက ဘယ်ဟာတွေက breaking လဲ? (a) product response တွေမှာ `discount_price` ထည့် (b) `price` ကို `price_mmk` လို့ နာမည်ပြောင်း (c) optional `?currency=` query parameter ထည့် (d) ဗလာ search အတွက် `200 []` အစား `404` စပြန်ပေး။
3. OpenAPI ဥပမာထဲကို `NewProduct` schema သုံးတဲ့ request body နဲ့ `201` response ပါတဲ့ `POST /products` operation ထည့်ပါ။

## အဖြေများ

::: details အဖြေ ၁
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
(Production အတွက် Pydantic ရဲ့ `EmailStr` type — `pip install "pydantic[email]"` — က email တွေကို မှန်မှန်ကန်ကန် validate လုပ်ပါတယ်။)
:::

::: details အဖြေ ၂
(a) breaking မဟုတ် — response field အသစ်။ (b) **breaking** — `price` ကို ဖတ်တဲ့ client တွေ ဘာမှ မရတော့ဘူး။ (c) breaking မဟုတ် — optional။ (d) **breaking** — `200` နဲ့ list ဗလာကို မျှော်လင့်တဲ့ client တွေက error အဖြစ် သဘောထားသွားပါလိမ့်မယ်။
:::

::: details အဖြေ ၃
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
