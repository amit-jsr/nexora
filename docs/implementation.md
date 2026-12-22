# Implementation guide

How the code fits together, by following one interview through the real files. For the layers and the reasons behind
them, read [architecture.md](architecture.md) first. For the rules of the interview itself, see
[nexora/README.md](../backend/nexora/README.md).

All paths are under `backend/`.

## 1. One interview, step by step

Every route in `api_router.py` reads the request and calls one function. The table shows which.

| Step | Route | Function that does the work | What it touches |
|---|---|---|---|
| Setup form data | `GET /api/topics` | `handler/topics.py: list_topics` | The topic list (iMock) |
| Read an uploaded resume | `POST /api/extract-text` | `handler/uploads.py: extract_text` | `helpers/pdf_parser.py` for a PDF; other files are read as UTF-8 |
| Start | `POST /api/sessions` | `handler/sessions.py: create_session` | `agent/question_agent.py` (one LLM call), then `storage/sessions.py` |
| Record an answer | `POST /api/questions/{id}/answer` | `handler/flow.py: save_recording` | Writes the file, then `storage/answers.py: save_recording`. No Whisper, no LLM. |
| Move to the next question | `POST /api/questions/{id}/score` | `handler/flow.py: score_answer` | Whisper, then `agent/evaluation_agent.py`, then `storage/answers.py` |
| Ask for a follow-up | `POST /api/questions/{id}/follow-up` | `handler/flow.py: request_follow_up` | Whisper if needed, then `agent/follow_up_agent.py`, then `storage/questions.py` |
| Finish | `POST /api/sessions/{id}/finish` | `handler/flow.py: finish_session` | Scores what is still unscored, then `evaluation_agent.summarize_session` |
| Retake | `POST /api/sessions/{id}/retry` | `handler/sessions.py: retry_session` | Copies the main questions. No LLM call. |
| Read, list, delete | `GET /api/sessions`, `GET /api/sessions/{id}`, `GET /api/sessions/by-uid/{uid}`, `DELETE /api/sessions/{id}` | `handler/sessions.py` | `storage/sessions.py`. Delete also removes the session's recordings folder. |

In more detail:

1. **Create.** `create_session` rejects a personalized interview with neither a resume nor a job description. In iMock
   (`mode == "topic"`) it picks one subtopic per question with `pick_subtopics` and calls
   `generate_topic_questions`. Otherwise it calls `generate_questions`. A failed call becomes
   `UpstreamError("Question generation failed: ...")`. The tokens spent are saved once the session exists.
2. **Record.** `save_recording` checks the clip is not empty and not over 500 MB, keeps the extension only if it is
   `.webm`, `.mp4`, `.m4a`, `.ogg` or `.wav` (anything else is saved as `.webm`), and writes
   `data/recordings/session_<session id>/q<question id>.<ext>`. It returns `{"saved": true}` at once.
3. **Score.** `score_answer` calls `_score_if_needed`, which calls `_transcribe_if_needed` (Whisper, then
   `delivery_metrics`) and then the scoring agent. Each stage checks whether its result is already saved and skips
   the work if so.
4. **Follow-up.** `request_follow_up` is the one call the user waits on. A follow-up can only hang off a main question,
   and a question has at most one: asking again returns the saved one. The agent may also answer "none".
5. **Finish.** `finish_session` needs at least one recorded answer. It runs `_score_if_needed` on each answered
   question, then writes the debrief and saves it as the session's summary.

## 2. What an answer row goes through

An `answers` row is created by `save_recording` and filled in by later steps. Each column is written by one function.

| Column | Written by | When |
|---|---|---|
| `video_path` | `storage/answers.py: save_recording` | On upload |
| `transcript`, `metrics_json` | `save_transcript` | At the first score or follow-up |
| `evaluation_json` | `save_evaluation` | After the answer is scored |

Recording again uses `INSERT OR REPLACE` on the row, so the old transcript, metrics and score are gone and the answer
starts over.

