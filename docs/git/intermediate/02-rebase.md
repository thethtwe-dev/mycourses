# Rebase

`git rebase` is the other way (besides merge) to bring changes from one branch into another. It gives a cleaner history — but it **rewrites** commits, so you need to know when it's safe.

## Merge vs rebase

You branched `feature` from `main`; meanwhile `main` got new commits:

```
main      A───B───C
               ╲
feature         D───E
```

**Merge** (`git switch feature && git merge main`) keeps everything and adds a merge commit:

```
main      A───B───C
               ╲   ╲
feature         D───E───M
```

**Rebase** (`git switch feature && git rebase main`) **replays** D and E on top of C, as new commits D′ and E′:

```
main      A───B───C
                   ╲
feature             D′───E′
```

The history is a straight line, as if you had started your work from the latest `main`. Then merging into `main` is a simple fast-forward.

## Try it

<!-- check: run -->
```bash
mkdir rebase-lab && cd rebase-lab && git init -q
echo "v1" > app.txt && git add . && git commit -q -m "A: initial"

git switch -q -c feature
echo "feature part 1" > feature.txt && git add . && git commit -q -m "D: feature part 1"
echo "feature part 2" >> feature.txt && git commit -q -am "E: feature part 2"

git switch -q main
echo "bug fix" > fix.txt && git add . && git commit -q -m "B: fix bug"
echo "docs" > docs.txt && git add . && git commit -q -m "C: add docs"

git log --oneline --graph --all
```

```text
* 9d3f1a2 (main) C: add docs
* 4e7c0b8 B: fix bug
| * 2a6d5e1 (feature) E: feature part 2
| * 7b1f9c4 D: feature part 1
|/
* 0c5e8a3 A: initial
```

<!-- check: run -->
```bash
git switch -q feature
git rebase main
git log --oneline --graph --all
```

```text
Successfully rebased and updated refs/heads/feature.
* 5f20c7e (feature) E: feature part 2
* 1d8e6b9 D: feature part 1
* 9d3f1a2 (main) C: add docs
* 4e7c0b8 B: fix bug
* 0c5e8a3 A: initial
```

D and E got **new hashes** — they are new commits with the same changes. Now `main` can fast-forward:

<!-- check: run -->
```bash
git switch -q main
git merge --ff-only feature
```

## The golden rule of rebasing

::: danger Never rebase commits that others have already pulled
Rebase replaces commits with new ones. If a teammate built on the old commits, their history and yours no longer match, and you'll both face confusing duplicates and conflicts.

✅ Rebase **your own local or feature-branch** commits.
❌ Don't rebase `main` or any branch others work on.
:::

If you've already pushed your **own** feature branch and then rebase it, the remote has the old commits, so a normal push is rejected. Use:

<!-- check: skip -->
```bash
git push --force-with-lease
```

`--force-with-lease` only overwrites the remote branch if nobody else pushed to it since your last fetch.

## Conflicts during a rebase

Rebase applies your commits one by one, so you may resolve conflicts **per commit**:

<!-- check: run -->
```bash
git switch -q -c restyle
echo "v2 (restyled)" > app.txt && git commit -q -am "Restyle app"
git switch -q main
echo "v2 (new feature)" > app.txt && git commit -q -am "Change app on main"
git switch -q restyle
```

<!-- check: run, error -->
```bash
git rebase main
```

```text
CONFLICT (content): Merge conflict in app.txt
error: could not apply 3c1b2d4... Restyle app
hint: Resolve all conflicts manually, mark them as resolved with
hint: "git add/rm <conflicted_files>", then run "git rebase --continue".
```

<!-- check: run -->
```bash
echo "v2 (new feature, restyled)" > app.txt   # resolve
git add app.txt
GIT_EDITOR=true git rebase --continue          # keep the commit message as it is
git log --oneline -2
```

Other options while rebasing: `git rebase --skip` (drop this commit) and `git rebase --abort` (go back to how things were before the rebase).

## Interactive rebase: clean up before sharing

`git rebase -i` opens a list of your recent commits in your editor, and lets you rewrite them before opening a PR:

<!-- check: skip -->
```bash
git rebase -i HEAD~4
```

