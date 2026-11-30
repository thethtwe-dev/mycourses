# Rebase

`git rebase` က branch တစ်ခုက ပြောင်းလဲမှုတွေကို နောက် branch တစ်ခုထဲ ယူလာတဲ့ (merge အပြင်) နောက်ထပ် နည်းလမ်းပါ။ ပိုသန့်ရှင်းတဲ့ သမိုင်းကြောင်း ပေးပါတယ် — ဒါပေမဲ့ commit တွေကို **ပြန်ရေး** တာမို့ ဘယ်အချိန် ဘေးကင်းလဲ သိထားဖို့ လိုပါတယ်။

## Merge နဲ့ rebase

`main` ကနေ `feature` branch ခွဲခဲ့ပါတယ်၊ အဲဒီအတောအတွင်း `main` မှာ commit အသစ်တွေ ရောက်လာပါတယ်:

```
main      A───B───C
               ╲
feature         D───E
```

**Merge** (`git switch feature && git merge main`) က အားလုံးကို ထိန်းထားပြီး merge commit တစ်ခု ထည့်ပါတယ်:

```
main      A───B───C
               ╲   ╲
feature         D───E───M
```

**Rebase** (`git switch feature && git rebase main`) က D နဲ့ E ကို C ရဲ့ အပေါ်မှာ commit အသစ် D′ နဲ့ E′ အဖြစ် **ပြန်ထပ်** ပါတယ်:

```
main      A───B───C
                   ╲
feature             D′───E′
```

နောက်ဆုံး `main` ကနေ အလုပ်စခဲ့သလို သမိုင်းကြောင်းက မျဉ်းဖြောင့် ဖြစ်သွားပါတယ်။ ပြီးရင် `main` ထဲ merge လုပ်တာက ရိုးရှင်းတဲ့ fast-forward ပါပဲ။

## စမ်းကြည့်ပါ

<!-- check: run -->
```bash
mkdir rebase-lab && cd rebase-lab && git init -q
echo "v1" > app.txt && git add . && git commit -q -m "A: initial"

git switch -q -c feature
echo "feature part 1" > feature.txt && git add . && git commit -q -m "D: feature part 1"
echo "feature part 2" >> feature.txt && git commit -q -am "E: feature part 2"

git switch -q main
echo "bug fix" > fix.txt && git add . && git commit -q -m "B: fix bug"
echo "docs" > docs.txt && git add . && git commit -q -m "C: add docs"

git log --oneline --graph --all
```

```text
* 9d3f1a2 (main) C: add docs
* 4e7c0b8 B: fix bug
| * 2a6d5e1 (feature) E: feature part 2
| * 7b1f9c4 D: feature part 1
|/
* 0c5e8a3 A: initial
```

<!-- check: run -->
```bash
git switch -q feature
git rebase main
git log --oneline --graph --all
```

```text
Successfully rebased and updated refs/heads/feature.
* 5f20c7e (feature) E: feature part 2
* 1d8e6b9 D: feature part 1
* 9d3f1a2 (main) C: add docs
* 4e7c0b8 B: fix bug
* 0c5e8a3 A: initial
```

D နဲ့ E က **hash အသစ်** တွေ ရသွားပါတယ် — ပြောင်းလဲမှု တူတဲ့ commit အသစ်တွေပါ။ အခု `main` က fast-forward လုပ်နိုင်ပါပြီ:

<!-- check: run -->
```bash
git switch -q main
git merge --ff-only feature
```

## Rebase ရဲ့ ရွှေစည်းမျဉ်း

::: danger တခြားသူတွေ pull လုပ်ပြီးသား commit တွေကို ဘယ်တော့မှ rebase မလုပ်ပါနဲ့
Rebase က commit တွေကို အသစ်တွေနဲ့ အစားထိုးပါတယ်။ အဖွဲ့ဝင်တစ်ယောက်က commit အဟောင်းတွေပေါ်မှာ တည်ဆောက်ထားရင် သူ့သမိုင်းကြောင်းနဲ့ ကိုယ့်ဟာ မကိုက်တော့ဘဲ နှစ်ယောက်လုံး ရှုပ်ထွေးတဲ့ ထပ်နေတာတွေနဲ့ conflict တွေ ကြုံရပါလိမ့်မယ်။

✅ **ကိုယ့်ကိုယ်ပိုင် local ဒါမှမဟုတ် feature-branch** commit တွေကို rebase လုပ်ပါ။
❌ `main` ဒါမှမဟုတ် တခြားသူတွေ အလုပ်လုပ်နေတဲ့ branch ကို rebase မလုပ်ပါနဲ့။
:::