## 3. Where each rule lives

| Rule | Where |
|---|---|
| Allowed levels, difficulties and styles; text and question-count limits | `handler/schema.py` (`NewSession`) |
| Upload size limit (5 MB) and the PDF or text split | `handler/uploads.py` |
| Recording size limit, extension whitelist and the folder layout | `handler/flow.py` (`save_recording`) |
| One lock per question, so a background score, "Finish" and a re-record never clash | `handler/flow.py` (`_lock_for`) |
| Short user-facing errors | `nexora/errors.py`, turned into `{"detail": "text"}` by `main.py` |
| Invalid request bodies in the same `{"detail": ...}` shape | `main.py` (`show_invalid_request`) |
| Model replies are checked before use | `agent/question_agent.py` (`_read_questions`) and `llm_caller.call_json` (empty or non-JSON reply) |
| Filler words, long-pause limit (2 s), pace | `handler/delivery_metrics.py` |
| Whisper keeps "um" and "uh" | `speech_engine/whisper_engine.py` (`DISFLUENT_PROMPT`) |
| Every setting and its default | `config/settings.py` |
| Missing columns added to an older database | `storage/schema.py` (`NEW_COLUMNS`, `_migrate`) |
| WAL mode, foreign keys on, 15 s wait on a busy database | `storage/schema.py`, `db_engine/sqlite.py` |

## 4. A model call, from top to bottom

```
handler (flow.py / sessions.py)
   -> agent (evaluation_agent.py, ...)      builds the message with a function from prompt/
      -> llm_engine/llm_caller.call_json    the only code that talks to OpenAI
```

- `call_json` sends one system message and one user message, asks for a JSON reply and returns it parsed. It raises
  `ValueError` for an empty or invalid reply.
- Agents pick the model from settings: `openai_model` for questions, scoring and the debrief, and
  `openai_follow_up_model` for the follow-up check.
- **Usage counting.** `handler/usage.py: track_usage` opens a counter in a context variable. `call_json` adds the
  tokens and wait time of each call to it, and when the block ends the total is saved to `llm_usage` and the session.
  A call that raises before the model answers has no tokens to record, so nothing is saved for it. A reply that
  came back but was unusable is still counted.

## 5. Startup

`main.py` creates the app and, in `lifespan`, runs `ensure_schema()` and loads Whisper once so the first answer is not
slow. If Whisper cannot load (for example no internet on the first run), it logs the error and the app still starts;
the model is tried again at the first transcription.

Order matters at the bottom of the file: the API router is added first, then `/recordings` and `/` are mounted as
static folders, because those catch every path the API did not.

## 6. Changing things

| To change | Edit |
|---|---|
| The wording of a prompt | The file in `nexora/prompt/` (the text and the function that builds the message). The safety rules shared by every prompt are in `security.py` |
| A setting or its default | `config/settings.py`, then `.env.example` and the table in [setup.md](setup.md) |
| What counts as a filler word | `FILLERS` in `handler/delivery_metrics.py` |
| What a new session may contain | `handler/schema.py` |
| A new column | `NEW_COLUMNS` in `storage/schema.py` (and the SQL in the matching `storage/` file) |
| A whole new feature | Follow the `add-feature` skill: storage, handler, model call if needed, route, test, docs |

Keep the 12 API URLs as they are, because the frontend calls them.

## 7. Words used in the app

| Word | Meaning |
|---|---|
| iVue | The mode that builds questions from a resume and/or a job description |
| iMock | The mode that drills topics you choose |
| Lazy scoring | An answer is transcribed and scored later, not when it is recorded |
| Follow-up | One extra question the model may ask after an answer; never a follow-up to a follow-up |
| Retake | The same main questions as a new attempt, linked back to the first (`retry_of`, `source_uid`) |
| Debrief | The final summary: overall score, readiness label, priorities and a practice plan |
