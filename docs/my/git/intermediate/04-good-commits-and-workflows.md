# Commit ကောင်းများနဲ့ အဖွဲ့ Workflow များ

Git က သမိုင်းကြောင်းကို ကိုယ်ကြိုက်သလို မှတ်တမ်းတင်ခွင့် ပေးပါတယ်။ **ဘယ်လို** commit နဲ့ branch လုပ်မလဲ သဘောတူထားတဲ့ အဖွဲ့တွေက တကယ်အသုံးဝင်တဲ့ သမိုင်းကြောင်း ရပါတယ်။

## Commit ကောင်းတစ်ခုမှာ ဘာတွေ ရှိရမလဲ?

1. **Logical ပြောင်းလဲမှု တစ်ခု။** "Fix login redirect" — "Fix login, update README, rename variables" မဟုတ်ပါ။ သေးငယ်ပြီး အာရုံစိုက်ထားတဲ့ commit တွေက review၊ revert နဲ့ နားလည်ရ လွယ်ပါတယ်။
2. **အလုပ်လုပ်တယ်။** `git bisect` (Advanced အဆင့်) လို tool တွေက သမိုင်းကြောင်းရဲ့ ဘယ်အမှတ်ကိုမဆို test လုပ်နိုင်အောင် commit တိုင်းက build ဖြစ်ပြီး test အောင်ရပါမယ်။
3. *ဘာ* နဲ့ *ဘာကြောင့်* ကို ရှင်းပြတဲ့ **ရှင်းလင်းတဲ့ message**။

## Commit message ရေးခြင်း

```text
Redirect to the previous page after login            ← subject: ≤ 50 chars, imperative

Users were always sent to the dashboard after logging in, even when
they had followed a link to a specific order. We now store the
requested URL in the session and redirect there after a successful
login, falling back to the dashboard.                ← body: why, wrapped at ~72 chars

Fixes #42                                            ← references
```

လက်တွေ့ စည်းမျဉ်းများ:

- Subject ကို အမိန့်ပေးသလို **imperative** ပုံစံနဲ့ ရေးပါ: "Add", "Fix", "Remove" — "Added" ဒါမှမဟုတ် "Fixes" မဟုတ်ပါ။ စစ်ဆေးနည်းကောင်း: *"If applied, this commit will **‹subject›**."*
- Subject ရဲ့ အဆုံးမှာ full stop မထည့်ပါနဲ့။
- Subject နဲ့ body ကြားမှာ စာကြောင်းလွတ် တစ်ကြောင်း ထားပါ။
- Body က **ဘာကြောင့်** ကို ရှင်းပြပါတယ် — diff က *ဘာ* ကို ပြပြီးသားပါ။

| ❌ | ✅ |
|---|---|
| `fix` | `Fix crash when the cart is empty` |
| `updates` | `Update Go to 1.24 and refresh dependencies` |
| `asdfgh` | `Add CSV export for orders` |
| `Fixed bug in login and also changed colors` | Commit နှစ်ခု: `Fix login redirect loop` + `Use brand colours on the login page` |

### Conventional Commits

