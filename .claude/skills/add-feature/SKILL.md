---
name: add-feature
description: Add a new backend feature to Nexora that the frontend calls, through the project's layers (storage, handler, route, test, docs). Use when the user asks for a new feature, API or endpoint.
---

# Add a feature

Follow the layers in `docs/architecture.md`. Change one layer at a time, bottom up.

1. **Storage** (`backend/nexora/storage/`): any SQL goes here and nowhere else. A new column also goes in `NEW_COLUMNS`
   in `storage/schema.py`, so older databases are updated on startup.
2. **Handler** (`backend/nexora/handler/`): the logic. Raise `NotFound`, `BadRequest` or `UpstreamError` from
   `nexora/errors.py`; never return an HTTP response here. A new request body is a pydantic model in `handler/schema.py`.
3. **Model calls**, only if the feature needs the LLM: the prompt text goes in `nexora/prompt/`, the call in
   `nexora/agent/`, and the call itself only through `llm_engine/llm_caller.py`.
4. **Route** (`backend/api_router.py`): add it to the matching group (setup, sessions or questions). The route reads
   the request and calls one handler function, nothing more.
5. **Test** (`backend/tests/`): name it after the behaviour, for example `test_retry_copies_main_questions_and_links_back`.
   Cover the success path and one failure path. Reuse the stubs in `tests/stubs.py`.
6. **Docs**: if it changes the interview flow, update the table in `backend/nexora/README.md`.

Rules that apply:
- Keep every existing URL as it is; `frontend/index.html` calls them.
- Do not edit `frontend/index.html` unless the user asks. If the frontend needs a change, say what it is.
- No dead code: no unused function, import or constant.
- Run the `run-tests` skill when done, and report what was and was not verified.
