# Nexora: AI Mock Interview

Records your answers, transcribes them locally with faster-whisper, and scores them with the OpenAI API.
Audio never leaves your system; only the transcript, delivery metrics, JD and resume text are sent to OpenAI.

## Setup

Needs Python 3.10+ and a browser that can record from the microphone.

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt
cp .env.example .env               # Windows cmd: copy .env.example .env. Then add your OPENAI_API_KEY
cd backend && uvicorn main:app --port 8000
```

Open http://localhost:8000 (use `localhost`, not an IP: the microphone only works there). The first run downloads the
Whisper model, so it takes a while. Full steps, settings and fixes: [docs/setup.md](docs/setup.md).

## How it works

1. Sign in with a name (a demo sign-in: it is saved only in this browser), then pick a mode on the landing page.
   **iVue** builds questions from your resume and/or a job description (at least one is required); **iMock** drills
   GenAI topics you choose. On the **New** tab, set the role, seniority, question count, difficulty and focus area.
   Your choices are remembered for next time.
2. You land in the room with the mic off. Click **Turn on mic** to grant access, then **Begin interview**
   once you're ready. Each question is read aloud (browser text-to-speech).
3. Press **Start answer** (or Space), answer, then **Stop and submit**. The clip is saved to
   `data/recordings/session_<id>/` right away, no waiting: nothing is transcribed yet.
4. You get two choices: **Next question** moves on immediately, and the answer is transcribed and scored in the
   background while you keep going. **Ask a follow-up** is the one moment that waits on you: it transcribes the
   answer and asks the LLM whether a follow-up is worth it.
5. When you're done, **End interview** takes you to a summary screen; **Analyze interview** scores anything that
   hasn't been scored yet and writes the debrief (overall score, a readiness label, top priorities, a practice plan).
   Every session lands in **History**: full interview ID (with a copy button), score, readiness decision, and the tokens and LLM time it used. History has search plus difficulty, status, decision and time-range filters, and pages of 10.
   **View** opens the report. An unfinished interview shows **Start / Continue interview** there, and every report has **Retake**: the same questions again as a new attempt (new ID, no new LLM call, linked back through "Retry of" / "Source interview"). Setup choices are saved with each session, so resuming or retaking uses the original settings.

Everything is stored in `data/interviews.db` (SQLite).

## Files

- `backend/main.py` and `api_router.py`: the app and its routes
- `backend/nexora/`: the interview logic, model calls, prompts and SQL (see its README)
- `backend/db_engine/`, `llm_engine/`, `speech_engine/`: generic SQLite, OpenAI and faster-whisper code
- `backend/config/`, `helpers/`: settings and logging, PDF text extraction
- `backend/tests/`: run with `cd backend && pytest -q` (Whisper and the LLM are stubbed)
- `frontend/index.html`: the whole UI (vanilla JS, no build step)
- `docs/`: `setup.md`, `architecture.md`, `implementation.md` and `future-work.md`. `CLAUDE.md`, `.claude/` and `AI_USAGE.md`: how AI was used.

## Notes

- Whisper normally drops "um" and "uh", so `speech_engine/whisper_engine.py` primes it to keep them. "like" and
  "actually" are counted as fillers even when used normally, so the scoring prompt tells the LLM to use judgment.
- The Nexora name and logo are AI-generated and used as project branding only; no trademark or copyright is claimed.
