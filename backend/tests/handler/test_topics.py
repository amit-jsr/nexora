"""Picking subtopics for topic practice."""

from nexora.handler.topics import pick_subtopics


def test_picked_subtopics_are_spread_across_the_chosen_topics():
    picks = pick_subtopics(["llm_fundamentals", "fine_tuning"], 6)
    topics = [pick["topic"] for pick in picks]
    assert len(picks) == 6
    assert topics.count("llm_fundamentals") == topics.count("fine_tuning") == 3
