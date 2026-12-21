"""The pace, filler and pause numbers worked out from word timestamps."""

from nexora.handler.delivery_metrics import delivery_metrics


def test_delivery_metrics_count_fillers_and_long_pauses():
    words = [
        {"word": "um", "start": 0.0, "end": 0.4},
        {"word": "I", "start": 0.5, "end": 0.7},
        {"word": "agree", "start": 3.5, "end": 4.0},
    ]
    metrics = delivery_metrics("um I agree", words, 5.0)
    assert metrics["word_count"] == 3
    assert metrics["fillers"] == {"um": 1}
    assert metrics["long_pauses"] == 1
    assert metrics["longest_pause_sec"] == 2.8


def test_delivery_metrics_for_silence_are_zero():
    assert delivery_metrics("", [], 3.0)["word_count"] == 0
