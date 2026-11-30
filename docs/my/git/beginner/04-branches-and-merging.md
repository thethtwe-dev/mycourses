# Branch နဲ့ Merge များ

**Branch** ဆိုတာ သီးခြား အလုပ်လမ်းကြောင်း တစ်ခုပါ။ `main` ကို တည်ငြိမ်အောင် ထားရင်း branch ပေါ်မှာ feature တစ်ခု တည်ဆောက်တာ ဒါမှမဟုတ် စမ်းသပ်မှု လုပ်တာ လုပ်နိုင်ပါတယ် — အဆင်သင့်ဖြစ်ရင် ပြန် merge လုပ်ပါ။

```
main      A───B───────────M        M = merge commit
               ╲         ╱
feature         C───D───E
```

Git မှာ branch တွေက အရမ်းသက်သာပါတယ်: branch ဆိုတာ commit တစ်ခုရဲ့ hash ပါတဲ့ file သေးသေးလေး တစ်ခုပါပဲ။ ဆောက်တာ ချက်ချင်းပါ။

## Setup

<!-- check: run -->
```bash
mkdir shop && cd shop && git init -q
echo "Products: tea" > products.txt
git add . && git commit -q -m "Initial products"
```

## Branch ဆောက်ခြင်းနဲ့ ပြောင်းခြင်း

<!-- check: run -->
```bash
git branch                       # list branches; * marks the current one
git switch -c add-coffee         # create a new branch AND switch to it
git branch
```

```text
* main
Switched to a new branch 'add-coffee'
* add-coffee
  main
```

ပထမ `git branch` က `main` ကိုပဲ ပြပါတယ်၊ `git switch -c` ပြီးနောက် `*` က branch အသစ်ဆီ ရွှေ့သွားပါတယ်။ (Tutorial အဟောင်းတွေက အတူတူပဲ လုပ်တဲ့ `git checkout -b` ကို သုံးပါတယ်။)

Branch ပေါ်မှာ အလုပ်လုပ်ပါ:

<!-- check: run -->
```bash
echo "Products: tea, coffee" > products.txt
git commit -q -am "Add coffee"
git log --oneline --all --graph
```

```text
* 5d1e0b2 (HEAD -> add-coffee) Add coffee
* 1c9a7f3 (main) Initial products
```

`main` က မရွေ့ပါဘူး။ ပြန်ပြောင်းလိုက်ရင် file ကလည်း ပြန်ပြောင်းသွားပါတယ်:

<!-- check: run -->
```bash
git switch main
cat products.txt
```

```text
Products: tea
```

## Merge လုပ်ခြင်း

### Fast-forward merge

Branch စကတည်းက `main` မှာ commit အသစ် မရှိရင် Git က `main` ကို ရှေ့ကို ရွှေ့လိုက်ရုံပါပဲ:

<!-- check: run -->
```bash
git merge add-coffee
```

```text
Updating 1c9a7f3..5d1e0b2
Fast-forward
 products.txt | 2 +-
```

```
before:  main ─ A               after:  A ─ B   ← main, add-coffee
                 ╲
                  B ← add-coffee
```

Merge ပြီးတာနဲ့ branch ကို ဖျက်ပါ:

<!-- check: run -->
```bash
git branch -d add-coffee
```

### Three-way merge

Branch **နှစ်ခုလုံး** မှာ commit အသစ်တွေ ရှိရင် Git က သူတို့ကို ပေါင်းတဲ့ **merge commit** တစ်ခု ဆောက်ပါတယ်:

<!-- check: run -->
```bash
git switch -c add-prices
echo "Prices: tea 1500" > prices.txt
git add prices.txt && git commit -q -m "Add prices"

git switch main
echo "Opening hours: 9-18" > hours.txt
git add hours.txt && git commit -q -m "Add opening hours"

git merge --no-edit add-prices
git log --oneline --graph
```

```text
*   8a2c6d1 Merge branch 'add-prices'
|\
| * 3f9e2b7 Add prices
* | 7b14c05 Add opening hours
|/
* 5d1e0b2 Add coffee
* 1c9a7f3 Initial products
```

Branch တွေက **မတူတဲ့ file တွေ** ကို ပြောင်းခဲ့တာမို့ Git က အလိုအလျောက် ပေါင်းပေးပါတယ်။

## Merge conflict များ

Branch နှစ်ခုလုံးက file တစ်ခုရဲ့ **စာကြောင်း တူတူ** ကို ပြောင်းခဲ့ရင် **conflict** ဖြစ်ပါတယ်။ ဘယ် version ကို လိုချင်လဲ Git က မသိနိုင်တာမို့ ကိုယ့်ကို မေးပါတယ်။

<!-- check: run -->
```bash
git switch -c rename-tea
echo "Products: green tea, coffee" > products.txt
git commit -q -am "Rename tea to green tea"

git switch main
echo "Products: tea, coffee, juice" > products.txt
git commit -q -am "Add juice"
```

<!-- check: run, error -->
```bash
git merge rename-tea
```

```text
Auto-merging products.txt
CONFLICT (content): Merge conflict in products.txt
Automatic merge failed; fix conflicts and then commit the result.
```

Git က file ထဲမှာ conflict ကို အမှတ်အသား လုပ်ပါတယ်:

<!-- check: run -->
```bash
cat products.txt
```