Project အများအပြားက standard ရှေ့ဆက် ([conventionalcommits.org](https://www.conventionalcommits.org)) ကို သုံးပါတယ်:

```text
feat: add CSV export for orders
fix(auth): redirect to the previous page after login
docs: explain how to run the tests
refactor: extract price calculation into its own function
test: cover empty-cart checkout
chore: update dependencies
feat!: remove the v1 API        ← "!" marks a breaking change
```

ဒါဆိုရင် tool တွေက changelog တွေ ထုတ်ပေးပြီး နောက် semantic version ကို အလိုအလျောက် ရွေးပေးနိုင်ပါတယ် (`feat` → minor, `fix` → patch, `!` → major)။

## Branching workflow များ

### GitHub flow (ရိုးရှင်း — default ကောင်း)

```
main   ●───────●───────────●──────────●───▶   always deployable
        ╲     ╱ ╲         ╱
         ●───●   ●───●───●       short-lived feature branches + PRs
```

1. `main` က အမြဲ deploy လုပ်လို့ ရတယ်။
2. ပြောင်းလဲမှု တိုင်းအတွက် `main` ကနေ အဓိပ္ပာယ်ရှိတဲ့ နာမည်နဲ့ branch တစ်ခု ဆောက်ပါ။
3. Pull request ကို စောစော ဖွင့်ပါ၊ review ယူပါ၊ CI အောင်ရမယ်။
4. `main` ထဲ merge → deploy။

### Trunk-based development

GitHub flow လိုပါပဲ၊ ဒါပေမဲ့ branch တွေက နာရီပိုင်းကနေ တစ်ရက်နှစ်ရက်ပဲ သက်တမ်းရှိပြီး လူတိုင်းက `main` ("trunk") ထဲ အရမ်း မကြာခဏ ပေါင်းထည့်ပါတယ်။ မပြီးသေးတဲ့ feature တွေကို သက်တမ်းရှည် branch တွေအစား **feature flag** နောက်ကွယ်မှာ ဖုံးထားပါတယ်။ မြန်ဆန်ပြီး စဉ်ဆက်မပြတ် delivery အတွက် tech ကုမ္ပဏီကြီး အများအပြားက သုံးပါတယ်။

### Git flow (ပိုလေးလံ)

`main` (release များ)၊ `develop` (ပေါင်းစည်းမှု)၊ `feature/*`၊ `release/*` နဲ့ `hotfix/*` branch တွေ သီးခြားစီ ရှိပါတယ်။ အချိန်ဇယားနဲ့ version ပါတဲ့ release တွေရှိတဲ့ software (desktop app၊ version အများကြီး ထောက်ပံ့တဲ့ library) တွေနဲ့ သင့်တော်ပါတယ်။ Web project အများစုအတွက်တော့ လိုတာထက် လုပ်ထုံးလုပ်နည်း ပိုများပါတယ်။

::: tip အလုပ်ဖြစ်တဲ့ အရိုးရှင်းဆုံး workflow ကို ရွေးပါ
GitHub flow နဲ့ စပါ။ Version အများကြီးကို တပြိုင်နက် တကယ် ထိန်းသိမ်းရမှသာ release branch တွေ ထည့်ပါ။
:::

### Branch နာမည်ပေးခြင်း

တသမတ်တည်း နာမည်တွေက လူတိုင်းကို ကူညီပါတယ်: `feature/csv-export`, `fix/login-redirect`, `docs/api-examples`၊ မကြာခဏ issue နံပါတ်နဲ့: `fix/42-login-redirect`။

## Git hook များ: commit မလုပ်ခင် အလိုအလျောက် စစ်ဆေးမှုများ

**Hook** တွေက Git က သတ်မှတ်ထားတဲ့ အချိန်တွေမှာ run တဲ့ script တွေပါ။ `pre-commit` hook က formatter ဒါမှမဟုတ် test တွေကို run ပြီး fail ဖြစ်ရင် commit ကို **တားဆီး** နိုင်ပါတယ်၊ `commit-msg` hook က message format ကို စစ်နိုင်ပါတယ်။

<!-- check: run -->
```bash
mkdir hooks-demo && cd hooks-demo && git init -q

cat > .git/hooks/commit-msg <<'EOF'
#!/bin/sh
# Reject commit messages that don't follow Conventional Commits.
if ! head -1 "$1" | grep -qE '^(feat|fix|docs|refactor|test|chore)(\(.+\))?!?: .+'; then
    echo "✋ Commit message must look like 'feat: add something'" >&2
    exit 1
fi
EOF
chmod +x .git/hooks/commit-msg

echo "hello" > hello.txt && git add hello.txt
```

<!-- check: run, error -->
```bash
git commit -m "added stuff"
```

```text
✋ Commit message must look like 'feat: add something'
```

<!-- check: run -->
```bash
git commit -m "feat: add greeting file"
git log --oneline
```

`.git/hooks/` ထဲက file တွေကို commit လုပ်တာ ဒါမှမဟုတ် မျှတာ မရှိပါဘူး။ Hook တွေကို အဖွဲ့နဲ့ မျှသုံးဖို့ [pre-commit](https://pre-commit.com) (Python၊ ဘယ် language အတွက်မဆို ရ)၊ [Lefthook](https://github.com/evilmartians/lefthook) ဒါမှမဟုတ် Husky (JavaScript) လို tool ကို သုံးပါ — ပြီးတော့ `git commit --no-verify` နဲ့ ဘယ်သူမဆို local hook တွေကို ကျော်လို့ရတာမို့ CI မှာလည်း စစ်ဆေးမှု တူတူကို run ပါ။

## အသုံးဝင်တဲ့ alias များ

`~/.gitconfig` ထဲမှာ alias တွေနဲ့ ရိုက်ရတာ သက်သာအောင် လုပ်ပါ:

<!-- check: run -->
```bash
git config --global alias.st "status --short"
git config --global alias.lg "log --oneline --graph --all --decorate"
git config --global alias.last "log -1 --stat"
git st
git lg
```

## လေ့ကျင့်ခန်းများ

1. ဒီ commit message တွေကို လမ်းညွှန်ချက်အတိုင်း ပြန်ရေးပါ: `fixed stuff`, `Update`, `added new feature for users to be able to reset their password and also fixed typo`။
2. အဲဒီ သုံးခုကိုပဲ Conventional Commits အဖြစ် ရေးပါ။
3. လေးယောက်ပါတဲ့ ကိုယ့်အဖွဲ့က တစ်ရက်ကို အကြိမ်ကြိမ် deploy လုပ်တဲ့ web app တစ်ခု ဆောက်နေပါတယ်။ ဘယ် workflow ကို အကြံပြုမလဲ၊ ဘာကြောင့်လဲ?
4. Stage လုပ်ထားတဲ့ file တစ်ခုခုမှာ `TODO: remove` စာသား ပါရင် commit ကို ငြင်းပယ်တဲ့ `pre-commit` hook တစ်ခု ရေးပါ။

## အဖြေများ

::: details အဖြေ ၁
- `fixed stuff` → `Fix total price when a coupon is applied twice` (*ဘာ* ကို ပြင်ခဲ့လဲ တိတိကျကျ ပြောပါ)
- `Update` → `Update README with setup instructions`
- တတိယ တစ်ခုက အရာ နှစ်ခု လုပ်တယ် → commit နှစ်ခု: `Add password reset by email` နဲ့ `Fix typo on the signup page`
:::

::: details အဖြေ ၂
```text
fix(cart): apply each coupon only once
docs: add setup instructions to the README
feat(auth): add password reset by email
fix: correct typo on the signup page
```
:::

::: details အဖြေ ၃
**GitHub flow** (ဒါမှမဟုတ် trunk-based development): သက်တမ်းတို branch တွေ၊ ပြောင်းလဲမှုတိုင်းအတွက် review နဲ့ CI ပါတဲ့ PR၊ `main` ထဲ merge ပြီး `main` ကနေ deploy။ မကြာခဏ deploy လုပ်တာမို့ `develop` ဒါမှမဟုတ် release branch တွေ မလိုပါဘူး — နှေးအောင်ပဲ လုပ်ပါလိမ့်မယ်။ Merge မလုပ်ခင် CI အောင်ရအောင် `main` ကို ကာကွယ်ပါ။
:::

::: details အဖြေ ၄
<!-- check: run -->
```bash
cat > .git/hooks/pre-commit <<'EOF'
#!/bin/sh
if git diff --cached | grep -q '^+.*TODO: remove'; then
    echo "✋ Staged changes contain 'TODO: remove'" >&2
    exit 1
fi
EOF
chmod +x .git/hooks/pre-commit

echo "x = 1  # TODO: remove" > debug.py && git add debug.py
git commit -m "feat: add debug" && echo "should not get here" && exit 1 || echo "blocked ✅"

echo "x = 1" > debug.py && git add debug.py
git commit -q -m "feat: add config value" && echo "committed ✅"
```
`git diff --cached` က stage လုပ်ထားတာကို အတိအကျ ပြပါတယ်၊ `^+` က ထည့်ထားတဲ့ စာကြောင်းတွေကိုပဲ ကိုက်တာမို့ `TODO: remove` အဟောင်းကို ဖယ်တာကို ခွင့်ပြုထားဆဲပါ။
:::
