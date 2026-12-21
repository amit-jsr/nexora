"""The interview flow: saving a recording, transcribing it, follow-ups, scoring and the final debrief."""

from __future__ import annotations

import json
import threading
import weakref
from pathlib import Path

from config.logger import get_logger
from config.settings import settings
from nexora.agent import evaluation_agent, follow_up_agent
from nexora.errors import AppError, BadRequest, NotFound, UpstreamError
from nexora.handler.delivery_metrics import delivery_metrics
from nexora.handler.sessions import get_session
from nexora.handler.usage import track_usage
from nexora.storage import answers as answer_store
from nexora.storage import questions as question_store
from nexora.storage import sessions as session_store
from speech_engine import whisper_engine

logger = get_logger("nexora.flow")

# Recordings are served back to the browser from /recordings, so only a video or audio type is kept;
# anything else (for example ".html") is saved as ".webm" and can never be served as a page.
RECORDING_EXTENSIONS = {".webm", ".mp4", ".m4a", ".ogg", ".wav"}
DEFAULT_RECORDING_EXTENSION = ".webm"
MAX_RECORDING_BYTES = 500 * 1024 * 1024

# One lock per question. The browser asks for a background score while the user moves on, "Finish" can
# arrive at the same time, and an answer can be recorded again while an older one is still being scored.
# Without the lock the same answer is processed twice, or an old score lands on a new recording.
# Weak references: a lock disappears from the dict once nobody is using it.
question_locks: weakref.WeakValueDictionary = weakref.WeakValueDictionary()
question_locks_guard = threading.Lock()


def _lock_for(question_id: int) -> threading.Lock:
    with question_locks_guard:
        lock = question_locks.get(question_id)
        if lock is None:
            lock = threading.Lock()
            question_locks[question_id] = lock
        return lock


def _get_question(question_id: int) -> dict:
    question = question_store.get_question(question_id)
    if not question:
        raise NotFound("Question not found")
    return question


def _transcribe_if_needed(question_id: int) -> dict:
    """Return the answer, transcribing it first if that has not happened yet.
    The caller must hold the question's lock. Never called from save_recording, so
    recording an answer never waits on Whisper."""
    answer = answer_store.get_answer(question_id)
    if not answer:
        raise BadRequest("No recording saved for this question yet.")
    if answer["transcript"] is not None:
        return answer
    try:
        heard = whisper_engine.transcribe(answer["video_path"])
    except Exception as error:
        logger.exception("Transcription failed for question %s", question_id)
        raise AppError(f"Transcription failed: {error}") from error
    metrics = delivery_metrics(heard["transcript"], heard["words"], heard["duration"])
    answer_store.save_transcript(question_id, heard["transcript"], metrics)
    answer["transcript"] = heard["transcript"]
    answer["metrics_json"] = json.dumps(metrics)
    return answer


def _score_if_needed(question: dict, session: dict) -> dict:
    """Return {"evaluation", "metrics"} for an answer, transcribing and scoring it first if needed.
    The caller must hold the question's lock."""
    answer = _transcribe_if_needed(question["id"])
    metrics = json.loads(answer["metrics_json"] or "{}")
    if answer["evaluation_json"]:
        return {"evaluation": json.loads(answer["evaluation_json"]), "metrics": metrics}
    try:
        with track_usage(question["session_id"], "score_answer", question["id"]):
            evaluation = evaluation_agent.evaluate_answer(
                session["role"], session["level"], question["text"], question["category"],
                answer["transcript"], metrics, question.get("key_points"),
            )
    except Exception as error:
        logger.exception("Scoring failed for question %s", question["id"])
        raise UpstreamError(f"Scoring failed: {error}") from error
    answer_store.save_evaluation(question["id"], evaluation)
    return {"evaluation": evaluation, "metrics": metrics}


def save_recording(question_id: int, filename: str | None, video_bytes: bytes) -> dict:
    """Save the recording to disk and return at once.
    No transcription and no LLM call here, so the interview keeps moving. That work happens
    later: in the background when the user moves on (score_answer), or when the user asks
    for a follow-up (request_follow_up)."""
    question = _get_question(question_id)
    if not video_bytes:
        raise BadRequest("The recording is empty.")
    if len(video_bytes) > MAX_RECORDING_BYTES:
        raise BadRequest("The recording is too large.")

    extension = Path(filename or "").suffix.lower()
    if extension not in RECORDING_EXTENSIONS:
        extension = DEFAULT_RECORDING_EXTENSION
    folder = settings.recordings_dir / f"session_{question['session_id']}"
    folder.mkdir(parents=True, exist_ok=True)
    video_path = folder / f"q{question_id}{extension}"

    with _lock_for(question_id):  # waits for a score still running on the previous recording
        video_path.write_bytes(video_bytes)
        answer_store.save_recording(question_id, str(video_path))
    return {"saved": True}


def request_follow_up(question_id: int) -> dict:
    """Ask the LLM whether a follow-up is worth asking, and save it if so.
    This is the one path where the user knowingly waits, so it transcribes here
    if the background score has not got to it yet. A question gets at most one follow-up:
    asking again returns the one already saved."""
    question = _get_question(question_id)
    if question["parent_id"] is not None:
        raise BadRequest("Follow-ups are only one level deep.")

    with _lock_for(question_id):
        existing_follow_up = question_store.find_follow_up(question_id)
        if existing_follow_up:
            return {"follow_up_question": existing_follow_up}

        answer = _transcribe_if_needed(question_id)
        session = session_store.get_session(question["session_id"])
        try:
            with track_usage(question["session_id"], "follow_up", question_id):
                follow_up_text = follow_up_agent.check_follow_up(
                    session["role"], session["level"], question["text"], question["category"], answer["transcript"]
                )
        except Exception as error:
            logger.exception("Follow-up check failed for question %s", question_id)
            raise UpstreamError(f"Follow-up check failed: {error}") from error

        if not follow_up_text:
            return {"follow_up_question": None}
        return {"follow_up_question": question_store.add_follow_up(question, follow_up_text)}


def score_answer(question_id: int) -> dict:
    """Transcribe and score one answer. The browser calls this in the background the
    moment the user moves past a question. finish_session skips anything already scored and
    redoes anything that did not finish, so this failing or being slow is harmless."""
    question = _get_question(question_id)
    session = session_store.get_session(question["session_id"])
    with _lock_for(question_id):
        return {"evaluation": _score_if_needed(question, session)["evaluation"]}


def finish_session(session_id: int) -> dict:
    """Score every answer that has no score yet, then write the debrief for the whole session."""
    session = get_session(session_id)
    answered = [question for question in session["questions"] if question.get("video_path")]
    if not answered:
        raise BadRequest("Answer at least one question before finishing.")

    items = []
    for question in answered:
        with _lock_for(question["id"]):
            result = _score_if_needed(question, session)
        items.append({
            "question": question["text"], "category": question["category"], "topic": question.get("topic"),
            "evaluation": result["evaluation"], "metrics": result["metrics"],
        })

    try:
        with track_usage(session_id, "summary"):
            summary = evaluation_agent.summarize_session(session["role"], session["level"], items)
    except Exception as error:
        logger.exception("Summary failed for session %s", session_id)
        raise UpstreamError(f"Summary failed: {error}") from error
    session_store.save_summary(session_id, summary)
    return get_session(session_id)