```text
<<<<<<< HEAD
Products: tea, coffee, juice
=======
Products: green tea, coffee
>>>>>>> rename-tea
```

- `<<<<<<< HEAD` နဲ့ `=======` ကြား: **ကိုယ့်** လက်ရှိ branch (`main`) ရဲ့ version
- `=======` နဲ့ `>>>>>>>` ကြား: merge လုပ်နေတဲ့ branch ရဲ့ version

### ဖြေရှင်းခြင်း

1. File ကို လိုချင်တဲ့ ရလဒ်အတိုင်း ပြင်ပြီး **အမှတ်အသားတွေကို ဖျက်ပါ**။
2. ဖြေရှင်းပြီးကြောင်း မှတ်ဖို့ file ကို `git add` လုပ်ပါ။
3. Merge ကို အဆုံးသတ်ဖို့ `git commit` လုပ်ပါ။

<!-- check: run -->
```bash
echo "Products: green tea, coffee, juice" > products.txt   # keep both ideas
git add products.txt
git commit --no-edit
git log --oneline -1
```

```text
f2b0d39 Merge branch 'rename-tea'
```

::: tip Conflict တွေက ပုံမှန်ပါ
သူတို့က error မဟုတ်ပါဘူး — Git ဆီက မေးခွန်းတစ်ခုပါပဲ။ VS Code လို editor တွေက conflict တစ်ခုချင်းရဲ့ အပေါ်မှာ **Accept Current / Accept Incoming / Accept Both** ခလုတ်တွေ ပြပေးပါတယ်။ ရှုပ်သွားရင် `git merge --abort` က အားလုံးကို merge မလုပ်ခင်အတိုင်း ပြန်ထားပေးပါတယ်။
:::

Conflict နည်းနည်းပဲ ဖြစ်အောင်:

- ကွာခြားချက်တွေ သေးနေအောင် `main` ကို ကိုယ့် branch ထဲ **မကြာခဏ** merge (ဒါမှမဟုတ် rebase) လုပ်ပါ။
- Branch တွေကို **သက်တမ်းတို** အောင် ထားပါ — ပတ်နဲ့ချီ မဟုတ်ဘဲ ရက်နဲ့ချီ။
- Format ပြောင်းလဲမှုတွေ တစ်ခုနဲ့တစ်ခု မတိုက်မိအောင် code format (`go fmt`, `black`, Prettier) ကို သဘောတူထားပါ။

## Branch command အနှစ်ချုပ်

```bash
git branch                 # list local branches
git branch -a              # include remote branches
git switch name            # go to a branch
git switch -c name         # create and go
git merge name             # merge `name` into the current branch
git branch -d name         # delete (only if merged)
git branch -D name         # force delete (unmerged work is lost!)
git branch -m old new      # rename
```

## လေ့ကျင့်ခန်းများ

1. `add-juice` branch တစ်ခု ဆောက်ပြီး commit တစ်ခု ထည့်ကာ `main` ထဲ fast-forward merge လုပ်ပါ။
2. Three-way merge လိုတဲ့ အခြေအနေ (branch နှစ်ခုလုံး မတူတဲ့ file တွေကို commit လုပ်) တစ်ခု ဖန်တီးပြီး merge လုပ်ပါ။
3. ရည်ရွယ်ချက်ရှိရှိ conflict တစ်ခု ဖြစ်အောင် လုပ်ပြီး conflict အမှတ်အသားတွေကို ကြည့်ကာ `git merge --abort` နဲ့ merge ကို ဖျက်သိမ်းပါ။
4. `main` ထဲ merge ပြီးသား branch တွေကို စာရင်းပြုစုပြီး ဖျက်ပါ။

## အဖြေများ

::: details အဖြေ ၁
<!-- check: run -->
```bash
git switch -c add-juice
echo "Juice: mango, lime" > juice.txt
git add juice.txt && git commit -q -m "Add juice menu"
git switch main
git merge add-juice              # "Fast-forward"
git branch -d add-juice
```
:::

::: details အဖြေ ၂
<!-- check: run -->
```bash
git switch -c add-snacks
echo "Snacks: chips" > snacks.txt
git add . && git commit -q -m "Add snacks"

git switch main
echo "Contact: shop@example.com" > contact.txt
git add . && git commit -q -m "Add contact"

git merge --no-edit add-snacks   # creates a merge commit
git log --oneline --graph -4
```
:::

::: details အဖြေ ၃
<!-- check: run -->
```bash
git switch -c conflict-demo
echo "Opening hours: 8-20" > hours.txt && git commit -q -am "Longer hours"
git switch main
echo "Opening hours: 10-17" > hours.txt && git commit -q -am "Shorter hours"
git merge conflict-demo || true   # conflict!
grep -c "<<<<<<<" hours.txt       # the markers are there
git merge --abort                 # back to before the merge
git status --short                # clean
```
:::

::: details အဖြေ ၄
<!-- check: run -->
```bash
git branch --merged main
git branch --merged main | grep -v -E '^\*|main$' | xargs -r git branch -d
git branch
```
`git branch --merged` က commit အားလုံး `main` ထဲမှာ ရှိနေပြီဖြစ်တဲ့ branch တွေကို စာရင်းပြပါတယ် — ဖျက်လို့ ဘေးကင်းပါတယ်။ (`conflict-demo` ကတော့ ဘယ်တော့မှ merge မလုပ်ခဲ့လို့ ကျန်နေပါတယ်။)
:::
