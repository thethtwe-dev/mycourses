# Pull Request နဲ့ Code Review

အဖွဲ့လိုက် အလုပ်လုပ်တဲ့အခါ `main` ကို တိုက်ရိုက် push လုပ်တာ ရှားပါတယ်။ အဲဒီအစား branch တစ်ခု push လုပ်ပြီး **pull request** (PR) ဖွင့်ပါတယ် — *"ဒီပြောင်းလဲမှုတွေကို review လုပ်ပြီး main ထဲ merge လုပ်ပေးပါ"* လို့ ပြောတဲ့ အဆိုပြုချက် တစ်ခုပါ။

```
 1. branch      2. commits      3. push       4. open PR      5. review       6. merge
 main ──┐       ●──●──●         origin/       "Add login"     comments,       into main,
        └──▶ feature            feature       description     CI checks ✅    delete branch
```

PR က အဖွဲ့ကို ဒါတွေ ပေးပါတယ်:

- **Code review** — merge မလုပ်ခင် နောက်တစ်ယောက်က ပြောင်းလဲမှုကို ဖတ်ပါတယ်
- **အလိုအလျောက် စစ်ဆေးမှု** — PR တိုင်းမှာ test နဲ့ linter တွေ run ပါတယ် ([GitHub Actions](../advanced/03-github-actions) ကို ကြည့်ပါ)
- **ဆွေးနွေးမှု** — မေးခွန်းတွေနဲ့ ဆုံးဖြတ်ချက်တွေကို code ဘေးမှာ မှတ်တမ်းတင်ပါတယ်
- **သမိုင်းကြောင်း** — လပေါင်းများစွာ ကြာပြီးနောက် ပြောင်းလဲမှုကို *ဘာကြောင့်* လုပ်ခဲ့လဲ ရှာလို့ ရပါတယ်

## Workflow ကို အဆင့်ဆင့်

<!-- check: skip -->
```bash
git switch main
git pull                                  # start from the latest main
git switch -c fix-login-redirect          # 1. a branch for one change

# ... edit code, run tests ...
git add -A
git commit -m "Redirect to the previous page after login"   # 2. commit(s)

git push -u origin fix-login-redirect     # 3. push the branch
```

4. GitHub က **"Compare & pull request"** banner တစ်ခု ပြပါတယ် — ဒါမှမဟုတ် CLI ကို သုံးပါ:

<!-- check: skip -->
```bash
gh pr create --title "Redirect to the previous page after login" \
             --body "Fixes #42. Users were always sent to the dashboard."
```

5. အဖွဲ့ဝင်တွေ review လုပ်ပြီး CI run ပါတယ်။ Feedback ကို ဖြေရှင်းဖို့ **branch တူတူ** ကို commit ထပ် push လုပ်ပါ — PR က အလိုအလျောက် update ဖြစ်ပါတယ်။

6. Approve ရပြီး အစိမ်းရောင် ဖြစ်တဲ့အခါ **Merge** ကို နှိပ် (ဒါမှမဟုတ် `gh pr merge`) ပြီး ရှင်းလင်းပါ:

<!-- check: skip -->
```bash
git switch main
git pull
git branch -d fix-login-redirect
```

## Pull request ကောင်းကောင်း ရေးခြင်း

**ခေါင်းစဉ်:** ဘာလုပ်လဲ၊ စကားလုံး အနည်းငယ်နဲ့ — `Add CSV export to the orders page`

**ဖော်ပြချက်:**

```md
## What
Adds an "Export CSV" button to the orders page.

## Why
Customer support exports orders weekly by copy-pasting (#118).

## How
- New `/orders/export` endpoint that streams CSV
- Reuses the existing order filters

## Testing
- Unit tests for the CSV writer
- Tried with 10,000 orders locally: 0.4 s

## Screenshots
(before / after)
```

::: tip PR တွေကို သေးသေး ထားပါ
စာကြောင်း ၁၀၀ PR က မိနစ် ၁၀ အတွင်း သေချာ review ခံရပါတယ်။ စာကြောင်း ၂,၀၀၀ PR ကတော့ အမြန် scroll လုပ်ပြီး "LGTM 👍" ပဲ ရပါတယ်။ Feature ကြီးတွေကို သူ့ဘာသာ အဓိပ္ပာယ်ရှိတဲ့ PR အများကြီးအဖြစ် ခွဲပါ။
:::

ဖော်ပြချက်ထဲမှာ `Fixes #42` ဒါမှမဟုတ် `Closes #42` လို့ ရေးထားရင် PR merge လုပ်တဲ့အခါ issue #42 ကို အလိုအလျောက် ပိတ်ပေးပါတယ်။

## Code ကို review လုပ်ခြင်း

Reviewer အနေနဲ့ ဒါတွေကို ရှာပါ:

