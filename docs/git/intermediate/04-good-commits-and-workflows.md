# Good Commits & Team Workflows

Git lets you record history any way you like. Teams that agree on **how** to commit and branch get a history that's actually useful.

## What makes a good commit?

1. **One logical change.** "Fix login redirect" — not "Fix login, update README, rename variables". Small, focused commits are easy to review, revert and understand.
2. **It works.** Every commit should build and pass the tests, so tools like `git bisect` (Advanced level) can test any point in history.
3. **A clear message** that explains *what* and *why*.

## Writing commit messages

```text
Redirect to the previous page after login            ← subject: ≤ 50 chars, imperative

Users were always sent to the dashboard after logging in, even when
they had followed a link to a specific order. We now store the
requested URL in the session and redirect there after a successful
login, falling back to the dashboard.                ← body: why, wrapped at ~72 chars

Fixes #42                                            ← references
```

Rules of thumb:

- Write the subject in the **imperative**, as if giving a command: "Add", "Fix", "Remove" — not "Added" or "Fixes". A good test: *"If applied, this commit will **‹subject›**."*
- No period at the end of the subject.
- Leave a blank line between subject and body.
- The body explains **why** — the diff already shows *what*.

| ❌ | ✅ |
|---|---|
| `fix` | `Fix crash when the cart is empty` |
| `updates` | `Update Go to 1.24 and refresh dependencies` |
| `asdfgh` | `Add CSV export for orders` |
| `Fixed bug in login and also changed colors` | Two commits: `Fix login redirect loop` + `Use brand colours on the login page` |

### Conventional Commits

Many projects use a standard prefix ([conventionalcommits.org](https://www.conventionalcommits.org)):

```text
feat: add CSV export for orders
fix(auth): redirect to the previous page after login
docs: explain how to run the tests
refactor: extract price calculation into its own function
test: cover empty-cart checkout
chore: update dependencies
feat!: remove the v1 API        ← "!" marks a breaking change
```

Tools can then generate changelogs and choose the next semantic version automatically (`feat` → minor, `fix` → patch, `!` → major).

## Branching workflows

### GitHub flow (simple — great default)

```
main   ●───────●───────────●──────────●───▶   always deployable
        ╲     ╱ ╲         ╱
         ●───●   ●───●───●       short-lived feature branches + PRs
```

1. `main` is always deployable.
2. For any change, create a descriptively named branch from `main`.
3. Open a pull request early; get review; CI must pass.
4. Merge into `main` → deploy.

### Trunk-based development

Like GitHub flow, but branches live only hours to a day or two, and everyone integrates into `main` ("trunk") very frequently. Unfinished features are hidden behind **feature flags** instead of long-lived branches. Used by many large tech companies for fast, continuous delivery.

### Git flow (heavier)

Separate `main` (releases), `develop` (integration), `feature/*`, `release/*` and `hotfix/*` branches. Suited to software with scheduled, versioned releases (desktop apps, libraries with several supported versions). For most web projects it's more process than needed.

::: tip Pick the simplest workflow that works
Start with GitHub flow. Add release branches only when you really need to maintain several versions at once.
:::

### Branch naming

Consistent names help everyone: `feature/csv-export`, `fix/login-redirect`, `docs/api-examples`, often with an issue number: `fix/42-login-redirect`.

## Git hooks: automatic checks before committing

**Hooks** are scripts Git runs at certain moments. A `pre-commit` hook can run a formatter or tests and **block** the commit if they fail; a `commit-msg` hook can check the message format.

<!-- check: run -->
```bash
mkdir hooks-demo && cd hooks-demo && git init -q

cat > .git/hooks/commit-msg <<'EOF'
#!/bin/sh
# Reject commit messages that don't follow Conventional Commits.
if ! head -1 "$1" | grep -qE '^(feat|fix|docs|refactor|test|chore)(\(.+\))?!?: .+'; then
    echo "✋ Commit message must look like 'feat: add something'" >&2
    exit 1
fi
EOF
chmod +x .git/hooks/commit-msg

echo "hello" > hello.txt && git add hello.txt
```

<!-- check: run, error -->
```bash
git commit -m "added stuff"
```

```text
✋ Commit message must look like 'feat: add something'
```

<!-- check: run -->
```bash
git commit -m "feat: add greeting file"
git log --oneline
```

Files in `.git/hooks/` aren't committed or shared. To share hooks with a team, use a tool like [pre-commit](https://pre-commit.com) (Python, works for any language), [Lefthook](https://github.com/evilmartians/lefthook), or Husky (JavaScript) — and run the same checks in CI, since anyone can skip local hooks with `git commit --no-verify`.

## Useful aliases

Save typing with aliases in `~/.gitconfig`:

<!-- check: run -->
```bash
git config --global alias.st "status --short"
git config --global alias.lg "log --oneline --graph --all --decorate"
git config --global alias.last "log -1 --stat"
git st
git lg
```

## Exercises

1. Rewrite these commit messages to follow the guidelines: `fixed stuff`, `Update`, `added new feature for users to be able to reset their password and also fixed typo`.
2. Write the same three as Conventional Commits.
3. Your team of 4 builds a web app deployed several times a day. Which workflow would you suggest, and why?
4. Write a `pre-commit` hook that refuses the commit if any staged file contains the text `TODO: remove`.

## Solutions

::: details Solution 1
- `fixed stuff` → `Fix total price when a coupon is applied twice` (be specific about *what* was fixed)
- `Update` → `Update README with setup instructions`
- The third does two things → two commits: `Add password reset by email` and `Fix typo on the signup page`
:::

::: details Solution 2
```text
fix(cart): apply each coupon only once
docs: add setup instructions to the README
feat(auth): add password reset by email
fix: correct typo on the signup page
```
:::

::: details Solution 3
**GitHub flow** (or trunk-based development): short-lived branches, a PR with review and CI for every change, merge to `main`, and deploy from `main`. With frequent deploys, there's no need for `develop` or release branches — they would only slow you down. Protect `main` so that CI must pass before merging.
:::

::: details Solution 4
<!-- check: run -->
```bash
cat > .git/hooks/pre-commit <<'EOF'
#!/bin/sh
if git diff --cached | grep -q '^+.*TODO: remove'; then
    echo "✋ Staged changes contain 'TODO: remove'" >&2
    exit 1
fi
EOF
chmod +x .git/hooks/pre-commit

echo "x = 1  # TODO: remove" > debug.py && git add debug.py
git commit -m "feat: add debug" && echo "should not get here" && exit 1 || echo "blocked ✅"

echo "x = 1" > debug.py && git add debug.py
git commit -q -m "feat: add config value" && echo "committed ✅"
```
`git diff --cached` shows exactly what's staged; `^+` matches only added lines, so removing an old `TODO: remove` is still allowed.
:::
