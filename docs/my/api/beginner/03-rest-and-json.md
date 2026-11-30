# REST နဲ့ JSON

**REST** (REpresentational State Transfer) ဆိုတာ web API တွေကို **resource** တွေ — စနစ်ရဲ့ "နာမ်" တွေ — နဲ့ standard HTTP method တွေ — "ကြိယာ" တွေ — ပတ်လည်မှာ ဒီဇိုင်းဆွဲတဲ့ ပုံစံပါ။

## Resource နဲ့ URL များ

**Resource** ဆိုတာ နာမည်ပေးလို့ရတဲ့ ဘယ်အရာမဆိုပါ: product၊ order၊ user၊ comment။ တစ်ခုချင်းမှာ URL ရှိပါတယ်။ **Collection** တွေက resource အများကြီးကို ကိုင်ထားပါတယ်:

| URL | အဓိပ္ပာယ် |
|---|---|
| `/products` | product အားလုံးရဲ့ collection |
| `/products/42` | product နံပါတ် 42 |
| `/users/7/orders` | user 7 ရဲ့ order များ |

## HTTP method တွေနဲ့ CRUD

URL တစ်ခုတည်းက method ပေါ်မူတည်ပြီး မတူတာတွေ လုပ်ပါတယ်:

| လုပ်ဆောင်ချက် | Method + URL | အောင်မြင်တဲ့ response |
|---|---|---|
| Product တွေကို **စာရင်းပြ** | `GET /products` | `200 OK` + array |
| တစ်ခုကို **ဖတ်** | `GET /products/42` | `200 OK` + object |
| **ဆောက်** | `POST /products` | `201 Created` + object အသစ် + `Location` header |
| **အစားထိုး** | `PUT /products/42` | `200 OK` + object |
| **တစ်စိတ်တစ်ပိုင်း ပြင်** | `PATCH /products/42` | `200 OK` + object |
| **ဖျက်** | `DELETE /products/42` | `204 No Content` |

❌ URL တွေထဲမှာ ကြိယာ မထည့်ပါနဲ့: `POST /createProduct`, `GET /getProducts`, `POST /products/42/delete`။
✅ Method ကို ကြိယာ ဖြစ်ပါစေ: `POST /products`, `GET /products`, `DELETE /products/42`။

## JSON

**JSON** (JavaScript Object Notation) က API တွေအတွက် standard data format ပါ:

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

| JSON type | ဥပမာ | Python | Go |
|---|---|---|---|
| object | `{"a": 1}` | `dict` | `struct` / `map[string]any` |
| array | `[1, 2]` | `list` | slice |
| string | `"tea"` | `str` | `string` |
| number | `1500`, `3.5` | `int` / `float` | `int`, `float64` |
| boolean | `true` | `bool` | `bool` |
| null | `null` | `None` | `nil` / zero value |

စည်းမျဉ်းများ: key တွေက **double-quote** string ဖြစ်ရမယ်၊ နောက်ဆုံးမှာ comma မပါရ၊ comment မပါရ။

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

## JSON API တွေအတွက် ဓလေ့များ

ဓလေ့တွေ ရွေးပြီး **နေရာတိုင်း** မှာ ကျင့်သုံးပါ — ဘယ်ဟာ ရွေးလဲထက် တသမတ်တည်း ဖြစ်တာက ပိုအရေးကြီးပါတယ်:

- **Field နာမည်:** `snake_case` (`created_at`) ဒါမှမဟုတ် `camelCase` (`createdAt`)။ ဘယ်တော့မှ မရောပါနဲ့။
- **ရက်စွဲနဲ့ အချိန်:** UTC နဲ့ ISO 8601 string: `"2025-06-01T03:30:00Z"`။
- **ငွေ:** အသေးဆုံးယူနစ်နဲ့ integer (`1500` ကျပ်၊ `1999` cent) ဒါမှမဟုတ် decimal string (`"19.99"`) — ဒဿမ အများကြီးကို အတိအကျ မကိုယ်စားပြုနိုင်တဲ့ float ကို ဘယ်တော့မှ မသုံးပါနဲ့။
- **ID:** string တွေက အနာဂတ်အတွက် ပိုသင့်တော်ပါတယ် (နောက်ပိုင်း UUID ကို ပြောင်းလို့ရ)၊ ရိုးရှင်းတဲ့ API တွေအတွက် ကိန်းတွေလည်း ရပါတယ်။
- **List:** client တွေကို မပျက်စေဘဲ နောက်ပိုင်း metadata ထည့်လို့ရအောင် object တစ်ခုနဲ့ အုပ်ပါ:

```json
{
  "data": [ { "id": 1, "name": "Tea" }, { "id": 2, "name": "Coffee" } ],
  "next_cursor": "eyJpZCI6Mn0"
}
```

