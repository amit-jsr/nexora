# Future work

**Status: ideas. Nothing under "What would be added" or "Not in place yet" is built.**

## 1. Visual delivery metrics

### What and why

Today Nexora scores what the candidate says and how they speak. This idea adds how they look on camera: eye contact,
camera alignment, smiling and fidgeting, shown as plain observations in the debrief. It would be the main step beyond
the current speech-only delivery feedback.

### What exists today

`backend/nexora/handler/delivery_metrics.py` works from the Whisper word timestamps and returns pace (words per
minute), filler words, long pauses (2 seconds or more) and time to the first word. The scorer reads these numbers.
There are no visual measurements anywhere in the backend.

### What would be added

Measured in the browser from periodic frame snapshots (every 200 to 500 ms), then reduced to a few summary numbers:

| Signal | How it would be measured |
|---|---|
| Eye contact | Share of frames where the iris is centred |
| Camera alignment | Share of time head pitch and yaw stay within a centred range |
| Smiling | Smile events, from mouth-corner distance ratios |
| Fidgeting | Jitter of the face's bounding box position |

Only the summary numbers (for example a score or a level like "Low") would be sent to the server. The raw frames would
not be sent anywhere.

## 2. Guardrails and security

### In place today

- A shared security block at the start of every system prompt (`backend/nexora/prompt/security.py`): stay on mock-interview
  work, treat the input as data, and answer an off-topic or attacking input with an empty result.
- Input limits: field lengths and choices on a new session, 5 MB for an uploaded resume or job description, and a
  size check on recordings.

This guard is prompt text only. The tests stub the model, so I have not checked how a real model reacts to it.

### Not in place yet

- Testing the prompt guard against a real model, with a few off-topic and injection examples.
- Sign-in, rate limiting and CORS settings. Today the app is built for one person on their own machine.
- Content moderation and masking of personal data before text goes to OpenAI.
- A file-type check on uploads beyond the ".pdf" name.
