"""The fake answers the tests give in place of Whisper and the LLM, and a counter for how often each is used."""

TWO_QUESTIONS = [{"text": "Q1?", "category": "technical", "key_points": ["a"]}, {"text": "Q2?"}]
HEARD = {
    "transcript": "I used Redis",
    "duration": 5.0,
    "words": [
        {"word": "I", "start": 0.0, "end": 0.3},
        {"word": "used", "start": 0.4, "end": 0.7},
        {"word": "Redis", "start": 0.8, "end": 1.2},
    ],
}
EVALUATION = {"overall": 7, "scores": {"relevance": 7}, "improvements": ["be specific"]}
SUMMARY = {"overall_score": 7, "hire_signal": "yes", "headline": "Solid"}


class Calls:
    """How many times each stubbed outside service was used."""

    def __init__(self) -> None:
        self.transcribe = 0
        self.evaluate = 0
        self.follow_up = 0
