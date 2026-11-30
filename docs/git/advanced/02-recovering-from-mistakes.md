# Recovering from Mistakes

Git rarely loses committed work. This lesson is your emergency kit.

<!-- check: run -->
```bash
mkdir rescue && cd rescue && git init -q
for n in 1 2 3 4; do echo "step $n" >> work.txt; git add .; git commit -q -m "Step $n"; done
git log --oneline
```

```text
d4c3b2a Step 4
c3b2a19 Step 3
b2a1908 Step 2
a190876 Step 1
```

## git reflog — Git's undo history

The **reflog** records every time `HEAD` moved — commits, resets, switches, rebases, merges — for about 90 days. It's local to your machine.

Let's "lose" two commits with a hard reset:

<!-- check: run -->
```bash
git reset -q --hard HEAD~2
git log --oneline          # Step 3 and Step 4 are gone!
git reflog -5
```

```text
b2a1908 HEAD@{0}: reset: moving to HEAD~2
d4c3b2a HEAD@{1}: commit: Step 4
c3b2a19 HEAD@{2}: commit: Step 3
b2a1908 HEAD@{3}: commit: Step 2
a190876 HEAD@{4}: commit (initial): Step 1
```

The commits still exist — nothing points to them anymore. Reset back to where we were:

<!-- check: run -->
```bash
git reset -q --hard 'HEAD@{1}'
git log --oneline -1
```

```text
d4c3b2a Step 4
```

✅ Recovered. The same trick undoes a bad rebase or merge: find the line just **before** it in `git reflog` and reset to it.

## Recovering a deleted branch

<!-- check: run -->
```bash
git switch -q -c experiment
echo "great idea" > idea.txt && git add . && git commit -q -m "A great idea"
git switch -q main
git branch -D experiment          # forced delete of unmerged work 😱
```

```text
Deleted branch experiment (was 7e6f5d4).
```

Git even printed the hash! If you missed it, the reflog has it:

<!-- check: run -->
```bash
lost=$(git reflog | grep "A great idea" | head -1 | cut -d' ' -f1)
git branch experiment "$lost"     # recreate the branch at that commit
git log --oneline -1 experiment
```

## Committed to the wrong branch

You made commits on `main` that should be on a feature branch:

<!-- check: run -->
```bash
echo "feature work" > feature.txt && git add . && git commit -q -m "Start feature (oops, on main)"

git branch feature-x            # 1. a new branch pointing at the current commit
git reset -q --hard HEAD~1      # 2. move main back
git switch -q feature-x         # 3. continue on the branch
git log --oneline -1
```

If `main` was already pushed with that commit, use `git revert` on main instead of `reset`.

## Finding the commit that introduced a bug: git bisect

Something worked last week and is broken now, with 200 commits in between. `git bisect` does a **binary search** through history: about 8 steps for 200 commits (log₂ 200 ≈ 7.6) — the same idea as binary search in the DSA course.

Let's build a history with a hidden bug:

<!-- check: run -->
```bash
git switch -q main
cat > calc.sh <<'EOF'
#!/bin/sh
echo $((2 + 2))
EOF
chmod +x calc.sh && git add calc.sh && git commit -q -m "Add calculator"
git tag good-version

for n in 1 2 3 4 5 6 7 8; do
    echo "change $n" >> changes.txt
    if [ $n -eq 5 ]; then sed -i.bak 's/2 + 2/2 + 3/' calc.sh && rm -f calc.sh.bak; fi   # the bug sneaks in
    git add -A && git commit -q -m "Change $n"
done
./calc.sh        # prints 5 — wrong!
```

Tell bisect one bad and one good commit, and give it a test command that exits 0 for "good" and non-zero for "bad":

<!-- check: run -->
```bash
git bisect start HEAD good-version
git bisect run sh -c 'test "$(./calc.sh)" = 4'
```

```text
...
2b9e4d1 is the first bad commit
commit 2b9e4d1
    Change 5
bisect found first bad commit
```

<!-- check: run -->
```bash
git bisect reset          # go back to where you started
```

Without a test script, you'd mark each step by hand with `git bisect good` / `git bisect bad` after checking.

## Removing a file from history

Committed a 500 MB video or a password? Deleting it in a new commit isn't enough — it stays in the history.

::: danger Leaked a secret? Revoke it first
If a password, API key or token was ever pushed, assume it's compromised: **revoke/rotate it immediately** in the service it belongs to. Cleaning the history comes second — clones, forks and caches may already have it.
:::

If it was **only committed locally** (not pushed), the fix is easy — amend or rebase it away:

<!-- check: run -->
```bash
echo "API_KEY=abc123" > .env
git add .env && git commit -q -m "Add config"

git rm -q --cached .env              # stop tracking, keep the file on disk
echo ".env" >> .gitignore
git add .gitignore
git commit -q --amend -m "Add config (without secrets)"
git show --stat --oneline HEAD
```

For history that's already shared, use [git filter-repo](https://github.com/newren/git-filter-repo) (the modern, recommended tool):

<!-- check: skip -->
```bash
pip install git-filter-repo
git filter-repo --path .env --invert-paths      # remove .env from every commit
git push --force --all                          # everyone must re-clone afterwards
```

This rewrites **every** commit hash, so coordinate with your team. GitHub's **push protection** can block secrets before they're ever pushed — turn it on in the repository's security settings.

## Quick reference

| Problem | Fix |
|---|---|
| Lost commits after reset/rebase | `git reflog` → `git reset --hard HEAD@{n}` |
| Deleted a branch | `git reflog` → `git branch name <hash>` |
| Committed to the wrong branch | `git branch new` → `git reset --hard HEAD~1` → `git switch new` |
| Bad merge in progress | `git merge --abort` |
| Bad rebase in progress | `git rebase --abort` |
| Bad commit already pushed | `git revert <hash>` |
| Find the commit that broke something | `git bisect` |
| Secret committed | **Revoke it**, then amend (local) or `git filter-repo` (pushed) |
| "I've made a total mess" | `git stash -u`, then `git switch main && git reset --hard origin/main` (⚠️ discards local commits) |

## Exercises

1. Make 3 commits, reset `--hard` back 3 commits, then restore them using the reflog.
2. Create a branch with one commit, delete it with `-D`, and bring it back.
3. Write a `git bisect run` command for a project whose test is `go test ./...` (or `pytest`).

## Solutions

::: details Solution 1
<!-- check: run -->
```bash
git switch -q main
for n in a b c; do echo $n >> ex1.txt; git add .; git commit -q -m "ex1 $n"; done
git reset -q --hard HEAD~3
git reflog -4                  # HEAD@{1} is "commit: ex1 c"
git reset -q --hard 'HEAD@{1}'
git log --oneline -3
```
:::

::: details Solution 2
<!-- check: run -->
```bash
git switch -q -c temp
echo temp > temp.txt && git add . && git commit -q -m "Temp work"
git switch -q main
git branch -D temp
git branch temp "$(git reflog | grep 'Temp work' | head -1 | cut -d' ' -f1)"
git log --oneline -1 temp
```
:::

::: details Solution 3
<!-- check: skip -->
```bash
git bisect start <bad-commit> <good-commit>
git bisect run go test ./...        # or: git bisect run pytest -x
git bisect reset
```
The test command's exit code decides: 0 = good, 1–127 = bad (125 = "can't test this commit, skip it").
:::
