# Project: အဖွဲ့ Workflow တစ်ခု

အဖွဲ့သေးသေးလေး တစ်ခု — **Aung** နဲ့ **Su** — က မျှသုံးတဲ့ remote၊ feature branch၊ "pull request"၊ conflict၊ release နဲ့ hotfix တွေနဲ့ project တစ်ခုကို အတူတူ တည်ဆောက်တာကို simulate လုပ်ကြည့်ကြရအောင်။ အားလုံးက ကိုယ့်စက်ပေါ်က folder တွေထဲမှာ ဖြစ်တာမို့ အစကနေ အဆုံးထိ run ကြည့်ပြီး ပြီးရင် သူငယ်ချင်းတစ်ယောက်နဲ့ GitHub ပေါ်မှာ တကယ် ပြန်လုပ်ကြည့်လို့ ရပါတယ်။

```
            ┌──────────────── origin (shared, "GitHub") ────────────────┐
            │                                                            │
   aung/  ◀─┤ clone, push, pull                       clone, push, pull ├─▶  su/
            └────────────────────────────────────────────────────────────┘
```

## အဆင့် ၁: မျှသုံးတဲ့ repository ကို ဆောက်ပါ

<!-- check: run -->
```bash
mkdir team && cd team
git init -q --bare origin.git                     # plays the role of GitHub

git clone -q origin.git aung 2>/dev/null           # Aung's computer
cd aung
git config user.name "Aung" && git config user.email "aung@example.com"

cat > README.md <<'EOF'
# Tea Shop
A tiny menu app.
EOF
echo "tea: 1500" > menu.txt
git add . && git commit -q -m "chore: start the project"
git push -q -u origin main
cd ..
```

(`--global` မပါတဲ့ `git config` က ဒီ repository မှာပဲ နာမည်ကို သတ်မှတ်ပါတယ် — folder တစ်ခုချင်းက လူမတူသလို ဟန်ဆောင်တာ ဒီနည်းနဲ့ပါ။)

## အဆင့် ၂: Su က project ထဲ ဝင်လာတယ်

<!-- check: run -->
```bash
git clone -q origin.git su
cd su
git config user.name "Su" && git config user.email "su@example.com"
git log --oneline
cd ..
```

```text
a1b2c3d chore: start the project
```

## အဆင့် ၃: Feature နှစ်ခု ပြိုင်တူ

Developer တစ်ယောက်ချင်းက **feature branch** ပေါ်မှာ အလုပ်လုပ်ပါတယ် — `main` ပေါ်မှာ တိုက်ရိုက် ဘယ်တော့မှ မလုပ်ပါ။

<!-- check: run -->
```bash
# Aung adds coffee
cd aung
git switch -q -c feat/coffee
echo "coffee: 3000" >> menu.txt
git commit -q -am "feat: add coffee to the menu"
git push -q -u origin feat/coffee
cd ..

# Su adds prices in USD to the README
cd su
git switch -q -c feat/usd
cat >> README.md <<'EOF'

Prices are in MMK. 1 USD ≈ 4500 MMK.
EOF
git commit -q -am "docs: explain the currency"
git push -q -u origin feat/usd
cd ..
```

## အဆင့် ၄: "Pull request" review နဲ့ merge

GitHub ပေါ်မှာဆိုရင် Su က Aung ရဲ့ PR ကို review လုပ်ပြီး **Merge** ကို နှိပ်ပါလိမ့်မယ်။ ကျွန်တော်တို့က အဲဒါနဲ့ ညီမျှတာကို လုပ်ပါတယ် — review လုပ်ပြီးသား branch ကို merge commit နဲ့ `main` ထဲ merge လုပ်ပြီး push လုပ်ပါ:

<!-- check: run -->
```bash
cd aung
git switch -q main
git pull -q
git merge -q --no-ff --no-edit feat/coffee        # --no-ff keeps a merge commit, like GitHub's button
git push -q
git branch -d feat/coffee && git push -q origin --delete feat/coffee
cd ..
```

