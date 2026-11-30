# NestJS

**NestJS** က **Node.js** နဲ့ **TypeScript** သုံးပြီး backend API တွေ တည်ဆောက်ဖို့ framework တစ်ခုပါ။ Code ကို ရှင်းလင်းတဲ့ ဖွဲ့စည်းပုံ ပေးပါတယ် — module၊ controller၊ service၊ dependency injection၊ validation၊ guard၊ testing စတာတွေ အားလုံး built-in ပါပြီးသားပါ။ API ကြီးလာတာနဲ့အမျှ ပြင်ရလွယ်နေစေချင်တဲ့ အဖွဲ့တွေက သုံးကြပါတယ်။

ဒီ course မှာ သင်ယူရမှာတွေ:

- TypeScript နဲ့ NestJS ရဲ့ အခြေခံ အစိတ်အပိုင်းတွေ: **controller**၊ **provider** (service) နဲ့ **module**
- DTO နဲ့ input ကို validate လုပ်ခြင်း၊ request pipeline: **pipe၊ guard၊ interceptor နဲ့ exception filter**
- **TypeORM** နဲ့ တကယ့် database ထဲ data သိမ်းခြင်း
- Configuration နဲ့ **testing** (Vitest နဲ့ unit test၊ end-to-end test)
- **JWT authentication** နဲ့ role၊ **OpenAPI/Swagger** docs၊ versioning နဲ့ rate limiting
- Event၊ schedule လုပ်ထားတဲ့ job နဲ့ **WebSocket**
- Project အပြည့်အစုံ: auth၊ database၊ test နဲ့ Dockerfile ပါတဲ့ **Bookmarks API**

ဒီ course က **NestJS 12** ကို ခေတ်မီ default တွေနဲ့ သုံးပါတယ်: ES module၊ TypeScript 6 နဲ့ Vitest။ ဒီ page တွေထဲက code ဥပမာတိုင်းကို type-check လုပ်ထားပြီး project တိုင်းကို အလိုအလျောက် test လုပ်ထားပါတယ်။

## လိုအပ်ချက်

- JavaScript အခြေခံ: variable၊ function၊ object၊ array၊ `async`/`await`။ လိုအပ်တဲ့ TypeScript ကို ပထမ သင်ခန်းစာမှာ သင်ရပါမယ်။
- [HTTP & REST API Design](/my/api/) course။ Request၊ status code နဲ့ JSON ဆိုတာ ဘာလဲ သိထားရပါမယ်။
- Database သင်ခန်းစာအတွက် [SQL](/my/sql/) အခြေခံ သိထားရင် အထောက်အကူ ဖြစ်ပါတယ်။
- **Node.js 24 LTS** (NestJS 12 က အနည်းဆုံး Node.js 22.12 လိုပါတယ်)။

## Course အကြမ်းဖျင်း

### 🌱 အခြေခံ

1. [မိတ်ဆက်နဲ့ Setup](./beginner/01-introduction)
2. [Controller နဲ့ Routing](./beginner/02-controllers)
3. [Provider နဲ့ Dependency Injection](./beginner/03-providers)
4. [Module များ](./beginner/04-modules)

### 🌿 အလယ်အလတ်

1. [Validation နဲ့ DTO များ](./intermediate/01-validation)
2. [Pipe၊ Guard၊ Interceptor နဲ့ Filter များ](./intermediate/02-request-pipeline)
3. [TypeORM နဲ့ Database](./intermediate/03-typeorm)
4. [Configuration နဲ့ Testing](./intermediate/04-config-and-testing)

### 🌳 အဆင့်မြင့်

1. [JWT နဲ့ Authentication](./advanced/01-authentication)
2. [OpenAPI၊ Versioning နဲ့ Rate Limiting](./advanced/02-openapi-and-production)
3. [Event၊ Scheduling နဲ့ WebSocket](./advanced/03-events-scheduling-websockets)
4. [Project: Bookmarks API](./advanced/04-project-bookmarks-api)

👉 [ပထမဆုံး သင်ခန်းစာ စမယ်](./beginner/01-introduction)
