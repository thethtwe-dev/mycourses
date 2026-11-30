# Stash, Tags & Cherry-pick

Three tools you'll reach for every week.

<!-- check: run -->
```bash
mkdir toolbox && cd toolbox && git init -q
echo "v1" > app.txt && git add . && git commit -q -m "Initial version"
```

## git stash — put work aside for a moment

You're halfway through a feature when an urgent bug report arrives. Your changes aren't ready to commit, but you need a clean working directory to switch branches.

<!-- check: run -->
```bash
echo "half-finished feature" >> app.txt
echo "new idea" > idea.txt

git stash push -u -m "feature in progress"   # -u also stashes untracked files
git status --short                           # clean!
git stash list
```

```text
stash@{0}: On main: feature in progress
```

Fix the bug, then bring your work back:

<!-- check: run -->
```bash
echo "bugfix" > fix.txt && git add . && git commit -q -m "Fix urgent bug"

git stash pop          # re-apply the most recent stash and remove it from the list
git status --short
```

```text
 M app.txt
?? idea.txt
```

| Command | Does |
|---|---|
| `git stash` / `git stash push -m "msg"` | Save tracked changes and clean the working directory |
| `git stash -u` | Include untracked files |
| `git stash list` | Show all stashes |
| `git stash pop` | Apply the latest stash and drop it |
| `git stash apply stash@{1}` | Apply a stash but keep it in the list |
| `git stash drop stash@{0}` | Delete a stash |
| `git stash show -p` | See what's inside |

::: tip Don't let stashes pile up
Stashes are easy to forget. If work will be paused for more than a few hours, commit it on a branch instead (`git switch -c wip-feature && git commit -am "WIP"`).
:::

Let's commit this work so we can continue:

<!-- check: run -->
```bash
git add -A && git commit -q -m "Add feature and idea"
```

## Tags — name important commits

A **tag** is a permanent label on a commit, typically used for releases: `v1.0.0`, `v1.1.0`.

<!-- check: run -->
```bash
git tag -a v1.0.0 -m "First release"     # annotated tag (has author, date, message)
git tag
git show v1.0.0 --stat --oneline | head -5
```

```text
v1.0.0
tag v1.0.0

First release
2d6a1e4 Add feature and idea
```

(Without `--oneline`, `git show v1.0.0` also shows the **Tagger** name and date.)

- **Annotated tags** (`-a`) store who tagged, when, and a message — use these for releases.
- **Lightweight tags** (`git tag v1.0.0` without `-a`) are just a name for a commit.

Tag an older commit by giving its hash: `git tag -a v0.9.0 <commit> -m "Beta"`.

Tags are **not** pushed by default:

<!-- check: skip -->
```bash
git push origin v1.0.0       # one tag
git push --tags              # all tags
```

On GitHub, a tag can become a **Release** with notes and downloadable files, and many deployment pipelines run when a `v*` tag is pushed.

### Semantic versioning

Most projects number releases as **MAJOR.MINOR.PATCH** ([semver.org](https://semver.org)):

| Change | Bump | Example |
|---|---|---|
| Breaking change (users must change their code) | MAJOR | 1.4.2 → **2.0.0** |
| New feature, backwards compatible | MINOR | 1.4.2 → 1.**5**.0 |
| Bug fix only | PATCH | 1.4.2 → 1.4.**3** |

Go modules rely on this: a module at `v2` or higher must change its import path (`example.com/lib/v2`).

### Comparing releases

<!-- check: run -->
```bash
echo "v2" > app.txt && git commit -q -am "Rewrite app"
git tag -a v1.1.0 -m "Second release"

git log --oneline v1.0.0..v1.1.0      # what changed between the releases
git describe --tags                   # nearest tag to the current commit
```

```text
4c1e9a7 Rewrite app
v1.1.0
```

## git cherry-pick — copy one commit to another branch

Sometimes you need **one** specific commit from another branch, not the whole branch — for example, applying a bug fix to an older release branch.

<!-- check: run -->
```bash
git switch -q -c release-1.0 v1.0.0          # a branch for maintaining 1.0

git switch -q main
echo "security fix" > security.txt && git add . && git commit -q -m "Fix security issue"
fix=$(git rev-parse HEAD)

git switch -q release-1.0
git cherry-pick "$fix"                       # copy that commit here
git log --oneline -2
```

```text
8b3d0f6 Fix security issue
2d6a1e4 Add feature and idea
```

The copied commit has a **new hash** (different parent), but the same changes and message. Add `-x` to append "(cherry picked from commit …)" to the message, which helps track where it came from.

::: warning Use sparingly
Cherry-picking the same change into many branches creates duplicate commits that can conflict later. It's the right tool for hotfixes and backports — not a replacement for merging.
:::

## git blame and git log -S — who changed this, and why?

<!-- check: run -->
```bash
git switch -q main
git blame app.txt                     # last commit that touched each line
git log -S "security" --oneline       # commits that added or removed the text "security"
```

```text
4c1e9a7 (Thet Htwe 2025-06-01 10:00:00 +0630 1) v2
5a2f8c0 Fix security issue
```

`blame` sounds negative, but it's about finding **context**: open that commit (or its PR) to learn why a line exists before changing it. On GitHub, press **Blame** on any file.

## Exercises

1. Make some uncommitted changes, stash them with a message, create a commit on another branch, then come back and pop the stash.
2. Create an annotated tag `v0.1.0` on the first commit of a repository and list all tags.
3. Create a branch `hotfix`, commit a fix on it, and cherry-pick **only** that commit onto `main`.

## Solutions

::: details Solution 1
<!-- check: run -->
```bash
echo "wip" >> app.txt
git stash push -m "wip on app"
git switch -q -c docs
echo "docs" > docs.txt && git add . && git commit -q -m "Add docs"
git switch -q main
git stash pop
git diff --stat
```
:::

::: details Solution 2
<!-- check: run -->
```bash
first=$(git rev-list --max-parents=0 HEAD)   # the root commit
git tag -a v0.1.0 "$first" -m "Very first version"
git tag --list
```

```text
v0.1.0
v1.0.0
v1.1.0
```
:::

::: details Solution 3
<!-- check: run -->
```bash
git stash -q                       # (keep main clean for this exercise)
git switch -q -c hotfix
echo "hotfix" > hotfix.txt && git add . && git commit -q -m "Hotfix: handle empty input"
git switch -q main
git cherry-pick hotfix             # a branch name works too: it means "the commit at its tip"
git log --oneline -1
```
:::
