# ပြောင်းလဲမှုတွေကို ပြန်ဖျက်ခြင်း

လူတိုင်း အမှားလုပ်ပါတယ်။ သတင်းကောင်းကတော့: Git မှာ အမြဲတမ်း ဖြစ်သွားတာ ဘာမှ မရှိသလောက်ပါပဲ။ ဒီသင်ခန်းစာမှာ အခြေအနေတစ်ခုချင်းအတွက် undo command ကို သင်ပါမယ်။

စမ်းသပ်ဖို့ repository သေးသေးလေး တစ်ခု ပြင်ဆင်ကြရအောင်:

<!-- check: run -->
```bash
mkdir undo-lab && cd undo-lab && git init -q
echo "line 1" > story.txt
git add story.txt && git commit -q -m "Start the story"
echo "line 2" >> story.txt
git commit -q -am "Add line 2"
git log --oneline
```

```text
b7d2e41 Add line 2
4a1c9f0 Start the story
```

(`git commit -a` က **track လုပ်ပြီးသား** ပြောင်းသွားတဲ့ file အားလုံးကို stage လုပ်ပြီး commit လုပ်ပါတယ် — အဆင်ပြေပေမဲ့ file အသစ်တွေကိုတော့ မထည့်ပါဘူး။)

## ဘယ် undo လိုလဲ?

| အခြေအနေ | Command |
|---|---|
| File ကို ပြင်ပြီးသွားပြီး နောက်ဆုံး commit လုပ်ထားတဲ့ version ကို ပြန်လိုချင်တယ် | `git restore <file>` |
| File ကို မတော်တဆ stage လုပ်မိတယ် | `git restore --staged <file>` |
| နောက်ဆုံး commit message မှာ စာလုံးပေါင်းမှားတယ် / file တစ်ခု မေ့ကျန်ခဲ့တယ် | `git commit --amend` |
| နောက်ဆုံး commit ကို ပြန်ဖျက်ပေမဲ့ ပြောင်းလဲမှုတွေကို ထားချင်တယ် | `git reset --soft HEAD~1` |
| **Push လုပ်ပြီးသား** commit ကို ပြန်ဖျက်ချင်တယ် | `git revert <commit>` |
| Commit တွေနဲ့ ပြောင်းလဲမှုတွေကို လုံးဝ လွှင့်ပစ်ချင်တယ် | `git reset --hard <commit>` ⚠️ |

## File တစ်ခုထဲက ပြောင်းလဲမှုတွေကို လွှင့်ပစ်ခြင်း

<!-- check: run -->
```bash
echo "oops, garbage" >> story.txt
git restore story.txt          # back to the last committed version
cat story.txt
```

```text
line 1
line 2
```

::: warning restore ကို ပြန်ဖျက်လို့ မရပါ
လွှင့်ပစ်လိုက်တဲ့ commit မလုပ်ရသေးတဲ့ ပြောင်းလဲမှုတွေက ပျောက်သွားပါပြီ — Git က သူတို့ကို ဘယ်တော့မှ မသိမ်းခဲ့ပါဘူး။ `git diff` နဲ့ အရင် ထပ်စစ်ပါ။
:::

## File တစ်ခုကို unstage လုပ်ခြင်း

<!-- check: run -->
```bash
echo "draft" > notes.txt
git add notes.txt
git restore --staged notes.txt    # removed from the staging area, file is still there
git status --short
```

```text
?? notes.txt
```

## နောက်ဆုံး commit ကို ပြင်ခြင်း: --amend

File တစ်ခု မေ့ကျန်ခဲ့တာ ဒါမှမဟုတ် message မှာ စာလုံးပေါင်း မှားခဲ့တာလား? Amend က နောက်ဆုံး commit ကို အသစ်တစ်ခုနဲ့ အစားထိုးပါတယ်:

<!-- check: run -->
```bash
git add notes.txt
git commit --amend -m "Add line 2 and some notes"
git log --oneline
```

```text
e93a6c8 Add line 2 and some notes
4a1c9f0 Start the story
```