1. **မှန်ကန်မှု** — ပြောထားတာကို လုပ်လား? Edge case တွေ? Error ကိုင်တွယ်ပုံ?
2. **Test များ** — အပြုအမူအသစ်ကို test လုပ်ထားလား?
3. **ဖတ်ရလွယ်မှု** — ၆ လကြာရင် ဒါကို နားလည်ပါ့မလား?
4. **ဒီဇိုင်း** — codebase ရဲ့ ကျန်တာနဲ့ ကိုက်လား?
5. **လုံခြုံရေး** — user input၊ SQL injection၊ code ထဲက secret တွေ?

ကြင်ကြင်နာနာနဲ့ တိတိကျကျ ပြောပါ။ လူကို မဟုတ်ဘဲ code ကို comment ပေးပြီး *ဘာကြောင့်* လဲ ရှင်းပြပါ:

| ❌ | ✅ |
|---|---|
| "ဒါ မှားနေတယ်။" | "`items` ဗလာဖြစ်ရင် ဒါ crash ဖြစ်ပါလိမ့်မယ် — `items[0]` က `IndexError` ထုတ်ပါတယ်။ စောစော return ပြန်လို့ ရမလား?" |
| "Map ကို သုံး။" | "List ထဲမှာ user တွေကို ရှာတာက request တစ်ခုကို O(n) ပါ။ id ကို key လုပ်ထားတဲ့ `dict` က O(1) ဖြစ်စေပါလိမ့်မယ်။ အရေးတကြီး မဟုတ်ပါဘူး။" |

မဖြစ်မနေ မဟုတ်တဲ့ အကြံပြုချက်တွေကို **nit:** နဲ့ စပါ ("nit: ဒီ variable နာမည်က ပိုရှင်းနိုင်တယ်")၊ ဒါမှ ရေးသူက ဘာက ပိတ်ဆို့နေလဲ၊ ဘာက မဟုတ်လဲ သိမှာပါ။ ကောင်းတဲ့ အရာတွေကိုလည်း ထောက်ပြပါ!

GitHub ပေါ်မှာ reviewer တွေက **Comment**, **Approve** ဒါမှမဟုတ် **Request changes** လုပ်နိုင်ပြီး ရေးသူက တစ်ချက်နှိပ်ရုံနဲ့ apply လုပ်နိုင်တဲ့ code ပြောင်းလဲမှု အတိအကျကို အကြံပြုနိုင်ပါတယ်။

## GitHub ပေါ်က merge ရွေးချယ်စရာများ

| ခလုတ် | ရလဒ် | ဘယ်အချိန် သုံးမလဲ |
|---|---|---|
| **Create a merge commit** | Commit အားလုံး + merge commit တစ်ခု | Branch သမိုင်းကြောင်း အပြည့်အစုံ လိုချင်ရင် |
| **Squash and merge** | Commit အားလုံးကို main ပေါ်မှာ commit **တစ်ခုတည်း** အဖြစ် ပေါင်း | အဖွဲ့အများစုရဲ့ default: main သန့်ရှင်းပြီး PR တစ်ခုကို commit တစ်ခု |
| **Rebase and merge** | Commit တွေကို main ပေါ် ပြန်ထပ်၊ merge commit မရှိ | Commit တွေက သန့်ရှင်းပြီး အဓိပ္ပာယ်ရှိပြီးသား ဆိုရင် |

## main ကို ကာကွယ်ခြင်း

Repository **Settings → Branches → Branch protection rules** (ဒါမှမဟုတ် **Rulesets**) မှာ `main` အတွက် ဒါတွေကို လိုအပ်ချက်အဖြစ် သတ်မှတ်နိုင်ပါတယ်:

- merge မလုပ်ခင် pull request (တိုက်ရိုက် push မရ)
- approve လုပ်တဲ့ review အနည်းဆုံး ၁ ခု
- status check (CI) တွေ အောင်ရမယ်
- merge မလုပ်ခင် branch တွေ နောက်ဆုံးအခြေအနေ ဖြစ်ရမယ်

ဒါက "main က အမြဲ အလုပ်လုပ်တယ်" ကို မျှော်လင့်ချက် မဟုတ်ဘဲ စည်းမျဉ်း ဖြစ်စေပါတယ်။

## Fork များ: တခြားသူရဲ့ project ကို ပါဝင်ကူညီခြင်း

ကိုယ်မပိုင်တဲ့ repository တွေကို branch push လုပ်လို့ မရပါဘူး။ အဲဒီအစား:

1. Repository ကို **fork** လုပ်ပါ — GitHub ပေါ်က ကိုယ်ပိုင် copy။
2. **ကိုယ့် fork** ကို clone လုပ်ပြီး branch ဆောက်ကာ ကိုယ့် fork ကို push လုပ်ပါ။
3. ကိုယ့် fork ရဲ့ branch ကနေ မူရင်း repository ဆီ PR ဖွင့်ပါ။

ကိုယ့် fork ကို မူရင်း (**upstream** လို့ ခေါ်) နဲ့ update ဖြစ်နေအောင် ထားပါ:

<!-- check: skip -->
```bash
git remote add upstream https://github.com/original-owner/project.git
git fetch upstream
git switch main
git merge upstream/main
git push
```

Project ရဲ့ `CONTRIBUTING.md` ကို အရင်ဖတ်ပါ — code style၊ test နဲ့ commit message အတွက် သူတို့ စည်းမျဉ်းတွေကို ရှင်းပြထားပါတယ်။

## Issue များ

**Issue** တွေက bug၊ feature တောင်းဆိုမှုနဲ့ task တွေကို မှတ်တမ်းတင်ပါတယ်။ Bug report ကောင်းတစ်ခုမှာ ဒါတွေ ပါပါတယ်: ဘာလုပ်ခဲ့လဲ၊ ဘာကို မျှော်လင့်ခဲ့လဲ၊ အဲဒီအစား ဘာဖြစ်ခဲ့လဲ၊ version/environment။ Label (`bug`, `good first issue`)၊ assignee နဲ့ milestone တွေက သူတို့ကို စီစဉ်ဖို့ ကူညီပါတယ်။ Open-source project အများအပြားက စတင်သူတွေအတွက် သင့်တော်တဲ့ issue တွေကို **good first issue** လို့ tag လုပ်ထားပါတယ် — ပထမဆုံး ပါဝင်ကူညီမှု လုပ်ဖို့ အကောင်းဆုံး နည်းလမ်းပါ။

## လေ့ကျင့်ခန်းများ

1. ဒီပြောင်းလဲမှုအတွက် PR ခေါင်းစဉ်နဲ့ ဖော်ပြချက် ရေးပါ: *"@" မပါတဲ့ email တွေကို error message နဲ့ ငြင်းပယ်အောင် signup form မှာ input validation ထည့်ခဲ့တယ်။*
2. ဒီ review comment ကို ပိုအသုံးဝင်အောင် ပြန်ရေးပါ: *"Variable နာမည်တွေ ညံ့တယ်။"*
3. ကိုယ့်အဖွဲ့က `main` ပေါ်က ပြောင်းလဲမှုတိုင်းကို review နဲ့ test လုပ်စေချင်ပါတယ်။ ဘယ် branch protection setting တွေကို ဖွင့်မလဲ?
4. GitHub ပေါ်မှာ public repository သေးသေးလေး တစ်ခုကို fork လုပ်ပြီး branch ဆောက်ကာ README ကို ပြင်ပြီး **ကိုယ့် fork ရဲ့ main ဆီ** pull request ဖွင့်ပါ (ဒါမှ ဘယ်သူ့ကိုမှ မနှောင့်ယှက်ဘဲ လေ့ကျင့်နိုင်မှာပါ)။

## အဖြေများ

::: details အဖြေ ၁
**ခေါင်းစဉ်:** `Validate email format on the signup form`

```md
## What
Rejects signup emails that don't contain "@", showing "Please enter a valid email address".

## Why
We had ~40 accounts last month with typos like "su.gmail.com" that could never receive the confirmation email.

## Testing
- Added tests for valid, missing "@", and empty emails
- Checked the error message appears in the form manually
```
:::

::: details အဖြေ ၂
> "`d`, `tmp` နဲ့ `x2` ဆိုတဲ့ နာမည်တွေက ဒီ function ကို လိုက်ဖတ်ရ ခက်စေပါတယ်။ `orders_by_day`, `current_total` နဲ့ `discount_rate` လိုမျိုးဆိုရင် စာကြောင်း ၁၂ က comment မလိုဘဲ ရည်ရွယ်ချက် ရှင်းသွားပါလိမ့်မယ်။ ဘယ်လို ထင်လဲ?"

**ဘယ်နေရာ**၊ **ဘာကြောင့် အရေးကြီးလဲ** ကို ပြောပြီး **တိကျတဲ့ အကြံပြုချက်** ကို အမိန့်ပေးတာမျိုး မဟုတ်ဘဲ မေးခွန်းအနေနဲ့ ပေးပါတယ်။
:::

::: details အဖြေ ၃
- ✅ Require a pull request before merging
- ✅ Require approvals: 1 (အရေးကြီးတဲ့ code အတွက် 2)
- ✅ Dismiss stale approvals when new commits are pushed
- ✅ Require status checks to pass (ကိုယ့် CI job ကို ရွေးပါ၊ ဥပမာ `check`)
- ✅ Require branches to be up to date before merging
- ✅ Do not allow bypassing the above settings (admin တွေကိုလည်း သက်ရောက်)
:::

::: details အဖြေ ၄
<!-- check: skip -->
```bash
gh repo fork owner/small-repo --clone
cd small-repo
git switch -c improve-readme
echo "Practice edit" >> README.md
git commit -am "Add a practice line to the README"
git push -u origin improve-readme
gh pr create --repo YOUR-USERNAME/small-repo --base main --title "Practice PR" --body "Learning pull requests"
```
:::
