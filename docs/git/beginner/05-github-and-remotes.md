# GitHub & Remotes

So far everything lived on your computer. A **remote** is a copy of the repository somewhere else — usually on GitHub — that you **push** your commits to and **pull** other people's commits from.

```
   your computer                         GitHub
 ┌────────────────┐    git push    ┌──────────────────┐
 │ local repo     │ ─────────────▶ │ remote "origin"  │
 │                │ ◀───────────── │                  │
 └────────────────┘  git pull /    └──────────────────┘
                     git fetch              ▲
                                            │ push / pull
                                    ┌───────┴────────┐
                                    │ teammate's repo│
                                    └────────────────┘
```

## Connecting to GitHub

GitHub doesn't accept your account password for Git commands. Use one of:

### Option A: SSH keys (recommended)

<!-- check: skip -->
```bash
ssh-keygen -t ed25519 -C "you@example.com"   # press Enter to accept the defaults
cat ~/.ssh/id_ed25519.pub                     # copy this PUBLIC key
```

Paste the public key in GitHub → **Settings → SSH and GPG keys → New SSH key**. Then test:

<!-- check: skip -->
```bash
ssh -T git@github.com
# Hi thethtwe-dev! You've successfully authenticated...
```

::: danger Never share the private key
`id_ed25519` (without `.pub`) is your private key. It never leaves your computer. Only the `.pub` file goes to GitHub.
:::

### Option B: HTTPS with GitHub CLI

