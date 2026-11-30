# Endpoint ဒီဇိုင်းဆွဲခြင်း

API ဆိုတာ developer တွေအတွက် user interface တစ်ခုပါ။ ဒီဇိုင်းကောင်းတယ်ဆိုတာ သူတို့က ဘယ်လို အလုပ်လုပ်လဲ **ခန့်မှန်း** နိုင်ပြီး docs ကို လိုတာ ရှားတာပါ။

## Resource တွေကို နာမည်ပေးခြင်း

- Collection တွေအတွက် **အများကိန်း နာမ်**: `/products`, `/orders`, `/users`
- Item တစ်ခုချင်းအတွက် **ID**: `/products/42`
- **စာလုံးအသေး၊ hyphen** နဲ့ ဆက်ထားတဲ့ စကားလုံး: `/order-items`၊ `/orderItems` ဒါမှမဟုတ် `/Order_Items` မဟုတ်
- **ကြိယာ မပါ**၊ file extension မပါ: `/products`၊ `/getProducts.json` မဟုတ်

## Nesting: ဆက်ဆံရေးတွေကို ပြခြင်း

```
GET /users/7/orders              orders of user 7
GET /orders/1001/items           items of order 1001
```

Nesting ကို **တစ်ဆင့်တည်း** ထားပါ။ `/users/7/orders/1001/items/3` အစား order item ကို `/order-items/3` ဒါမှမဟုတ် `/orders/1001/items/3` နဲ့ ရောက်နိုင်ပါတယ်။ နက်တဲ့ URL တွေက ဖတ်ရခက်ပြီး client တွေကို parent ID တိုင်း သိထားဖို့ အတင်းအကျပ် လုပ်ပါတယ်။

## CRUD မဟုတ်တဲ့ action များ

တချို့ လုပ်ဆောင်ချက်တွေက ဆောက်/ဖတ်/ပြင်/ဖျက် နဲ့ သေသေသပ်သပ် မကိုက်ပါဘူး: order ဖျက်သိမ်းခြင်း၊ ငွေတောင်းခံလွှာ ပို့ခြင်း၊ password ပြန်သတ်မှတ်ခြင်း။ အသုံးများတဲ့ ချဉ်းကပ်ပုံ နှစ်ခု:

```
POST /orders/1001/cancel            a "sub-resource" action — simple and clear
PATCH /orders/1001  {"status": "cancelled"}   treat it as a state change
```

လုပ်ဆောင်ချက်မှာ field တစ်ခု ပြောင်းတာထက် ပိုတဲ့ side effect ဒါမှမဟုတ် စည်းမျဉ်းတွေ (ငွေပြန်အမ်း၊ email၊ stock) ရှိရင် action ပုံစံကို သုံးပါ။

## Filter၊ sort နဲ့ search

Collection ပေါ်မှာ **query parameter** တွေကို သုံးပါ:

```
GET /products?category=drinks&in_stock=true
GET /products?min_price=1000&max_price=5000
GET /products?sort=price            ascending
GET /products?sort=-price           descending (the "-" prefix)
GET /products?sort=-rating,price    by rating desc, then price
GET /products?q=tea                 full-text search
GET /products?fields=id,name,price  only some fields (smaller responses)
```

::: warning Sort နဲ့ filter field တွေကို whitelist လုပ်ပါ
`sort` value ကို SQL (`ORDER BY {sort}`) ထဲ တိုက်ရိုက် ဘယ်တော့မှ မထည့်ပါနဲ့ — အဲဒါ SQL injection ပါ။ ခွင့်ပြုထားတဲ့ field list နဲ့ အရင်စစ်ပါ ([Python ကနေ SQL သုံးခြင်း](/my/sql/advanced/01-sql-from-python) သင်ခန်းစာကို ကြည့်ပါ)။
:::

## Pagination

အကန့်အသတ်မရှိတဲ့ list ကို ဘယ်တော့မှ ပြန်မပေးပါနဲ့ — တစ်နေ့ table မှာ row တစ်သန်း ရှိလာပါလိမ့်မယ်။ အသုံးများတဲ့ ပုံစံ နှစ်ခု:

### Offset pagination

```
GET /products?limit=20&offset=40        items 41–60
```

```json
{ "data": [...], "total": 1834, "limit": 20, "offset": 40 }
```

✅ ရိုးရှင်း၊ client တွေက ဘယ်စာမျက်နှာကိုမဆို ခုန်သွားနိုင်တယ်။
❌ Offset ကြီးရင် နှေးတယ် (database က ကျော်သွားတဲ့ row တွေကို လျှောက်ဖတ်နေတုန်းပဲ)၊ စာမျက်နှာလှန်နေတုန်း row တွေ ထည့်ရင် item တွေ ရွေ့သွားတယ်။

### Cursor (keyset) pagination

```
GET /products?limit=20
GET /products?limit=20&cursor=eyJpZCI6NjB9
```

```json
{ "data": [...], "next_cursor": "eyJpZCI6ODB9" }
```

Cursor က "နောက်ဆုံး စာမျက်နှာ ဘယ်မှာ ဆုံးခဲ့လဲ" (ဥပမာ နောက်ဆုံး id) ကို encode လုပ်ပါတယ်။ Server က `WHERE id > 80 ORDER BY id LIMIT 20` ကို run ပါတယ် — ဘယ်လောက် နက်နက် မြန်ပြီး row အသစ်တွေ ရောက်လာတဲ့အခါ တည်ငြိမ်ပါတယ်။ Twitter၊ Stripe နဲ့ API ကြီး အများစုက သုံးပါတယ်။

```python
import base64
import json

def encode_cursor(last_id: int) -> str:
    return base64.urlsafe_b64encode(json.dumps({"id": last_id}).encode()).decode()

def decode_cursor(cursor: str) -> int:
    return json.loads(base64.urlsafe_b64decode(cursor.encode()))["id"]

ITEMS = [{"id": i, "name": f"item {i}"} for i in range(1, 51)]

def list_items(limit=20, cursor=None):
    after = decode_cursor(cursor) if cursor else 0
    page = [it for it in ITEMS if it["id"] > after][:limit]
    next_cursor = encode_cursor(page[-1]["id"]) if len(page) == limit else None
    return {"data": page, "next_cursor": next_cursor}

page1 = list_items()
page2 = list_items(cursor=page1["next_cursor"])
page3 = list_items(cursor=page2["next_cursor"])
assert [p["id"] for p in page2["data"]][:2] == [21, 22]
assert len(page3["data"]) == 10 and page3["next_cursor"] is None
print(page1["next_cursor"])    # eyJpZCI6IDIwfQ==
```

Cursor က client တွေအတွက် **opaque** (အထဲကို မမြင်ရ) ပါ — သူတို့က ပြန်ပို့ရုံပါပဲ — ဒါကြောင့် အထဲမှာ ဘာထည့်လဲ နောက်ပိုင်း ပြောင်းလို့ ရပါတယ်။

## PUT နဲ့ PATCH

```
PUT   /users/7   {"name": "Su Su", "email": "su@ex.com", "city": "Mandalay"}
      → replaces the WHOLE user; a missing field means "set it to empty/default"

PATCH /users/7   {"city": "Yangon"}
      → changes ONLY the fields you send
```

API အများစုက `PUT` ထက် `PATCH` ကို အများကြီး ပိုလိုပါတယ်။ PATCH မှာ **"field ကို မပို့ဘူး"** (မထိနဲ့) နဲ့ **`null`** (ရှင်းပစ်) ကို ခွဲခြားပါ။

## Bulk operation များ

Request ၅၀၀ နဲ့ item ၅၀၀ ဆောက်တာ နှေးပါတယ်။ Client တွေ လိုအပ်ရင် batch endpoint တစ်ခု ပေးပါ:

```
POST /products/batch
{"items": [{...}, {...}]}
→ 207 Multi-Status or 200 with a per-item result list
```

## တသမတ်တည်း ဖြစ်မှု စစ်ဆေးစာရင်း

