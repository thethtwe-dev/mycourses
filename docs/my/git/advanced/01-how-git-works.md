# Git အတွင်းပိုင်း ဘယ်လို အလုပ်လုပ်လဲ

`.git` ထဲမှာ ဘာရှိလဲ မြင်လိုက်ရင် Git က မှော်ပညာလို သိပ်မခံစားရတော့ပါဘူး။ ရိုးရှင်းပြီး လှပတဲ့ ဒီဇိုင်းပါ: **object database** တစ်ခုနဲ့ **pointer** အနည်းငယ်။

## Content-addressed storage

Git က အရာအားလုံးကို **object** တွေအဖြစ် သိမ်းပြီး **သူတို့ content ရဲ့ SHA-1 hash** နဲ့ နာမည်ပေးပါတယ်။ Content တူရင် hash အမြဲ တူပြီး byte တစ်ခုတည်း ပြောင်းရင်တောင် လုံးဝ မတူတဲ့ hash ရပါတယ်။

<!-- check: run -->
```bash
mkdir internals && cd internals && git init -q
echo "hello" | git hash-object --stdin
```

```text
ce013625030ba8dba906f756967f9e9ca394464a
```

အဲဒီ hash က ကမ္ဘာပေါ်က ကွန်ပျူတာတိုင်းမှာ တူပါတယ် — စမ်းကြည့်ပါ။ ဒါကြောင့် Git က data ပျက်စီးမှုကို ရှာတွေ့နိုင်ပြီး repository နှစ်ခုက တစ်ခုနဲ့တစ်ခု ဘယ် object တွေ မရှိလဲ မြန်မြန် သိနိုင်တာပါ။

## Object အမျိုးအစား လေးမျိုး

| Object | သိမ်းတာ | ဆင်တူတာ... |
|---|---|---|
| **blob** | File တစ်ခုရဲ့ content (နာမည် မပါ!) | file data |
| **tree** | နာမည် → blob နဲ့ sub-tree တွေရဲ့ list | directory |
| **commit** | Tree (snapshot) + parent(s) + author + message | သိမ်းထားတဲ့ version |
| **tag** | Commit ကို ညွှန်တဲ့ နာမည် + message (annotated tag များ) | label |

Commit တစ်ခု လုပ်ပြီး သူ့ object တွေကို ကြည့်ကြရအောင်:

<!-- check: run -->
```bash
mkdir docs
echo "hello" > greeting.txt
echo "# Docs" > docs/index.md
git add . && git commit -q -m "First commit"

git cat-file -t HEAD          # type of the object HEAD points to
git cat-file -p HEAD          # pretty-print its contents
```

```text
commit
tree 8f4b1a2c3d...
author Thet Htwe <thet@example.com> 1748751600 +0630
committer Thet Htwe <thet@example.com> 1748751600 +0630

First commit
```

Commit က သေးသေးလေးပါ: **tree** ကို ညွှန်တဲ့ pointer၊ author အချက်အလက်နဲ့ message။ Tree ကို လိုက်ကြည့်ပါ:

<!-- check: run -->
```bash
git cat-file -p 'HEAD^{tree}'
```

```text
040000 tree 2a5f...    docs
100644 blob ce01362503... greeting.txt
```

`greeting.txt` ရဲ့ blob က `ce01362...` ဖြစ်တာ သတိပြုပါ — အပေါ်မှာ "hello" အတွက် တွက်ခဲ့တဲ့ hash တူတူပါပဲ။

<!-- check: run -->
```bash
git cat-file -p ce013625030ba8dba906f756967f9e9ca394464a
```

```text
hello
```

ဒါကြောင့် commit ဆိုတာ ပြောင်းလဲမှု list မဟုတ်ဘဲ project တစ်ခုလုံးရဲ့ **snapshot** ပါ:

```
 commit ─────▶ tree (/)
   │             ├── greeting.txt ──▶ blob "hello"
   │             └── docs/ ─────────▶ tree
   │                                   └── index.md ──▶ blob "# Docs"
   ▼
 parent commit ─▶ tree ...
```

### Snapshot တွေက သက်သာပါတယ်

