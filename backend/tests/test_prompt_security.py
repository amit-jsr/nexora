"""Every system prompt starts with the shared safety rules, so none of them can be sent without a guard."""

from __future__ import annotations

import pytest

from nexora.prompt.evaluation import EVALUATION_PROMPT, SUMMARY_PROMPT
from nexora.prompt.follow_up import FOLLOW_UP_PROMPT
from nexora.prompt.questions import QUESTION_PROMPT, TOPIC_QUESTION_PROMPT
from nexora.prompt.security import SECURITY_RULES


@pytest.mark.parametrize(
    "prompt",
    [QUESTION_PROMPT, TOPIC_QUESTION_PROMPT, FOLLOW_UP_PROMPT, EVALUATION_PROMPT, SUMMARY_PROMPT],
)
def test_every_system_prompt_carries_the_security_rules_before_its_task(prompt):
    assert prompt.startswith("<system>\n<security>\n" + SECURITY_RULES)
    assert prompt.index("</security>") < prompt.index("<task_instructions>")
    assert prompt.endswith("</task_instructions>\n</system>")