- Field အားလုံးအတွက် နာမည်ပေးပုံ တူတူ (နေရာတိုင်း `created_at` — တစ်နေရာမှာ `createdAt`၊ နောက်တစ်နေရာမှာ `creation_date` မဟုတ်)
- Collection တိုင်းမှာ pagination၊ sort နဲ့ error format တူတူ
- ISO 8601 UTC နဲ့ timestamp များ
- Resource တိုင်းမှာ `id` နဲ့ standard field အစုတူ (`created_at`, `updated_at`)

## လေ့ကျင့်ခန်းများ

1. **Food delivery** API အတွက် endpoint တွေ ဒီဇိုင်းဆွဲပါ: စားသောက်ဆိုင်များ၊ သူတို့ menu များ၊ customer order များ၊ order ကို ပို့ပြီးလို့ မှတ်တဲ့ action တစ်ခု။
2. Offset pagination သုံးပြီး "drinks" ရဲ့ စာမျက်နှာ ၃ ကို အသစ်ဆုံး အရင်၊ တစ်မျက်နှာကို ၂၅ ခုနဲ့ ယူဖို့ query string ရေးပါ။
3. User က စာမျက်နှာလှန်နေတုန်း item အသစ်တစ်ခုကို ထိပ်ဆုံးမှာ ထည့်ရင် offset pagination က ဘာကြောင့် ထပ်နေတဲ့ item ပြလဲ? Cursor တွေက ဒါကို ဘယ်လို ရှောင်လဲ?
4. Cursor နဲ့ တွဲပြီး အလုပ်လုပ်တဲ့ optional `name_contains` filter ကို ထောက်ပံ့အောင် `list_items` ကို ချဲ့ပါ။

## အဖြေများ

::: details အဖြေ ၁
```
GET    /restaurants?city=yangon&q=noodle
GET    /restaurants/{id}
GET    /restaurants/{id}/menu-items
POST   /orders                         {"restaurant_id": ..., "items": [...]}
GET    /orders/{id}
GET    /users/{id}/orders
POST   /orders/{id}/deliver            (action: sets status, notifies the customer)
```
:::

::: details အဖြေ ၂
```
GET /products?category=drinks&sort=-created_at&limit=25&offset=50
```
တစ်မျက်နှာ ၂၅ ခုနဲ့ စာမျက်နှာ ၃ က ပထမ item ၅၀ ကို ကျော်ပါတယ်။
:::

::: details အဖြေ ၃
စာမျက်နှာ ၁ က item ၁–၂၀ (အသစ်ဆုံး အရင်) ကို ပြခဲ့ပါတယ်။ Item အသစ်တစ်ခုကို ထိပ်ဆုံးမှာ ထည့်လိုက်တော့ item တိုင်း တစ်နေရာ အောက်ကို ရွေ့သွားပါတယ်: item 20 အဟောင်းက အခု နေရာ 21 မှာ ရှိနေပြီး `offset=20` က စာမျက်နှာ ၂ မှာ ထပ်ပြန်ပေးပါတယ်။ Cursor ကတော့ "id X ရှိတဲ့ item ထက် **ပိုဟောင်းတဲ့** item များ" လို့ ပြောတာမို့ နေရာပေါ် မမှီခိုဘဲ ထည့်တာတွေက ဘာကိုမှ မရွေ့စေပါဘူး။
:::

::: details အဖြေ ၄
```python
def list_items_filtered(limit=20, cursor=None, name_contains=None):
    after = decode_cursor(cursor) if cursor else 0
    matching = (it for it in ITEMS
                if it["id"] > after and (name_contains is None or name_contains in it["name"]))
    page = []
    for it in matching:
        page.append(it)
        if len(page) == limit:
            break
    next_cursor = encode_cursor(page[-1]["id"]) if len(page) == limit else None
    return {"data": page, "next_cursor": next_cursor}

p1 = list_items_filtered(limit=3, name_contains="item 1")
assert [x["id"] for x in p1["data"]] == [1, 10, 11]
p2 = list_items_filtered(limit=3, cursor=p1["next_cursor"], name_contains="item 1")
assert [x["id"] for x in p2["data"]] == [12, 13, 14]
```
:::
