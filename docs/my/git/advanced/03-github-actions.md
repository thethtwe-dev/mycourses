# GitHub Actions (CI/CD)

**GitHub Actions** က repository မှာ တစ်ခုခု ဖြစ်တဲ့အခါ — push၊ pull request၊ tag အသစ်၊ အချိန်ဇယား — script တွေကို အလိုအလျောက် run ပါတယ်။ ပြောင်းလဲမှုတိုင်းကို test လုပ်ကြောင်း သေချာစေတဲ့ (**CI**, continuous integration) နဲ့ code ကို အလိုအလျောက် deploy လုပ်တဲ့ (**CD**, continuous delivery) နည်းလမ်းပါ။

ဒီ website ကိုယ်တိုင်က GitHub Actions ကို သုံးပါတယ်: push လုပ်တိုင်း သင်ခန်းစာတွေထဲက Python၊ Go၊ SQL နဲ့ Git ဥပမာ အားလုံးကို run ပြီး အားလုံး အောင်မှသာ site ကို ထုတ်ဝေပါတယ်။

## Workflow တစ်ခုရဲ့ ဖွဲ့စည်းပုံ

Workflow တွေက `.github/workflows/` ထဲက YAML file တွေပါ:

```yaml
# .github/workflows/test.yml
name: Tests                         # shown in the Actions tab

on:                                 # WHEN to run
  push:
    branches: [main]
  pull_request:

jobs:                               # WHAT to run
  test:
    runs-on: ubuntu-latest          # a fresh virtual machine for every run
    steps:
      - uses: actions/checkout@v4   # 1. get the repository's code
      - uses: actions/setup-python@v5
        with:
          python-version: '3.13'    # 2. install Python
      - run: pip install pytest     # 3. install dependencies
      - run: pytest -v              # 4. run the tests — a non-zero exit code fails the job
```

