# The nexora folder

Records a spoken answer, transcribes it on this machine, and scores it with an LLM. It runs two ways: from a resume
and/or job description, or from a list of topics.

## Flow

```
create session -> record answer -> (background) transcribe + score -> optional follow-up -> finish -> debrief
```

| Step | Endpoint | What happens |
|---|---|---|
| 1 | `POST /api/sessions` | The LLM writes the questions. They are saved with the session. |
| 2 | `POST /api/questions/{id}/answer` | The recording is saved and the call returns at once. No transcription, no LLM. |
| 3a | `POST /api/questions/{id}/score` | Sent in the background when the user moves on. Transcribes, then scores. |
| 3b | `POST /api/questions/{id}/follow-up` | The one call the user waits on. Transcribes if needed, then asks the LLM if a follow-up is worth asking. |
| 4 | `POST /api/sessions/{id}/finish` | Scores any answer still missing a score, then writes the debrief. |
| 5 | `POST /api/sessions/{id}/retry` | Copies the main questions into a new attempt. No LLM call. |

## Where things live

| Folder | Holds |
|---|---|
| `prompt/` | The text of every prompt, and the function that builds each user message. Change the wording here. |
| `agent/` | The model calls: send a prompt, check the reply. `question_agent.py`, `follow_up_agent.py`, `evaluation_agent.py`. |
| `handler/` | The logic: `sessions.py`, `flow.py` (recording, follow-up, scoring, finish), `usage.py` (token counting), `delivery_metrics.py`, `topics.py`, `uploads.py` (text from a resume upload), `schema.py` (what a new-session request may contain). |
| `storage/` | The tables. `schema.py` creates them and adds missing columns; `sessions.py`, `questions.py` and `answers.py` hold the SQL. |

The platform folders next to `nexora/` (`db_engine/`, `llm_engine/`, `speech_engine/`) know nothing about interviews.
Only this folder does.

## Rules this app follows

- Recording never waits on Whisper or the LLM. Transcription and scoring are lazy and happen in the background.
- A question has one lock (`handler/flow.py`), so a background score and "Finish" never process the same answer twice.
- Recording an answer again waits for any score still running on the old recording, then clears the old transcript and score.
- A recording must not be empty or over 500 MB, and its extension must be a video or audio type; anything else is saved as `.webm`.
- A question has at most one follow-up. Asking again returns the saved one.
- "Finish" can be run again after a failure: answers already scored keep their score.
- A model reply is checked before it is used: no questions, a question without text, or too few topic questions
  is an error with a clear message, not a crash later.
- Resume, job description and transcript text is marked as data in the prompt, never as instructions.
