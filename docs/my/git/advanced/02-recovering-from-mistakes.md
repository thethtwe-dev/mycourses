# အမှားတွေကနေ ပြန်ကောင်းအောင် လုပ်ခြင်း

Git က commit လုပ်ပြီးသား အလုပ်ကို ပျောက်ဆုံးစေတာ ရှားပါတယ်။ ဒီသင်ခန်းစာက ကိုယ့်ရဲ့ အရေးပေါ် ကိရိယာအစုံပါ။

<!-- check: run -->
```bash
mkdir rescue && cd rescue && git init -q
for n in 1 2 3 4; do echo "step $n" >> work.txt; git add .; git commit -q -m "Step $n"; done
git log --oneline
```

```text
d4c3b2a Step 4
c3b2a19 Step 3
b2a1908 Step 2
a190876 Step 1
```

## git reflog — Git ရဲ့ undo သမိုင်းကြောင်း

**Reflog** က `HEAD` ရွေ့တိုင်း — commit၊ reset၊ switch၊ rebase၊ merge — ကို ရက် ၉၀ လောက် မှတ်တမ်းတင်ပါတယ်။ ကိုယ့်စက်ပေါ်မှာပဲ ရှိပါတယ်။

Hard reset နဲ့ commit နှစ်ခုကို "ပျောက်" အောင် လုပ်ကြည့်ကြရအောင်:

<!-- check: run -->
```bash
git reset -q --hard HEAD~2
git log --oneline          # Step 3 and Step 4 are gone!
git reflog -5
```

```text
b2a1908 HEAD@{0}: reset: moving to HEAD~2
d4c3b2a HEAD@{1}: commit: Step 4
c3b2a19 HEAD@{2}: commit: Step 3
b2a1908 HEAD@{3}: commit: Step 2
a190876 HEAD@{4}: commit (initial): Step 1
```

Commit တွေက ရှိနေဆဲပါ — သူတို့ကို ဘာမှ မညွှန်တော့တာပါ။ ရှိခဲ့တဲ့နေရာကို ပြန် reset လုပ်ပါ:

<!-- check: run -->
```bash
git reset -q --hard 'HEAD@{1}'
git log --oneline -1
```

```text
d4c3b2a Step 4
```

✅ ပြန်ရပါပြီ။ လှည့်ကွက် တူတူက မှားတဲ့ rebase ဒါမှမဟုတ် merge ကိုလည်း ပြန်ဖျက်ပေးပါတယ်: `git reflog` ထဲမှာ အဲဒါရဲ့ **ရှေ့** စာကြောင်းကို ရှာပြီး အဲဒီကို reset လုပ်ပါ။

## ဖျက်လိုက်တဲ့ branch ကို ပြန်ယူခြင်း

<!-- check: run -->
```bash
git switch -q -c experiment
echo "great idea" > idea.txt && git add . && git commit -q -m "A great idea"
git switch -q main
git branch -D experiment          # forced delete of unmerged work 😱
```

```text
Deleted branch experiment (was 7e6f5d4).
```

Git က hash ကိုတောင် print ထုတ်ပေးခဲ့ပါတယ်! လွတ်သွားရင် reflog မှာ ရှိပါတယ်:

<!-- check: run -->
```bash
lost=$(git reflog | grep "A great idea" | head -1 | cut -d' ' -f1)
git branch experiment "$lost"     # recreate the branch at that commit
git log --oneline -1 experiment
```

## Branch မှားပေါ်မှာ commit လုပ်မိခြင်း

Feature branch ပေါ်မှာ ရှိသင့်တဲ့ commit တွေကို `main` ပေါ်မှာ လုပ်မိခဲ့ပါတယ်:

<!-- check: run -->
```bash
echo "feature work" > feature.txt && git add . && git commit -q -m "Start feature (oops, on main)"

git branch feature-x            # 1. a new branch pointing at the current commit
git reset -q --hard HEAD~1      # 2. move main back
git switch -q feature-x         # 3. continue on the branch
git log --oneline -1
```

အဲဒီ commit နဲ့ `main` ကို push လုပ်ပြီးသားဆိုရင် `reset` အစား main ပေါ်မှာ `git revert` ကို သုံးပါ။

