# Your First Repository

Let's create a small project and track it with Git. Follow along in a terminal — every command on this page runs in order.

## git init — start tracking a folder

<!-- check: run -->
```bash
mkdir recipes
cd recipes
git init
```

```text
Initialized empty Git repository in /home/thet/recipes/.git/
```

Git created a hidden `.git` folder — that's the whole repository: history, branches and settings. Delete `.git` and the folder is just a normal folder again.

## git status — what's going on?

Create a file and ask Git:

<!-- check: run -->
```bash
echo "# Mohinga" > mohinga.md
echo "Fish soup with rice noodles." >> mohinga.md
git status
```

```text
On branch main

No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	mohinga.md

nothing added to commit but untracked files present (use "git add" to track)
```

**Untracked** means Git sees the file but isn't tracking it yet. Run `git status` often — it always tells you where you are and what you can do next.

## git add — stage changes

<!-- check: run -->
```bash
git add mohinga.md
git status --short
```

```text
A  mohinga.md
```

`A` = added to the staging area. Useful variations:

```bash
git add file1 file2      # specific files
git add src/             # everything in a folder
git add .                # everything in the current folder (check `git status` first!)
git add -p               # choose individual changes interactively ("patch" mode)
```

## git commit — save a snapshot

<!-- check: run -->
```bash
git commit -m "Add mohinga recipe"
```

```text
[main (root-commit) 3f2a9c1] Add mohinga recipe
 1 file changed, 2 insertions(+)
 create mode 100644 mohinga.md
```

Every commit gets a unique ID (a **hash**) like `3f2a9c1...`. Yours will be different — it's calculated from the content, author and time.

Without `-m`, Git opens your editor so you can write a longer message.

## The edit → add → commit cycle

<!-- check: run -->
```bash
echo "" >> mohinga.md
echo "## Ingredients" >> mohinga.md
echo "- catfish, lemongrass, banana stem" >> mohinga.md

echo "# Tea Leaf Salad" > lahpet.md

git status --short
```

```text
 M mohinga.md
?? lahpet.md
```

`M` = modified, `??` = untracked. Let's see exactly what changed:

## git diff — see changes

<!-- check: run -->
```bash
git diff
```

```diff
diff --git a/mohinga.md b/mohinga.md
--- a/mohinga.md
+++ b/mohinga.md
@@ -1,2 +1,5 @@
 # Mohinga
 Fish soup with rice noodles.
+
+## Ingredients
+- catfish, lemongrass, banana stem
```

Lines starting with `+` were added, `-` removed.

| Command | Shows |
|---|---|
| `git diff` | unstaged changes (working directory vs staging area) |
| `git diff --staged` | staged changes (what the next commit will contain) |
| `git diff main~1` | everything changed since the previous commit |

Commit the two changes **separately**, so each commit has one purpose:

<!-- check: run -->
```bash
git add mohinga.md
git commit -m "List mohinga ingredients"

git add lahpet.md
git commit -m "Add tea leaf salad recipe"
```

## git log — read the history

<!-- check: run -->
```bash
git log --oneline
```

```text
a81c4d2 (HEAD -> main) Add tea leaf salad recipe
6be03f7 List mohinga ingredients
3f2a9c1 Add mohinga recipe
```

Newest first. `HEAD -> main` means "you are here, on the `main` branch".

```bash
git log                        # full details: author, date, message
git log -p                     # with the diff of each commit
git log --stat                 # which files changed, and how much
git log --oneline --graph      # a text graph — very useful once you have branches
git log -- mohinga.md          # only commits that touched this file
git show 6be03f7               # one commit in detail
```

## .gitignore — files Git should never track

Some files don't belong in a repository: secrets, build output, dependencies, editor settings.

<!-- check: run -->
```bash
cat > .gitignore <<'EOF'
# secrets
.env

# dependencies & build output
node_modules/
__pycache__/
*.pyc
dist/

# OS / editor junk
.DS_Store
.vscode/
EOF

echo "API_KEY=super-secret" > .env
git status --short
```

```text
?? .gitignore
```

`.env` doesn't appear — it's ignored. Commit the `.gitignore` itself so everyone on the team shares it:

<!-- check: run -->
```bash
git add .gitignore
git commit -m "Ignore secrets, dependencies and OS files"
```

::: danger Never commit secrets
Passwords, API keys and tokens committed to Git stay in the history even after you delete the file — and on GitHub, bots scan public repositories for leaked keys within minutes. If it happens, **revoke the key immediately**; see [Recovering from Mistakes](../advanced/02-recovering-from-mistakes).
:::

[github/gitignore](https://github.com/github/gitignore) has ready-made `.gitignore` templates for every language.

## Moving and deleting files

Use Git's versions so the change is staged for you:

<!-- check: run -->
```bash
git mv lahpet.md tea-leaf-salad.md
git status --short
git commit -m "Rename lahpet.md to tea-leaf-salad.md"
```

```text
R  lahpet.md -> tea-leaf-salad.md
```

`git rm file` deletes a file and stages the deletion. `git rm --cached file` stops tracking a file but keeps it on disk — useful when you forgot to ignore something.

## Exercises

1. Create a new repository called `notes`, add a `README.md`, and make your first commit.
2. Change the README and add a second file. Use `git status` and `git diff` to look at the changes, then make **two** separate commits.
3. Show the history as a one-line log, then show only the commits that touched `README.md`.
4. Create a `secret.txt` file and make sure Git ignores it.

## Solutions

::: details Solution 1
<!-- check: run -->
```bash
cd ..               # leave the recipes folder
mkdir notes && cd notes
git init
echo "# My notes" > README.md
git add README.md
git commit -m "Add README"
```
:::

::: details Solution 2
<!-- check: run -->
```bash
echo "Things I learned about Git." >> README.md
echo "- git add stages changes" > git.md
git status --short      #  M README.md  /  ?? git.md
git diff                # shows the new README line

git add README.md
git commit -m "Describe what the notes are about"
git add git.md
git commit -m "Start Git notes"
```
:::

::: details Solution 3
<!-- check: run -->
```bash
git log --oneline
git log --oneline -- README.md
```

```text
d41e2a0 Describe what the notes are about
5c8b1f3 Add README
```
:::

::: details Solution 4
<!-- check: run -->
```bash
echo "secret.txt" >> .gitignore
echo "password123" > secret.txt
git status --short            # only .gitignore shows up, not secret.txt
git check-ignore -v secret.txt
git add .gitignore && git commit -m "Ignore secret.txt"
```

```text
.gitignore:1:secret.txt	secret.txt
```

`git check-ignore -v` tells you **which rule** ignores a file — great for debugging `.gitignore`.
:::