Commit အဟောင်း `b7d2e41` ကို `e93a6c8` နဲ့ အစားထိုးလိုက်ပါတယ် (content ပြောင်းသွားလို့ hash အသစ်ပါ)။

::: danger Push မလုပ်ရသေးတဲ့ commit တွေကိုပဲ amend လုပ်ပါ
Amend က သမိုင်းကြောင်းကို ပြန်ရေးပါတယ်။ တခြားသူတွေမှာ commit အဟောင်း ရှိနှင့်ပြီးဆိုရင် သမိုင်းကြောင်းတွေ ပဋိပက္ခ ဖြစ်ပါလိမ့်မယ်။ Push လုပ်ပြီးသား commit တွေအတွက် `git revert` ကို သုံးပါ။
:::

## git reset — branch ကို နောက်ပြန်ရွှေ့ခြင်း

`HEAD~1` ဆိုတာ "HEAD ရဲ့ ရှေ့ commit တစ်ခု"၊ `HEAD~2` က နှစ်ခု စသဖြင့်ပါ။ `git reset` က လက်ရှိ branch ကို တခြား commit တစ်ခုဆီ ရွှေ့ပါတယ်။ "ဖယ်လိုက်တဲ့" commit တွေက ပြောင်းလဲမှုတွေ ဘာဖြစ်မလဲကို mode သုံးမျိုးက ဆုံးဖြတ်ပါတယ်:

| Mode | Commit တွေ ဖယ်လား | ပြောင်းလဲမှုတွေက... |
|---|---|---|
| `--soft` | ✅ | ထားပြီး **stage လုပ်ထား** |
| `--mixed` (default) | ✅ | ထားပေမဲ့ **unstage** |
| `--hard` | ✅ | **ဖျက်ပစ်** ⚠️ |

<!-- check: run -->
```bash
echo "line 3" >> story.txt
git commit -q -am "Add line 3"

git reset --soft HEAD~1        # undo the commit, keep the change staged
git status --short
```

```text
M  story.txt
```

ပြောင်းလဲမှုက ရှိနေဆဲပါ၊ ထပ် commit လုပ်ဖို့ အသင့်ပါ (message ပိုကောင်းကောင်းနဲ့ ဒါမှမဟုတ် commit နှစ်ခု ခွဲပြီး)။

<!-- check: run -->
```bash
git commit -q -m "Add line 3 (better message)"
git reset --hard HEAD~1        # ⚠️ remove the commit AND its changes
cat story.txt
```

```text
line 1
line 2
```

::: tip --hard တောင် များသောအားဖြင့် ပြန်ဖျက်လို့ ရပါတယ်
`git reflog` က မကြာသေးခင်က branch ဘယ်ကို ညွှန်ခဲ့လဲ မှတ်ထားတာမို့ "ဖျက်လိုက်တဲ့" commit တွေကို အချိန်တစ်ခုအထိ ပြန်ယူလို့ ရပါတယ်။ [အမှားတွေကနေ ပြန်ကောင်းအောင် လုပ်ခြင်း](../advanced/02-recovering-from-mistakes) ကို ကြည့်ပါ။
:::

## git revert — push လုပ်ပြီးသား commit ကို ဘေးကင်းစွာ ပြန်ဖျက်ခြင်း

`revert` က ဘာမှ မဖျက်ပါဘူး။ Commit အဟောင်းတစ်ခုရဲ့ **ဆန့်ကျင်ဘက်ကို လုပ်တဲ့ commit အသစ်** တစ်ခု ဆောက်ပါတယ်။ သမိုင်းကြောင်း မပျက်တာမို့ မျှသုံးတဲ့ branch တွေပေါ်မှာ ဘေးကင်းပါတယ်။

<!-- check: run -->
```bash
echo "a bad idea" >> story.txt
git commit -q -am "Add a bad idea"

git revert --no-edit HEAD      # new commit that removes "a bad idea"
git log --oneline -3
cat story.txt
```

