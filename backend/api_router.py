"""The routes: read the request, call one function in nexora/handler/, return its result."""

from __future__ import annotations

from fastapi import APIRouter, File, UploadFile

from nexora.handler import flow, sessions, topics, uploads
from nexora.handler.schema import NewSession

router = APIRouter()


# ---- Setup form ----


@router.get("/api/topics")
def get_topics():
    return topics.list_topics()


@router.post("/api/extract-text")
async def extract_text(file: UploadFile = File(...)):
    return uploads.extract_text(file.filename, await file.read())


# ---- Sessions ----


@router.post("/api/sessions")
def create_session(body: NewSession):
    return sessions.create_session(body)


@router.get("/api/sessions")
def list_sessions():
    return sessions.list_sessions()


@router.get("/api/sessions/by-uid/{uid}")
def get_session_by_uid(uid: str):
    return sessions.get_session_by_uid(uid)


@router.get("/api/sessions/{session_id}")
def get_session(session_id: int):
    return sessions.get_session(session_id)


@router.post("/api/sessions/{session_id}/retry")
def retry_session(session_id: int):
    return sessions.retry_session(session_id)


@router.post("/api/sessions/{session_id}/finish")
def finish_session(session_id: int):
    return flow.finish_session(session_id)


@router.delete("/api/sessions/{session_id}")
def delete_session(session_id: int):
    return sessions.delete_session(session_id)


# ---- Questions ----


@router.post("/api/questions/{question_id}/answer")
def submit_answer(question_id: int, file: UploadFile = File(...)):
    return flow.save_recording(question_id, file.filename, file.file.read())


@router.post("/api/questions/{question_id}/follow-up")
def request_follow_up(question_id: int):
    return flow.request_follow_up(question_id)


@router.post("/api/questions/{question_id}/score")
def score_answer(question_id: int):
    return flow.score_answer(question_id)
