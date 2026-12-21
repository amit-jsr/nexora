"""Create, read, retry and delete interview sessions."""

from __future__ import annotations

import shutil
from pathlib import Path

from config.logger import get_logger
from config.settings import settings
from nexora.agent import question_agent
from nexora.errors import BadRequest, NotFound, UpstreamError
from nexora.handler.schema import NewSession
from nexora.handler.topics import pick_subtopics
from nexora.handler.usage import save_usage, track_usage
from nexora.storage import sessions as session_store

logger = get_logger("nexora.sessions")


def _recording_url(video_path: str) -> str:
    """Stored paths are absolute, so they break if the project folder is moved or renamed.
    Fall back to whatever follows the 'recordings' folder in the old path."""
    path = Path(video_path)
    try:
        return "/recordings/" + path.relative_to(settings.recordings_dir).as_posix()
    except ValueError:
        parts = path.parts
        if "recordings" not in parts:
            return ""
        folder_index = len(parts) - 1 - parts[::-1].index("recordings")
        return "/recordings/" + "/".join(parts[folder_index + 1:])


def get_session(session_id: int) -> dict:
    session = session_store.get_session_with_questions(session_id)
    if not session:
        raise NotFound("Session not found")
    for question in session["questions"]:
        if question["video_path"]:
            question["video_url"] = _recording_url(question["video_path"])
    return session


def get_session_by_uid(uid: str) -> dict:
    session_id = session_store.find_session_id_by_uid(uid)
    if session_id is None:
        raise NotFound("Session not found")
    return get_session(session_id)


def list_sessions() -> list[dict]:
    return session_store.list_sessions()


def create_session(body: NewSession) -> dict:
    is_topic_mode = body.mode == "topic"
    if not is_topic_mode and not (body.job_description or body.resume):
        raise BadRequest("Add a resume or a job description so the questions can be tailored, or switch to iMock for topic practice.")
    try:
        with track_usage() as usage:
            if is_topic_mode:
                subtopics = pick_subtopics(body.topics, body.num_questions)
                questions = question_agent.generate_topic_questions(body.role, body.level, subtopics, body.difficulty, body.style)
            else:
                questions = question_agent.generate_questions(
                    body.role, body.level, body.job_description, body.resume, body.num_questions,
                    body.focus, body.difficulty,
                )
    except Exception as error:  # show OpenAI errors (bad key, quota) in the UI
        logger.exception("Question generation failed")
        raise UpstreamError(f"Question generation failed: {error}") from error

    session_id = session_store.create_session(
        role=body.role, level=body.level, difficulty=body.difficulty,
        job_description=None if is_topic_mode else body.job_description,
        resume=None if is_topic_mode else body.resume,
        mode=body.mode, settings=body.settings().model_dump(),
        questions=questions, default_category="concept" if is_topic_mode else "technical",
    )
    save_usage(session_id, usage, "generate_questions")  # the tokens spent generating the questions
    return get_session(session_id)


def retry_session(session_id: int) -> dict:
    """Starts a new attempt with the same settings and the same main questions.
    No LLM call is made, and the old attempt keeps its scores."""
    original = get_session(session_id)
    main_questions = [question for question in original["questions"] if not question.get("parent_id")]
    new_session_id = session_store.create_session(
        role=original["role"], level=original.get("level"), difficulty=original.get("difficulty"),
        job_description=original.get("job_description"), resume=original.get("resume"),
        mode=original.get("mode") or "personalized", settings=original.get("settings"),
        questions=main_questions, default_category=None,
        retry_of=original["uid"], source_uid=original.get("source_uid") or original["uid"],
    )
    session_store.add_usage(new_session_id, 0, 0, "generate_questions")  # a retry reuses the questions, so this step costs nothing
    return get_session(new_session_id)


def delete_session(session_id: int) -> dict:
    if not session_store.delete_session(session_id):
        raise NotFound("Session not found")
    shutil.rmtree(settings.recordings_dir / f"session_{session_id}", ignore_errors=True)
    return {"deleted": session_id}
