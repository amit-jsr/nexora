---
name: run-tests
description: Run the Nexora tests before a commit, and also scan for unused imports and leftovers. Lists what was and was not verified. Use when the user says run the tests, check, verify, or is about to commit.
---

# Run the tests

Run from the repo root. Report real output; do not say "passes" without running it.

1. Run the tests:
   ```bash
   cd backend && python -m pytest -q
   ```
   They use a temporary database and stubs for Whisper and OpenAI, so no key or internet is needed.

   If `pytest-cov` is installed, also report coverage of the app code (leave the test files out of the number):
   ```bash
   cd backend && python -m pytest -q --cov=. --cov-report=term-missing
   ```
   If it is not installed, say so and skip it. Do not install it without asking. The percentage only shows the code ran
   under the stubs; it says nothing about real OpenAI or Whisper calls.

2. Look for unused imports and variables. If `ruff` is installed:
   ```bash
   cd backend && python -m ruff check . --select F,B,I --ignore B008 --exclude .venv
   ```
   If it is not installed, say so and skip this step. Do not install it into the user's environment without asking.

3. Look for leftovers a commit should not have:
   - `git status --short` for stray files (`.env`, anything under `data/`, `__pycache__`)
   - a search for `print(`, `TODO` and `breakpoint(` in `backend/` outside `tests/`

4. Clean up after yourself: remove `backend/.pytest_cache`, `backend/.coverage` and any `__pycache__` folders you created.

5. Finish with two short lists:
   - **Verified:** what you ran, with the result.
   - **Not verified:** always include real OpenAI calls and real Whisper transcription, because the tests stub both.

Do not commit or push. The owner does that.