Su ရဲ့ PR က merge မလုပ်ခင် `main` နဲ့ နောက်ဆုံးအခြေအနေ ဖြစ်ရပါမယ်။ သူ့ branch ကို နောက်ဆုံး `main` ပေါ် **rebase** လုပ်ပါတယ်:

<!-- check: run -->
```bash
cd su
git fetch -q
git rebase -q origin/main                          # her commit now sits on top of Aung's work
git push -q --force-with-lease                     # her own branch, so rewriting is OK

git switch -q main && git pull -q
git merge -q --no-ff --no-edit feat/usd
git push -q
git branch -d feat/usd && git push -q origin --delete feat/usd
git log --oneline --graph
cd ..
```

```text
*   e5f6a7b Merge branch 'feat/usd'
|\
| * c3d4e5f docs: explain the currency
|/
*   b2c3d4e Merge branch 'feat/coffee'
|\
| * a9b8c7d feat: add coffee to the menu
|/
* a1b2c3d chore: start the project
```

သန့်ရှင်းတဲ့ သမိုင်းကြောင်း: feature တစ်ခုချင်းက `main` ကနေ ထွက်လာတဲ့ "ပူဖောင်း" သေးသေးလေး တစ်ခုစီပါ။

## အဆင့် ၅: Conflict တစ်ခု

နှစ်ယောက်လုံးက `menu.txt` ရဲ့ **စာကြောင်း တူတူ** ကို ပြောင်းကြပါတယ်။ အရင်ဆုံး Aung က လက်ဖက်ရည်ဈေးကို တင်ပြီး `main` ကို push လုပ်ပါတယ်:

<!-- check: run -->
```bash
cd aung
git switch -q main && git pull -q
git switch -q -c fix/tea-price
sed -i.bak 's/tea: 1500/tea: 1800/' menu.txt && rm menu.txt.bak
git commit -q -am "fix: update tea price"
git switch -q main && git merge -q --ff-only fix/tea-price && git push -q
git branch -d fix/tea-price
cd ..
```

အဲဒီအတောအတွင်း နောက်ဆုံး merge ကတည်းက pull မလုပ်ရသေးတဲ့ Su က branch အသစ်တစ်ခုပေါ်မှာ လက်ဖက်ရည်ရဲ့ နာမည်ကို ပြောင်းပါတယ်:

<!-- check: run -->
```bash
cd su
git switch -q -c feat/green-tea                    # from her (now outdated) main
sed -i.bak 's/tea: 1500/green tea: 1500/' menu.txt && rm menu.txt.bak
git commit -q -am "feat: rename tea to green tea"
git fetch -q                                       # download Aung's new commits
cd ..
```

အခု Su က သူ့ branch ကို `main` နဲ့ update လုပ်ပါတယ် — Git က conflict မှာ ရပ်သွားပါတယ်:

<!-- check: run, error -->
```bash
cd su
git rebase origin/main
```

```text
CONFLICT (content): Merge conflict in menu.txt
error: could not apply 7d8e9f0... feat: rename tea to green tea
```

သူက ရည်ရွယ်ချက် **နှစ်ခုလုံး** ကို ထိန်းပြီး ဖြေရှင်းပါတယ် — နာမည်အသစ် *နဲ့* ဈေးနှုန်းအသစ်:

<!-- check: run -->
```bash
cat menu.txt                                      # see both versions between the markers
printf 'green tea: 1800\ncoffee: 3000\n' > menu.txt
git add menu.txt
GIT_EDITOR=true git rebase --continue
git push -q -u origin feat/green-tea
cat menu.txt
cd ..
```

```text
green tea: 1800
coffee: 3000
```

အရင်ကလိုပဲ merge လုပ်ပါ:

<!-- check: run -->
```bash
cd su
git switch -q main && git pull -q
git merge -q --no-ff --no-edit feat/green-tea && git push -q
cd ..
```

## အဆင့် ၆: Release

Aung က နောက်ဆုံး `main` ကို pull လုပ်ပြီး release တစ်ခုကို tag လုပ်ပါတယ်:

<!-- check: run -->
```bash
cd aung
git switch -q main && git pull -q
git tag -a v1.0.0 -m "Tea Shop 1.0"
git push -q origin v1.0.0
git log --oneline -1 --decorate
cd ..
```

