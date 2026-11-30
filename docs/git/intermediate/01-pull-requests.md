# Pull Requests & Code Review

On a team, people rarely push straight to `main`. Instead they push a branch and open a **pull request** (PR) — a proposal that says *"please review these changes and merge them into main."*

```
 1. branch      2. commits      3. push       4. open PR      5. review       6. merge
 main ──┐       ●──●──●         origin/       "Add login"     comments,       into main,
        └──▶ feature            feature       description     CI checks ✅    delete branch
```

A PR gives the team:

- **Code review** — another person reads the change before it's merged
- **Automatic checks** — tests and linters run on every PR (see [GitHub Actions](../advanced/03-github-actions))
- **Discussion** — questions and decisions are recorded next to the code
- **History** — months later, you can find *why* a change was made

## The workflow step by step

<!-- check: skip -->
```bash
git switch main
git pull                                  # start from the latest main
git switch -c fix-login-redirect          # 1. a branch for one change

# ... edit code, run tests ...
git add -A
git commit -m "Redirect to the previous page after login"   # 2. commit(s)

git push -u origin fix-login-redirect     # 3. push the branch
```

4. GitHub shows a banner **"Compare & pull request"** — or use the CLI:

<!-- check: skip -->
```bash
gh pr create --title "Redirect to the previous page after login" \
             --body "Fixes #42. Users were always sent to the dashboard."
```

5. Teammates review, CI runs. You push more commits to the **same branch** to address feedback — the PR updates automatically.

6. When approved and green, click **Merge** (or `gh pr merge`), then clean up:

<!-- check: skip -->
```bash
git switch main
git pull
git branch -d fix-login-redirect
```

## Writing a good pull request

**Title:** what it does, in a few words — `Add CSV export to the orders page`

**Description:**

```md
## What
Adds an "Export CSV" button to the orders page.

## Why
Customer support exports orders weekly by copy-pasting (#118).

## How
- New `/orders/export` endpoint that streams CSV
- Reuses the existing order filters

## Testing
- Unit tests for the CSV writer
- Tried with 10,000 orders locally: 0.4 s

## Screenshots
(before / after)
```

::: tip Keep PRs small
A 100-line PR gets a careful review in 10 minutes. A 2,000-line PR gets "LGTM 👍" after a quick scroll. Split big features into several PRs that each make sense on their own.
:::

Writing `Fixes #42` or `Closes #42` in the description automatically closes issue #42 when the PR is merged.

## Reviewing code

As a reviewer, look for:

1. **Correctness** — does it do what it says? Edge cases? Error handling?
2. **Tests** — is the new behaviour tested?
3. **Readability** — would you understand this in 6 months?
4. **Design** — does it fit the rest of the codebase?
5. **Security** — user input, SQL injection, secrets in code?

Be kind and specific. Comment on the code, not the person, and explain *why*:

| ❌ | ✅ |
|---|---|
| "This is wrong." | "This will crash when `items` is empty — `items[0]` raises an `IndexError`. Could we return early?" |
| "Use a map." | "Looking up users in a list is O(n) per request. A `dict` keyed by id would make it O(1). Not urgent though." |

Prefix optional suggestions with **nit:** ("nit: this variable name could be clearer") so the author knows what's blocking and what isn't. And point out good things too!

On GitHub, reviewers can **Comment**, **Approve**, or **Request changes**, and suggest exact code changes that the author applies with one click.

## Merge options on GitHub

| Button | Result | Use when |
|---|---|---|
| **Create a merge commit** | All commits + a merge commit | You want the full branch history |
| **Squash and merge** | All commits combined into **one** commit on main | Most teams' default: main stays clean, one commit per PR |
| **Rebase and merge** | Commits replayed onto main, no merge commit | Commits are already clean and meaningful |

## Protecting main

In the repository **Settings → Branches → Branch protection rules** (or **Rulesets**), you can require for `main`:

- a pull request before merging (no direct pushes)
- at least 1 approving review
- status checks (CI) to pass
- branches to be up to date before merging

This makes "main is always working" a rule instead of a hope.

## Forks: contributing to someone else's project

You can't push branches to repositories you don't own. Instead:

1. **Fork** the repository — your own copy on GitHub.
2. Clone **your fork**, create a branch, push to your fork.
3. Open a PR from your fork's branch to the original repository.

Keep your fork updated with the original (called **upstream**):

<!-- check: skip -->
```bash
git remote add upstream https://github.com/original-owner/project.git
git fetch upstream
git switch main
git merge upstream/main
git push
```

Read the project's `CONTRIBUTING.md` first — it explains their rules for code style, tests and commit messages.

## Issues

**Issues** track bugs, feature requests and tasks. A good bug report includes: what you did, what you expected, what happened instead, and versions/environment. Labels (`bug`, `good first issue`), assignees and milestones help organise them. Many open-source projects tag beginner-friendly issues as **good first issue** — a great way to make your first contribution.

## Exercises

1. Write a PR title and description for this change: *you added input validation to the signup form so that emails without "@" are rejected with an error message.*
2. Rewrite this review comment to be more helpful: *"Bad variable names."*
3. Your team wants every change on `main` to be reviewed and tested. Which branch protection settings would you turn on?
4. On GitHub, fork any small public repository, create a branch, change the README, and open a pull request **to your own fork's main** (so you can practise without bothering anyone).

## Solutions

::: details Solution 1
**Title:** `Validate email format on the signup form`

```md
## What
Rejects signup emails that don't contain "@", showing "Please enter a valid email address".

## Why
We had ~40 accounts last month with typos like "su.gmail.com" that could never receive the confirmation email.

## Testing
- Added tests for valid, missing "@", and empty emails
- Checked the error message appears in the form manually
```
:::

::: details Solution 2
> "The names `d`, `tmp` and `x2` make this function hard to follow. Something like `orders_by_day`, `current_total` and `discount_rate` would make the intent clear without the comment on line 12. What do you think?"

It says **where**, **why it matters**, and offers a **concrete suggestion**, as a question rather than an order.
:::

::: details Solution 3
- ✅ Require a pull request before merging
- ✅ Require approvals: 1 (or 2 for critical code)
- ✅ Dismiss stale approvals when new commits are pushed
- ✅ Require status checks to pass (select your CI job, e.g. `check`)
- ✅ Require branches to be up to date before merging
- ✅ Do not allow bypassing the above settings (applies to admins too)
:::

::: details Solution 4
<!-- check: skip -->
```bash
gh repo fork owner/small-repo --clone
cd small-repo
git switch -c improve-readme
echo "Practice edit" >> README.md
git commit -am "Add a practice line to the README"
git push -u origin improve-readme
gh pr create --repo YOUR-USERNAME/small-repo --base main --title "Practice PR" --body "Learning pull requests"
```
:::
