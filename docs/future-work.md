# Future work: visual delivery metrics

**Status: an idea. Nothing in this file is built.**

## What and why

Today Nexora scores what the candidate says and how they speak. This idea adds how they look on camera: eye contact,
camera alignment, smiling and fidgeting, shown as plain observations in the debrief. It would be the main step beyond
the current speech-only delivery feedback.

## What exists today

`backend/nexora/handler/delivery_metrics.py` works from the Whisper word timestamps and returns pace (words per
minute), filler words, long pauses (2 seconds or more) and time to the first word. The scorer reads these numbers.
There are no visual measurements anywhere in the backend.

## What would be added

Measured in the browser from periodic frame snapshots (every 200 to 500 ms), then reduced to a few summary numbers:

| Signal | How it would be measured |
|---|---|
| Eye contact | Share of frames where the iris is centred |
| Camera alignment | Share of time head pitch and yaw stay within a centred range |
| Smiling | Smile events, from mouth-corner distance ratios |
| Fidgeting | Jitter of the face's bounding box position |

Only the summary numbers (for example a score or a level like "Low") would be sent to the server. The raw frames would
not be sent anywhere.
