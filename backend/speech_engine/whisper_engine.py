"""Local speech-to-text (faster-whisper). Audio never leaves the machine."""

from __future__ import annotations

from functools import lru_cache

from faster_whisper import WhisperModel

from config.settings import settings

# Whisper tends to "clean up" disfluencies. Priming it with a disfluent prompt
# makes it keep "um", "uh", "like" etc., which we need for filler analysis.
DISFLUENT_PROMPT = "Umm, let me think, like, hmm... Okay, uh, so here's what I'm, you know, thinking."


@lru_cache(maxsize=1)
def get_model() -> WhisperModel:
    return WhisperModel(settings.whisper_model, device=settings.whisper_device, compute_type=settings.whisper_compute_type)


def transcribe(path: str) -> dict:
    """Transcribe a recorded clip (webm, mp4 and wav all work; PyAV does the decoding).

    Return {"transcript", "duration", "words": [{"word", "start", "end"}, ...]}.
    """
    segments, info = get_model().transcribe(
        path,
        language="en",
        word_timestamps=True,
        beam_size=settings.whisper_beam_size,
        vad_filter=True,
        initial_prompt=DISFLUENT_PROMPT,
    )
    words, text_parts = [], []
    for segment in segments:
        text_parts.append(segment.text.strip())
        for word in segment.words or []:
            words.append({"word": word.word.strip(), "start": word.start, "end": word.end})
    return {"transcript": " ".join(text_parts).strip(), "duration": info.duration, "words": words}