```text
pick 1a2b3c4 Add login form
pick 5d6e7f8 WIP
pick 9a0b1c2 fix typo
pick 3d4e5f6 Add login tests

# Commands:
# p, pick   = use commit
# r, reword = use commit, but edit the message
# s, squash = combine with the previous commit (edit the combined message)
# f, fixup  = like squash, but discard this commit's message
# d, drop   = remove commit
```

Change the words, save and close:

```text
pick 1a2b3c4 Add login form
fixup 5d6e7f8 WIP
fixup 9a0b1c2 fix typo
pick 3d4e5f6 Add login tests
```

Result: two clean commits instead of four messy ones. You can also **reorder** lines to reorder commits.

### fixup commits without the editor

A neat trick: mark a commit as a fix for an earlier one, and let Git squash it automatically:

<!-- check: run -->
```bash
git switch -q main
git switch -q -c login
echo "form" > login.txt && git add . && git commit -q -m "Add login form"
echo "tests" > login_test.txt && git add . && git commit -q -m "Add login tests"

echo "form (typo fixed)" > login.txt
git commit -q -a --fixup HEAD~1                       # "fixup! Add login form"

GIT_SEQUENCE_EDITOR=true git rebase -q -i --autosquash main
git log --oneline main..login
```

```text
b8e2f40 Add login tests
71c3d9a Add login form
```

(`GIT_SEQUENCE_EDITOR=true` accepts the todo list without opening an editor — in normal use you'd just save the file Git opens.)

## pull --rebase

When `git pull` finds that both you and the remote have new commits, `git pull --rebase` replays your local commits on top of the remote ones instead of creating a "Merge branch 'main' of ..." commit:

<!-- check: skip -->
```bash
git pull --rebase
# or make it the default:
git config --global pull.rebase true
```

## Merge or rebase?

| | Merge | Rebase |
|---|---|---|
| History | True record, with merge commits | Linear, easier to read |
| Rewrites commits | No — always safe | Yes — only on your own branches |
| Conflicts | Resolved once | Possibly once per commit |
| Typical use | Merging PRs into main | Updating your feature branch; cleaning up before a PR |

Many teams do both: **rebase** your feature branch onto `main` while you work, and **squash-merge** the PR.

## Exercises

1. Create a `main` with 2 new commits and a `feature` branch with 2 commits. Rebase `feature` onto `main` and confirm the history is linear.
2. Start a rebase that conflicts, then abort it. Check that the branch is unchanged.
3. Make three commits "Add page", "fix", "fix again", then squash them into one commit called "Add page" without opening an editor. (Hint: `git reset --soft`, or fixup commits.)

## Solutions

::: details Solution 1
<!-- check: run -->
```bash
git switch -q main
git switch -q -c ex1
echo 1 > ex1.txt && git add . && git commit -q -m "ex1 part 1"
echo 2 >> ex1.txt && git commit -q -am "ex1 part 2"
git switch -q main
echo m1 > m1.txt && git add . && git commit -q -m "main change 1"
echo m2 > m2.txt && git add . && git commit -q -m "main change 2"

git switch -q ex1
git rebase -q main
git log --oneline --graph -5          # one straight line
git merge-base --is-ancestor main ex1 && echo "main is now an ancestor of ex1"
```
:::

::: details Solution 2
<!-- check: run -->
```bash
before=$(git rev-parse HEAD)
git switch -q -c ex2
echo "ex2 version" > m1.txt && git commit -q -am "ex2 edits m1"
git switch -q main
echo "main version" > m1.txt && git commit -q -am "main edits m1"
git switch -q ex2
ex2_before=$(git rev-parse HEAD)

git rebase main || true      # conflict
git rebase --abort
[ "$(git rev-parse HEAD)" = "$ex2_before" ] && echo "unchanged ✅"
```
:::

::: details Solution 3
<!-- check: run -->
```bash
git switch -q main
git switch -q -c page
echo "page" > page.txt && git add . && git commit -q -m "Add page"
echo "fix" >> page.txt && git commit -q -am "fix"
echo "fix again" >> page.txt && git commit -q -am "fix again"

git reset --soft HEAD~3          # undo 3 commits, keep all changes staged
git commit -q -m "Add page"
git log --oneline main..page     # just one commit
```
:::
