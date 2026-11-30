# FastAPI နဲ့ API တည်ဆောက်ခြင်း

**FastAPI** ဆိုတာ type hint တွေပေါ်မှာ တည်ဆောက်ထားတဲ့ ခေတ်မီ Python web framework ပါ။ Input နဲ့ output တွေကို Python type နဲ့ Pydantic model တွေနဲ့ ဖော်ပြလိုက်ရုံနဲ့ FastAPI က request တွေကို validate လုပ်၊ JSON ကို ပြောင်း၊ validation error တွေအတွက် status code ရွေးပြီး interactive **OpenAPI documentation** ကို အလိုအလျောက် ထုတ်ပေးပါတယ်။

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install "fastapi[standard]"      # FastAPI + Uvicorn server + test client
```

## Hello, API

<!-- check: file=hello.py -->
```python
# hello.py
from fastapi import FastAPI

app = FastAPI(title="Tea Shop API", version="1.0.0")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/greet/{name}")
def greet(name: str, excited: bool = False):
    message = f"Mingalaba, {name}"
    return {"message": message + ("!" if excited else ".")}
```

```bash
fastapi dev hello.py        # development server with auto-reload on http://127.0.0.1:8000
```

- Path ထဲက `{name}` က `name` parameter ဖြစ်လာပါတယ်။
- `excited: bool = False` က optional **query parameter** ဖြစ်လာပါတယ်: `/greet/Su?excited=true`။
- `dict` ကို ပြန်ပေးရင် status 200 နဲ့ JSON ထွက်ပါတယ်။

အခု **http://127.0.0.1:8000/docs** ကို ဖွင့်ကြည့်ပါ — ကိုယ့် code ကနေ ထုတ်ပေးထားတဲ့ endpoint တိုင်းကို စမ်းလို့ရတဲ့ interactive documentation ပါ။ `/openapi.json` က မူရင်း OpenAPI spec ပါ။

## CRUD API အပြည့်အစုံ

Validation၊ မှန်ကန်တဲ့ status code နဲ့ error တွေပါတဲ့ products API။ (တိုအောင် data ကို memory ထဲမှာ ထားပါတယ် — project သင်ခန်းစာက database ကို သုံးပါတယ်။)

<!-- check: file=shop.py -->
```python
# shop.py
from fastapi import FastAPI, HTTPException, Query, Response, status
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI(title="Tea Shop API", version="1.0.0")


class ProductIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1, max_length=100)
    price: int = Field(ge=0, description="Price in MMK")
    stock: int = Field(default=0, ge=0)


class ProductPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str | None = Field(default=None, min_length=1, max_length=100)
    price: int | None = Field(default=None, ge=0)
    stock: int | None = Field(default=None, ge=0)


class Product(ProductIn):
    id: int


class ProductPage(BaseModel):
    data: list[Product]
    total: int


PRODUCTS: dict[int, Product] = {}
_next_id = 1


def get_or_404(product_id: int) -> Product:
    product = PRODUCTS.get(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail=f"No product with id {product_id}")
    return product


