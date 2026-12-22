# Architecture

Nexora is one FastAPI process plus a static page. Audio stays on the machine; only text goes to OpenAI. The backend
keeps generic platform folders apart from the one folder that holds the interview logic.

## Layers

```
browser (frontend/index.html)
   |  HTTP /api/...
api_router.py       the routes (grouped: setup, sessions, questions): read the request, call one handler function
   |
nexora/              everything specific to interviews
   |   handler/      the logic: what happens, in what order
   |   agent/        the model calls: send a prompt, check the reply
   |   prompt/       the prompt text and the functions that build each message
   |   storage/      the tables and all SQL
   |
db_engine/  llm_engine/  speech_engine/  helpers/     platform: generic, no interview words
config/                                               settings.py (every setting), logger.py
```

![Architecture flow: browser, routes, handler, agent, prompt, storage, engines and external services](architecture-flow.png)

The numbers follow one answer through the layers. It is simplified: the recording is saved first, and transcription and
scoring run later as separate requests.

Rules that keep it this way:

- **Platform and app stay separate.** `db_engine/`, `llm_engine/` and `speech_engine/` never import from `nexora/`.
  Interview tables, prompts and scoring live in `nexora/`.
- **`main.py` and `api_router.py` know about HTTP; nothing below them does.** `nexora/` raises `NotFound`, `BadRequest` or
  `UpstreamError` (`nexora/errors.py`), and `main.py` turns them into JSON.
- **SQL lives in `nexora/storage/` only.** OpenAI is called only through `llm_engine/llm_caller.py`.
  Every setting comes from `config/settings.py`.

The steps of one interview and the app's rules are in [nexora/README.md](../backend/nexora/README.md).

## Data

| Table | One row is | Notes |
|---|---|---|
| `sessions` | one interview attempt | `uid` is the random id used in page URLs. `retry_of` and `source_uid` link attempts made with Retake. `settings_json` keeps every setup choice. `summary_json` is the final debrief. |
| `questions` | one question | `position` orders them; a follow-up sits at its parent's position + 0.5 and has `parent_id`. |
| `answers` | one recording, 1:1 with a question | Holds the video path, then the transcript and metrics, then the evaluation, filled in as each step finishes. |
| `llm_usage` | one LLM call | Holds the step (for example scoring an answer), the tokens and the time it took. A call whose reply was unusable is counted too. |

Recordings are files in `data/recordings/session_<id>/`, not in the database.

## Decisions worth knowing

- **A bad request is stopped at the door.** `handler/schema.py` limits level, difficulty and style to the values the form
  offers, and `create_session` rejects a personalized interview with neither a resume nor a job description. Errors
  always come back as `{"detail": "text"}`, so the page can show them as they are.
- **Recording never waits on Whisper or the LLM.** Scoring runs in the background, and "Finish" does whatever is
  missing. One lock per question keeps a background score, "Finish" and a re-record from clashing. It is the only
  threading code we wrote. The rules are in [nexora/README.md](../backend/nexora/README.md).
- **Whisper loads once at startup**, so the first answer is not slow. The app still starts if it cannot load (for
  example the first run with no internet), and the model is tried again on the first answer.
- **Failures are logged with their traceback**, and the user sees a short message.
- **SQLite runs in WAL mode with foreign keys on**, and a busy database is waited on for 15 seconds, because a
  background score and an upload can write at the same moment.
- **LLM usage is counted per session and per step** (generating questions, scoring each answer, follow-up checks, the debrief), including calls that fail, since the tokens were still spent. The steps are rows in `llm_usage`; the session keeps the running total.
- **Privacy.** Audio and video never leave the machine. The LLM gets the resume and job description text, transcripts
  and delivery metrics.

## Limits and what comes next

The current build keeps data in SQLite and recordings on local disk, which fits a single server. That stops fitting when:

- many people use it at once (SQLite allows one writer at a time), or
- it runs on more than one server (the database file and recordings are on local disk).

Then the move is Postgres for the data and object storage for recordings, with Whisper and the LLM calls on a
background worker. `db_engine/` and `nexora/storage/` change, and so do the recording paths. Not built yet.

A larger idea for the feedback itself, not built yet, is in [future-work.md](future-work.md).
