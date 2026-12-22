"""The app: startup, error handling, the routes (api_router.py), and the frontend and recordings it serves.
Run with `uvicorn main:app` from the backend folder.
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from api_router import router
from config.logger import get_logger
from config.settings import settings
from nexora.errors import AppError
from nexora.storage.schema import ensure_schema
from speech_engine import whisper_engine

logger = get_logger("nexora")
settings.recordings_dir.mkdir(parents=True, exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_schema()
    try:
        whisper_engine.get_model()  # load Whisper once at startup so the first answer is not slow
    except Exception:
        # For example the first run with no internet. History and setup still work, and the model
        # is tried again on the first answer.
        logger.exception("Whisper could not be loaded at startup")
    yield


app = FastAPI(title="Nexora — AI Mock Interview", lifespan=lifespan)


@app.exception_handler(AppError)
async def show_app_error(request: Request, error: AppError):
    return JSONResponse({"detail": error.detail}, status_code=error.status)


@app.exception_handler(RequestValidationError)
async def show_invalid_request(request: Request, error: RequestValidationError):
    """Same {"detail": "text"} shape as every other error, so the page can show it as it is."""
    problems = []
    for issue in error.errors():
        field = ".".join(str(part) for part in issue["loc"][1:])
        problems.append(f"{field}: {issue['msg']}")
    return JSONResponse({"detail": "; ".join(problems)}, status_code=422)


@app.middleware("http")
async def no_cache_frontend(request, call_next):
    """Make the browser recheck the page and its assets, so a code change shows on a normal refresh."""
    response = await call_next(request)
    if not request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-cache"
    return response


app.include_router(router)

# Mounted last: these catch everything the API routes did not.
app.mount("/recordings", StaticFiles(directory=settings.recordings_dir), name="recordings")
app.mount("/", StaticFiles(directory=settings.frontend_dir, html=True), name="frontend")
