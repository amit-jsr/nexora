"""Errors the handlers raise. main.py turns them into JSON, so nothing below it deals with HTTP."""


class AppError(Exception):
    status = 500

    def __init__(self, detail: str):
        super().__init__(detail)
        self.detail = detail


class NotFound(AppError):
    status = 404


class BadRequest(AppError):
    status = 400


class UpstreamError(AppError):
    """OpenAI (or another outside service) failed."""
    status = 502