## Bug ကို စတင်ထည့်ခဲ့တဲ့ commit ကို ရှာခြင်း: git bisect

ပြီးခဲ့တဲ့အပတ်က အလုပ်လုပ်ခဲ့ပြီး အခု ပျက်နေပါတယ်၊ ကြားထဲမှာ commit ၂၀၀ ရှိပါတယ်။ `git bisect` က သမိုင်းကြောင်းထဲမှာ **binary search** လုပ်ပါတယ်: commit ၂၀၀ အတွက် အဆင့် ၈ ဆင့်လောက် (log₂ 200 ≈ 7.6) — DSA course ထဲက binary search နဲ့ အယူအဆ တူတူပါပဲ။

ဝှက်ထားတဲ့ bug ပါတဲ့ သမိုင်းကြောင်း တစ်ခု ဆောက်ကြရအောင်:

<!-- check: run -->
```bash
git switch -q main
cat > calc.sh <<'EOF'
#!/bin/sh
echo $((2 + 2))
EOF
chmod +x calc.sh && git add calc.sh && git commit -q -m "Add calculator"
git tag good-version

for n in 1 2 3 4 5 6 7 8; do
    echo "change $n" >> changes.txt
    if [ $n -eq 5 ]; then sed -i.bak 's/2 + 2/2 + 3/' calc.sh && rm -f calc.sh.bak; fi   # the bug sneaks in
    git add -A && git commit -q -m "Change $n"
done
./calc.sh        # prints 5 — wrong!
```

Bisect ကို ဆိုးတဲ့ commit တစ်ခုနဲ့ ကောင်းတဲ့ commit တစ်ခု ပြောပြီး "ကောင်း" အတွက် 0 နဲ့၊ "ဆိုး" အတွက် 0 မဟုတ်တာနဲ့ ထွက်တဲ့ test command တစ်ခု ပေးပါ:

<!-- check: run -->
```bash
git bisect start HEAD good-version
git bisect run sh -c 'test "$(./calc.sh)" = 4'
```

```text
...
2b9e4d1 is the first bad commit
commit 2b9e4d1
    Change 5
bisect found first bad commit
```

<!-- check: run -->
```bash
git bisect reset          # go back to where you started
```

Test script မရှိရင် စစ်ပြီးတိုင်း `git bisect good` / `git bisect bad` နဲ့ အဆင့်တိုင်းကို လက်နဲ့ မှတ်ရပါလိမ့်မယ်။

## သမိုင်းကြောင်းထဲက file တစ်ခုကို ဖယ်ရှားခြင်း

500 MB video ဒါမှမဟုတ် password တစ်ခုကို commit လုပ်မိခဲ့လား? Commit အသစ်တစ်ခုမှာ ဖျက်ရုံနဲ့ မလုံလောက်ပါဘူး — သမိုင်းကြောင်းထဲမှာ ကျန်နေပါတယ်။

::: danger Secret ပေါက်ကြားသွားလား? အရင် revoke လုပ်ပါ
Password၊ API key ဒါမှမဟုတ် token တစ်ခုကို push လုပ်မိခဲ့ဖူးရင် ခိုးယူခံရပြီလို့ ယူဆပါ: သက်ဆိုင်တဲ့ service မှာ **ချက်ချင်း revoke/rotate လုပ်ပါ**။ သမိုင်းကြောင်းကို ရှင်းတာက ဒုတိယပါ — clone၊ fork နဲ့ cache တွေမှာ ရှိနှင့်ပြီး ဖြစ်နိုင်ပါတယ်။
:::

**Local မှာပဲ** commit လုပ်ထားရင် (push မလုပ်ရသေးရင်) ပြင်ရတာ လွယ်ပါတယ် — amend ဒါမှမဟုတ် rebase နဲ့ ဖယ်ပါ:

<!-- check: run -->
```bash
echo "API_KEY=abc123" > .env
git add .env && git commit -q -m "Add config"

git rm -q --cached .env              # stop tracking, keep the file on disk
echo ".env" >> .gitignore
git add .gitignore
git commit -q --amend -m "Add config (without secrets)"
git show --stat --oneline HEAD
```

