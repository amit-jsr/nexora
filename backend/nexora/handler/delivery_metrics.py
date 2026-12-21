"""How an answer was delivered: pace, filler words and pauses, worked out from word timestamps."""

from __future__ import annotations

import re

FILLERS = [
    "um", "umm", "uh", "uhh", "er", "ah", "hmm",
    "like", "basically", "actually", "literally",
    "you know", "i mean", "sort of", "kind of", "so yeah",
]
LONG_PAUSE_SEC = 2.0


def delivery_metrics(transcript: str, words: list, clip_duration: float) -> dict:
    """Return the numbers the scorer reads: words per minute, fillers, long pauses and time to the first word."""
    if not words:
        return {"word_count": 0, "speaking_time_sec": 0, "wpm": 0, "fillers": {},
                "filler_count": 0, "filler_rate_per_100": 0, "long_pauses": 0,
                "longest_pause_sec": 0, "time_to_first_word_sec": None,
                "clip_duration_sec": round(clip_duration or 0, 1)}

    speaking_time = max(words[-1]["end"] - words[0]["start"], 1e-6)
    word_count = len(words)

    lowered = " " + re.sub(r"[^a-z' ]", " ", transcript.lower()) + " "
    fillers = {}
    for filler in FILLERS:
        times_used = len(re.findall(rf"(?<=\s){re.escape(filler)}(?=\s)", lowered))
        if times_used:
            fillers[filler] = times_used
    filler_count = sum(fillers.values())

    gaps = [words[index + 1]["start"] - words[index]["end"] for index in range(word_count - 1)]
    long_pauses = [gap for gap in gaps if gap >= LONG_PAUSE_SEC]

    return {
        "word_count": word_count,
        "speaking_time_sec": round(speaking_time, 1),
        "wpm": round(word_count / speaking_time * 60),
        "fillers": fillers,
        "filler_count": filler_count,
        "filler_rate_per_100": round(filler_count / word_count * 100, 1),
        "long_pauses": len(long_pauses),
        "longest_pause_sec": round(max(gaps), 1) if gaps else 0,
        "time_to_first_word_sec": round(words[0]["start"], 1),
        "clip_duration_sec": round(clip_duration or 0, 1),
    }