## REST မူများ (အကျဉ်း)

မူရင်း REST အဓိပ္ပာယ်ဖွင့်ဆိုချက် (Roy Fielding, 2000) မှာ ဒီလို ကန့်သတ်ချက်တွေ ပါပါတယ်:

1. **Client–server** — UI နဲ့ data သိမ်းဆည်းမှုကို ခွဲထားတယ်။
2. **Stateless** — request တစ်ခုချင်းက နားလည်ဖို့ လိုသမျှ အားလုံးကို သယ်ဆောင်တယ်။
3. **Cacheable** — response တွေက cache လုပ်လို့ရမရ ပြောတယ်။
4. **Uniform interface** — resource တွေကို URL နဲ့ ခွဲခြားပြီး ကိုယ်စားပြုမှု (JSON) နဲ့ standard method တွေကနေ ကိုင်တွယ်တယ်။

လက်တွေ့မှာ "REST API" ဆိုတာ များသောအားဖြင့် *"resource တွေပတ်လည်မှာ စီစဉ်ထားပြီး method နဲ့ status code တွေကို မှန်မှန်ကန်ကန် သုံးတဲ့ HTTP ပေါ်က JSON"* လို့ ဆိုလိုပါတယ်။ ဒီ course က ဒါကို သင်ပါတယ်။

::: info တခြား API ပုံစံများ
**GraphQL** က client ကို query တစ်ခုတည်းနဲ့ လိုတဲ့ field တွေကို အတိအကျ တောင်းခွင့်ပေးပါတယ် — ရှုပ်ထွေးတဲ့ frontend တွေအတွက် လူကြိုက်များပါတယ်။ **gRPC** က HTTP/2 ပေါ်မှာ binary Protocol Buffers ကို သုံးပါတယ် — မြန်ပြီး internal service တွေကြားမှာ အသုံးများပါတယ်။ REST ကတော့ public API တွေအတွက် အအသုံးအများဆုံး ပုံစံဖြစ်ပြီး စဖို့ အလွယ်ဆုံးပါ။
:::

## ဥပမာ အပြည့်အစုံ: "tasks" resource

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

ဒီ API ကို Go course ရဲ့ [Todo REST API project](/my/go/advanced/04-project-rest-api) မှာ အတိအကျ တည်ဆောက်ခဲ့ပြီးပါပြီ။

## လေ့ကျင့်ခန်းများ

1. **စာကြည့်တိုက်** အတွက် URL နဲ့ method တွေကို ဒီဇိုင်းဆွဲပါ: စာအုပ်တွေ စာရင်းပြ၊ စာအုပ် ထည့်၊ စာအုပ်တစ်အုပ် ကြည့်၊ ခေါင်းစဉ် ပြင်၊ ဖယ်ရှား၊ ပြီးတော့ စာအုပ်တစ်အုပ်ရဲ့ ငှားရမ်းမှုတွေ စာရင်းပြ။
2. ဒီ endpoint တွေကို ပြင်ပါ: `GET /getAllUsers`, `POST /users/7/update`, `GET /deleteComment?id=5`။
3. id၊ ခေါင်းစဉ်၊ author (id နဲ့ name ပါတဲ့ object)၊ tag များ၊ ထုတ်ဝေချိန်နဲ့ မရှိတဲ့ optional cover image ပါတဲ့ blog post အတွက် JSON ရေးပါ။
4. ဒီ Python dict ကို မြန်မာစာ ဖတ်လို့ရနေအောင် ထိန်းပြီး JSON ပြောင်းကာ ပြန်ပြောင်းပါ: `{"city": "ရန်ကုန်", "population": 5600000}`။

## အဖြေများ

::: details အဖြေ ၁
```
GET    /books
POST   /books
GET    /books/{id}
PATCH  /books/{id}          body: {"title": "New title"}
DELETE /books/{id}
GET    /books/{id}/loans
```
:::

::: details အဖြေ ၂
- `GET /getAllUsers` → `GET /users`
- `POST /users/7/update` → `PATCH /users/7` (ဒါမှမဟုတ် အားလုံး အစားထိုးဖို့ `PUT`)
- `GET /deleteComment?id=5` → `DELETE /comments/5` — GET နဲ့ data ကို ဘယ်တော့မှ မပြောင်းပါနဲ့!
:::

::: details အဖြေ ၃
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

::: details အဖြေ ၄
```python
import json

city = {"city": "ရန်ကုန်", "population": 5600000}
text = json.dumps(city, ensure_ascii=False)
print(text)                     # {"city": "ရန်ကုန်", "population": 5600000}
assert json.loads(text) == city

print(json.dumps(city))         # without ensure_ascii=False: {"city": "ရန...", ...}
```
:::
