"""PDF text extraction (pypdf)."""

from __future__ import annotations

from io import BytesIO

from pypdf import PdfReader


def parse_pdf(pdf_bytes: bytes) -> str:
    """Return the text of a PDF, page by page, from its bytes."""
    reader = PdfReader(BytesIO(pdf_bytes))
    return "\n".join((page.extract_text() or "").strip() for page in reader.pages).strip()