File မပြောင်းရင် tree အသစ်က **blob တူတူ** ကိုပဲ ညွှန်ပါတယ် — ဘာမှ copy မကူးပါဘူး။ `greeting.txt` ကိုပဲ ပြောင်းတဲ့ ဒုတိယ commit တစ်ခု လုပ်ပါ:

<!-- check: run -->
```bash
echo "hello again" > greeting.txt
git commit -q -am "Change greeting"

git rev-parse 'HEAD:docs'      # the docs/ tree in the new commit
git rev-parse 'HEAD~1:docs'    # the docs/ tree in the previous commit
```

စာကြောင်း နှစ်ကြောင်းလုံးက **hash တူ** ကို print ထုတ်ပါတယ်: မပြောင်းတဲ့ `docs/` folder ကို snapshot နှစ်ခုကြား မျှသုံးထားပါတယ်။

Diff (`git diff`, `git show`) တွေကို snapshot တွေကို နှိုင်းယှဉ်ပြီး ချက်ချင်း တွက်ပါတယ်။ အတွင်းပိုင်းမှာ Git က နေရာသက်သာအောင် ဆင်တူတဲ့ object တွေကို **packfile** တွေအဖြစ်လည်း ချုံ့ပါတယ်။

## Commit တွေက graph တစ်ခု ဖွဲ့ပါတယ်

Commit တစ်ခုချင်းက သူ့ parent ရဲ့ hash ကို သိမ်းပါတယ် (merge commit အတွက် နှစ်ခု)။ Commit ရဲ့ hash က parent hash ပေါ် မူတည်တာမို့ commit အဟောင်း တစ်ခုခုကို ပြောင်းရင် သူ့နောက်က commit တိုင်းရဲ့ hash ပြောင်းပါတယ် — ဒါကြောင့် သမိုင်းကြောင်းကို ပြန်ရေးတာ (amend, rebase) က commit *အသစ်* တွေ ဆောက်ပြီး သမိုင်းကြောင်းကို တိတ်တိတ်လေး ပြင်လို့ မရတာပါ။

```
 A ◀── B ◀── C ◀── D        each commit points to its parent
```

## Branch နဲ့ HEAD တွေက pointer သက်သက်ပါ

**Branch** ဆိုတာ commit hash ပါတဲ့ file သေးသေးလေး တစ်ခုပါ:

<!-- check: run -->
```bash
cat .git/refs/heads/main
git rev-parse main
```

နှစ်ခုလုံးက hash တူကို print ထုတ်ပါတယ်။ Branch ဆောက်တာက 41-byte file တစ်ခု ရေးတာပါ — ဒါကြောင့် branch တွေက ချက်ချင်းဖြစ်ပြီး အလကားပါ။

**HEAD** က ကိုယ် ဘယ် branch ပေါ်မှာ ရှိလဲ Git ကို ပြောပါတယ်:

<!-- check: run -->
```bash
cat .git/HEAD
```

```text
ref: refs/heads/main
```

Commit လုပ်တဲ့အခါ Git က:

1. Stage လုပ်ထားတဲ့ content အတွက် blob နဲ့ tree object တွေ ရေးပါတယ်၊
2. အဲဒီ tree နဲ့ လက်ရှိ commit ကို parent အဖြစ် ညွှန်တဲ့ commit object တစ်ခု ရေးပါတယ်၊
3. လက်ရှိ branch pointer (`refs/heads/main`) ကို commit အသစ်ဆီ ရွှေ့ပါတယ်။

```
before commit:   HEAD → main → C          after:   HEAD → main → D
                                                                 │
                                                                 ▼
                                                                 C
```

### Detached HEAD

Commit ဒါမှမဟုတ် tag ဆီ (branch မဟုတ်ဘဲ) တိုက်ရိုက် switch လုပ်ရင် HEAD က commit ကို တိုက်ရိုက် ညွှန်ပါတယ် — **detached HEAD**:

<!-- check: run -->
```bash
git switch --detach HEAD~1
cat .git/HEAD          # a hash, not "ref: refs/heads/..."
git switch -q main     # go back to the branch
```

