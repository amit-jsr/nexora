---
name: raise-pr
description: Open a pull request for the current Nexora branch with a clear description. Use when the user asks to raise, open or create a PR.
---

# Raise a pull request

The base branch is `main`. The working branch is usually `dev`. Pushing and opening a PR are visible to other people,
so confirm before each outward step.

1. **Look first.** Run `git status --short`, `git branch --show-current` and `git log main..HEAD --oneline`.
   - Stop and tell the user if the branch is `main`, or if there is nothing ahead of `main`.
   - If there are uncommitted changes, say so and ask whether to commit them. Do not commit on your own.
2. **Run the `run-tests` skill** and keep its verified / not-verified lists for the description.
3. **Read the change.** Run `git diff main...HEAD --stat`, then read the parts you will describe. Describe what is in
   the diff, not what you remember.
4. **Write the description** with these sections, each in plain words:
   - **What this changes:** one or two sentences.
   - **Why:** the problem or decision behind it.
   - **What changed:** the main files or folders.
   - **How it was checked:** the real commands and results from step 2.
   - **Not checked:** always say real OpenAI calls and real Whisper transcription are stubbed in the tests.
   Do not claim speed-ups, sizes or platform support that nobody measured.
5. **Show the title and body to the user and ask before pushing.** The title is one short line saying what changes.
6. **Push and open it**, after the user agrees:
   ```bash
   git push -u origin HEAD
   gh pr create --base main --title "<title>" --body-file <file with the description>
   ```
   Put the body file in the scratchpad or a temp folder, not in the repo.
7. **Report the PR link** and anything that was not done.

No "Generated with Claude Code" line or any other attribution in the PR body.

Never force-push, never merge, and never push to `main`.
