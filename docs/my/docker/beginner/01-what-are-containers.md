# Container ဆိုတာ ဘာလဲ?

## ပြဿနာ

ကိုယ့် FastAPI app က laptop ပေါ်မှာ အလုပ်လုပ်ပါတယ်။ Server ပေါ်မှာတော့:

- Python က 3.9 ဖြစ်နေပေမဲ့ ကိုယ်က 3.12 ရဲ့ feature တွေ သုံးထားတယ်
- မတူတဲ့ system library နဲ့ compile လုပ်ထားတဲ့ library တစ်ခု crash ဖြစ်တယ်
- Environment variable တစ်ခု ပျောက်နေတယ်
- Windows သုံးတဲ့ အဖွဲ့ဝင်က လုံးဝ run လို့ မရဘူး

**Container** က app ကို **သူ့ environment နဲ့အတူ** ပို့ပေးခြင်းဖြင့် ဒါကို ဖြေရှင်းပါတယ်။

## Container နဲ့ virtual machine

```
        Virtual machines                         Containers
 ┌──────────┐ ┌──────────┐            ┌──────────┐ ┌──────────┐ ┌──────────┐
 │  App A   │ │  App B   │            │  App A   │ │  App B   │ │  App C   │
 │  libs    │ │  libs    │            │  libs    │ │  libs    │ │  libs    │
 │ Guest OS │ │ Guest OS │            └──────────┘ └──────────┘ └──────────┘
 └──────────┘ └──────────┘            ┌──────────────────────────────────────┐
 ┌────────────────────────┐           │        Container runtime (Docker)    │
 │      Hypervisor        │           ├──────────────────────────────────────┤
 ├────────────────────────┤           │     Host operating system (Linux)    │
 │      Host OS           │           ├──────────────────────────────────────┤
 ├────────────────────────┤           │              Hardware                │
 │      Hardware          │           └──────────────────────────────────────┘
 └────────────────────────┘
```

| | Virtual machine | Container |
|---|---|---|
| ပါဝင်တာ | Operating system တစ်ခုလုံး | App နဲ့ သူ့ library တွေပဲ |
| အရွယ်အစား | Gigabyte | Megabyte |
| စတင်ချိန် | မိနစ် | Millisecond ကနေ စက္ကန့် |
| သီးခြားခွဲထားမှု | အရမ်းအားကောင်း (kernel သီးခြား) | အားကောင်း (kernel မျှ၊ process တွေ သီးခြား) |

Container ဆိုတာ တကယ်တော့ ကိုယ်ပိုင် filesystem၊ network နဲ့ process list လို စနစ်ကို သီးခြား မြင်တဲ့ ရိုးရိုး **Linux process** တစ်ခုပါပဲ — Linux kernel feature တွေ (namespace နဲ့ cgroup) နဲ့ ဆောက်ထားတာပါ။ ဒါကြောင့် container တွေက ပေါ့ပါးတာပါ။

macOS နဲ့ Windows မှာ container တွေက Linux kernel လိုတာမို့ Docker Desktop က နောက်ကွယ်မှာ Linux VM သေးသေးလေး တစ်ခု run ပါတယ်။

## အဓိက ဝေါဟာရများ

| ဝေါဟာရ | အဓိပ္ပာယ် | ဥပမာတင်စားချက် |
|---|---|---|
| **Image** | ဖတ်ရုံသာ template: filesystem + setting + run ရမယ့် command | Class / ဟင်းချက်နည်း |
| **Container** | Image ရဲ့ run နေတဲ့ (ဒါမှမဟုတ် ရပ်ထားတဲ့) instance | Object / ချက်ပြီးသား ဟင်း |
| **Dockerfile** | Image ဆောက်ဖို့ ညွှန်ကြားချက်တွေပါတဲ့ text file | ဟင်းချက်နည်း ကတ် |
| **Registry** | Image တွေ သိမ်းတဲ့ server: Docker Hub, GitHub Container Registry (ghcr.io)... | App store |
| **Tag** | Image ပေါ်က version label: `python:3.13-slim`, `myapp:1.4.0` | Version နံပါတ် |

```
 Dockerfile ──docker build──▶ Image ──docker run──▶ Container(s)
                               │  ▲
                   docker push │  │ docker pull
                               ▼  │
                             Registry
```

Image တစ်ခုက တူညီတဲ့ container အများကြီး စနိုင်ပါတယ် — app ကို copy အများကြီးအဖြစ် scale လုပ်တာ ဒီနည်းနဲ့ပါ။

## Docker install လုပ်ခြင်း

