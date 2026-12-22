# Nexora: notes for an AI assistant

Nexora is an AI mock-interview app: a FastAPI backend, one static page (`frontend/index.html`), SQLite,
faster-whisper for transcription and the OpenAI API for questions and scoring. Read `README.md` for what it does and
`docs/architecture.md` for how it fits together.

## Commands

Run from `backend/` with the virtual environment active (`.venv` in the repo root).

- Start: `uvicorn main:app --port 8000`, then open http://localhost:8000
- Test: `pytest -q`. It needs no OpenAI key and no internet: Whisper and the LLM are replaced by stubs.
- Setup on a new machine, every setting and troubleshooting: `docs/setup.md`.

## Where things go

- `main.py`: app startup and error handling. `api_router.py`: the routes, which only read the request and call one function.
- `nexora/handler/`: the logic. `agent/`: model calls. `prompt/`: prompt text. `storage/`: all SQL.
- `db_engine/`, `llm_engine/`, `speech_engine/`, `helpers/`: generic code that never imports from `nexora/`.
- `config/settings.py`: every setting. Read settings from there, not from `os.environ` elsewhere.
- Skills in `.claude/skills/`: `/run-tests` (verify before a commit), `/add-feature`, `/commit`, `/push` and `/raise-pr`.
- `.claude/settings.json` and its hook `.claude/hooks/guard-git.sh`: a git command that pushes to `main` or stages
  `.env` or `data/` is blocked, and `.env` cannot be read. If one of these is refused, that is why.
- Why it is built this way: `docs/architecture.md`. How the code runs, step by step: `docs/implementation.md`.

## Code style

1. Every file opens with a short docstring saying what it does.
2. One idea per line: a named variable instead of a chained expression, an early `return` or `raise` instead of deep nesting.
3. Comments say why, not what. Do not number steps in comments: the number is wrong as soon as a step moves.
4. Plain names: `session_id`, not `sid`. A function name is a verb (`save_recording`); a yes/no name starts with `is_` or `has_`.
5. One way to do each job: routes in `api_router.py`, SQL in `nexora/storage/` only, OpenAI only through
   `llm_engine/llm_caller.py` from an `agent/` file, prompt text and its builder in `prompt/`. Do not add a second pattern.
6. Errors shown to the user are short sentences with no ids, model names or file paths ("Session not found").
   Exception: when OpenAI, Whisper or the PDF reader fails, the message ends with their own error text
   ("Scoring failed: ..."), so a bad key or no credit is visible on the page.
7. A test names the behaviour: `test_retry_copies_main_questions_and_links_back`, not `test_retry_2`.
8. No dead code: no unused functions, imports, constants or empty folders.

## How to work in this repo

- **Do not commit or push unless asked.** The owner wants clean, deliberate commits.
- **Do not edit `frontend/index.html` or the "How it works" section of `README.md` unless asked.** Leave them as they are.
- Discuss a large design change before making it. Do one thing at a time.
- Say what was verified and what was not. The tests use stubs, so a passing test run does not prove a real OpenAI
  call or a real Whisper transcription works.
- Never put a key or personal data in a committed file. `.env` and `data/` are git-ignored; keep it that way.
- Keep the URLs of the 12 API endpoints stable, because the frontend calls them.
- When a docs claim is a number or a browser or platform, only write it if it was measured or tried.
