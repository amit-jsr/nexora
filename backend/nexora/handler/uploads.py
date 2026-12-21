"""Read the text out of a resume or job description the user uploads."""

from __future__ import annotations

from helpers.pdf_parser import parse_pdf
from nexora.errors import BadRequest

MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # a resume or job description; far more than any real one


def extract_text(file_name: str | None, file_bytes: bytes) -> dict[str, str]:
    """A PDF (by file name) is parsed; any other file is read as UTF-8 text."""
    if len(file_bytes) > MAX_UPLOAD_BYTES:
        raise BadRequest("That file is too large. Paste the text instead, or upload a smaller file.")
    if (file_name or "").lower().endswith(".pdf"):
        try:
            text = parse_pdf(file_bytes)
        except Exception as error:
            raise BadRequest(f"Could not read PDF: {error}") from error
    else:
        text = file_bytes.decode("utf-8", errors="ignore").strip()
    if not text:
        raise BadRequest("No extractable text found in that file.")
    return {"text": text}
