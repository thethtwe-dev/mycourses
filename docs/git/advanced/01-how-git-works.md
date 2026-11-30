# How Git Works Inside

Git feels much less magical once you see what's inside `.git`. It's a simple, elegant design: a **database of objects** plus a few **pointers**.

## Content-addressed storage

Git stores everything as **objects**, named by the **SHA-1 hash of their content**. The same content always gets the same hash, and changing even one byte gives a completely different hash.

<!-- check: run -->
```bash
mkdir internals && cd internals && git init -q
echo "hello" | git hash-object --stdin
```

```text
ce013625030ba8dba906f756967f9e9ca394464a
```

That hash is the same on every computer in the world — try it. This is why Git can detect corruption and why two repositories can quickly figure out which objects the other is missing.

## The four object types

| Object | Stores | Like... |
|---|---|---|
| **blob** | The contents of one file (no name!) | file data |
| **tree** | A list of names → blobs and sub-trees | a directory |
| **commit** | A tree (snapshot) + parent(s) + author + message | a saved version |
| **tag** | A name + message pointing to a commit (annotated tags) | a label |

Let's make a commit and look at its objects:

<!-- check: run -->
```bash
mkdir docs
echo "hello" > greeting.txt
echo "# Docs" > docs/index.md
git add . && git commit -q -m "First commit"

git cat-file -t HEAD          # type of the object HEAD points to
git cat-file -p HEAD          # pretty-print its contents
```

```text
commit
tree 8f4b1a2c3d...
author Thet Htwe <thet@example.com> 1748751600 +0630
committer Thet Htwe <thet@example.com> 1748751600 +0630

First commit
```

A commit is tiny: a pointer to a **tree**, author info and the message. Follow the tree:

<!-- check: run -->
```bash
git cat-file -p 'HEAD^{tree}'
```

```text
040000 tree 2a5f...    docs
100644 blob ce01362503... greeting.txt
```

Notice `greeting.txt`'s blob is `ce01362...` — the same hash we computed for "hello" above.

<!-- check: run -->
```bash
git cat-file -p ce013625030ba8dba906f756967f9e9ca394464a
```

```text
hello
```

So a commit is a **snapshot** of the whole project, not a list of changes:

```
 commit ─────▶ tree (/)
   │             ├── greeting.txt ──▶ blob "hello"
   │             └── docs/ ─────────▶ tree
   │                                   └── index.md ──▶ blob "# Docs"
   ▼
 parent commit ─▶ tree ...
```

### Snapshots are cheap

If a file didn't change, the new tree simply points to the **same blob** — nothing is copied. Make a second commit that only changes `greeting.txt`:

<!-- check: run -->
```bash
echo "hello again" > greeting.txt
git commit -q -am "Change greeting"

git rev-parse 'HEAD:docs'      # the docs/ tree in the new commit
git rev-parse 'HEAD~1:docs'    # the docs/ tree in the previous commit
```

Both lines print the **same hash**: the unchanged `docs/` folder is shared between the two snapshots.

Diffs (`git diff`, `git show`) are calculated on the fly by comparing snapshots. Internally, Git also compresses similar objects into **packfiles** to save space.

## Commits form a graph

Each commit stores its parent's hash (two for a merge commit). Because a commit's hash depends on its parent's hash, changing any old commit changes the hash of every commit after it — that's why rewriting history (amend, rebase) creates *new* commits, and why history can't be silently tampered with.

```
 A ◀── B ◀── C ◀── D        each commit points to its parent
```

## Branches and HEAD are just pointers

A **branch** is a tiny file containing a commit hash:

<!-- check: run -->
```bash
cat .git/refs/heads/main
git rev-parse main
```

Both print the same hash. Creating a branch writes one 41-byte file — that's why branches are instant and free.

**HEAD** tells Git which branch you're on:

<!-- check: run -->
```bash
cat .git/HEAD
```

```text
ref: refs/heads/main
```

When you commit, Git:

1. writes blob and tree objects for the staged content,
2. writes a commit object pointing to that tree and to the current commit as its parent,
3. moves the current branch pointer (`refs/heads/main`) to the new commit.

```
before commit:   HEAD → main → C          after:   HEAD → main → D
                                                                 │
                                                                 ▼
                                                                 C
```

### Detached HEAD

If you switch to a commit or tag directly (not a branch), HEAD points straight at a commit — **detached HEAD**:

<!-- check: run -->
```bash
git switch --detach HEAD~1
cat .git/HEAD          # a hash, not "ref: refs/heads/..."
git switch -q main     # go back to the branch
```

Looking around in detached HEAD is fine. If you make commits there, create a branch (`git switch -c name`) before leaving, or they'll only be reachable through the reflog.

## The index (staging area)

The index is a binary file, `.git/index`, listing the exact blob for each path that will go into the next commit:

<!-- check: run -->
```bash
git ls-files --stage
```

```text
100644 b2f3e5... 0	docs/index.md
100644 9c4d7a... 0	greeting.txt
```

`git add` writes a blob and updates this list; `git commit` turns the list into trees and a commit.

## Explaining everyday commands

| Command | What really happens |
|---|---|
| `git branch x` | Create `refs/heads/x` containing the current commit hash |
| `git switch x` | Point HEAD at `refs/heads/x`; update working files and index to that commit's tree |
| `git commit` | Write tree + commit objects; move the current branch to the new commit |
| `git reset --soft C` | Move the current branch to C (index and files untouched) |
| `git merge` (fast-forward) | Move the branch pointer forward |
| `git fetch` | Download missing objects; update `refs/remotes/origin/*` |
| `git tag -a v1` | Write a tag object; create `refs/tags/v1` |

## Exercises

1. Compute the hash Git would give a file containing `Mingalaba`, then create that file, add it, and verify the blob in the index has the same hash.
2. Make two commits. Using `git cat-file -p`, follow the second commit to its parent and print the parent's message.
3. Create a branch, then find the file that represents it inside `.git` and print its contents.

## Solutions

::: details Solution 1
<!-- check: run -->
```bash
expected=$(echo "Mingalaba" | git hash-object --stdin)
echo "Mingalaba" > hello-mm.txt
git add hello-mm.txt
actual=$(git ls-files --stage hello-mm.txt | cut -d' ' -f2)
[ "$expected" = "$actual" ] && echo "same hash: $actual"
```
:::

::: details Solution 2
<!-- check: run -->
```bash
git commit -q -m "Add Myanmar greeting"
parent=$(git cat-file -p HEAD | awk '/^parent/ {print $2}')
git cat-file -p "$parent" | tail -1
```

```text
Change greeting
```
:::

::: details Solution 3
<!-- check: run -->
```bash
git branch experiment
cat .git/refs/heads/experiment
```
(After `git gc`, refs may be moved into a single `.git/packed-refs` file — `git rev-parse experiment` always works.)
:::