```text
c41f0a2 Revert "Add a bad idea"
88e1d36 Add a bad idea
e93a6c8 Add line 2 and some notes
line 1
line 2
```

နောက်ဆုံး commit တင်မကဘဲ ဘယ် commit ကိုမဆို hash နဲ့ revert လုပ်လို့ ရပါတယ်: `git revert 88e1d36`။

## File တစ်ခုရဲ့ version အဟောင်းကို ယူခြင်း

<!-- check: run -->
```bash
git restore --source=HEAD~2 story.txt    # story.txt as it was 2 commits ago
git diff --stat
git restore story.txt                    # never mind — back to the current version
```

## အနှစ်ချုပ်

```
                      working dir     staging      commits
git restore file          ◀────────────── (from staging / last commit)
git restore --staged      ................ ◀─────── (unstage)
git commit --amend                                  replace last commit
git reset --soft HEAD~1                    ◀─────── move branch back, keep staged
git reset --hard HEAD~1   ◀──────────────────────── move branch back, discard ⚠️
git revert <commit>                                 new commit that undoes one
```

## လေ့ကျင့်ခန်းများ

1. Track လုပ်ထားတဲ့ file တစ်ခုကို ပြင်ပြီး အဲဒီ ပြင်ဆင်မှုကို လွှင့်ပစ်ပါ။
2. Message မှာ စာလုံးပေါင်းမှားတဲ့ commit တစ်ခု လုပ်ပြီး message ကို ပြင်ပါ။
3. Commit နှစ်ခု လုပ်ပြီး နှစ်ခုလုံးကို ပြန်ဖျက်ပါ၊ ဒါပေမဲ့ တစ်ခုတည်းအဖြစ် ပြန် commit လုပ်လို့ရအောင် ပြောင်းလဲမှု အားလုံးကို (unstage အနေနဲ့) ထားပါ။
4. "Bug" တစ်ခုကို commit လုပ်ပြီး `revert` နဲ့ ပြန်ဖျက်ပါ။ ပြီးနောက် log ထဲမှာ commit ဘယ်နှခု ရှိလဲ — ဒါက မျှသုံးတဲ့ branch အတွက် ဘာကြောင့် ကောင်းလဲ?

## အဖြေများ

::: details အဖြေ ၁
<!-- check: run -->
```bash
echo "unwanted" >> story.txt
git diff                 # check what you're about to lose
git restore story.txt
```
:::

::: details အဖြေ ၂
<!-- check: run -->
```bash
echo "line 4" >> story.txt
git commit -q -am "Add lien 4"
git commit --amend -m "Add line 4"
git log --oneline -1
```
:::

::: details အဖြေ ၃
<!-- check: run -->
```bash
echo "line 5" >> story.txt && git commit -q -am "Add line 5"
echo "line 6" >> story.txt && git commit -q -am "Add line 6"

git reset HEAD~2            # --mixed is the default: changes kept, unstaged
git status --short          #  M story.txt
git commit -q -am "Add lines 5 and 6"
```
ဒါက local commit အများကြီးကို တစ်ခုတည်းအဖြစ် **squash** လုပ်တဲ့ ရိုးရှင်းတဲ့ နည်းလမ်းပါ။
:::

::: details အဖြေ ၄
<!-- check: run -->
```bash
before=$(git rev-list --count HEAD)
echo "bug" >> story.txt && git commit -q -am "Introduce a bug"
git revert --no-edit HEAD
after=$(git rev-list --count HEAD)
echo "$before → $after commits"
```
Commit အသစ် နှစ်ခု: bug နဲ့ သူ့ revert။ သမိုင်းကြောင်းထဲက ဘာမှ မဖယ်ရှားခဲ့တာမို့ "bug" commit ကို pull လုပ်ပြီးသားသူတိုင်းက revert ကိုလည်း pull လုပ်ရုံပါပဲ — conflict မရှိဘဲ သမိုင်းကြောင်းက ဘာဖြစ်ခဲ့လဲ ရှင်းပြပေးပါတယ်။
:::