**ကိုယ်ပိုင်** feature branch ကို push လုပ်ပြီးမှ rebase လုပ်ရင် remote မှာ commit အဟောင်းတွေ ရှိနေတာမို့ ပုံမှန် push ကို ငြင်းပယ်ပါတယ်။ ဒါကို သုံးပါ:

<!-- check: skip -->
```bash
git push --force-with-lease
```

`--force-with-lease` က နောက်ဆုံး fetch လုပ်ပြီးကတည်းက ဘယ်သူမှ push မလုပ်ထားမှသာ remote branch ကို ထပ်ရေးပါတယ်။

## Rebase လုပ်နေတုန်း conflict များ

Rebase က ကိုယ့် commit တွေကို တစ်ခုချင်း apply လုပ်တာမို့ conflict တွေကို **commit တစ်ခုချင်းအလိုက်** ဖြေရှင်းရနိုင်ပါတယ်:

<!-- check: run -->
```bash
git switch -q -c restyle
echo "v2 (restyled)" > app.txt && git commit -q -am "Restyle app"
git switch -q main
echo "v2 (new feature)" > app.txt && git commit -q -am "Change app on main"
git switch -q restyle
```

<!-- check: run, error -->
```bash
git rebase main
```

```text
CONFLICT (content): Merge conflict in app.txt
error: could not apply 3c1b2d4... Restyle app
hint: Resolve all conflicts manually, mark them as resolved with
hint: "git add/rm <conflicted_files>", then run "git rebase --continue".
```

<!-- check: run -->
```bash
echo "v2 (new feature, restyled)" > app.txt   # resolve
git add app.txt
GIT_EDITOR=true git rebase --continue          # keep the commit message as it is
git log --oneline -2
```

Rebase လုပ်နေတုန်း တခြား ရွေးချယ်စရာများ: `git rebase --skip` (ဒီ commit ကို လွှင့်ပစ်) နဲ့ `git rebase --abort` (rebase မလုပ်ခင်အတိုင်း ပြန်သွား)။

## Interactive rebase: မမျှခင် ရှင်းလင်းခြင်း

`git rebase -i` က မကြာသေးခင်က commit တွေရဲ့ စာရင်းကို editor မှာ ဖွင့်ပေးပြီး PR မဖွင့်ခင် ပြန်ရေးခွင့် ပေးပါတယ်:

<!-- check: skip -->
```bash
git rebase -i HEAD~4
```

```text
pick 1a2b3c4 Add login form
pick 5d6e7f8 WIP
pick 9a0b1c2 fix typo
pick 3d4e5f6 Add login tests

# Commands:
# p, pick   = use commit
# r, reword = use commit, but edit the message
# s, squash = combine with the previous commit (edit the combined message)
# f, fixup  = like squash, but discard this commit's message
# d, drop   = remove commit
```

စကားလုံးတွေကို ပြောင်းပြီး save လုပ်ကာ ပိတ်ပါ:

```text
pick 1a2b3c4 Add login form
fixup 5d6e7f8 WIP
fixup 9a0b1c2 fix typo
pick 3d4e5f6 Add login tests
```

ရလဒ်: ရှုပ်ပွနေတဲ့ commit လေးခုအစား သန့်ရှင်းတဲ့ commit နှစ်ခု။ စာကြောင်းတွေကို **အစဉ်ပြောင်း** ပြီး commit တွေရဲ့ အစဉ်ကိုလည်း ပြောင်းလို့ ရပါတယ်။

### Editor မလိုတဲ့ fixup commit များ

လှပတဲ့ လှည့်ကွက်တစ်ခု: commit တစ်ခုကို အရင် commit တစ်ခုရဲ့ ပြင်ဆင်ချက်အဖြစ် မှတ်ပြီး Git ကို အလိုအလျောက် squash လုပ်ခိုင်းပါ:

<!-- check: run -->
```bash
git switch -q main
git switch -q -c login
echo "form" > login.txt && git add . && git commit -q -m "Add login form"
echo "tests" > login_test.txt && git add . && git commit -q -m "Add login tests"

echo "form (typo fixed)" > login.txt
git commit -q -a --fixup HEAD~1                       # "fixup! Add login form"

GIT_SEQUENCE_EDITOR=true git rebase -q -i --autosquash main
git log --oneline main..login
```

```text
b8e2f40 Add login tests
71c3d9a Add login form
```

