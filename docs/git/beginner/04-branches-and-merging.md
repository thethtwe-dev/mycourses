# Branches & Merging

A **branch** is a separate line of work. You can build a feature or try an experiment on a branch while `main` stays stable — and merge it back when it's ready.

```
main      A───B───────────M        M = merge commit
               ╲         ╱
feature         C───D───E
```

Branches in Git are extremely cheap: a branch is just a small file containing the hash of a commit. Creating one is instant.

## Setup

<!-- check: run -->
```bash
mkdir shop && cd shop && git init -q
echo "Products: tea" > products.txt
git add . && git commit -q -m "Initial products"
```

## Create and switch branches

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

The first `git branch` shows only `main`; after `git switch -c`, the `*` moves to the new branch. (Older tutorials use `git checkout -b`, which does the same thing.)

Work on the branch:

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

`main` hasn't moved. Switch back and the file changes back too:

<!-- check: run -->
```bash
git switch main
cat products.txt
```

```text
Products: tea
```

## Merging

### Fast-forward merge

If `main` has no new commits since the branch started, Git simply moves `main` forward:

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

Delete the branch once it's merged:

<!-- check: run -->
```bash
git branch -d add-coffee
```

### Three-way merge

When **both** branches have new commits, Git creates a **merge commit** combining them:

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

The branches changed **different files**, so Git combined them automatically.

## Merge conflicts

A **conflict** happens when both branches changed **the same lines** of a file. Git can't know which version you want, so it asks you.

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

Git marks the conflict inside the file:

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

- Between `<<<<<<< HEAD` and `=======`: **your** current branch's version (`main`)
- Between `=======` and `>>>>>>>`: the version from the branch you're merging

### Resolving it

1. Edit the file to the result you want and **delete the markers**.
2. `git add` the file to mark it resolved.
3. `git commit` to finish the merge.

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

::: tip Conflicts are normal
They aren't errors — just a question from Git. Editors like VS Code show **Accept Current / Accept Incoming / Accept Both** buttons above each conflict. If you get lost, `git merge --abort` returns everything to how it was before the merge.
:::

How to get fewer conflicts:

- Merge `main` into your branch (or rebase) **often**, so differences stay small.
- Keep branches **short-lived** — days, not weeks.
- Agree on code formatting (`go fmt`, `black`, Prettier) so formatting changes don't fight each other.

## Branch commands summary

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

## Exercises

1. Create a branch `add-juice`, add a commit on it, and fast-forward merge it into `main`.
2. Create a situation where a three-way merge is needed (both branches commit to different files), and merge it.
3. Cause a conflict on purpose, look at the conflict markers, then cancel the merge with `git merge --abort`.
4. List the branches that are already merged into `main`, and delete them.

## Solutions

::: details Solution 1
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

::: details Solution 2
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

::: details Solution 3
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

::: details Solution 4
<!-- check: run -->
```bash
git branch --merged main
git branch --merged main | grep -v -E '^\*|main$' | xargs -r git branch -d
git branch
```
`git branch --merged` lists branches whose commits are all in `main` — safe to delete. (`conflict-demo` stays because it was never merged.)
:::
