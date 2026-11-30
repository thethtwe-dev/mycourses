# 📚 My Courses

Programming သင်ခန်းစာများကို **မြန်မာဘာသာ** ဖြင့် ဖတ်ရလွယ်အောင် ရေးသားထားသော course site ဖြစ်ပါသည်။

🌐 **Site:** https://thethtwe-dev.github.io/mycourses/

[![Deploy to GitHub Pages](https://github.com/thethtwe-dev/mycourses/actions/workflows/deploy.yml/badge.svg)](https://github.com/thethtwe-dev/mycourses/actions/workflows/deploy.yml)

## Courses

| Course | အကြောင်းအရာ | Link |
|---|---|---|
| 🐍 Python | ရေးရလွယ်ပြီး AI/ML၊ data နဲ့ automation အတွက် လူကြိုက်အများဆုံး language | [ဖတ်မယ်](https://thethtwe-dev.github.io/mycourses/python/) |
| 🐹 Go | မြန်ဆန်ပြီး concurrency ကောင်းတဲ့ backend နဲ့ cloud tools တွေအတွက် language | [ဖတ်မယ်](https://thethtwe-dev.github.io/mycourses/go/) |

နောက်ပိုင်း course အသစ်များ (NestJS စသည်) ဆက်လက်ထည့်သွင်းပါမည်။

## Project ဖွဲ့စည်းပုံ

```
mycourses/
├── docs/
│   ├── index.md                 # Home page
│   ├── python/                  # Python course
│   │   ├── index.md             # Course မိတ်ဆက်
│   │   └── 01-getting-started.md
│   ├── go/                      # Go course
│   │   ├── index.md
│   │   └── 01-getting-started.md
│   └── .vitepress/
│       ├── config.mts           # Site setting၊ course list၊ sidebar
│       └── theme/               # မြန်မာ font နဲ့ style
├── .github/workflows/deploy.yml # GitHub Pages auto deploy
└── package.json
```

## Local မှာ run ခြင်း

[Node.js](https://nodejs.org) 18 နှင့်အထက် လိုအပ်ပါသည်။

```bash
npm install
npm run dev
```

ပြီးရင် browser မှာ http://localhost:5173/mycourses/ ကို ဖွင့်ပါ။

| Command | လုပ်ဆောင်ချက် |
|---|---|
| `npm run dev` | Local dev server (ပြင်တာနဲ့ ချက်ချင်းမြင်ရ) |
| `npm run build` | Production အတွက် build |
| `npm run preview` | Build ထားတာကို local မှာ ကြည့်ရန် |

## သင်ခန်းစာအသစ် ထည့်ခြင်း

`docs/<course>/` ထဲမှာ နံပါတ်တပ်ပြီး markdown file အသစ်ထည့်ပါ:

```
docs/go/02-loops.md
```

File ရဲ့ ပထမဆုံးစာကြောင်းကို `# ၂။ Loop များ` လို ခေါင်းစဉ်ရေးပါ။ Sidebar မှာ အဲ့ဒီခေါင်းစဉ်နဲ့ **အလိုအလျောက်** ပေါ်လာပါမည်။ (File နာမည်အစဉ်အတိုင်း စီပေးသဖြင့် `01-`, `02-` စသည်ဖြင့် နံပါတ်တပ်ပေးပါ။)

## Course အသစ် ထည့်ခြင်း

ဥပမာ NestJS course ထည့်ရန်:

1. `docs/nest/index.md` (course မိတ်ဆက်) ဆောက်ပါ
2. `docs/.vitepress/config.mts` ထဲက `courses` list မှာ တစ်ကြောင်းထည့်ပါ:
   ```ts
   const courses = [
     { dir: 'python', text: 'Python' },
     { dir: 'go', text: 'Go' },
     { dir: 'nest', text: 'NestJS' }, // 👈 အသစ်
   ]
   ```
3. Home page မှာ card ပြချင်ရင် `docs/index.md` ရဲ့ `features` ထဲမှာ ထည့်ပါ

Navigation bar နဲ့ sidebar ကို အလိုအလျောက် ထည့်ပေးပါမည်။

## Markdown အထူးသုံးနည်းများ

VitePress ရဲ့ container များကို သုံးနိုင်ပါသည်:

```md
::: tip ခေါင်းစဉ်
အကြံပြုချက်
:::

::: warning
သတိပြုရန်
:::

::: info
မှတ်ချက်
:::
```

## Deploy

`main` branch ကို push လုပ်တိုင်း GitHub Actions က build လုပ်ပြီး GitHub Pages ပေါ် အလိုအလျောက် တင်ပေးပါသည်။

> ပထမဆုံးအကြိမ်တွင် repo ၏ **Settings → Pages → Source** ကို **GitHub Actions** ဟု ရွေးပေးရန် လိုအပ်ပါသည်။

## Built with

- [VitePress](https://vitepress.dev)
- [Noto Sans Myanmar](https://fonts.google.com/noto/specimen/Noto+Sans+Myanmar)