(`GIT_SEQUENCE_EDITOR=true` က editor မဖွင့်ဘဲ todo list ကို လက်ခံပါတယ် — ပုံမှန်သုံးတဲ့အခါ Git ဖွင့်ပေးတဲ့ file ကို save လုပ်ရုံပါပဲ။)

## pull --rebase

ကိုယ်ရော remote ရော commit အသစ်တွေ ရှိနေကြောင်း `git pull` က တွေ့တဲ့အခါ `git pull --rebase` က "Merge branch 'main' of ..." commit မဆောက်ဘဲ ကိုယ့် local commit တွေကို remote commit တွေ အပေါ်မှာ ပြန်ထပ်ပေးပါတယ်:

<!-- check: skip -->
```bash
git pull --rebase
# or make it the default:
git config --global pull.rebase true
```

## Merge လား rebase လား?

| | Merge | Rebase |
|---|---|---|
| သမိုင်းကြောင်း | Merge commit တွေပါတဲ့ မှန်ကန်တဲ့ မှတ်တမ်း | မျဉ်းဖြောင့်၊ ဖတ်ရ ပိုလွယ် |
| Commit တွေကို ပြန်ရေးလား | မရေး — အမြဲ ဘေးကင်း | ရေးတယ် — ကိုယ်ပိုင် branch တွေပေါ်မှာပဲ |
| Conflict များ | တစ်ခါပဲ ဖြေရှင်း | Commit တစ်ခုကို တစ်ခါ ဖြစ်နိုင် |
| ပုံမှန် အသုံးပြုပုံ | PR တွေကို main ထဲ merge | Feature branch ကို update၊ PR မတိုင်ခင် ရှင်းလင်း |

အဖွဲ့ အများအပြားက နှစ်ခုလုံး လုပ်ပါတယ်: အလုပ်လုပ်နေတုန်း feature branch ကို `main` ပေါ် **rebase** လုပ်ပြီး PR ကို **squash-merge** လုပ်ပါတယ်။

## လေ့ကျင့်ခန်းများ

1. Commit အသစ် ၂ ခုပါတဲ့ `main` နဲ့ commit ၂ ခုပါတဲ့ `feature` branch တစ်ခု ဆောက်ပါ။ `feature` ကို `main` ပေါ် rebase လုပ်ပြီး သမိုင်းကြောင်း မျဉ်းဖြောင့် ဖြစ်ကြောင်း အတည်ပြုပါ။
2. Conflict ဖြစ်တဲ့ rebase တစ်ခု စပြီး abort လုပ်ပါ။ Branch မပြောင်းကြောင်း စစ်ပါ။
3. "Add page", "fix", "fix again" commit သုံးခု လုပ်ပြီး editor မဖွင့်ဘဲ "Add page" လို့ခေါ်တဲ့ commit တစ်ခုတည်းအဖြစ် squash လုပ်ပါ။ (အရိပ်အမြွက်: `git reset --soft` ဒါမှမဟုတ် fixup commit များ။)

## အဖြေများ

::: details အဖြေ ၁
<!-- check: run -->
```bash
git switch -q main
git switch -q -c ex1
echo 1 > ex1.txt && git add . && git commit -q -m "ex1 part 1"
echo 2 >> ex1.txt && git commit -q -am "ex1 part 2"
git switch -q main
echo m1 > m1.txt && git add . && git commit -q -m "main change 1"
echo m2 > m2.txt && git add . && git commit -q -m "main change 2"

git switch -q ex1
git rebase -q main
git log --oneline --graph -5          # one straight line
git merge-base --is-ancestor main ex1 && echo "main is now an ancestor of ex1"
```
:::

::: details အဖြေ ၂
<!-- check: run -->
```bash
before=$(git rev-parse HEAD)
git switch -q -c ex2
echo "ex2 version" > m1.txt && git commit -q -am "ex2 edits m1"
git switch -q main
echo "main version" > m1.txt && git commit -q -am "main edits m1"
git switch -q ex2
ex2_before=$(git rev-parse HEAD)

git rebase main || true      # conflict
git rebase --abort
[ "$(git rev-parse HEAD)" = "$ex2_before" ] && echo "unchanged ✅"
```
:::

::: details အဖြေ ၃
<!-- check: run -->
```bash
git switch -q main
git switch -q -c page
echo "page" > page.txt && git add . && git commit -q -m "Add page"
echo "fix" >> page.txt && git commit -q -am "fix"
echo "fix again" >> page.txt && git commit -q -am "fix again"

git reset --soft HEAD~3          # undo 3 commits, keep all changes staged
git commit -q -m "Add page"
git log --oneline main..page     # just one commit
```
:::
