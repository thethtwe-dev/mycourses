# ပထမဆုံး Repository

Project သေးသေးလေး တစ်ခု ဆောက်ပြီး Git နဲ့ track လုပ်ကြရအောင်။ Terminal မှာ လိုက်လုပ်ပါ — ဒီစာမျက်နှာက command တိုင်းက အစဉ်လိုက် run ပါတယ်။

## git init — folder တစ်ခုကို စ track လုပ်ခြင်း

<!-- check: run -->
```bash
mkdir recipes
cd recipes
git init
```

```text
Initialized empty Git repository in /home/thet/recipes/.git/
```

Git က ဝှက်ထားတဲ့ `.git` folder တစ်ခု ဆောက်ပါတယ် — အဲဒါက repository တစ်ခုလုံးပါ: သမိုင်းကြောင်း၊ branch တွေနဲ့ setting တွေ။ `.git` ကို ဖျက်လိုက်ရင် folder က ရိုးရိုး folder တစ်ခု ပြန်ဖြစ်သွားပါတယ်။

## git status — ဘာဖြစ်နေလဲ?

File တစ်ခု ဆောက်ပြီး Git ကို မေးကြည့်ပါ:

<!-- check: run -->
```bash
echo "# Mohinga" > mohinga.md
echo "Fish soup with rice noodles." >> mohinga.md
git status
```

```text
On branch main

No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	mohinga.md

nothing added to commit but untracked files present (use "git add" to track)
```

**Untracked** ဆိုတာ Git က file ကို မြင်ပေမဲ့ track မလုပ်ရသေးတာပါ။ `git status` ကို မကြာခဏ run ပါ — ကိုယ်ဘယ်ရောက်နေလဲ၊ နောက် ဘာလုပ်လို့ရလဲ အမြဲ ပြောပြပါတယ်။

## git add — ပြောင်းလဲမှုတွေကို stage လုပ်ခြင်း

<!-- check: run -->
```bash
git add mohinga.md
git status --short
```

```text
A  mohinga.md
```

`A` = staging area ထဲ ထည့်ပြီး။ အသုံးဝင်တဲ့ ပုံစံကွဲများ:

```bash
git add file1 file2      # specific files
git add src/             # everything in a folder
git add .                # everything in the current folder (check `git status` first!)
git add -p               # choose individual changes interactively ("patch" mode)
```

## git commit — snapshot တစ်ခု သိမ်းခြင်း

<!-- check: run -->
```bash
git commit -m "Add mohinga recipe"
```

```text
[main (root-commit) 3f2a9c1] Add mohinga recipe
 1 file changed, 2 insertions(+)
 create mode 100644 mohinga.md
```

Commit တိုင်းက `3f2a9c1...` လို တစ်မူထူးခြားတဲ့ ID (**hash**) ကို ရပါတယ်။ ကိုယ့်ဟာက ကွဲပါလိမ့်မယ် — content၊ author နဲ့ အချိန်ကနေ တွက်ထုတ်တာမို့ပါ။

`-m` မပါရင် message ရှည်ရှည် ရေးလို့ရအောင် Git က editor ကို ဖွင့်ပေးပါတယ်။

## ပြင် → add → commit သံသရာ

<!-- check: run -->
```bash
echo "" >> mohinga.md
echo "## Ingredients" >> mohinga.md
echo "- catfish, lemongrass, banana stem" >> mohinga.md

echo "# Tea Leaf Salad" > lahpet.md

git status --short
```

```text
 M mohinga.md
?? lahpet.md
```

`M` = ပြင်ထားတယ်၊ `??` = untracked။ ဘာပြောင်းခဲ့လဲ အတိအကျ ကြည့်ကြရအောင်:

## git diff — ပြောင်းလဲမှုတွေကို ကြည့်ခြင်း

<!-- check: run -->
```bash
git diff
```

```diff
diff --git a/mohinga.md b/mohinga.md
--- a/mohinga.md
+++ b/mohinga.md
@@ -1,2 +1,5 @@
 # Mohinga
 Fish soup with rice noodles.
+
+## Ingredients
+- catfish, lemongrass, banana stem
```

`+` နဲ့ စတဲ့ စာကြောင်းတွေက ထည့်ထားတာ၊ `-` က ဖယ်ထားတာပါ။

| Command | ပြတာ |
|---|---|
| `git diff` | stage မလုပ်ရသေးတဲ့ ပြောင်းလဲမှုများ (working directory နဲ့ staging area) |
| `git diff --staged` | stage လုပ်ပြီးသား ပြောင်းလဲမှုများ (နောက် commit ထဲမှာ ပါမယ့်ဟာ) |
| `git diff main~1` | ရှေ့ commit ကတည်းက ပြောင်းခဲ့သမျှ |

Commit တစ်ခုချင်းမှာ ရည်ရွယ်ချက် တစ်ခုစီ ရှိအောင် ပြောင်းလဲမှု နှစ်ခုကို **သီးခြားစီ** commit လုပ်ပါ:

<!-- check: run -->
```bash
git add mohinga.md
git commit -m "List mohinga ingredients"

git add lahpet.md
git commit -m "Add tea leaf salad recipe"
```

## git log — သမိုင်းကြောင်းကို ဖတ်ခြင်း

<!-- check: run -->
```bash
git log --oneline
```

```text
a81c4d2 (HEAD -> main) Add tea leaf salad recipe
6be03f7 List mohinga ingredients
3f2a9c1 Add mohinga recipe
```

အသစ်ဆုံး အရင်။ `HEAD -> main` ဆိုတာ "ကိုယ်ဒီမှာ ရှိတယ်၊ `main` branch ပေါ်မှာ" လို့ ဆိုလိုပါတယ်။

