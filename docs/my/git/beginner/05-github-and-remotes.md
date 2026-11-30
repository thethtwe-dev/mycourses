# GitHub နဲ့ Remote များ

အခုထိ အားလုံးက ကိုယ့်ကွန်ပျူတာပေါ်မှာပဲ ရှိခဲ့ပါတယ်။ **Remote** ဆိုတာ repository ရဲ့ တခြားနေရာက copy တစ်ခုပါ — များသောအားဖြင့် GitHub ပေါ်မှာပါ — ကိုယ့် commit တွေကို အဲဒီကို **push** လုပ်ပြီး တခြားသူတွေရဲ့ commit တွေကို အဲဒီကနေ **pull** လုပ်ပါတယ်။

```
   your computer                         GitHub
 ┌────────────────┐    git push    ┌──────────────────┐
 │ local repo     │ ─────────────▶ │ remote "origin"  │
 │                │ ◀───────────── │                  │
 └────────────────┘  git pull /    └──────────────────┘
                     git fetch              ▲
                                            │ push / pull
                                    ┌───────┴────────┐
                                    │ teammate's repo│
                                    └────────────────┘
```

## GitHub နဲ့ ချိတ်ဆက်ခြင်း

GitHub က Git command တွေအတွက် account password ကို လက်မခံပါဘူး။ ဒီထဲက တစ်ခုကို သုံးပါ:

### ရွေးချယ်မှု A: SSH key (အကြံပြု)

<!-- check: skip -->
```bash
ssh-keygen -t ed25519 -C "you@example.com"   # press Enter to accept the defaults
cat ~/.ssh/id_ed25519.pub                     # copy this PUBLIC key
```

Public key ကို GitHub → **Settings → SSH and GPG keys → New SSH key** မှာ paste လုပ်ပါ။ ပြီးရင် စမ်းကြည့်ပါ:

<!-- check: skip -->
```bash
ssh -T git@github.com
# Hi thethtwe-dev! You've successfully authenticated...
```

::: danger Private key ကို ဘယ်တော့မှ မမျှပါနဲ့
`id_ed25519` (`.pub` မပါ) က ကိုယ့် private key ပါ။ ကိုယ့်ကွန်ပျူတာကနေ ဘယ်တော့မှ မထွက်ရပါဘူး။ `.pub` file ကိုပဲ GitHub ကို ပို့ပါ။
:::

### ရွေးချယ်မှု B: GitHub CLI နဲ့ HTTPS

