# Project: A Team Workflow

Let's simulate a small team — **Aung** and **Su** — building a project together with a shared remote, feature branches, "pull requests", a conflict, a release and a hotfix. Everything happens in folders on your own machine, so you can run it start to finish, then repeat it for real on GitHub with a friend.

```
            ┌──────────────── origin (shared, "GitHub") ────────────────┐
            │                                                            │
   aung/  ◀─┤ clone, push, pull                       clone, push, pull ├─▶  su/
            └────────────────────────────────────────────────────────────┘
```

## Step 1: Create the shared repository

<!-- check: run -->
```bash
mkdir team && cd team
git init -q --bare origin.git                     # plays the role of GitHub

git clone -q origin.git aung 2>/dev/null           # Aung's computer
cd aung
git config user.name "Aung" && git config user.email "aung@example.com"

cat > README.md <<'EOF'
# Tea Shop
A tiny menu app.
EOF
echo "tea: 1500" > menu.txt
git add . && git commit -q -m "chore: start the project"
git push -q -u origin main
cd ..
```

(`git config` without `--global` sets the name only in this repository — that's how each folder pretends to be a different person.)

## Step 2: Su joins the project

<!-- check: run -->
```bash
git clone -q origin.git su
cd su
git config user.name "Su" && git config user.email "su@example.com"
git log --oneline
cd ..
```

```text
a1b2c3d chore: start the project
```

## Step 3: Two features in parallel

Each developer works on a **feature branch** — never directly on `main`.

<!-- check: run -->
```bash
# Aung adds coffee
cd aung
git switch -q -c feat/coffee
echo "coffee: 3000" >> menu.txt
git commit -q -am "feat: add coffee to the menu"
git push -q -u origin feat/coffee
cd ..

# Su adds prices in USD to the README
cd su
git switch -q -c feat/usd
cat >> README.md <<'EOF'

Prices are in MMK. 1 USD ≈ 4500 MMK.
EOF
git commit -q -am "docs: explain the currency"
git push -q -u origin feat/usd
cd ..
```

## Step 4: "Pull request" review and merge

On GitHub, Su would review Aung's PR and click **Merge**. We do the equivalent — merge the reviewed branch into `main` with a merge commit, and push:

<!-- check: run -->
```bash
cd aung
git switch -q main
git pull -q
git merge -q --no-ff --no-edit feat/coffee        # --no-ff keeps a merge commit, like GitHub's button
git push -q
git branch -d feat/coffee && git push -q origin --delete feat/coffee
cd ..
```

Su's PR must be up to date with `main` before merging. She **rebases** her branch on the latest `main`:

<!-- check: run -->
```bash
cd su
git fetch -q
git rebase -q origin/main                          # her commit now sits on top of Aung's work
git push -q --force-with-lease                     # her own branch, so rewriting is OK

git switch -q main && git pull -q
git merge -q --no-ff --no-edit feat/usd
git push -q
git branch -d feat/usd && git push -q origin --delete feat/usd
git log --oneline --graph
cd ..
```

```text
*   e5f6a7b Merge branch 'feat/usd'
|\
| * c3d4e5f docs: explain the currency
|/
*   b2c3d4e Merge branch 'feat/coffee'
|\
| * a9b8c7d feat: add coffee to the menu
|/
* a1b2c3d chore: start the project
```

A clean history: each feature is a small "bubble" off `main`.

## Step 5: A conflict

Both change the **same line** of `menu.txt`. First, Aung raises the tea price and pushes it to `main`:

<!-- check: run -->
```bash
cd aung
git switch -q main && git pull -q
git switch -q -c fix/tea-price
sed -i.bak 's/tea: 1500/tea: 1800/' menu.txt && rm menu.txt.bak
git commit -q -am "fix: update tea price"
git switch -q main && git merge -q --ff-only fix/tea-price && git push -q
git branch -d fix/tea-price
cd ..
```

Meanwhile Su — who hasn't pulled since her last merge — renames tea on a new branch:

<!-- check: run -->
```bash
cd su
git switch -q -c feat/green-tea                    # from her (now outdated) main
sed -i.bak 's/tea: 1500/green tea: 1500/' menu.txt && rm menu.txt.bak
git commit -q -am "feat: rename tea to green tea"
git fetch -q                                       # download Aung's new commits
cd ..
```

Now Su updates her branch with `main` — and Git stops at the conflict:

<!-- check: run, error -->
```bash
cd su
git rebase origin/main
```

```text
CONFLICT (content): Merge conflict in menu.txt
error: could not apply 7d8e9f0... feat: rename tea to green tea
```

She resolves it by keeping **both** intentions — the new name *and* the new price:

<!-- check: run -->
```bash
cat menu.txt                                      # see both versions between the markers
printf 'green tea: 1800\ncoffee: 3000\n' > menu.txt
git add menu.txt
GIT_EDITOR=true git rebase --continue
git push -q -u origin feat/green-tea
cat menu.txt
cd ..
```

```text
green tea: 1800
coffee: 3000
```

Merge it like before:

<!-- check: run -->
```bash
cd su
git switch -q main && git pull -q
git merge -q --no-ff --no-edit feat/green-tea && git push -q
cd ..
```

## Step 6: Release

Aung pulls the latest `main` and tags a release:

<!-- check: run -->
```bash
cd aung
git switch -q main && git pull -q
git tag -a v1.0.0 -m "Tea Shop 1.0"
git push -q origin v1.0.0
git log --oneline -1 --decorate
cd ..
```

## Step 7: Development continues — and a hotfix

After the release, Su starts a bigger feature on `main`... and then a bug is found in 1.0: the coffee price should be 3200. The fix must ship **without** the unfinished work.

<!-- check: run -->
```bash
cd su
git pull -q --tags
echo "mango juice: (recipe not finished)" > juice-menu.txt
git add juice-menu.txt
git commit -q -m "feat: start juice menu (WIP)"
git push -q
cd ..

cd aung
git fetch -q --tags
git switch -q -c hotfix/1.0.1 v1.0.0               # branch from the release, not from main
sed -i.bak 's/coffee: 3000/coffee: 3200/' menu.txt && rm menu.txt.bak
git commit -q -am "fix: correct coffee price"
git tag -a v1.0.1 -m "Tea Shop 1.0.1"
git push -q origin hotfix/1.0.1 v1.0.1

# bring the fix into main too
git switch -q main && git pull -q
git cherry-pick hotfix/1.0.1 >/dev/null
git push -q
cd ..
```

Check the result: both `v1.0.1` and `main` have the corrected price, but only `main` contains the unfinished juice menu.

<!-- check: run -->
```bash
cd aung
echo "--- v1.0.1 ---"; git show v1.0.1:menu.txt; git ls-tree --name-only v1.0.1
echo "--- main ---";   git show main:menu.txt;   git ls-tree --name-only main
cd ..
```

```text
--- v1.0.1 ---
green tea: 1800
coffee: 3200
README.md
menu.txt
--- main ---
green tea: 1800
coffee: 3200
README.md
juice-menu.txt
menu.txt
```

## What you practised

| Step | Skill |
|---|---|
| 1–2 | Remotes, clone, per-repository identity |
| 3 | Feature branches, pushing branches |
| 4 | Merging "PRs", keeping a branch up to date with rebase, `--force-with-lease` |
| 5 | Resolving a conflict during a rebase |
| 6 | Annotated tags and releases |
| 7 | Hotfix branches from a tag, cherry-picking the fix back to `main` |

## Do it for real

1. Create a repository on GitHub and invite a friend as a collaborator (**Settings → Collaborators**).
2. Turn on branch protection for `main`: require a pull request and 1 approval.
3. Repeat steps 3–7 with real pull requests, reviews and a GitHub Release for each tag.
4. Add the GitHub Actions workflow from the previous lesson so every PR is tested.

🎉 **Congratulations — you've finished the Git & GitHub course!** You now know the tools every software team uses daily.