```bash
git log                        # full details: author, date, message
git log -p                     # with the diff of each commit
git log --stat                 # which files changed, and how much
git log --oneline --graph      # a text graph — very useful once you have branches
git log -- mohinga.md          # only commits that touched this file
git show 6be03f7               # one commit in detail
```

## .gitignore — Git ဘယ်တော့မှ track မလုပ်သင့်တဲ့ file များ

တချို့ file တွေက repository ထဲမှာ မရှိသင့်ပါဘူး: secret တွေ၊ build output၊ dependency တွေ၊ editor setting တွေ။

<!-- check: run -->
```bash
cat > .gitignore <<'EOF'
# secrets
.env

# dependencies & build output
node_modules/
__pycache__/
*.pyc
dist/

# OS / editor junk
.DS_Store
.vscode/
EOF

echo "API_KEY=super-secret" > .env
git status --short
```

```text
?? .gitignore
```

`.env` မပေါ်ပါဘူး — ignore လုပ်ထားလို့ပါ။ အဖွဲ့ထဲက လူတိုင်း မျှသုံးနိုင်အောင် `.gitignore` ကိုယ်တိုင်ကို commit လုပ်ပါ:

<!-- check: run -->
```bash
git add .gitignore
git commit -m "Ignore secrets, dependencies and OS files"
```

::: danger Secret တွေကို ဘယ်တော့မှ commit မလုပ်ပါနဲ့
Git ထဲ commit လုပ်မိတဲ့ password၊ API key နဲ့ token တွေက file ကို ဖျက်ပြီးတောင် သမိုင်းကြောင်းထဲမှာ ကျန်နေပါတယ် — GitHub ပေါ်မှာ bot တွေက public repository တွေထဲက ပေါက်ကြားနေတဲ့ key တွေကို မိနစ်ပိုင်းအတွင်း ရှာဖွေနေပါတယ်။ ဖြစ်သွားရင် **key ကို ချက်ချင်း ပယ်ဖျက် (revoke) ပါ**၊ [အမှားတွေကနေ ပြန်ကောင်းအောင် လုပ်ခြင်း](../advanced/02-recovering-from-mistakes) ကို ကြည့်ပါ။
:::

[github/gitignore](https://github.com/github/gitignore) မှာ language တိုင်းအတွက် အသင့်လုပ်ထားတဲ့ `.gitignore` template တွေ ရှိပါတယ်။

## File တွေ ရွှေ့ခြင်းနဲ့ ဖျက်ခြင်း

ပြောင်းလဲမှုကို ကိုယ့်အစား stage လုပ်ပေးအောင် Git ရဲ့ version တွေကို သုံးပါ:

<!-- check: run -->
```bash
git mv lahpet.md tea-leaf-salad.md
git status --short
git commit -m "Rename lahpet.md to tea-leaf-salad.md"
```

```text
R  lahpet.md -> tea-leaf-salad.md
```

`git rm file` က file ကို ဖျက်ပြီး ဖျက်တာကို stage လုပ်ပါတယ်။ `git rm --cached file` က file ကို track လုပ်တာ ရပ်ပေမဲ့ disk ပေါ်မှာ ထားပါတယ် — ignore လုပ်ဖို့ မေ့သွားတဲ့အခါ အသုံးဝင်ပါတယ်။

## လေ့ကျင့်ခန်းများ

1. `notes` လို့ခေါ်တဲ့ repository အသစ်တစ်ခု ဆောက်ပြီး `README.md` ထည့်ကာ ပထမဆုံး commit လုပ်ပါ။
2. README ကို ပြင်ပြီး file နောက်တစ်ခု ထည့်ပါ။ ပြောင်းလဲမှုတွေကို `git status` နဲ့ `git diff` နဲ့ ကြည့်ပြီး commit **နှစ်ခု** သီးခြားစီ လုပ်ပါ။
3. သမိုင်းကြောင်းကို တစ်ကြောင်းတည်း log အဖြစ် ပြပြီး `README.md` ကို ထိခဲ့တဲ့ commit တွေကိုပဲ ပြပါ။
4. `secret.txt` file တစ်ခု ဆောက်ပြီး Git က ignore လုပ်ကြောင်း သေချာပါစေ။

## အဖြေများ

::: details အဖြေ ၁
<!-- check: run -->
```bash
cd ..               # leave the recipes folder
mkdir notes && cd notes
git init
echo "# My notes" > README.md
git add README.md
git commit -m "Add README"
```
:::

::: details အဖြေ ၂
<!-- check: run -->
```bash
echo "Things I learned about Git." >> README.md
echo "- git add stages changes" > git.md
git status --short      #  M README.md  /  ?? git.md
git diff                # shows the new README line

git add README.md
git commit -m "Describe what the notes are about"
git add git.md
git commit -m "Start Git notes"
```
:::

::: details အဖြေ ၃
<!-- check: run -->
```bash
git log --oneline
git log --oneline -- README.md
```

```text
d41e2a0 Describe what the notes are about
5c8b1f3 Add README
```
:::

::: details အဖြေ ၄
<!-- check: run -->
```bash
echo "secret.txt" >> .gitignore
echo "password123" > secret.txt
git status --short            # only .gitignore shows up, not secret.txt
git check-ignore -v secret.txt
git add .gitignore && git commit -m "Ignore secret.txt"
```

```text
.gitignore:1:secret.txt	secret.txt
```

`git check-ignore -v` က file တစ်ခုကို **ဘယ်စည်းမျဉ်း** က ignore လုပ်နေလဲ ပြောပြပါတယ် — `.gitignore` ကို debug လုပ်ဖို့ အရမ်းကောင်းပါတယ်။
:::
