# U01 · Browser experience

Functional design for review. [Records](domain-entities.md) · [Workflows](business-logic-model.md) · [Rules](business-rules.md)

## Page structure and ownership

AppShell owns the active session, view, selected plan ID and selection generation in memory. SessionGate wraps the authenticated workspace. Inside it, the header contains HealthPanel and sign-out. SavedTrips and TripEditor flank the main Results region on wide screens. On narrow screens use a single flow in that order with a skip link to results. Results contains JobProgress, JourneyPanel, DayCards, RevisionReview and SaveStatus. ConfirmationDialog is shared by destructive actions and review steps. Only one active selection can update the screen.

Routes below are relative to /api/v1. All private calls require a valid session. Mutations require origin and anti-forgery checks. No raw provider markup, token in a URL or locally stored chat history.

| Component | Inputs and local state | Interaction and contract |
|---|---|---|
| SessionGate | one-use credential, session state, expiry | POST /session/bootstrap, clear token immediately. DELETE /session on logout. Clear all transient views and focus sign-in on expiry. |
| HealthPanel | authenticated readiness, last refresh | GET /health. Show app, model, data, backup and protection states separately. Public /health/live only reports liveness. Offer structured mode if model unavailable. |
| SavedTrips | current ID, dirty flag, summaries, cursor | GET /itineraries, then GET /itineraries/{id}. Display destination, dates and last update. Announce empty list. Confirm discarding a draft before switching. Refresh after save, delete or reset. |
| TripEditor | normalized request, provisional fields, validation errors | Mode, city, dates, party, food, daily cap, interests, pace, ranking and venue constraints. GET /attractions for valid IDs. Show interests-first as the default with an explicit Less travel option. POST /planning-jobs returns a ticket. |
| CampusFields and WindowEditor | mode, campus, confirmed anchors, margins, date-specific inputs | GET /academic-events and /transport-options for supported context. Mark links as references. Ask for missing boundary windows and disclose the intersection on a one-day trip. Hide and clear campus fields on General. |
| JobProgress | job ID, epoch, selection generation, status | GET /jobs/{id} until terminal or expiry. DELETE /jobs/{id} to cancel. Stop polling on exit. Announce queued, working and outcome changes only. Do not replay a lost job. |
| JourneyPanel and SourceDetails | paths, assumptions, status, stamps | Show feeder legs, transfer waits, terminal access, margin arithmetic and official links. Explain the ten-minute rule and identify unverifiable links. Separate unknown from a verified miss. |
| DayCards | local date, ordered visits, gaps, cost status, unscheduled reasons | Show estimated travel, evidence beside each fact, per-person and group amounts, excluded costs and unknown fees. Partial results offer an explicit change or keep action. |
| RevisionReview | saved ID/version, target, proposal, diff and confirmations | POST /itineraries/{id}/revision-jobs. Ask target versus general savings. Show old and new visits, times, cost and unchanged dates. Submit replies bound to the proposal. Require separate permission for optional removal or wider scope. Reject returns to saved view. |
| SaveStatus and ConfirmationDialog | candidate, accepted changes, current version, receipt | POST /itineraries only on explicit save. Distinguish saving, saved, backup pending, backup failed and save failed. DELETE /itineraries/{id} for one plan. POST /local-plans/reset for all owner plans. No restore control in the browser. |

## Interaction and failure checks

- Use real labels and fieldsets. Show each limit from R1 beside the field, including food ≤ daily cap. Focus a linked error summary, retain entered values and connect inline messages to inputs. A provisional model suggestion needs confirmation before becoming a trusted value.
- A keyboard traveler can choose Cornell, enter North Campus, review evidence, accept a change, save and switch trips. A General traveler can complete the flow without any campus field. Preserve meaningful heading order and visible focus. Use descriptive links such as “Check TCAT schedule” and text for historical, incomplete and fallback states.
- Announce job and receipt changes in a polite live region. Reserve immediate alerts for blocking failures. Dialogs name the affected trip or all trips, focus Cancel first, contain focus, support Escape and return focus to the trigger or next remaining heading. No destructive action occurs on dismissal.
- A 401 clears private views, 403 blocks the action, 404 avoids disclosing other owners, 409 offers reload without overwrite, 422 highlights inputs, 429 offers manual retry and 503 explains the unavailable capability. Never disclose stack traces or private paths. Decline stale responses by generation even if they arrive successfully.
- Verify keyboard and screen-reader navigation, narrow layouts and zoom. Reflow diffs as labeled Before and After blocks. Keep warnings and controls reachable without hover, color or horizontal scrolling.
