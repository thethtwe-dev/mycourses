# Git & GitHub

**Git** က project ရဲ့ သမိုင်းကြောင်း — ပြောင်းလဲမှုတိုင်း၊ ဘယ်သူလုပ်လဲ၊ ဘာကြောင့်လဲ — ကို မှတ်တမ်းတင်ပေးတာမို့ အချိန်နောက်ပြန် သွားလို့ရတယ်၊ branch တွေပေါ်မှာ အကြံအစည်တွေကို ဘေးကင်းစွာ စမ်းလို့ရတယ်၊ တစ်ယောက်ရဲ့ code ကို နောက်တစ်ယောက်က ထပ်ရေးမသွားဘဲ အတူတကွ အလုပ်လုပ်လို့ ရပါတယ်။ **GitHub** က Git repository တွေကို online မှာ host လုပ်ပေးပြီး ပူးပေါင်းဆောင်ရွက်ဖို့ tool တွေ ထပ်ထည့်ပေးပါတယ်: pull request၊ code review၊ issue နဲ့ automation။

Professional developer တိုင်းက Git ကို နေ့တိုင်း သုံးပါတယ်။ ဒီ course website ကိုယ်တိုင်ကိုလည်း ဒီနည်းနဲ့ တည်ဆောက်ပြီး ထုတ်ဝေထားတာပါ။

## သင်ရမှာတွေ

- ကိုယ့်အလုပ်ရဲ့ snapshot တွေ သိမ်းပြီး သမိုင်းကြောင်းကို ကြည့်ခြင်း
- အမှားတွေကို ဘေးကင်းစွာ ပြန်ပြင်ခြင်း — "ပျောက်သွားတဲ့" commit တွေတောင်
- Branch တွေ သုံး၊ merge လုပ်ပြီး conflict တွေ ဖြေရှင်းခြင်း
- GitHub ပေါ်မှာ pull request နဲ့ code review တွေနဲ့ ပူးပေါင်းဆောင်ရွက်ခြင်း
- Rebase နဲ့ သမိုင်းကြောင်းကို သန့်ရှင်းအောင် ထားပြီး GitHub Actions နဲ့ testing ကို အလိုအလျောက် လုပ်ခြင်း
- Git အတွင်းပိုင်းမှာ ဘယ်လို အလုပ်လုပ်လဲ နားလည်ခြင်း၊ ဒါမှ မှော်ပညာလို မခံစားရတော့မှာပါ

## လိုအပ်ချက်

ကွန်ပျူတာ တစ်လုံးနဲ့ terminal တစ်ခု။ Programming အတွေ့အကြုံ မလိုပါဘူး — ဒါပေမဲ့ version control အောက်မှာ ထားဖို့ project သေးသေးလေး တစ်ခု (Python ဒါမှမဟုတ် Go course ကနေ) ရှိရင် ပိုအကျိုးရှိပါလိမ့်မယ်။

::: tip ဒီမှာ command တိုင်းကို test လုပ်ထားပါတယ်
Run လို့ရတယ်လို့ မှတ်ထားတဲ့ သင်ခန်းစာတွေထဲက command တွေကို ဒီ site update လုပ်တိုင်း folder အသစ်တစ်ခုထဲမှာ အလိုအလျောက် run ကြည့်တာမို့ ရေးထားတဲ့အတိုင်း အတိအကျ အလုပ်လုပ်ပါတယ်။
:::

## Course အကြမ်းဖျင်း

### 🌱 အခြေခံ

1. [Git ဆိုတာ ဘာလဲ? Install နဲ့ Configure](./beginner/01-what-is-git)
2. [ပထမဆုံး Repository](./beginner/02-first-repository)
3. [ပြောင်းလဲမှုတွေကို ပြန်ဖျက်ခြင်း](./beginner/03-undoing-changes)
4. [Branch နဲ့ Merge များ](./beginner/04-branches-and-merging)
5. [GitHub နဲ့ Remote များ](./beginner/05-github-and-remotes)

### 🌿 အလယ်အလတ်

1. [Pull Request နဲ့ Code Review](./intermediate/01-pull-requests)
2. [Rebase](./intermediate/02-rebase)
3. [Stash၊ Tag နဲ့ Cherry-pick](./intermediate/03-stash-tags-cherry-pick)
4. [Commit ကောင်းများနဲ့ အဖွဲ့ Workflow များ](./intermediate/04-good-commits-and-workflows)

### 🌳 အဆင့်မြင့်

1. [Git အတွင်းပိုင်း ဘယ်လို အလုပ်လုပ်လဲ](./advanced/01-how-git-works)
2. [အမှားတွေကနေ ပြန်ကောင်းအောင် လုပ်ခြင်း](./advanced/02-recovering-from-mistakes)
3. [GitHub Actions (CI/CD)](./advanced/03-github-actions)
4. [Project: အဖွဲ့ Workflow တစ်ခု](./advanced/04-project-team-workflow)

👉 [ပထမဆုံး သင်ခန်းစာ စမယ်](./beginner/01-what-is-git)