| ဝေါဟာရ | အဓိပ္ပာယ် |
|---|---|
| **Workflow** | YAML file တစ်ခု၊ event တွေက စတင်စေတယ် |
| **Event** (`on:`) | `push`, `pull_request`, `schedule`, `workflow_dispatch` (လက်နဲ့နှိပ်တဲ့ ခလုတ်), `release`... |
| **Job** | စက်တစ်လုံးပေါ်မှာ run တဲ့ step အစုအဝေး၊ `needs:` နဲ့ ချိတ်မထားရင် job တွေက **ပြိုင်တူ** run တယ် |
| **Step** | `run:` (shell command) ဒါမှမဟုတ် `uses:` (ပြန်သုံးလို့ရတဲ့ **action**) |
| **Action** | [Marketplace](https://github.com/marketplace?type=actions) က ထုပ်ပိုးထားတဲ့ step၊ ဥပမာ `actions/checkout` |
| **Runner** | စက်: `ubuntu-latest`, `windows-latest`, `macos-latest` |

Pull request ပေါ်မှာ check တစ်ခု fail ဖြစ်ရင် GitHub က ဘေးမှာ အနီရောင် ❌ ပြပါတယ်၊ branch protection ရှိရင် ပြင်ပြီးမှသာ PR ကို merge လုပ်လို့ ရပါတယ်။

::: info YAML indentation က အရေးကြီးပါတယ်
YAML က Python လိုပဲ ဖွဲ့စည်းပုံကို ပြဖို့ **space** (tab ဘယ်တော့မှ မဟုတ်) ကို သုံးပါတယ်။ Workflow error အများစုက indentation အမှားတွေပါ။ VS Code ရဲ့ "GitHub Actions" extension က ရိုက်နေရင်း workflow တွေကို စစ်ပေးပါတယ်။
:::

## Go workflow တစ်ခု

```yaml
name: Go

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-go@v5
        with:
          go-version: stable
      - run: go vet ./...
      - run: go test -race -cover ./...

  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-go@v5
        with:
          go-version: stable
      - name: Check formatting
        run: test -z "$(gofmt -l .)" || (gofmt -l . && exit 1)
```

`test` နဲ့ `lint` က စက်နှစ်လုံးပေါ်မှာ တပြိုင်နက် run ပါတယ်။

## Version အမျိုးမျိုးပေါ်မှာ test လုပ်ခြင်း: matrix

```yaml
jobs:
  test:
    runs-on: ${{ matrix.os }}
    strategy:
      matrix:
        os: [ubuntu-latest, windows-latest, macos-latest]
        python: ['3.11', '3.12', '3.13']
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python }}
      - run: pip install -r requirements.txt pytest
      - run: pytest
```

ဒါက သတ်မှတ်ချက် တစ်ခုတည်းကနေ **job ၉ ခု** (စနစ် ၃ ခု × version ၃ ခု) ဆောက်ပါတယ်။

## Service များ: test အတွက် database အစစ်

Test တွေမှာ PostgreSQL လိုလား? **Service container** အဖြစ် စပါ — SQL course ကို စစ်ဖို့ ဒီ site လုပ်တာ အတိအကျ ဒါပါပဲ:

```yaml
jobs:
  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:16
        env:
          POSTGRES_PASSWORD: postgres
        ports:
          - 5432:5432
        options: >-
          --health-cmd pg_isready
          --health-interval 5s
          --health-retries 10
    env:
      DATABASE_URL: postgres://postgres:postgres@localhost:5432/postgres
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-go@v5
        with:
          go-version: stable
      - run: go test ./...
```

## Secret များ

Password ဒါမှမဟုတ် token တွေကို workflow file ထဲ ဘယ်တော့မှ မထည့်ပါနဲ့။ **Settings → Secrets and variables → Actions** မှာ သိမ်းပြီး ရည်ညွှန်းပါ:

```yaml
steps:
  - name: Deploy
    run: ./deploy.sh
    env:
      API_TOKEN: ${{ secrets.DEPLOY_TOKEN }}   # masked as *** in logs
```

**Fork** တွေက pull request တွေကြောင့် စတင်တဲ့ workflow တွေမှာ secret တွေ မရနိုင်တာမို့ မသိတဲ့သူတွေက PR ဖွင့်ပြီး ခိုးယူလို့ မရပါဘူး။

## Dependency တွေကို cache လုပ်ခြင်း

Run တိုင်း dependency တွေကို download လုပ်တာ နှေးပါတယ်။ `setup-*` action အများစုက သူတို့ကို cache လုပ်ပေးနိုင်ပါတယ်:

```yaml
- uses: actions/setup-python@v5
  with:
    python-version: '3.13'
    cache: pip                 # caches pip downloads between runs
- uses: actions/setup-node@v4
  with:
    node-version: 22
    cache: npm
```

(`setup-go` က Go module တွေကို အလိုအလျောက် cache လုပ်ပါတယ်။)

## CD: အလိုအလျောက် deploy လုပ်ခြင်း

Job တစ်ခုက `needs:` နဲ့ နောက် job တစ်ခုပေါ် မှီခိုနိုင်ပြီး `if:` နဲ့ အခြေအနေ တချို့မှာပဲ run နိုင်ပါတယ်။ ဒီ course site က (ရိုးရှင်းအောင် လုပ်ထားတဲ့ပုံစံ) ဒီလို deploy လုပ်ပါတယ်:

```yaml
name: Check & Deploy

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read
  pages: write
  id-token: write

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: python scripts/check_code.py

  build:
    needs: check                                  # only after the checks pass
    if: github.event_name != 'pull_request'       # PRs are checked, not deployed
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: npm ci && npm run build
      - uses: actions/upload-pages-artifact@v3
        with:
          path: docs/.vitepress/dist

  deploy:
    needs: build
    runs-on: ubuntu-latest
    environment: github-pages
    steps:
      - uses: actions/deploy-pages@v4
```

Tag တွေပေါ်မှာ release — `v1.2.0` လို tag push လုပ်တဲ့အခါ run ပါ:

```yaml
on:
  push:
    tags: ['v*']
```

## Fail ဖြစ်နေတဲ့ workflow တွေကို debug လုပ်ခြင်း

1. **Actions** tab → fail ဖြစ်တဲ့ run → အနီရောင် step ကို ဖွင့်ပါ။ Log က command နဲ့ error အတိအကျကို ပြပါတယ်။
2. Local မှာ ပြန်ဖြစ်အောင် လုပ်ပါ — command တူတူက ကိုယ့်စက်ပေါ်မှာလည်း fail ဖြစ်သင့်ပါတယ်။
3. Debug step တစ်ခု ထည့်ပါ: `- run: ls -la && env | sort`။
4. အသေးစိတ် ပိုရဖို့ **"Enable debug logging"** နဲ့ ပြန် run ပါ။
5. [act](https://github.com/nektos/act) လို tool တွေက workflow တွေကို Docker ထဲမှာ local run ပေးပါတယ်။

::: tip Status badge
ရလဒ်ကို README မှာ ပြပါ:
`![Tests](https://github.com/OWNER/REPO/actions/workflows/test.yml/badge.svg)`
:::

## လေ့ကျင့်ခန်းများ

1. Push နဲ့ pull request တိုင်းမှာ Python 3.13 နဲ့ `pytest` ကို run တဲ့ workflow တစ်ခု ရေးပါ။
2. Python 3.12 နဲ့ 3.13 အတွက် matrix နဲ့ ချဲ့ပါ။
3. **တနင်္လာနေ့တိုင်း 06:00 UTC** မှာ run ပြီး (လက်နဲ့လည်း စလို့ရတဲ့) ရက်စွဲကို print ထုတ်တဲ့ workflow တစ်ခု ရေးပါ။ (အရိပ်အမြွက်: `cron` နဲ့ `schedule`၊ ပြီးတော့ `workflow_dispatch`။)
4. ကိုယ့် Go project က PR တွေမှာ test run ရမယ်၊ ဒါပေမဲ့ `v*` tag push လုပ်မှသာ binary ကို build ပြီး upload လုပ်ရမယ်။ `on:` နဲ့ `if:` အပိုင်းတွေကို ကြမ်းရေးပါ။

## အဖြေများ

::: details အဖြေ ၁
```yaml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.13'
          cache: pip
      - run: pip install -r requirements.txt pytest
      - run: pytest -v
```
:::

::: details အဖြေ ၂
```yaml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false            # keep testing other versions if one fails
      matrix:
        python: ['3.12', '3.13']
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python }}
      - run: pip install -r requirements.txt pytest
      - run: pytest -v
```
:::

::: details အဖြေ ၃
```yaml
name: Weekly
on:
  schedule:
    - cron: '0 6 * * 1'          # minute hour day month weekday (1 = Monday), in UTC
  workflow_dispatch:              # adds a "Run workflow" button
jobs:
  hello:
    runs-on: ubuntu-latest
    steps:
      - run: date -u
```
:::

::: details အဖြေ ၄
```yaml
on:
  pull_request:
  push:
    tags: ['v*']

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-go@v5
        with:
          go-version: stable
      - run: go test ./...

  release:
    needs: test
    if: startsWith(github.ref, 'refs/tags/v')
    runs-on: ubuntu-latest
    permissions:
      contents: write
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-go@v5
        with:
          go-version: stable
      - run: GOOS=linux GOARCH=amd64 go build -o app-linux-amd64 .
      - run: gh release create "$GITHUB_REF_NAME" app-linux-amd64 --generate-notes
        env:
          GH_TOKEN: ${{ github.token }}
```
:::
