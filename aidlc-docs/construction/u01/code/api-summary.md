# HTTP boundary

## Current review · December 15, 2026

The planning endpoint returns a pending interpretation for supported preference changes. Revision accepts six distinct protected IDs at most, then checks membership against the selected day. API save requires the existing job-specific confirmation and a nonpending draft. See docs/api.md and tests/integration/test_api_journeys.py.

## Earlier implementation record

backend/app.py registers api/sessions.py, lookups.py, jobs.py and itineraries.py. The UI shell, liveness and one-time exchange are public. Remaining requests require the owner session and secure origin. Writes require CSRF after exchange. Cancellation discards the result. It cannot undo a save. tests/integration/test_api_journeys.py exercises both cities. tests/backend/api covers access, lookups and reset. See docs/api.md for routes.
