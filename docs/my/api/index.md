# HTTP & REST API Design

ကိုယ်သုံးနေတဲ့ app တိုင်းနီးပါး — mobile app၊ website၊ smart TV — က **server** တစ်ခုနဲ့ **HTTP** ပေါ်ကနေ **API** (Application Programming Interface) တစ်ခုကို ဖြတ်ပြီး ဆက်သွယ်ပါတယ်။ Backend developer တွေက ဒီ API တွေကို တည်ဆောက်ပြီး frontend နဲ့ mobile developer တွေက သုံးပါတယ်။

ဒီ course မှာ သင်ရမှာတွေ:

- Web နဲ့ HTTP က တကယ် ဘယ်လို အလုပ်လုပ်လဲ: request၊ response၊ header၊ status code
- တခြား developer တွေ သုံးရတာ နှစ်သက်မယ့် သန့်ရှင်းပြီး ကြိုခန့်မှန်းလို့ရတဲ့ **REST API** တွေ ဒီဇိုင်းဆွဲနည်း
- Authentication၊ validation၊ pagination၊ caching၊ rate limiting နဲ့ versioning
- **Python (FastAPI)** နဲ့ **Go** နဲ့ API တစ်ခုကို တည်ဆောက်၊ test လုပ်ပြီး document ရေးနည်း
- API တွေကို လုံခြုံအောင် ထားနည်း

## လိုအပ်ချက်

[Python](/my/python/) ဒါမှမဟုတ် [Go](/my/go/) ရဲ့ **အခြေခံ** အဆင့်ကို ပြီးအောင် လုပ်ပါ။ [SQL](/my/sql/) course က project အတွက် အထောက်အကူဖြစ်ပြီး [Go course ရဲ့ HTTP server သင်ခန်းစာ](/my/go/advanced/03-http-server) က ဒီ course နဲ့ တွဲဖတ်ဖို့ ကောင်းပါတယ်။

## Course အကြမ်းဖျင်း

### 🌱 အခြေခံ

1. [Web ဘယ်လို အလုပ်လုပ်လဲ](./beginner/01-how-the-web-works)
2. [HTTP Request နဲ့ Response များ](./beginner/02-http-requests-and-responses)
3. [REST နဲ့ JSON](./beginner/03-rest-and-json)
4. [Status Code နဲ့ Error များ](./beginner/04-status-codes-and-errors)

### 🌿 အလယ်အလတ်

1. [Endpoint ဒီဇိုင်းဆွဲခြင်း](./intermediate/01-designing-endpoints)
2. [Authentication နဲ့ Authorization](./intermediate/02-authentication)
3. [Validation၊ Documentation နဲ့ Versioning](./intermediate/03-validation-docs-versioning)
4. [Caching၊ Rate Limit နဲ့ Idempotency](./intermediate/04-caching-rate-limits-idempotency)

### 🌳 အဆင့်မြင့်

1. [FastAPI နဲ့ API တည်ဆောက်ခြင်း](./advanced/01-fastapi)
2. [API Security](./advanced/02-api-security)
3. [Webhook နဲ့ Real-time API များ](./advanced/03-webhooks-and-real-time)
4. [Project: URL Shortener API](./advanced/04-project-url-shortener)

👉 [ပထမဆုံး သင်ခန်းစာ စမယ်](./beginner/01-how-the-web-works)
