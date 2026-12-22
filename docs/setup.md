# Setup and running

How to set Nexora up on a machine that has never run it, start it, change its settings and fix the usual problems.
For what it does, see the [README](../README.md).

## 1. What you need

| Need | Check it | If it is missing |
|---|---|---|
| Python 3.10 or newer (tried on 3.12) | `python --version` (`python3` on Linux/macOS, `py` on Windows) | python.org. On Windows, tick "Add python.exe to PATH". |
| Git | `git --version` | git-scm.com, or copy the project folder instead. |
| An OpenAI API key | none | Create one in your OpenAI account. It needs credit. |
| A browser with a microphone | none | Any browser that can record from the microphone. Which ones work has not been tested here. |

The first start needs internet: Whisper (the speech model; its size depends on `WHISPER_MODEL`) downloads then.

## 2. Get the code

```bash
git clone https://github.com/amit-jsr/nexora
cd nexora
```

Recordings and the database are not in the repository, so a new machine starts empty (see "Move your data" below).

## 3. Create the environment and install

Run these from the project folder (the one that contains `backend/` and `frontend/`). Do this once.

**Windows (cmd or PowerShell)**

```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r backend\requirements.txt
copy .env.example .env
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cp .env.example .env
```

You will see `(.venv)` at the start of the prompt when the environment is active. In every new terminal, run only the
`activate` line again. Run `pip install` again only when `backend/requirements.txt` changes.

If PowerShell refuses to run the activate script, run `Set-ExecutionPolicy -Scope Process Bypass` in that window,
or use cmd instead.

## 4. Add your key

Open the new `.env` file in the project folder and fill in the first line:

```
OPENAI_API_KEY=your-key-here
```

Leave the other lines as they are; they have defaults (see "Settings"). Never commit `.env`: git already ignores it.

## 5. Start it

```bash
cd backend
uvicorn main:app --port 8000
```

Open **http://localhost:8000**. Use `localhost`, not an IP address: browsers only allow the microphone on `localhost`
or https.

- **The first start is slow.** It downloads the Whisper model and loads it. Later starts are quicker, because the
  model is already on disk.
- **Stop** the server with `Ctrl+C`.
- **Auto-reload while editing code:** add `--reload`.

To confirm it works, start an interview, allow the microphone, record a short answer and press next. The terminal
shows the `/answer` and `/score` requests. The steps in the app are in the README under "How it works".

## 6. Settings (`.env`)

Every setting has a default, so only the key is required. Restart the server after changing any of them.

| Setting | Default | What it does |
|---|---|---|
| `OPENAI_API_KEY` | none | Your OpenAI key. Required. |
| `OPENAI_MODEL` | `gpt-4.1` | Writes the questions, scores answers and writes the debrief. Any chat model that supports JSON mode. |
| `OPENAI_FOLLOW_UP_MODEL` | `gpt-4.1-mini` | The quick follow-up check after an answer. Favor speed and cost. |
| `WHISPER_MODEL` | `small` | Speech model: `tiny`, `base`, `small`, `medium`, `large-v3` or `distil-large-v3`. Bigger is more accurate and slower. |
| `WHISPER_DEVICE` | `auto` | `cpu`, `cuda` or `auto`. |
| `WHISPER_COMPUTE_TYPE` | `int8` | `int8` for a CPU, `float16` for an NVIDIA GPU. |
| `WHISPER_BEAM_SIZE` | `1` | `1` is the fastest and usually gives nearly the same text. Raise it if you want slightly better accuracy. |
| `LOG_LEVEL` | `INFO` | `DEBUG`, `INFO` or `WARNING`. |

For an NVIDIA GPU, set `WHISPER_DEVICE=cuda` and `WHISPER_COMPUTE_TYPE=float16`, and try `medium` or `distil-large-v3`.

## 7. Tests

```bash
cd backend
pytest -q
```

The tests use a temporary database and replace Whisper and OpenAI with stubs, so they need no API key and no internet.
Passing means Python and the packages are installed correctly. It does not check your key, a real OpenAI call or the
speech model. Run them from the `backend` folder.

## 8. Where the data lives

| What | Where |
|---|---|
| Sessions, questions, answers, scores | `data/interviews.db` (SQLite). It is created when the server starts. The `-wal` and `-shm` files next to it appear while the server runs. |
| Recordings | `data/recordings/session_<id>/q<question id>.webm` |
| Your settings | `.env` (never committed) |

The whole `data/` folder is ignored by git, so recordings are never committed.

- **Back up:** stop the server, then copy `data/`.
- **Move your data to another machine:** stop the app, then copy the whole `data/` folder into the project folder on
  the new machine before its first start.
- **Start fresh:** stop the server and delete `data/interviews.db` (and the `-wal` and `-shm` files). Delete
  `data/recordings/` too if you want the recordings gone. Both are recreated on the next start.
- **Delete one interview:** use the delete button in History. It removes the session and its recordings.

## 9. Troubleshooting

| Problem | What to do |
|---|---|
| The page shows "Question generation failed: ..." | The text after the colon is OpenAI's own error, usually a missing or wrong key or no credit. Fix `OPENAI_API_KEY` in `.env` and restart. |
| `ModuleNotFoundError` when starting | The environment is not active, or the packages are missing. Activate `.venv` and run the `pip install` line again. Start `uvicorn` from the `backend` folder. |
| The microphone is blocked | Open `http://localhost:8000`, not an IP address, and allow the microphone in the browser. |
| Port 8000 is already in use | Start with another port (`--port 8001`) and open that one, or find the other process: `netstat -ano \| findstr :8000` on Windows. |
| The first start hangs or fails with no internet | The Whisper model must be downloaded once. The server still starts and logs "Whisper could not be loaded at startup", and it tries again at the first answer. Connect once, then retry. |
| "Transcription failed: ..." | Check the terminal log for the cause. On a CPU keep `WHISPER_COMPUTE_TYPE=int8`; `float16` needs an NVIDIA GPU. |
| Transcription is slow | Use a smaller `WHISPER_MODEL` (`base`), keep `WHISPER_BEAM_SIZE=1`, or use a GPU. |
| "database is locked" | The server waits 15 seconds for a busy database. If it keeps happening, another program has `data/interviews.db` open: close it. |
| A code change does not show in the browser | Refresh the page. Changes to `.env` or Python files need a server restart (or start with `--reload`). |
| `pytest` cannot find the modules | Run it from the `backend` folder. |