Install the [GitHub CLI](https://cli.github.com) and run `gh auth login`. It configures everything, and `gh` also lets you create repos and pull requests from the terminal.

## Pushing an existing project

Create an **empty** repository on GitHub (no README), then:

<!-- check: skip -->
```bash
git remote add origin git@github.com:thethtwe-dev/recipes.git
git push -u origin main
```

- `origin` is the conventional name for "the main remote".
- `-u` (upstream) links your local `main` to `origin/main`, so afterwards plain `git push` and `git pull` know where to go.

## Try it locally

You don't need GitHub to practise. A **bare repository** (one without a working directory) on your own disk behaves exactly like a remote. The rest of this lesson uses one, so every command runs anywhere:

<!-- check: run -->
```bash
git init -q --bare server/recipes.git             # pretend this is GitHub

mkdir recipes && cd recipes && git init -q
echo "# Recipes" > README.md
git add . && git commit -q -m "Add README"

git remote add origin ../server/recipes.git
git remote -v
git push -u origin main
```

```text
origin	../server/recipes.git (fetch)
origin	../server/recipes.git (push)
To ../server/recipes.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
```

## Cloning

`git clone` downloads a complete copy of a repository — all files and the **entire** history — and sets up `origin` for you:

<!-- check: run -->
```bash
cd ..
git clone -q server/recipes.git recipes-su      # Su's computer
cd recipes-su
git log --oneline
```

```text
6f1a0e3 Add README
```

For GitHub it would be `git clone git@github.com:owner/repo.git`.

## Push and pull: working together

Su adds a recipe and pushes it:

<!-- check: run -->
```bash
echo "# Mohinga" > mohinga.md
git add . && git commit -q -m "Add mohinga (by Su)"
git push -q
```

Back on **your** computer, get Su's work:

<!-- check: run -->
```bash
cd ../recipes
git pull
ls
```

```text
Updating 6f1a0e3..b23c9d7
Fast-forward
 mohinga.md | 1 +
README.md  mohinga.md
```

## fetch vs pull

| Command | Does |
|---|---|
| `git fetch` | Downloads new commits into `origin/main`, but **doesn't touch your branch** |
| `git pull` | `git fetch` + merge `origin/main` into your branch |

`git fetch` is always safe — use it to look before you merge:

<!-- check: run -->
```bash
git fetch
git log --oneline main..origin/main    # commits on the remote that you don't have yet
git status
```

```text
On branch main
Your branch is up to date with 'origin/main'.
```

## When the remote has moved on: rejected push

If someone pushed while you were working, Git refuses to overwrite their work:

<!-- check: run -->
```bash
# Su pushes something new...
cd ../recipes-su
echo "# Lahpet" > lahpet.md && git add . && git commit -q -m "Add lahpet (by Su)" && git push -q

# ...while you committed something else
cd ../recipes
echo "Recipes from Myanmar." >> README.md && git commit -q -am "Describe the project"
```

<!-- check: run, error -->
```bash
git push
```

```text
 ! [rejected]        main -> main (fetch first)
error: failed to push some refs to '../server/recipes.git'
hint: Updates were rejected because the remote contains work that you do not
hint: have locally. ... use 'git pull' before pushing again.
```

Pull first (which merges Su's commit with yours), then push:

<!-- check: run -->
```bash
git pull --no-rebase --no-edit
git push
git log --oneline --graph -4
```

```text
*   4c8e2f1 Merge branch 'main' of ../server/recipes
|\
| * 1d7b3a6 Add lahpet (by Su)
* | 9e0c5d2 Describe the project
|/
* b23c9d7 Add mohinga (by Su)
```

::: tip A cleaner history with --rebase
`git pull --rebase` replays your commits **on top of** the remote ones instead of creating a merge commit, giving a straight line of history. Many teams set `git config --global pull.rebase true`. You'll learn rebase in the Intermediate level.
:::

## Pushing branches

<!-- check: run -->
```bash
git switch -q -c add-shan-noodles
echo "# Shan noodles" > shan.md && git add . && git commit -q -m "Add Shan noodles"
git push -u origin add-shan-noodles
git branch -r          # branches on the remote
```

```text
  origin/add-shan-noodles
  origin/main
```

On GitHub, a pushed branch is where a **pull request** starts — that's the next lesson.

::: danger Never force-push to a shared branch
`git push --force` overwrites the remote branch with yours, **deleting** commits others pushed. If you must (e.g. after rebasing your own feature branch), use `git push --force-with-lease`, which refuses if someone else pushed in the meantime.
:::

## README and the GitHub repository page

GitHub shows `README.md` on your repository's front page. A good README answers: what is this, how do I install/run it, and how do I contribute? Add a `LICENSE` file (e.g. MIT) if you want others to be allowed to use your code.

## Exercises

1. Create a bare "server" repository and a local project, connect them, and push.
2. Clone the server repository into a second folder (your "laptop"), make a commit there and push. Pull it into the first folder.
3. Make both folders commit to `main` at the same time, then get both pushed without losing anything.
4. Push a new branch and list the remote branches.

## Solutions

::: details Solution 1
<!-- check: run -->
```bash
cd ..
git init -q --bare server/notes.git
mkdir notes && cd notes && git init -q
echo "# Notes" > README.md && git add . && git commit -q -m "Start notes"
git remote add origin ../server/notes.git
git push -u origin main
```
:::

::: details Solution 2
<!-- check: run -->
```bash
cd ..
git clone -q server/notes.git notes-laptop
cd notes-laptop
echo "- learned git push" > today.md && git add . && git commit -q -m "Add today's notes"
git push -q

cd ../notes
git pull -q
ls        # README.md  today.md
```
:::

::: details Solution 3
<!-- check: run -->
```bash
cd ../notes-laptop
echo "laptop line" >> today.md && git commit -q -am "Laptop edit" && git push -q

cd ../notes
echo "desktop" > desktop.md && git add . && git commit -q -m "Desktop edit"
git push 2>/dev/null || echo "rejected — need to pull first"
git pull --no-rebase --no-edit -q
git push -q
git log --oneline --graph -4
```
:::

::: details Solution 4
<!-- check: run -->
```bash
git switch -q -c ideas
echo "idea" > ideas.md && git add . && git commit -q -m "Add ideas"
git push -q -u origin ideas
git branch -r
```
:::
