"""The one JSON call to the model: usage counting and a plain message when the reply is unusable."""

from types import SimpleNamespace

import pytest

from llm_engine import llm_caller


def fake_client(content, total_tokens=42):
    reply = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))],
                            usage=SimpleNamespace(total_tokens=total_tokens))
    return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=lambda **kwargs: reply)))


def test_json_reply_is_returned_and_its_tokens_are_counted(monkeypatch):
    monkeypatch.setattr(llm_caller, "client", lambda: fake_client('{"ok": true}'))
    usage = llm_caller.Usage()
    token = llm_caller.current_usage.set(usage)
    try:
        assert llm_caller.call_json("system", "user", model="m") == {"ok": True}
    finally:
        llm_caller.current_usage.reset(token)
    assert usage.tokens == 42


def test_reply_that_is_not_json_gives_a_plain_message(monkeypatch):
    monkeypatch.setattr(llm_caller, "client", lambda: fake_client("Sorry, I cannot help"))
    with pytest.raises(ValueError, match="not valid JSON"):
        llm_caller.call_json("system", "user", model="m")


def test_empty_reply_gives_a_plain_message(monkeypatch):
    monkeypatch.setattr(llm_caller, "client", lambda: fake_client(None))
    with pytest.raises(ValueError, match="empty reply"):
        llm_caller.call_json("system", "user", model="m")
