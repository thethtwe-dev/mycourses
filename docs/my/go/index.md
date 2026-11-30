# Go Course

Go (Golang) ကို Google မှာ ဖန်တီးခဲ့တာပါ။ ရိုးရှင်း၊ မြန်ဆန်ပြီး concurrency (အလုပ်အများကြီးကို တပြိုင်နက် လုပ်ခြင်း) ကို built-in ထောက်ပံ့ပါတယ်။ Backend server၊ API၊ cloud နဲ့ DevOps tool တွေမှာ ကျယ်ကျယ်ပြန့်ပြန့် သုံးကြပါတယ် — Docker နဲ့ Kubernetes ကို Go နဲ့ ရေးထားတာပါ။

## လိုအပ်ချက်

Programming အတွေ့အကြုံ မလိုပါဘူး။ တခြား language တစ်ခုခု သိပြီးသားဆိုရင် ပိုမြန်မြန် တက်ပါလိမ့်မယ်။

## Course အကြမ်းဖျင်း

### 🌱 အခြေခံ

Language ရဲ့ အဓိကအပိုင်းတွေ — type၊ control flow နဲ့ Go ရဲ့ built-in data structure တွေ။

1. [Go စတင်ခြင်း](./beginner/01-getting-started) — install၊ ပထမဆုံး program၊ variable၊ print ထုတ်ခြင်း
2. [Type နဲ့ Constant များ](./beginner/02-types-and-constants)
3. [Control Flow](./beginner/03-control-flow) — `if`, `for`, `switch`
4. [Function များ](./beginner/04-functions) — value အများ ပြန်ပေးခြင်း၊ closure၊ `defer`
5. [Array နဲ့ Slice များ](./beginner/05-arrays-and-slices)
6. [Map များ](./beginner/06-maps)
7. [Struct များ](./beginner/07-structs)
8. [Pointer များ](./beginner/08-pointers)

### 🌿 အလယ်အလတ်

Go ရေးဟန်အတိုင်း ရေးခြင်း — interface၊ error၊ package၊ concurrency၊ testing နဲ့ generic များ။

1. [Method နဲ့ Interface များ](./intermediate/01-methods-and-interfaces)
2. [Error ကိုင်တွယ်ခြင်း](./intermediate/02-error-handling)
3. [Package နဲ့ Module များ](./intermediate/03-packages-and-modules)
4. [Goroutine နဲ့ Channel များ](./intermediate/04-goroutines-and-channels)
5. [select၊ Mutex နဲ့ Race Condition များ](./intermediate/05-select-and-sync)
6. [Test ရေးခြင်း](./intermediate/06-testing)
7. [Generic များ](./intermediate/07-generics)

### 🌳 အဆင့်မြင့်

တကယ့် backend service တွေ တည်ဆောက်ခြင်း။

1. [Context](./advanced/01-context)
2. [Concurrency Pattern များ](./advanced/02-concurrency-patterns) — worker pool၊ pipeline၊ errgroup
3. [HTTP Server တည်ဆောက်ခြင်း](./advanced/03-http-server)
4. [Project: Todo REST API](./advanced/04-project-rest-api)

## ပြီးရင် ဘာဆက်လေ့လာမလဲ?

- [OOP course](/oop/) — Go ရဲ့ composition နဲ့ interface တွေကို classic OOP နဲ့ နှိုင်းယှဉ်ကြည့်ပါ (English)
- [Data Structures & Algorithms](/dsa/) — ဥပမာတိုင်းကို Go နဲ့ Python နှစ်မျိုးလုံးနဲ့ (English)

👉 [ပထမဆုံး သင်ခန်းစာ စမယ်](./beginner/01-getting-started)
