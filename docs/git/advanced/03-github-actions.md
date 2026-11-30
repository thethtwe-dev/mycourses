# GitHub Actions (CI/CD)

**GitHub Actions** runs scripts automatically when something happens in your repository — a push, a pull request, a new tag, a schedule. It's how teams make sure every change is tested (**CI**, continuous integration) and how code gets deployed automatically (**CD**, continuous delivery).

This very website uses GitHub Actions: on every push, it runs all the Python, Go, SQL and Git examples in the lessons, and only publishes the site if they all pass.

## Anatomy of a workflow

Workflows are YAML files in `.github/workflows/`:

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

| Term | Meaning |
|---|---|
| **Workflow** | One YAML file; triggered by events |
| **Event** (`on:`) | `push`, `pull_request`, `schedule`, `workflow_dispatch` (manual button), `release`... |
| **Job** | A set of steps that runs on one machine; jobs run **in parallel** unless linked with `needs:` |
| **Step** | Either `run:` (a shell command) or `uses:` (a reusable **action**) |
| **Action** | A packaged step from the [Marketplace](https://github.com/marketplace?type=actions), e.g. `actions/checkout` |
| **Runner** | The machine: `ubuntu-latest`, `windows-latest`, `macos-latest` |

When a check fails on a pull request, GitHub shows a red ❌ next to it; with branch protection, the PR can't be merged until it's fixed.

::: info YAML indentation matters
YAML uses **spaces** (never tabs) to show structure, like Python. Most workflow errors are indentation mistakes. The VS Code "GitHub Actions" extension validates workflows as you type.
:::

## A Go workflow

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

`test` and `lint` run at the same time on two machines.

## Test on several versions: the matrix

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

This creates **9 jobs** (3 systems × 3 versions) from one definition.

## Services: a real database for tests

Need PostgreSQL in your tests? Start it as a **service container** — exactly what this site does to check the SQL course:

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

## Secrets

Never put passwords or tokens in workflow files. Store them in **Settings → Secrets and variables → Actions**, then reference them:

```yaml
steps:
  - name: Deploy
    run: ./deploy.sh
    env:
      API_TOKEN: ${{ secrets.DEPLOY_TOKEN }}   # masked as *** in logs
```

Secrets aren't available to workflows triggered by pull requests from **forks**, so strangers can't steal them by opening a PR.

## Caching dependencies

Downloading dependencies on every run is slow. Most `setup-*` actions can cache them:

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

(`setup-go` caches Go modules automatically.)

## CD: deploying automatically

A job can depend on another with `needs:` and run only in some situations with `if:`. This is (simplified) how this course site deploys:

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

Release on tags — run when a tag like `v1.2.0` is pushed:

```yaml
on:
  push:
    tags: ['v*']
```

## Debugging failing workflows

1. Open the **Actions** tab → the failed run → the red step. The log shows the exact command and error.
2. Reproduce locally — the same commands should fail on your machine.
3. Add a debug step: `- run: ls -la && env | sort`.
4. Re-run with **"Enable debug logging"** for more detail.
5. Tools like [act](https://github.com/nektos/act) run workflows locally in Docker.

::: tip Status badge
Show the result in your README:
`![Tests](https://github.com/OWNER/REPO/actions/workflows/test.yml/badge.svg)`
:::

## Exercises

1. Write a workflow that runs `pytest` on every push and pull request, with Python 3.13.
2. Extend it with a matrix for Python 3.12 and 3.13.
3. Write a workflow that runs **every Monday at 06:00 UTC** (and can also be started by hand) and prints the date. (Hint: `schedule` with `cron`, and `workflow_dispatch`.)
4. Your Go project should run tests on PRs, but build and upload a binary only when a `v*` tag is pushed. Sketch the `on:` and `if:` parts.

## Solutions

::: details Solution 1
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

::: details Solution 2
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

::: details Solution 3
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

::: details Solution 4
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
