# Local API

HTTPS only at localhost port 8443. All API routes start with /api/v1. Bodies are JSON up to 32 KiB. Send the exact origin on mutations. Except for the one-time bootstrap, protected writes require the session cookie and x-csrf. Use integer cents, ISO dates and local HH:MM in the trip's IANA time zone; the original NYC/DC catalog uses Eastern time. See src/backend/contracts and src/frontend/contracts.ts for shapes.

| Method | Relative route | Request and reply |
|---|---|---|
| GET | health/live | Public live flag |
| POST | session/bootstrap | code → owner, csrf and Secure HttpOnly Strict cookie |
| DELETE | session | Revoke session and cancel associated work |
| GET | health | Aggregate readiness, queue, alerts and current reset confirmation |
| GET | academic-events | start, end → overlapping public events up to five days |
| GET | transport-options | campus, start, city=NYC, optional terminal → references and connection evidence |
| GET | attractions | city and optional interest → venue records |
| POST | planning-jobs | trip with explicit budget, travelers and starting location, optional text and structured → 202 job |
| POST | itineraries/{id}/revision-jobs | version, day, optional text, target, cheaper, count, protected, add, order, fill, drop or expanded → 202 job |
| POST | planning-jobs/{source}/revision-jobs | version 1, day, source confirmation and a supported target-day revision → 202 job; source must be the caller's unexpired, completed, non-pending unsaved preview |
| GET | jobs/{id} | State and any unexpired candidate |
| DELETE | jobs/{id} | Cancel and discard |
| GET | itineraries | Optional cursor → items and next |
| GET | itineraries/{id} | Versioned plan |
| POST | itineraries | job, confirm and accept_partial → id, version and pending backup flag |
| DELETE | itineraries/{id} | Required version query → deletion |
| POST | local-plans/reset | confirmation from current health response → owner reset |

The root and compiled assets are public. Setup, feed import, restore and release changes are CLI-only. A wider preview remains pending. Resubmit the same expanded constraints with broader true and proposal equal to the preview job ID before saving the new candidate. For a new trip, adoption can update pace, interests and ranking. The traveler submits again before saving. A validated saved-day or unsaved-draft revision proceeds to review and explicit confirmation. Ordered IDs must be unique, belong to the selected day, retain protected and required stops, and be feasible when recomputed; optional removal requires `drop`. Draft revisions cannot expand scope and the server resolves the source plan rather than trusting one submitted by the client. Protected IDs must be distinct, present on that day and at most six. Concurrent identical requests from the same session are rejected. Incomplete plans and unrecognized issues cannot be saved; recognized unknown-cost or estimated-travel warnings require explicit acknowledgment. A save retry uses its original body and job ID. Candidate expiry is five minutes. A failed backup leaves a committed plan and a pending warning.

Errors carry a safe code and detail. 401 means expired or missing access, 403 denied origin, credential or CSRF, 404 unknown object, 409 stale version or confirmation, 413 body limit, 422 invalid fields, 429 saturation or exchange throttling and 503 dependency failure. Tests live under tests/backend/api and tests/integration/test_api_journeys.py.


## Discovery and travel

Authenticated GET routes include `discovery/timezone`, `discovery/search`, `discovery/place/{place_id}` and `discovery/recommendations`. The POST routes `journeys/search`, `transit/route` and `attractions/availability` expose source-dependent options or validation. Route results do not change confirmed times unless the user selects an applicable anchor. A model tool call never authorizes a save.


The optional `transit/route` request accepts `arrival_deadline` as a same-day local clock. For a source-backed returned route, `validation` reports `fits`, `conflicts` or `unverified` against the submitted stop gap; a missing or ambiguous deadline is unverified. This does not validate an entire itinerary, modify it or guarantee service. Planning and revision job results may contain `instruction_review` with the original request, observed proposed/considered effects and heuristic text fragments requiring review. These are request-local and do not establish exhaustive understanding.
