# AI USAGE

## 1. Tools and models

- **Claude chat**, outside the repository, for the design, skeleton and structure of the first version.
- **Claude Code** (VS Code extension) as my coding assistant in the repository. The latest session ran on Claude
  Sonnet 5.5.
- **In the product:** OpenAI `gpt-4.1` (questions, scoring, debrief) and `gpt-4.1-mini` (follow-up check), both
  changeable in `.env`, and faster-whisper `small` for local transcription.

## 2. Instructions and configuration

- [`CLAUDE.md`](CLAUDE.md): my project notes, code style and working rules for Claude Code.
- [`.claude/`](.claude/): five skills (`run-tests`, `add-feature`, `commit`, `push`, `raise-pr`), and `settings.json` with a
  `pytest` and git-read allowlist, a deny rule on reading `.env`, and a hook that blocks pushing to `main` and staging
  `.env` or `data/`.
- I did not use any MCP servers. Claude Code used only its built-in file, search and shell tools.

## 3. How AI was used

I worked with Claude Code one task at a time: restructuring, tests, docs and skills. I reviewed each step and decided
what to commit and push.

It was a hybrid. I designed the first version with Claude chat and made the layout, naming and rule decisions. Claude
Code wrote and changed code in the repository under my direction: the layered backend, tests, docs, skills and hook.

- **Skills:** I used `/commit`, `/push` and `/run-tests` to keep commits small and check the tests before each one.
- **AI helped with:** the layered restructure, the test suite, the docs and the diagram.
- **I decided:** the folder layout and names, the rules in `CLAUDE.md`, and what to commit and push.
- **I reviewed:** the docs and code against `CLAUDE.md`, and the wording of the docs.

## 4. How validation was checked

- `pytest -q`: 49 tests, with Whisper and OpenAI stubbed. Coverage of the app code is about 93%.
- A review of the code against the rules in `CLAUDE.md`.