မျှပြီးသား သမိုင်းကြောင်းအတွက် [git filter-repo](https://github.com/newren/git-filter-repo) (ခေတ်မီပြီး အကြံပြုထားတဲ့ tool) ကို သုံးပါ:

<!-- check: skip -->
```bash
pip install git-filter-repo
git filter-repo --path .env --invert-paths      # remove .env from every commit
git push --force --all                          # everyone must re-clone afterwards
```

ဒါက commit hash **တိုင်း** ကို ပြန်ရေးတာမို့ အဖွဲ့နဲ့ ညှိနှိုင်းပါ။ GitHub ရဲ့ **push protection** က secret တွေကို push မလုပ်ခင်ကတည်းက တားဆီးနိုင်ပါတယ် — repository ရဲ့ security setting မှာ ဖွင့်ပါ။

## အမြန် ကိုးကားချက်

| ပြဿနာ | ပြင်နည်း |
|---|---|
| Reset/rebase ပြီးနောက် commit တွေ ပျောက် | `git reflog` → `git reset --hard HEAD@{n}` |
| Branch ကို ဖျက်မိ | `git reflog` → `git branch name <hash>` |
| Branch မှားပေါ်မှာ commit လုပ်မိ | `git branch new` → `git reset --hard HEAD~1` → `git switch new` |
| မှားတဲ့ merge လုပ်နေဆဲ | `git merge --abort` |
| မှားတဲ့ rebase လုပ်နေဆဲ | `git rebase --abort` |
| မှားတဲ့ commit ကို push လုပ်ပြီးပြီ | `git revert <hash>` |
| တစ်ခုခုကို ပျက်စေခဲ့တဲ့ commit ကို ရှာ | `git bisect` |
| Secret ကို commit လုပ်မိ | **Revoke လုပ်ပါ**၊ ပြီးမှ amend (local) ဒါမှမဟုတ် `git filter-repo` (push လုပ်ပြီး) |
| "အကုန် ရှုပ်ပွသွားပြီ" | `git stash -u`၊ ပြီးရင် `git switch main && git reset --hard origin/main` (⚠️ local commit တွေကို လွှင့်ပစ်) |

## လေ့ကျင့်ခန်းများ

1. Commit ၃ ခု လုပ်ပြီး commit ၃ ခု နောက်ကို `--hard` reset လုပ်ကာ reflog ကိုသုံးပြီး ပြန်ယူပါ။
2. Commit တစ်ခုပါတဲ့ branch တစ်ခု ဆောက်ပြီး `-D` နဲ့ ဖျက်ကာ ပြန်ယူပါ။
3. Test က `go test ./...` (ဒါမှမဟုတ် `pytest`) ဖြစ်တဲ့ project တစ်ခုအတွက် `git bisect run` command တစ်ခု ရေးပါ။

## အဖြေများ

::: details အဖြေ ၁
<!-- check: run -->
```bash
git switch -q main
for n in a b c; do echo $n >> ex1.txt; git add .; git commit -q -m "ex1 $n"; done
git reset -q --hard HEAD~3
git reflog -4                  # HEAD@{1} is "commit: ex1 c"
git reset -q --hard 'HEAD@{1}'
git log --oneline -3
```
:::

::: details အဖြေ ၂
<!-- check: run -->
```bash
git switch -q -c temp
echo temp > temp.txt && git add . && git commit -q -m "Temp work"
git switch -q main
git branch -D temp
git branch temp "$(git reflog | grep 'Temp work' | head -1 | cut -d' ' -f1)"
git log --oneline -1 temp
```
:::

::: details အဖြေ ၃
<!-- check: skip -->
```bash
git bisect start <bad-commit> <good-commit>
git bisect run go test ./...        # or: git bisect run pytest -x
git bisect reset
```
Test command ရဲ့ exit code က ဆုံးဖြတ်ပါတယ်: 0 = ကောင်း၊ 1–127 = ဆိုး (125 = "ဒီ commit ကို test လုပ်လို့ မရဘူး၊ ကျော်ပါ")။
:::