[GitHub CLI](https://cli.github.com) ကို install လုပ်ပြီး `gh auth login` ကို run ပါ။ အားလုံးကို configure လုပ်ပေးပြီး `gh` နဲ့ terminal ကနေ repo တွေနဲ့ pull request တွေကိုလည်း ဆောက်လို့ ရပါတယ်။

## ရှိပြီးသား project ကို push လုပ်ခြင်း

GitHub ပေါ်မှာ **ဗလာ** repository တစ်ခု (README မပါ) ဆောက်ပြီး:

<!-- check: skip -->
```bash
git remote add origin git@github.com:thethtwe-dev/recipes.git
git push -u origin main
```

- `origin` က "အဓိက remote" အတွက် ဓလေ့အရ သုံးတဲ့ နာမည်ပါ။
- `-u` (upstream) က local `main` ကို `origin/main` နဲ့ ချိတ်ပေးတာမို့ နောက်ပိုင်း ရိုးရိုး `git push` နဲ့ `git pull` က ဘယ်သွားရမလဲ သိပါတယ်။

## Local မှာ စမ်းကြည့်ပါ

လေ့ကျင့်ဖို့ GitHub မလိုပါဘူး။ ကိုယ့် disk ပေါ်က **bare repository** (working directory မပါတဲ့ repository) က remote လိုပဲ အတိအကျ အလုပ်လုပ်ပါတယ်။ ဒီသင်ခန်းစာရဲ့ ကျန်တာတွေက တစ်ခုကို သုံးတာမို့ command တိုင်း ဘယ်မှာမဆို run ပါတယ်:

<!-- check: run -->
```bash
git init -q --bare server/recipes.git             # pretend this is GitHub

mkdir recipes && cd recipes && git init -q
echo "# Recipes" > README.md
git add . && git commit -q -m "Add README"

git remote add origin ../server/recipes.git
git remote -v
git push -u origin main
```

```text
origin	../server/recipes.git (fetch)
origin	../server/recipes.git (push)
To ../server/recipes.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
```

## Clone လုပ်ခြင်း

`git clone` က repository ရဲ့ copy အပြည့်အစုံ — file အားလုံးနဲ့ သမိုင်းကြောင်း **တစ်ခုလုံး** — ကို download လုပ်ပြီး `origin` ကို ကိုယ့်အစား setup လုပ်ပေးပါတယ်:

<!-- check: run -->
```bash
cd ..
git clone -q server/recipes.git recipes-su      # Su's computer
cd recipes-su
git log --oneline
```

```text
6f1a0e3 Add README
```

GitHub အတွက်ဆိုရင် `git clone git@github.com:owner/repo.git` ဖြစ်ပါလိမ့်မယ်။

## Push နဲ့ pull: အတူတကွ အလုပ်လုပ်ခြင်း

Su က ဟင်းချက်နည်း တစ်ခု ထည့်ပြီး push လုပ်ပါတယ်:

<!-- check: run -->
```bash
echo "# Mohinga" > mohinga.md
git add . && git commit -q -m "Add mohinga (by Su)"
git push -q
```

**ကိုယ့်** ကွန်ပျူတာဆီ ပြန်လာပြီး Su ရဲ့ အလုပ်ကို ယူပါ:

<!-- check: run -->
```bash
cd ../recipes
git pull
ls
```

```text
Updating 6f1a0e3..b23c9d7
Fast-forward
 mohinga.md | 1 +
README.md  mohinga.md
```

## fetch နဲ့ pull

| Command | လုပ်တာ |
|---|---|
| `git fetch` | Commit အသစ်တွေကို `origin/main` ထဲ download လုပ်ပေမဲ့ **ကိုယ့် branch ကို မထိဘူး** |
| `git pull` | `git fetch` + `origin/main` ကို ကိုယ့် branch ထဲ merge |

`git fetch` က အမြဲ ဘေးကင်းပါတယ် — merge မလုပ်ခင် ကြည့်ဖို့ သုံးပါ:

<!-- check: run -->
```bash
git fetch
git log --oneline main..origin/main    # commits on the remote that you don't have yet
git status
```

```text
On branch main
Your branch is up to date with 'origin/main'.
```

## Remote က ရှေ့ရောက်သွားတဲ့အခါ: push ကို ငြင်းပယ်ခံရခြင်း

ကိုယ်အလုပ်လုပ်နေတုန်း တစ်ယောက်ယောက်က push လုပ်သွားရင် Git က သူတို့ အလုပ်ကို ထပ်ရေးဖို့ ငြင်းပါတယ်:

<!-- check: run -->
```bash
# Su pushes something new...
cd ../recipes-su
echo "# Lahpet" > lahpet.md && git add . && git commit -q -m "Add lahpet (by Su)" && git push -q

# ...while you committed something else
cd ../recipes
echo "Recipes from Myanmar." >> README.md && git commit -q -am "Describe the project"
```

<!-- check: run, error -->
```bash
git push
```

```text
 ! [rejected]        main -> main (fetch first)
error: failed to push some refs to '../server/recipes.git'
hint: Updates were rejected because the remote contains work that you do not
hint: have locally. ... use 'git pull' before pushing again.
```

အရင် pull လုပ်ပါ (Su ရဲ့ commit ကို ကိုယ့်ဟာနဲ့ merge လုပ်ပေးပါတယ်)၊ ပြီးမှ push လုပ်ပါ:

<!-- check: run -->
```bash
git pull --no-rebase --no-edit
git push
git log --oneline --graph -4
```

```text
*   4c8e2f1 Merge branch 'main' of ../server/recipes
|\
| * 1d7b3a6 Add lahpet (by Su)
* | 9e0c5d2 Describe the project
|/
* b23c9d7 Add mohinga (by Su)
```

::: tip --rebase နဲ့ ပိုသန့်ရှင်းတဲ့ သမိုင်းကြောင်း
`git pull --rebase` က merge commit ဆောက်မယ့်အစား ကိုယ့် commit တွေကို remote commit တွေ **အပေါ်မှာ** ပြန်ထပ်ပေးတာမို့ မျဉ်းဖြောင့် သမိုင်းကြောင်း ရပါတယ်။ အဖွဲ့ အများအပြားက `git config --global pull.rebase true` လို့ ထားကြပါတယ်။ Rebase ကို Intermediate အဆင့်မှာ သင်ရပါမယ်။
:::

## Branch တွေကို push လုပ်ခြင်း

<!-- check: run -->
```bash
git switch -q -c add-shan-noodles
echo "# Shan noodles" > shan.md && git add . && git commit -q -m "Add Shan noodles"
git push -u origin add-shan-noodles
git branch -r          # branches on the remote
```

```text
  origin/add-shan-noodles
  origin/main
```

GitHub ပေါ်မှာ push လုပ်ထားတဲ့ branch က **pull request** စတဲ့နေရာပါ — ဒါက နောက်သင်ခန်းစာပါ။

::: danger မျှသုံးတဲ့ branch ကို ဘယ်တော့မှ force-push မလုပ်ပါနဲ့
`git push --force` က remote branch ကို ကိုယ့်ဟာနဲ့ ထပ်ရေးပြီး တခြားသူတွေ push လုပ်ထားတဲ့ commit တွေကို **ဖျက်ပစ်** ပါတယ်။ မဖြစ်မနေ လုပ်ရရင် (ဥပမာ ကိုယ့် feature branch ကို rebase လုပ်ပြီးနောက်) `git push --force-with-lease` ကို သုံးပါ၊ ကြားထဲမှာ တခြားသူ push လုပ်ထားရင် ငြင်းပါတယ်။
:::

## README နဲ့ GitHub repository စာမျက်နှာ

GitHub က `README.md` ကို repository ရဲ့ ရှေ့စာမျက်နှာမှာ ပြပါတယ်။ README ကောင်းတစ်ခုက ဒါတွေကို ဖြေပါတယ်: ဒါဘာလဲ၊ ဘယ်လို install/run လုပ်ရမလဲ၊ ဘယ်လို ပါဝင်ကူညီရမလဲ။ တခြားသူတွေကို ကိုယ့် code သုံးခွင့်ပေးချင်ရင် `LICENSE` file (ဥပမာ MIT) ထည့်ပါ။

## လေ့ကျင့်ခန်းများ

1. Bare "server" repository တစ်ခုနဲ့ local project တစ်ခု ဆောက်ပြီး ချိတ်ကာ push လုပ်ပါ။
2. Server repository ကို ဒုတိယ folder (ကိုယ့် "laptop") ထဲ clone လုပ်ပြီး အဲဒီမှာ commit လုပ်ကာ push လုပ်ပါ။ ပထမ folder ထဲ pull လုပ်ပါ။
3. Folder နှစ်ခုလုံးကို `main` ပေါ်မှာ တပြိုင်နက် commit လုပ်ခိုင်းပြီး ဘာမှ မပျောက်ဘဲ နှစ်ခုလုံးကို push လုပ်ပါ။
4. Branch အသစ်တစ်ခု push လုပ်ပြီး remote branch တွေကို စာရင်းပြုစုပါ။

## အဖြေများ

::: details အဖြေ ၁
<!-- check: run -->
```bash
cd ..
git init -q --bare server/notes.git
mkdir notes && cd notes && git init -q
echo "# Notes" > README.md && git add . && git commit -q -m "Start notes"
git remote add origin ../server/notes.git
git push -u origin main
```
:::

::: details အဖြေ ၂
<!-- check: run -->
```bash
cd ..
git clone -q server/notes.git notes-laptop
cd notes-laptop
echo "- learned git push" > today.md && git add . && git commit -q -m "Add today's notes"
git push -q

cd ../notes
git pull -q
ls        # README.md  today.md
```
:::

::: details အဖြေ ၃
<!-- check: run -->
```bash
cd ../notes-laptop
echo "laptop line" >> today.md && git commit -q -am "Laptop edit" && git push -q

cd ../notes
echo "desktop" > desktop.md && git add . && git commit -q -m "Desktop edit"
git push 2>/dev/null || echo "rejected — need to pull first"
git pull --no-rebase --no-edit -q
git push -q
git log --oneline --graph -4
```
:::

::: details အဖြေ ၄
<!-- check: run -->
```bash
git switch -q -c ideas
echo "idea" > ideas.md && git add . && git commit -q -m "Add ideas"
git push -q -u origin ideas
git branch -r
```
:::
