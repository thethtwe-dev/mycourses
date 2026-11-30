# Docker & Deployment

"ကျွန်တော့်စက်မှာတော့ အလုပ်လုပ်တယ်" — ဒါပေမဲ့ server ပေါ်မှာရော အလုပ်လုပ်ပါ့မလား? **Docker** က ကိုယ့် application ကို လိုအပ်တာ အားလုံး (Python ဒါမှမဟုတ် Go version မှန်၊ library တွေ၊ setting တွေ) နဲ့အတူ နေရာတိုင်း — ကိုယ့် laptop၊ အဖွဲ့ဝင်ရဲ့ laptop၊ CI နဲ့ production — မှာ တူတူ run တဲ့ **image** တစ်ခုအဖြစ် ထုပ်ပိုးပေးပါတယ်။

ဒီ course မှာ ပထမဆုံး container ကနေ တကယ့် deployment အထိ သွားပါမယ်:

- Container တွေကို run၊ စစ်ဆေးပြီး debug လုပ်ခြင်း
- Python နဲ့ Go app တွေအတွက် ထိရောက်ပြီး လုံခြုံတဲ့ **Dockerfile** တွေ ရေးခြင်း
- **Docker Compose** နဲ့ app ကို သူ့ database နဲ့အတူ run ခြင်း
- Linux server၊ domain နဲ့ **HTTPS** ကို setup လုပ်ခြင်း
- **GitHub Actions** နဲ့ အလိုအလျောက် deploy လုပ်ခြင်း
- API course က URL shortener ကို internet ပေါ် တင်ခြင်း

## လိုအပ်ချက်

Terminal နဲ့ Git ကို အသုံးပြုတတ်ရမယ် ([Git course](/my/git/) အခြေခံ အဆင့်)။ Project က [HTTP & REST API Design](/my/api/) course ထဲက app ကို သုံးပါတယ်။

::: tip ဒီ course ထဲက Dockerfile တွေကို test လုပ်ထားပါတယ်
ဒီ site ကို update လုပ်တိုင်း ဒီသင်ခန်းစာတွေထဲက project image တွေကို တကယ် build၊ start လုပ်ပြီး HTTP health check နဲ့ စစ်ပါတယ်။
:::

## Course အကြမ်းဖျင်း

### 🌱 အခြေခံ

1. [Container ဆိုတာ ဘာလဲ?](./beginner/01-what-are-containers)
2. [Container များ Run ခြင်း](./beginner/02-running-containers)
3. [Dockerfile ရေးခြင်း](./beginner/03-writing-dockerfiles)
4. [Volume နဲ့ Network များ](./beginner/04-volumes-and-networks)

### 🌿 အလယ်အလတ်

1. [Multi-stage Build များ](./intermediate/01-multi-stage-builds)
2. [Docker Compose](./intermediate/02-docker-compose)
3. [Configuration နဲ့ Secret များ](./intermediate/03-configuration-and-secrets)
4. [Image အကောင်းဆုံး အလေ့အကျင့်များ](./intermediate/04-image-best-practices)

### 🌳 အဆင့်မြင့်

1. [Server၊ Domain နဲ့ HTTPS](./advanced/01-servers-and-https)
2. [Compose နဲ့ Deploy လုပ်ခြင်း](./advanced/02-deploying-with-compose)
3. [CI/CD Pipeline များ](./advanced/03-ci-cd-pipeline)
4. [Project: URL Shortener ကို Ship လုပ်ခြင်း](./advanced/04-project-ship-url-shortener)

👉 [ပထမဆုံး သင်ခန်းစာ စမယ်](./beginner/01-what-are-containers)
