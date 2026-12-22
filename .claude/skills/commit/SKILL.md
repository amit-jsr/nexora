---
name: commit
description: Make one small, incremental commit in the owner's message style. Use when the user asks to commit.
---

# Commit in small steps

The owner wants a clean history of small commits, each one idea. Only run this when the user asks to commit.

## Message style

`type : scope`, all lowercase, with a space on both sides of the colon. On the `dev` branch the scope starts with `dev/`.

```
feat : dev/frontend setup
chore : dev/gitignore and env example
```

- `feat` for new code, `fix` for a bug fix, `chore` for hygiene and config, `docs` for docs, `test` for tests, `refactor` for restructuring.
- Keep the message to one short line. No body unless the user asks.
- No `Co-Authored-By` line or any other attribution in the message.

## Steps

1. Run `git status --short` and `git branch --show-current`.
2. Pick one group of files that belongs together. Do not use `git add .` or `git add -A`.
3. Stage that group by path, then run `git diff --cached --stat` to confirm only those files are staged.
4. Refuse to stage `.env`, anything under `data/`, `__pycache__`, `.pytest_cache`, `.venv`. Warn the user if they ask for one.
5. Commit with the message above.
6. Run `git log --oneline -3` and report the result. Do not push. End by telling the user to run `/push` when they want to send it.
