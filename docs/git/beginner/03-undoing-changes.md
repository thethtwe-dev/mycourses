# Undoing Changes

Everyone makes mistakes. The good news: with Git, almost nothing is permanent. This lesson covers the undo command for each situation.

Let's set up a small repository to experiment with:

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

(`git commit -a` stages all **already-tracked** files that changed, then commits — handy, but it won't add new files.)

## Which undo do I need?

| Situation | Command |
|---|---|
| I changed a file and want the last committed version back | `git restore <file>` |
| I staged a file by accident | `git restore --staged <file>` |
| My last commit message has a typo / I forgot a file | `git commit --amend` |
| Undo my last commit but keep the changes | `git reset --soft HEAD~1` |
| Undo a commit that's already **pushed** | `git revert <commit>` |
| Throw away commits and changes completely | `git reset --hard <commit>` ⚠️ |

## Discard changes in a file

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

::: warning restore cannot be undone
Uncommitted changes that you discard are gone — Git never saved them. Double-check with `git diff` first.
:::

## Unstage a file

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

## Fix the last commit: --amend

Forgot a file, or made a typo in the message? Amend replaces the last commit with a new one:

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

The old commit `b7d2e41` is replaced by `e93a6c8` (a new hash, because the content changed).

::: danger Only amend commits you haven't pushed
Amending rewrites history. If others already have the old commit, your histories will conflict. For pushed commits, use `git revert`.
:::

## git reset — move the branch back

`HEAD~1` means "one commit before HEAD", `HEAD~2` two before, and so on. `git reset` moves the current branch to another commit. Three modes decide what happens to the changes from the commits you "remove":

| Mode | Commits removed | Changes are... |
|---|---|---|
| `--soft` | ✅ | kept and **staged** |
| `--mixed` (default) | ✅ | kept but **unstaged** |
| `--hard` | ✅ | **deleted** ⚠️ |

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

The change is still there, ready to be committed again (maybe with a better message, or split into two commits).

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

::: tip Even --hard can usually be undone
`git reflog` remembers where your branch pointed recently, so "deleted" commits can be recovered for a while. See [Recovering from Mistakes](../advanced/02-recovering-from-mistakes).
:::

## git revert — undo a pushed commit safely

`revert` doesn't delete anything. It creates a **new commit that does the opposite** of an old one. History stays intact, so it's safe on shared branches.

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

You can revert any commit by its hash, not just the latest: `git revert 88e1d36`.

## Get an old version of a file

<!-- check: run -->
```bash
git restore --source=HEAD~2 story.txt    # story.txt as it was 2 commits ago
git diff --stat
git restore story.txt                    # never mind — back to the current version
```

## Summary

```
                      working dir     staging      commits
git restore file          ◀────────────── (from staging / last commit)
git restore --staged      ................ ◀─────── (unstage)
git commit --amend                                  replace last commit
git reset --soft HEAD~1                    ◀─────── move branch back, keep staged
git reset --hard HEAD~1   ◀──────────────────────── move branch back, discard ⚠️
git revert <commit>                                 new commit that undoes one
```

## Exercises

1. Edit a tracked file, then throw the edit away.
2. Make a commit with a typo in the message, then fix the message.
3. Make two commits, then undo both but keep all the changes (unstaged) so you can recommit them as one.
4. Commit a "bug", then undo it with `revert`. How many commits are in the log afterwards — and why is that good for a shared branch?

## Solutions

::: details Solution 1
<!-- check: run -->
```bash
echo "unwanted" >> story.txt
git diff                 # check what you're about to lose
git restore story.txt
```
:::

::: details Solution 2
<!-- check: run -->
```bash
echo "line 4" >> story.txt
git commit -q -am "Add lien 4"
git commit --amend -m "Add line 4"
git log --oneline -1
```
:::

::: details Solution 3
<!-- check: run -->
```bash
echo "line 5" >> story.txt && git commit -q -am "Add line 5"
echo "line 6" >> story.txt && git commit -q -am "Add line 6"

git reset HEAD~2            # --mixed is the default: changes kept, unstaged
git status --short          #  M story.txt
git commit -q -am "Add lines 5 and 6"
```
This is a simple way to **squash** several local commits into one.
:::

::: details Solution 4
<!-- check: run -->
```bash
before=$(git rev-list --count HEAD)
echo "bug" >> story.txt && git commit -q -am "Introduce a bug"
git revert --no-edit HEAD
after=$(git rev-list --count HEAD)
echo "$before → $after commits"
```
Two new commits: the bug and its revert. Nothing was removed from history, so anyone who already pulled the "bug" commit just pulls the revert too — no conflicts, and the history explains what happened.
:::
