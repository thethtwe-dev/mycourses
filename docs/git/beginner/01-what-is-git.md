# What is Git? Install & Configure

## The problem Git solves

Without version control, projects end up like this:

```
report.docx
report_v2.docx
report_v2_final.docx
report_v2_final_REALLY_final.docx
report_v2_final_su_edits.docx
```

Which is the latest? What changed between versions? How do you combine Su's edits with yours?

**Version control** solves this: there's one folder, and a database of every saved version (called a **commit**) with a message explaining it. You can compare any two versions, restore old ones, and merge work from several people.

## Git in one picture

```
  working directory        staging area          repository (.git)
  (your files)             ("index")             (history of commits)
 ┌─────────────────┐     ┌───────────────┐     ┌───────────────────┐
 │ edit files here │────▶│ git add       │────▶│ git commit        │
 │                 │     │ choose what   │     │ save a snapshot   │
 │                 │     │ to save next  │     │ forever           │
 └─────────────────┘     └───────────────┘     └───────────────────┘
          ▲                                              │
          └──────────────── git restore / switch ◀───────┘
```

1. You **edit** files in the working directory.
2. You **stage** the changes you want with `git add`.
3. You **commit** them — Git stores a permanent snapshot with your message.

The staging area lets you commit only some of your changes — for example, the bug fix but not the half-finished feature in another file.

## Git vs GitHub

| Git | GitHub |
|---|---|
| A program on your computer | A website / company (owned by Microsoft) |
| Tracks history locally, works offline | Hosts Git repositories online |
| Free, open source, created by Linus Torvalds in 2005 | Adds pull requests, issues, Actions, Pages... |

Alternatives to GitHub include GitLab and Bitbucket — they all host the same Git repositories.

## Installing Git

- **macOS:** run `git --version` in Terminal; if it's missing, macOS offers to install the Command Line Tools. Or `brew install git`.
- **Windows:** install [Git for Windows](https://git-scm.com/download/win). It includes **Git Bash**, a terminal where all commands in this course work.
- **Linux:** `sudo apt install git` (Ubuntu/Debian) or `sudo dnf install git` (Fedora).

```bash
git --version
```

```text
git version 2.47.0
```

Any version from 2.30 upwards is fine for this course.

## First-time setup

Tell Git who you are — this name and email are recorded in every commit you make:

```bash
git config --global user.name "Thet Htwe"
git config --global user.email "thet@example.com"
```

::: tip Use the same email as your GitHub account
That way GitHub links your commits to your profile. If you want to keep your email private, GitHub gives you a `...@users.noreply.github.com` address in **Settings → Emails**.
:::

A few more settings worth having:

```bash
git config --global init.defaultBranch main     # name the first branch "main"
git config --global core.editor "code --wait"   # use VS Code for commit messages (optional)
git config --global pull.rebase false           # default behaviour of `git pull` (explained later)
```

Check your settings:

<!-- check: run -->
```bash
git config --global --list
```

```text
user.name=Thet Htwe
user.email=thet@example.com
init.defaultbranch=main
```

`--global` settings live in `~/.gitconfig` and apply to every repository. Without `--global`, a setting applies only to the current repository — handy for using a work email in work projects.

## Getting help

```bash
git help commit        # full manual page
git commit -h          # short summary of options
```

## Exercises

1. Install Git and check the version.
2. Configure your name and email, and set the default branch to `main`.
3. Find out which file `--global` settings are stored in, and look inside it.

## Solutions

::: details Solution 1
```bash
git --version
```
If you see `command not found`, Git isn't installed (or the terminal was opened before the installation finished — open a new one).
:::

::: details Solution 2
<!-- check: run -->
```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git config --global init.defaultBranch main
git config --global user.name        # prints just one value to confirm
```
:::

::: details Solution 3
<!-- check: run -->
```bash
git config --global --list --show-origin
cat ~/.gitconfig
```

```text
[user]
	name = Your Name
	email = you@example.com
[init]
	defaultBranch = main
```
It's a plain text file in your home folder — you can edit it directly too.
:::
