# Stash၊ Tag နဲ့ Cherry-pick

အပတ်တိုင်း သုံးရမယ့် tool သုံးခု။

<!-- check: run -->
```bash
mkdir toolbox && cd toolbox && git init -q
echo "v1" > app.txt && git add . && git commit -q -m "Initial version"
```

## git stash — အလုပ်ကို ခဏ ဘေးချထားခြင်း

Feature တစ်ခု တစ်ဝက်လောက် ရောက်နေတုန်း အရေးပေါ် bug report တစ်ခု ရောက်လာပါတယ်။ ကိုယ့်ပြောင်းလဲမှုတွေက commit လုပ်ဖို့ အဆင်သင့် မဖြစ်သေးပေမဲ့ branch ပြောင်းဖို့ သန့်ရှင်းတဲ့ working directory လိုပါတယ်။

<!-- check: run -->
```bash
echo "half-finished feature" >> app.txt
echo "new idea" > idea.txt

git stash push -u -m "feature in progress"   # -u also stashes untracked files
git status --short                           # clean!
git stash list
```

```text
stash@{0}: On main: feature in progress
```

Bug ကို ပြင်ပြီး ကိုယ့်အလုပ်ကို ပြန်ယူပါ:

<!-- check: run -->
```bash
echo "bugfix" > fix.txt && git add . && git commit -q -m "Fix urgent bug"

git stash pop          # re-apply the most recent stash and remove it from the list
git status --short
```

```text
 M app.txt
?? idea.txt
```

| Command | လုပ်တာ |
|---|---|
| `git stash` / `git stash push -m "msg"` | Track လုပ်ထားတဲ့ ပြောင်းလဲမှုတွေကို သိမ်းပြီး working directory ကို ရှင်း |
| `git stash -u` | Untracked file တွေပါ ထည့် |
| `git stash list` | Stash အားလုံးကို ပြ |
| `git stash pop` | နောက်ဆုံး stash ကို apply လုပ်ပြီး ဖျက် |
| `git stash apply stash@{1}` | Stash ကို apply လုပ်ပေမဲ့ list ထဲမှာ ထား |
| `git stash drop stash@{0}` | Stash ကို ဖျက် |
| `git stash show -p` | အထဲမှာ ဘာရှိလဲ ကြည့် |

::: tip Stash တွေ ပုံမနေပါစေနဲ့
Stash တွေကို မေ့လွယ်ပါတယ်။ အလုပ်ကို နာရီအနည်းငယ်ထက် ပိုရပ်ထားမယ်ဆိုရင် အဲဒီအစား branch တစ်ခုပေါ်မှာ commit လုပ်ပါ (`git switch -c wip-feature && git commit -am "WIP"`)။
:::

ဆက်လုပ်လို့ရအောင် ဒီအလုပ်ကို commit လုပ်ကြရအောင်:

<!-- check: run -->
```bash
git add -A && git commit -q -m "Add feature and idea"
```

## Tag များ — အရေးကြီးတဲ့ commit တွေကို နာမည်ပေးခြင်း

**Tag** ဆိုတာ commit ပေါ်က အမြဲတမ်း label တစ်ခုပါ၊ များသောအားဖြင့် release တွေအတွက် သုံးပါတယ်: `v1.0.0`, `v1.1.0`။

<!-- check: run -->
```bash
git tag -a v1.0.0 -m "First release"     # annotated tag (has author, date, message)
git tag
git show v1.0.0 --stat --oneline | head -5
```

```text
v1.0.0
tag v1.0.0

First release
2d6a1e4 Add feature and idea
```

(`--oneline` မပါရင် `git show v1.0.0` က **Tagger** နာမည်နဲ့ ရက်စွဲကိုလည်း ပြပါတယ်။)

- **Annotated tag** (`-a`) တွေက ဘယ်သူ tag လုပ်လဲ၊ ဘယ်တော့လဲနဲ့ message ကို သိမ်းပါတယ် — release တွေအတွက် ဒါတွေကို သုံးပါ။
- **Lightweight tag** (`-a` မပါတဲ့ `git tag v1.0.0`) တွေက commit တစ်ခုအတွက် နာမည်သက်သက်ပါ။

Commit အဟောင်းကို hash ပေးပြီး tag လုပ်ပါ: `git tag -a v0.9.0 <commit> -m "Beta"`။

Tag တွေကို default အနေနဲ့ push **မလုပ်ပါဘူး**:

<!-- check: skip -->
```bash
git push origin v1.0.0       # one tag
git push --tags              # all tags
```

GitHub ပေါ်မှာ tag တစ်ခုက မှတ်စုတွေနဲ့ download လုပ်လို့ရတဲ့ file တွေပါတဲ့ **Release** ဖြစ်လာနိုင်ပြီး deployment pipeline အများအပြားက `v*` tag push လုပ်တဲ့အခါ run ပါတယ်။

### Semantic versioning

