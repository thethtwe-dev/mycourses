# Git ဆိုတာ ဘာလဲ? Install နဲ့ Configure

## Git ဖြေရှင်းပေးတဲ့ ပြဿနာ

Version control မရှိရင် project တွေက ဒီလို ဖြစ်သွားပါတယ်:

```
report.docx
report_v2.docx
report_v2_final.docx
report_v2_final_REALLY_final.docx
report_v2_final_su_edits.docx
```

ဘယ်ဟာက နောက်ဆုံးလဲ? Version တွေကြား ဘာပြောင်းခဲ့လဲ? Su ပြင်ထားတာတွေကို ကိုယ့်ဟာနဲ့ ဘယ်လို ပေါင်းမလဲ?

**Version control** က ဒါကို ဖြေရှင်းပေးပါတယ်: folder တစ်ခုတည်း ရှိပြီး သိမ်းခဲ့တဲ့ version တိုင်း (**commit** လို့ ခေါ်) ကို ရှင်းပြချက် message နဲ့ database တစ်ခုထဲမှာ ထားပါတယ်။ ဘယ် version နှစ်ခုကိုမဆို နှိုင်းယှဉ်၊ အဟောင်းတွေကို ပြန်ယူ၊ လူအများကြီးရဲ့ အလုပ်ကို ပေါင်းလို့ ရပါတယ်။

## ပုံတစ်ပုံထဲက Git

```
  working directory        staging area          repository (.git)
  (your files)             ("index")             (history of commits)
 ┌─────────────────┐     ┌───────────────┐     ┌───────────────────┐
 │ edit files here │────▶│ git add       │────▶│ git commit        │
 │                 │     │ choose what   │     │ save a snapshot   │
 │                 │     │ to save next  │     │ forever           │
 └─────────────────┘     └───────────────┘     └───────────────────┘
          ▲                                              │
          └──────────────── git restore / switch ◀───────┘
```

1. Working directory ထဲက file တွေကို **ပြင်** ပါတယ်။
2. လိုချင်တဲ့ ပြောင်းလဲမှုတွေကို `git add` နဲ့ **stage** လုပ်ပါတယ်။
3. သူတို့ကို **commit** လုပ်ပါတယ် — Git က ကိုယ့် message နဲ့ အမြဲတမ်း snapshot တစ်ခု သိမ်းပါတယ်။

Staging area က ပြောင်းလဲမှု တချို့ကိုပဲ commit လုပ်ခွင့် ပေးပါတယ် — ဥပမာ bug fix ကိုတော့ commit လုပ်ပြီး တခြား file ထဲက မပြီးသေးတဲ့ feature ကို မလုပ်ဘဲ ထားခြင်း။

## Git နဲ့ GitHub

| Git | GitHub |
|---|---|
| ကွန်ပျူတာပေါ်က program တစ်ခု | Website / ကုမ္ပဏီ တစ်ခု (Microsoft ပိုင်) |
| သမိုင်းကြောင်းကို local မှာ မှတ်၊ offline အလုပ်လုပ် | Git repository တွေကို online host လုပ် |
| အခမဲ့၊ open source၊ ၂၀၀၅ မှာ Linus Torvalds ဖန်တီး | Pull request, issue, Actions, Pages... ထပ်ထည့်ပေး |

GitHub ရဲ့ အခြားရွေးချယ်စရာတွေမှာ GitLab နဲ့ Bitbucket ပါပါတယ် — အားလုံးက Git repository တူတူကို host လုပ်ကြပါတယ်။

## Git install လုပ်ခြင်း

- **macOS:** Terminal မှာ `git --version` ကို run ပါ၊ မရှိရင် macOS က Command Line Tools ကို install လုပ်ဖို့ ကမ်းလှမ်းပါလိမ့်မယ်။ ဒါမှမဟုတ် `brew install git`။
- **Windows:** [Git for Windows](https://git-scm.com/download/win) ကို install လုပ်ပါ။ ဒီ course ထဲက command အားလုံး အလုပ်လုပ်တဲ့ terminal ဖြစ်တဲ့ **Git Bash** ပါပါတယ်။
- **Linux:** `sudo apt install git` (Ubuntu/Debian) ဒါမှမဟုတ် `sudo dnf install git` (Fedora)။

```bash
git --version
```

```text
git version 2.47.0
```

ဒီ course အတွက် 2.30 နဲ့ အထက် ဘယ် version မဆို ရပါတယ်။

## ပထမဆုံးအကြိမ် setup

ကိုယ်ဘယ်သူလဲ Git ကို ပြောပါ — ဒီနာမည်နဲ့ email ကို ကိုယ်လုပ်တဲ့ commit တိုင်းမှာ မှတ်တမ်းတင်ပါတယ်:

```bash
git config --global user.name "Thet Htwe"
git config --global user.email "thet@example.com"
```

::: tip GitHub account နဲ့ email တူတူကို သုံးပါ
ဒါမှ GitHub က ကိုယ့် commit တွေကို profile နဲ့ ချိတ်ပေးမှာပါ။ Email ကို သီးသန့်ထားချင်ရင် GitHub က **Settings → Emails** မှာ `...@users.noreply.github.com` address တစ်ခု ပေးပါတယ်။
:::

ထားသင့်တဲ့ setting အနည်းငယ်:

```bash
git config --global init.defaultBranch main     # name the first branch "main"
git config --global core.editor "code --wait"   # use VS Code for commit messages (optional)
git config --global pull.rebase false           # default behaviour of `git pull` (explained later)
```

Setting တွေကို စစ်ကြည့်ပါ:

<!-- check: run -->
```bash
git config --global --list
```

```text
user.name=Thet Htwe
user.email=thet@example.com
init.defaultbranch=main
```

`--global` setting တွေက `~/.gitconfig` ထဲမှာ ရှိပြီး repository တိုင်းကို သက်ရောက်ပါတယ်။ `--global` မပါရင် setting က လက်ရှိ repository ကိုပဲ သက်ရောက်ပါတယ် — အလုပ် project တွေမှာ အလုပ် email သုံးဖို့ အဆင်ပြေပါတယ်။

## အကူအညီ ယူခြင်း

```bash
git help commit        # full manual page
git commit -h          # short summary of options
```

## လေ့ကျင့်ခန်းများ

1. Git ကို install လုပ်ပြီး version ကို စစ်ပါ။
2. နာမည်နဲ့ email ကို configure လုပ်ပြီး default branch ကို `main` လို့ ထားပါ။
3. `--global` setting တွေကို ဘယ် file မှာ သိမ်းလဲ ရှာပြီး အထဲကို ကြည့်ပါ။

## အဖြေများ

::: details အဖြေ ၁
```bash
git --version
```
`command not found` တွေ့ရင် Git က install မဖြစ်သေးပါဘူး (ဒါမှမဟုတ် install မပြီးခင် terminal ကို ဖွင့်ထားခဲ့တာပါ — အသစ်တစ်ခု ဖွင့်ပါ)။
:::

::: details အဖြေ ၂
<!-- check: run -->
```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git config --global init.defaultBranch main
git config --global user.name        # prints just one value to confirm
```
:::

::: details အဖြေ ၃
<!-- check: run -->
```bash
git config --global --list --show-origin
cat ~/.gitconfig
```

```text
[user]
	name = Your Name
	email = you@example.com
[init]
	defaultBranch = main
```
Home folder ထဲက ရိုးရိုး text file တစ်ခုပါ — တိုက်ရိုက် ပြင်လို့လည်း ရပါတယ်။
:::