Detached HEAD မှာ လျှောက်ကြည့်တာ အဆင်ပြေပါတယ်။ အဲဒီမှာ commit လုပ်ရင် မထွက်ခင် branch တစ်ခု (`git switch -c name`) ဆောက်ပါ၊ မဟုတ်ရင် reflog ကနေပဲ ရောက်နိုင်တော့မှာပါ။

## Index (staging area)

Index က နောက် commit ထဲ ပါမယ့် path တစ်ခုချင်းအတွက် blob အတိအကျကို စာရင်းပြုစုထားတဲ့ binary file `.git/index` ပါ:

<!-- check: run -->
```bash
git ls-files --stage
```

```text
100644 b2f3e5... 0	docs/index.md
100644 9c4d7a... 0	greeting.txt
```

`git add` က blob တစ်ခု ရေးပြီး ဒီ list ကို update လုပ်ပါတယ်၊ `git commit` က list ကို tree တွေနဲ့ commit တစ်ခုအဖြစ် ပြောင်းပါတယ်။

## နေ့စဉ် command တွေကို ရှင်းပြခြင်း

| Command | တကယ် ဘာဖြစ်လဲ |
|---|---|
| `git branch x` | လက်ရှိ commit hash ပါတဲ့ `refs/heads/x` ကို ဆောက် |
| `git switch x` | HEAD ကို `refs/heads/x` ဆီ ညွှန်၊ working file နဲ့ index ကို အဲဒီ commit ရဲ့ tree အတိုင်း update |
| `git commit` | Tree + commit object တွေ ရေး၊ လက်ရှိ branch ကို commit အသစ်ဆီ ရွှေ့ |
| `git reset --soft C` | လက်ရှိ branch ကို C ဆီ ရွှေ့ (index နဲ့ file တွေ မထိ) |
| `git merge` (fast-forward) | Branch pointer ကို ရှေ့ရွှေ့ |
| `git fetch` | မရှိတဲ့ object တွေ download လုပ်၊ `refs/remotes/origin/*` ကို update |
| `git tag -a v1` | Tag object ရေး၊ `refs/tags/v1` ကို ဆောက် |

## လေ့ကျင့်ခန်းများ

1. `Mingalaba` ပါတဲ့ file တစ်ခုကို Git ပေးမယ့် hash ကို တွက်ပါ၊ ပြီးရင် အဲဒီ file ကို ဆောက်ပြီး add လုပ်ကာ index ထဲက blob မှာ hash တူကြောင်း အတည်ပြုပါ။
2. Commit နှစ်ခု လုပ်ပါ။ `git cat-file -p` ကိုသုံးပြီး ဒုတိယ commit ကနေ သူ့ parent ဆီ လိုက်ပြီး parent ရဲ့ message ကို print ထုတ်ပါ။
3. Branch တစ်ခု ဆောက်ပြီး `.git` ထဲမှာ သူ့ကို ကိုယ်စားပြုတဲ့ file ကို ရှာကာ content ကို print ထုတ်ပါ။

## အဖြေများ

::: details အဖြေ ၁
<!-- check: run -->
```bash
expected=$(echo "Mingalaba" | git hash-object --stdin)
echo "Mingalaba" > hello-mm.txt
git add hello-mm.txt
actual=$(git ls-files --stage hello-mm.txt | cut -d' ' -f2)
[ "$expected" = "$actual" ] && echo "same hash: $actual"
```
:::

::: details အဖြေ ၂
<!-- check: run -->
```bash
git commit -q -m "Add Myanmar greeting"
parent=$(git cat-file -p HEAD | awk '/^parent/ {print $2}')
git cat-file -p "$parent" | tail -1
```

```text
Change greeting
```
:::

::: details အဖြေ ၃
<!-- check: run -->
```bash
git branch experiment
cat .git/refs/heads/experiment
```
(`git gc` ပြီးနောက် ref တွေကို `.git/packed-refs` file တစ်ခုတည်းထဲ ရွှေ့နိုင်ပါတယ် — `git rev-parse experiment` ကတော့ အမြဲ အလုပ်လုပ်ပါတယ်။)
:::