@app.get("/products", response_model=ProductPage)
def list_products(
    q: str | None = None,
    max_price: int | None = Query(default=None, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    items = sorted(PRODUCTS.values(), key=lambda p: p.id)
    if q:
        items = [p for p in items if q.lower() in p.name.lower()]
    if max_price is not None:
        items = [p for p in items if p.price <= max_price]
    return {"data": items[offset : offset + limit], "total": len(items)}


@app.post("/products", response_model=Product, status_code=status.HTTP_201_CREATED)
def create_product(body: ProductIn, response: Response):
    global _next_id
    product = Product(id=_next_id, **body.model_dump())
    PRODUCTS[product.id] = product
    _next_id += 1
    response.headers["Location"] = f"/products/{product.id}"
    return product


@app.get("/products/{product_id}", response_model=Product)
def read_product(product_id: int):
    return get_or_404(product_id)


@app.patch("/products/{product_id}", response_model=Product)
def update_product(product_id: int, body: ProductPatch):
    product = get_or_404(product_id)
    changes = body.model_dump(exclude_unset=True)      # only the fields the client sent
    updated = product.model_copy(update=changes)
    PRODUCTS[product_id] = updated
    return updated


@app.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int):
    get_or_404(product_id)
    del PRODUCTS[product_id]
```

ဒီမှာ FastAPI က ကိုယ့်အစား လုပ်ပေးတာတွေ:

- `body: ProductIn` → JSON ကို parse လုပ်ပြီး validate လုပ်ပါတယ်၊ input မမှန်ရင် ပြဿနာတိုင်းရဲ့ အသေးစိတ်နဲ့ **422** ရပါတယ်။
- `product_id: int` → `/products/abc` ကို 422 နဲ့ အလိုအလျောက် ငြင်းပယ်ပါတယ်။
- `response_model=Product` → output ကို validate လုပ်ပြီး အဲဒီ field တွေကိုပဲ အတိအကျ filter လုပ်ပါတယ် (password hash လို အတွင်းပိုင်း field တွေကို ဘယ်တော့မှ မပေါက်ကြားစေဖို့ အဆင်ပြေပါတယ်)။
- `HTTPException(404, ...)` → status 404 နဲ့ `{"detail": "..."}`။

`model_dump(exclude_unset=True)` က မှန်ကန်တဲ့ **PATCH** ရဲ့ သော့ချက်ပါ: request ထဲမှာ ပါတဲ့ field တွေကိုပဲ ပါတာမို့ `{"price": 1800}` က ဈေးနှုန်းကို ပြောင်းပြီး ကျန်တာ အားလုံးကို မထိပါဘူး။

## API ကို test လုပ်ခြင်း

FastAPI ရဲ့ `TestClient` က app ကို တိုက်ရိုက် ခေါ်တာမို့ — server မလို၊ network မလို — test တွေ မြန်ပါတယ်:

<!-- check: file=test_shop.py -->
```python
# test_shop.py
import pytest
from fastapi.testclient import TestClient

import shop

client = TestClient(shop.app)


@pytest.fixture(autouse=True)
def empty_store():
    shop.PRODUCTS.clear()
    shop._next_id = 1


def test_create_and_read():
    r = client.post("/products", json={"name": "Green Tea", "price": 1500})
    assert r.status_code == 201
    assert r.headers["location"] == "/products/1"
    assert r.json() == {"id": 1, "name": "Green Tea", "price": 1500, "stock": 0}

    assert client.get("/products/1").json()["name"] == "Green Tea"


def test_validation_errors():
    r = client.post("/products", json={"name": "", "price": -5, "colour": "red"})
    assert r.status_code == 422
    fields = {e["loc"][-1] for e in r.json()["detail"]}
    assert fields == {"name", "price", "colour"}


def test_not_found():
    r = client.get("/products/999")
    assert r.status_code == 404
    assert "999" in r.json()["detail"]


def test_patch_changes_only_sent_fields():
    client.post("/products", json={"name": "Coffee", "price": 3000, "stock": 5})
    r = client.patch("/products/1", json={"price": 3200})
    assert r.json() == {"id": 1, "name": "Coffee", "price": 3200, "stock": 5}


def test_filter_and_paginate():
    for name, price in [("Green Tea", 1500), ("Black Tea", 1200), ("Coffee", 3000)]:
        client.post("/products", json={"name": name, "price": price})
    r = client.get("/products", params={"q": "tea", "limit": 1})
    body = r.json()
    assert body["total"] == 2 and len(body["data"]) == 1


def test_delete():
    client.post("/products", json={"name": "Juice", "price": 2000})
    assert client.delete("/products/1").status_code == 204
    assert client.get("/products/1").status_code == 404


def test_docs_are_generated():
    spec = client.get("/openapi.json").json()
    assert "/products/{product_id}" in spec["paths"]
```

```bash
pytest -v
```

## Dependency များ: ပြန်သုံးလို့ရတဲ့ request logic

**Dependency** (`Depends`) တွေက မျှသုံးတဲ့ logic — database session၊ လက်ရှိ user၊ pagination param — တွေကို endpoint တွေထဲ ထည့်ပေးပါတယ်။ ဒီမှာ API-key စစ်ဆေးမှု:

<!-- check: file=secured.py -->
```python
# secured.py
import secrets

from fastapi import Depends, FastAPI, Header, HTTPException

app = FastAPI()
API_KEYS = {"sk_test_123": "partner-a"}            # in real life: hashed keys in a database


def current_client(authorization: str = Header(default="")) -> str:
    scheme, _, key = authorization.partition(" ")
    for valid_key, client_name in API_KEYS.items():
        if scheme == "Bearer" and secrets.compare_digest(key, valid_key):
            return client_name
    raise HTTPException(status_code=401, detail="Invalid or missing API key",
                        headers={"WWW-Authenticate": "Bearer"})


@app.get("/reports/sales")
def sales_report(client: str = Depends(current_client)):
    return {"client": client, "total_sales": 249200}
```

<!-- check: file=test_secured.py -->
```python
# test_secured.py
from fastapi.testclient import TestClient
from secured import app

client = TestClient(app)

def test_requires_key():
    assert client.get("/reports/sales").status_code == 401
    assert client.get("/reports/sales", headers={"Authorization": "Bearer wrong"}).status_code == 401

def test_valid_key():
    r = client.get("/reports/sales", headers={"Authorization": "Bearer sk_test_123"})
    assert r.status_code == 200 and r.json()["client"] == "partner-a"
```

## Async endpoint များ

Endpoint တစ်ခုက async library (`httpx.AsyncClient`, async database driver) တွေနဲ့ I/O ကို **await** လုပ်တဲ့အခါ `async def` ကို သုံးပါ။ ရိုးရိုး `def` endpoint တွေက thread pool ထဲမှာ run တာမို့ ပုံမှန် blocking code အတွက် အဆင်ပြေပါတယ် — `async def` ထဲမှာ blocking function တွေ (`time.sleep` ဒါမှမဟုတ် `requests.get` လို) ကို မခေါ်ရုံပါပဲ။

<!-- check: skip -->
```python
@app.get("/weather/{city}")
async def weather(city: str):
    async with httpx.AsyncClient(timeout=5) as http:
        r = await http.get("https://api.weather.example/v1/current", params={"city": city})
    return r.json()
```

## Production မှာ run ခြင်း

```bash
fastapi run shop.py --port 8000 --workers 4      # no auto-reload, several worker processes
```

HTTPS ကို ကိုင်တွယ်တဲ့ reverse proxy နောက်မှာ ထားပါ — [Docker & Deployment](/my/docker/) course က ဘယ်လိုလုပ်လဲ ပြထားပါတယ်။

::: info Go နဲ့ API တူတူ
Go course ရဲ့ [Todo REST API project](/my/go/advanced/04-project-rest-api) က standard library တစ်ခုတည်းနဲ့ ညီမျှတဲ့ API ကို တည်ဆောက်ပါတယ် — နှစ်ခုကို နှိုင်းယှဉ်ကြည့်ပါ: Go က ပိုရှင်းလင်းတဲ့ ထိန်းချုပ်မှု ပေးပြီး FastAPI က validation နဲ့ docs တွေကို အလကား ပေးပါတယ်။
:::

## လေ့ကျင့်ခန်းများ

1. အသက်သာဆုံး product ကို ပြန်ပေးတဲ့ (မရှိရင် 404) `GET /products/cheapest` ကို ထည့်ပါ။ သတိထားပါ: `/products/{product_id}` နဲ့ နှိုင်းယှဉ်ရင် ဘယ်နေရာမှာ သတ်မှတ်ရမလဲ?
2. `price`, `-price`, `name` ဒါမှမဟုတ် `-name` ကိုပဲ လက်ခံတဲ့ `sort` query parameter ကို `Enum` သုံးပြီး ထည့်ပါ၊ ဒါမှ မမှန်တဲ့ value တွေ 422 အလိုအလျောက် ရမှာပါ။
3. `-price` sort လုပ်တာနဲ့ `sort=stock` ကို ငြင်းပယ်တာကို စစ်တဲ့ လေ့ကျင့်ခန်း ၂ အတွက် test ရေးပါ။

## အဖြေများ

::: details အဖြေ ၁–၃
<!-- check: file=shop_ext.py -->
```python
# shop_ext.py — extends the products API
from enum import Enum

from fastapi import HTTPException

import shop
from shop import Product, app


class SortField(str, Enum):
    price = "price"
    price_desc = "-price"
    name = "name"
    name_desc = "-name"


# Exercise 1: FastAPI matches routes in the order they were added, so this route must be
# registered BEFORE /products/{product_id} — otherwise "cheapest" is treated as an id
# (and rejected with 422 because it isn't an int). We insert it at the front.
@app.get("/products/cheapest", response_model=Product)
def cheapest():
    if not shop.PRODUCTS:
        raise HTTPException(status_code=404, detail="No products")
    return min(shop.PRODUCTS.values(), key=lambda p: p.price)

app.router.routes.insert(0, app.router.routes.pop())   # move the route we just added to the front


# Exercise 2
@app.get("/products-sorted", response_model=list[Product])
def products_sorted(sort: SortField = SortField.name):
    key = sort.value.lstrip("-")
    return sorted(shop.PRODUCTS.values(), key=lambda p: getattr(p, key),
                  reverse=sort.value.startswith("-"))
```

<!-- check: file=test_shop_ext.py -->
```python
# test_shop_ext.py
import pytest
from fastapi.testclient import TestClient

import shop
import shop_ext  # noqa: F401  (registers the extra routes)

client = TestClient(shop.app)


@pytest.fixture(autouse=True)
def products():
    shop.PRODUCTS.clear()
    shop._next_id = 1
    for name, price in [("Green Tea", 1500), ("Coffee", 3000), ("Chips", 1200)]:
        client.post("/products", json={"name": name, "price": price})


def test_cheapest():
    assert client.get("/products/cheapest").json()["name"] == "Chips"


def test_cheapest_empty():
    shop.PRODUCTS.clear()
    assert client.get("/products/cheapest").status_code == 404


def test_sort_by_price_desc():
    names = [p["name"] for p in client.get("/products-sorted", params={"sort": "-price"}).json()]
    assert names == ["Coffee", "Green Tea", "Chips"]


def test_invalid_sort_rejected():
    assert client.get("/products-sorted", params={"sort": "stock"}).status_code == 422
```

File တစ်ခုတည်းထဲမှာဆိုရင် `/products/cheapest` function ကို `/products/{product_id}` ရဲ့ **အပေါ်** မှာ ရေးလိုက်ရုံပါပဲ — route အစဉ်က လှည့်ကွက် တစ်ခုလုံးပါ။
:::