Project အများစုက release တွေကို **MAJOR.MINOR.PATCH** နဲ့ နံပါတ်တပ်ပါတယ် ([semver.org](https://semver.org)):

| ပြောင်းလဲမှု | တိုးရမှာ | ဥပမာ |
|---|---|---|
| Breaking change (user တွေ code ပြင်ရမယ်) | MAJOR | 1.4.2 → **2.0.0** |
| Feature အသစ်၊ နောက်ပြန် ကိုက်ညီ | MINOR | 1.4.2 → 1.**5**.0 |
| Bug fix သက်သက် | PATCH | 1.4.2 → 1.4.**3** |

Go module တွေက ဒါကို မှီခိုပါတယ်: `v2` နဲ့ အထက်က module က import path ကို ပြောင်းရပါတယ် (`example.com/lib/v2`)။

### Release တွေကို နှိုင်းယှဉ်ခြင်း

<!-- check: run -->
```bash
echo "v2" > app.txt && git commit -q -am "Rewrite app"
git tag -a v1.1.0 -m "Second release"

git log --oneline v1.0.0..v1.1.0      # what changed between the releases
git describe --tags                   # nearest tag to the current commit
```

```text
4c1e9a7 Rewrite app
v1.1.0
```

## git cherry-pick — commit တစ်ခုကို တခြား branch ဆီ copy ကူးခြင်း

တခါတလေ branch တစ်ခုလုံး မဟုတ်ဘဲ တခြား branch ကနေ သီးသန့် commit **တစ်ခု** ပဲ လိုပါတယ် — ဥပမာ bug fix ကို release branch အဟောင်းတစ်ခုမှာ apply လုပ်ခြင်း။

<!-- check: run -->
```bash
git switch -q -c release-1.0 v1.0.0          # a branch for maintaining 1.0

git switch -q main
echo "security fix" > security.txt && git add . && git commit -q -m "Fix security issue"
fix=$(git rev-parse HEAD)

git switch -q release-1.0
git cherry-pick "$fix"                       # copy that commit here
git log --oneline -2
```

```text
8b3d0f6 Fix security issue
2d6a1e4 Add feature and idea
```

Copy ကူးထားတဲ့ commit မှာ **hash အသစ်** (parent မတူလို့) ရှိပေမဲ့ ပြောင်းလဲမှုနဲ့ message တူပါတယ်။ ဘယ်ကလာလဲ မှတ်ထားဖို့ message မှာ "(cherry picked from commit …)" ထည့်ချင်ရင် `-x` ကို ထည့်ပါ။

::: warning နည်းနည်းပဲ သုံးပါ
ပြောင်းလဲမှု တစ်ခုတည်းကို branch အများကြီးထဲ cherry-pick လုပ်ရင် နောက်ပိုင်း conflict ဖြစ်နိုင်တဲ့ ထပ်နေတဲ့ commit တွေ ဖြစ်လာပါတယ်။ Hotfix နဲ့ backport တွေအတွက် မှန်ကန်တဲ့ tool ပါ — merge ကို အစားမထိုးပါဘူး။
:::

## git blame နဲ့ git log -S — ဒါကို ဘယ်သူ ပြောင်းခဲ့လဲ၊ ဘာကြောင့်လဲ?

<!-- check: run -->
```bash
git switch -q main
git blame app.txt                     # last commit that touched each line
git log -S "security" --oneline       # commits that added or removed the text "security"
```

```text
4c1e9a7 (Thet Htwe 2025-06-01 10:00:00 +0630 1) v2
5a2f8c0 Fix security issue
```

`blame` (အပြစ်တင်) လို့ ဆိုးဆိုးကြားရပေမဲ့ **context** ရှာဖို့ပါ: စာကြောင်းတစ်ကြောင်းကို မပြင်ခင် ဘာကြောင့် ရှိနေလဲ သိဖို့ အဲဒီ commit (ဒါမှမဟုတ် သူ့ PR) ကို ဖွင့်ကြည့်ပါ။ GitHub ပေါ်မှာ ဘယ် file မှာမဆို **Blame** ကို နှိပ်ပါ။

## လေ့ကျင့်ခန်းများ

1. Commit မလုပ်ရသေးတဲ့ ပြောင်းလဲမှုတချို့ လုပ်ပြီး message နဲ့ stash လုပ်ကာ တခြား branch မှာ commit တစ်ခု ဆောက်ပြီးမှ ပြန်လာပြီး stash ကို pop လုပ်ပါ။
2. Repository ရဲ့ ပထမဆုံး commit ပေါ်မှာ annotated tag `v0.1.0` ဆောက်ပြီး tag အားလုံးကို စာရင်းပြုစုပါ။
3. `hotfix` branch ဆောက်ပြီး အဲဒီမှာ fix တစ်ခု commit လုပ်ကာ အဲဒီ commit **တစ်ခုတည်း** ကို `main` ပေါ် cherry-pick လုပ်ပါ။

## အဖြေများ

::: details အဖြေ ၁
<!-- check: run -->
```bash
echo "wip" >> app.txt
git stash push -m "wip on app"
git switch -q -c docs
echo "docs" > docs.txt && git add . && git commit -q -m "Add docs"
git switch -q main
git stash pop
git diff --stat
```
:::

::: details အဖြေ ၂
<!-- check: run -->
```bash
first=$(git rev-list --max-parents=0 HEAD)   # the root commit
git tag -a v0.1.0 "$first" -m "Very first version"
git tag --list
```

```text
v0.1.0
v1.0.0
v1.1.0
```
:::

::: details အဖြေ ၃
<!-- check: run -->
```bash
git stash -q                       # (keep main clean for this exercise)
git switch -q -c hotfix
echo "hotfix" > hotfix.txt && git add . && git commit -q -m "Hotfix: handle empty input"
git switch -q main
git cherry-pick hotfix             # a branch name works too: it means "the commit at its tip"
git log --oneline -1
```
:::
