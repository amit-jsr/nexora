---
name: push
description: Push the current Nexora branch to origin. Use when the user asks to push.
---

# Push to origin

Only run this when the user asks to push. Never push to `main`, and never force-push.

## Steps

1. Run `git branch --show-current`. If it is `main`, stop and tell the user.
2. Run `git status --short` and `git log --oneline origin/<branch>..HEAD` (or `git log --oneline -5` if the branch is not on origin yet) to list the commits that will be sent.
3. Run `git push -u origin <branch>`. Do not use `--force`.
4. Report the result: the branch, the commit range pushed and the remote URL. If the push is rejected, show the error and stop; do not pull, rebase or force without asking.