## အဆင့် ၇: Development ဆက်သွားတယ် — နဲ့ hotfix တစ်ခု

Release ပြီးနောက် Su က `main` ပေါ်မှာ feature ကြီးတစ်ခု စပါတယ်... ပြီးတော့ 1.0 မှာ bug တစ်ခု တွေ့ပါတယ်: ကော်ဖီဈေးက 3200 ဖြစ်ရမှာပါ။ Fix ကို မပြီးသေးတဲ့ အလုပ် **မပါဘဲ** ထုတ်ရပါမယ်။

<!-- check: run -->
```bash
cd su
git pull -q --tags
echo "mango juice: (recipe not finished)" > juice-menu.txt
git add juice-menu.txt
git commit -q -m "feat: start juice menu (WIP)"
git push -q
cd ..

cd aung
git fetch -q --tags
git switch -q -c hotfix/1.0.1 v1.0.0               # branch from the release, not from main
sed -i.bak 's/coffee: 3000/coffee: 3200/' menu.txt && rm menu.txt.bak
git commit -q -am "fix: correct coffee price"
git tag -a v1.0.1 -m "Tea Shop 1.0.1"
git push -q origin hotfix/1.0.1 v1.0.1

# bring the fix into main too
git switch -q main && git pull -q
git cherry-pick hotfix/1.0.1 >/dev/null
git push -q
cd ..
```

ရလဒ်ကို စစ်ပါ: `v1.0.1` နဲ့ `main` နှစ်ခုလုံးမှာ ပြင်ပြီးသား ဈေးနှုန်း ရှိပေမဲ့ မပြီးသေးတဲ့ juice menu က `main` မှာပဲ ရှိပါတယ်။

<!-- check: run -->
```bash
cd aung
echo "--- v1.0.1 ---"; git show v1.0.1:menu.txt; git ls-tree --name-only v1.0.1
echo "--- main ---";   git show main:menu.txt;   git ls-tree --name-only main
cd ..
```

```text
--- v1.0.1 ---
green tea: 1800
coffee: 3200
README.md
menu.txt
--- main ---
green tea: 1800
coffee: 3200
README.md
juice-menu.txt
menu.txt
```

## လေ့ကျင့်ခဲ့တာတွေ

| အဆင့် | ကျွမ်းကျင်မှု |
|---|---|
| ၁–၂ | Remote၊ clone၊ repository အလိုက် identity |
| ၃ | Feature branch၊ branch တွေ push လုပ်ခြင်း |
| ၄ | "PR" တွေ merge လုပ်ခြင်း၊ rebase နဲ့ branch ကို update ဖြစ်အောင် ထားခြင်း၊ `--force-with-lease` |
| ၅ | Rebase လုပ်နေတုန်း conflict ဖြေရှင်းခြင်း |
| ၆ | Annotated tag နဲ့ release များ |
| ၇ | Tag ကနေ hotfix branch၊ fix ကို `main` ဆီ cherry-pick ပြန်လုပ်ခြင်း |

## တကယ် လုပ်ကြည့်ပါ

1. GitHub ပေါ်မှာ repository တစ်ခု ဆောက်ပြီး သူငယ်ချင်းတစ်ယောက်ကို collaborator အဖြစ် ဖိတ်ပါ (**Settings → Collaborators**)။
2. `main` အတွက် branch protection ကို ဖွင့်ပါ: pull request နဲ့ approval ၁ ခု လိုအပ်ပါစေ။
3. အဆင့် ၃–၇ ကို pull request အစစ်၊ review တွေနဲ့ tag တစ်ခုချင်းအတွက် GitHub Release တွေနဲ့ ပြန်လုပ်ပါ။
4. PR တိုင်း test ဖြစ်အောင် ရှေ့သင်ခန်းစာက GitHub Actions workflow ကို ထည့်ပါ။

🎉 **ဂုဏ်ယူပါတယ် — Git & GitHub course ကို ပြီးဆုံးသွားပါပြီ!** Software အဖွဲ့တိုင်း နေ့စဉ်သုံးတဲ့ tool တွေကို အခု သိပါပြီ။