- **macOS / Windows:** [Docker Desktop](https://www.docker.com/products/docker-desktop/) (ကိုယ်ပိုင်သုံးဖို့နဲ့ လုပ်ငန်းငယ်တွေအတွက် အခမဲ့)။ macOS မှာ အခြားရွေးချယ်စရာ: OrbStack, Colima။
- **Linux:** Docker Engine ကို install လုပ်ပါ: `curl -fsSL https://get.docker.com | sh`၊ ပြီးရင် command တိုင်းအတွက် `sudo` မလိုအောင် `sudo usermod -aG docker $USER` လုပ်ပြီး logout ထွက်ကာ ပြန်ဝင်ပါ။

အလုပ်လုပ်မလုပ် စစ်ပါ:

```bash
docker version
docker run hello-world
```

```text
Hello from Docker!
This message shows that your installation appears to be working correctly.
...
```

ဘာဖြစ်သွားလဲ: Docker က `hello-world` image ကို local မှာ ရှာမတွေ့လို့ Docker Hub ကနေ **pull** လုပ်ပြီး အဲဒီကနေ container တစ်ခု ဆောက်ကာ run (message ကို print ထုတ်) ပြီး container က ထွက်သွားပါတယ်။

## Developer တွေ container တွေကို ဘာကြောင့် နှစ်သက်လဲ

- **ပြန်ထုတ်လို့ရ:** image တူတူက နေရာတိုင်းမှာ တူတူ run တယ်။
- **သီးခြားခွဲထား:** Python 3.11 နဲ့ 3.13 ဒါမှမဟုတ် PostgreSQL 15 နဲ့ 16 လိုတဲ့ app နှစ်ခုက ပဋိပက္ခမရှိဘဲ ဘေးချင်း run တယ်။
- **အမြန် စတင်:** အဖွဲ့ဝင်အသစ်က `docker compose up` ကို run ပြီး မိနစ်ပိုင်းအတွင်း app နဲ့ သူ့ database ကို run နေပြီ။
- **လွှင့်ပစ်လို့ရ:** database ဒါမှမဟုတ် tool တစ်ခုကို စမ်းပြီး စနစ်ပေါ်မှာ ခြေရာမကျန်ဘဲ ဖျက်လို့ရတယ်။
- **Deployment ယူနစ်:** cloud platform တွေ (AWS ECS, Google Cloud Run, Fly.io, Railway, Kubernetes) အားလုံးက container image တွေကို run ကြတယ်။

::: info Docker နဲ့ Kubernetes
Docker က စက်တစ်လုံးပေါ်မှာ container တွေကို build လုပ်ပြီး run ပါတယ်။ **Kubernetes** က container တွေကို စက်အများကြီးပေါ်မှာ စီမံပါတယ် (scheduling, scaling, self-healing)။ Project အများစုအတွက် Kubernetes မလိုပါဘူး — Docker Compose ပါတဲ့ server တစ်လုံးတည်းနဲ့ အများကြီး ရောက်နိုင်ပါတယ်၊ ဒီ course မှာ တွေ့ရပါလိမ့်မယ်။
:::

## လေ့ကျင့်ခန်းများ

1. ကိုယ့်စကားနဲ့: image နဲ့ container ရဲ့ ကွာခြားချက်က ဘာလဲ?
2. Container က virtual machine ထက် ဘာကြောင့် အများကြီး ပိုမြန်မြန် စလဲ?
3. Docker ကို install လုပ်ပြီး `docker run hello-world` ကို run ပါ။ ပြီးရင် `docker images` နဲ့ `docker ps -a` ကို run ပါ။ ဘာတွေ မြင်ရလဲ?

## အဖြေများ

::: details အဖြေ ၁
**Image** က ဖတ်ရုံသာ package (file + setting + start command) ပါ — ပုံစံငယ်ပါ။ **Container** က image ကနေ ဆောက်ထားတဲ့ ကိုယ်ပိုင် ရေးလို့ရတဲ့ layer နဲ့ process ပါတဲ့ run နေတဲ့ instance ပါ။ Image တစ်ခု → container အများကြီး။
:::

::: details အဖြေ ၂
VM က guest operating system တစ်ခုလုံးကို boot လုပ်ပါတယ်။ Container ကတော့ run နေပြီးသား host kernel ပေါ်မှာ သီးခြား environment ထဲမှာ process တစ်ခုကို စရုံပါပဲ — boot လုပ်ရမယ့် OS မရှိပါဘူး။
:::

::: details အဖြေ ၃
```bash
docker run hello-world
docker images          # hello-world appears in the list of local images
docker ps -a           # a container from hello-world with status "Exited (0)"
```
`docker ps` က run နေတဲ့ container တွေကိုပဲ ပြပါတယ်၊ `-a` က ရပ်ထားတာတွေပါ ထည့်ပါတယ်။ Container က ထွက်သွားပြီးနောက် `docker rm` နဲ့ မဖယ်မချင်း (ဒါမှမဟုတ် အလိုအလျောက် ဖယ်ဖို့ `--rm` နဲ့ မစမချင်း) ရှိနေဆဲပါ။
:::
