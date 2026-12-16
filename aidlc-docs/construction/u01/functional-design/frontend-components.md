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

## Planned online discovery and transit change

The [online discovery and transit design](online-discovery-and-transit.md) supersedes the fixed city selector and local-only discovery portions above for this planned change. It covers destination and must-see search, interest recommendations, an accessible map, transit legs and fallback. The current UI implements discovery, map display and travel guidance. Full accessibility and route verification remain open.

## Destination and travel controls refinement

Place destination search in the Destination field at the top of trip details, retain quick choices for the two bundled cities and keep the destination time-zone confirmation there. Present the separate must-see search without calling it online, while retaining a clear source/privacy notice. Group in-app transit and external transit and walking directions together for each successive itinerary stop. Existing route-availability and estimate warnings remain. This changes presentation of US-25 and US-26 and adds no new requirements or stories.

## Travel options beside the map

Place inter-stop transit lookup and external travel links in the map section after the map and place list, grouped by itinerary day. Do not put these controls inside the day cards or imply a connection between different days. The first stop of each day has no assumed origin. Existing US-26 and related routing requirements remain unchanged.

## Approved submission-readiness design · December 15, 2026

**Design approved December 15, 2026; browser acceptance remains pending.** Trip details retains the uncluttered destination search, quick picks, interests, must-see cards, readable field-specific errors and automatically determined destination time zone. Show date-specific known conflicts or unknown availability on place cards; never use color alone. Retain existing responsive navigation, map, images and source attributions.

JourneyPanel presents distinct outbound and return searches, direction-specific endpoints/date/earliest time, loading and unavailable states, provider provenance, and route cards with dates, local time zones and leg details. A separate explicit action confirms applicable arrival/departure anchors; show derived sightseeing windows and any conflict before replanning. Map-level transit stays grouped by day and clearly labels estimated versus validated travel. Selection is not a purchase or seat confirmation.

Show an interpretation review for supported free-text changes, including applied, unresolved and confirmation-required items. A revision view displays before/after changes and unchanged days; preserve existing saved state until confirmed. Provide text status, accessible names, keyboard operation and focus management for search results, route choice, confirmations and errors. Test loading, no results, unsupported hours, unknown prices, source outage, model fallback, cross-midnight travel and narrow/zoomed layouts.


## Model-first planning interface · December 15, 2026

Present the local Qwen assistant prominently at the beginning of new-trip planning, with a visible instruction field, supported examples, local-model status and clear explanation that dates, budgets and other structured fields remain the source of confirmed constraints. The text is interpreted only when the traveler submits the existing planning form; deterministic food handling must not be labeled as a Qwen action.

On a saved itinerary, expose a visible assistant revision form outside the collapsed trip-details panel, with day selection and a supported example for adding an existing catalog or selected place. Reuse the existing revision job, grounded tool requirements, deterministic checks, preview, fallback and explicit save confirmation. Keep structured revision controls available in trip details. Display actual model/tool status and evidence rather than claiming successful model use in advance. This is not a general chatbot or promise of arbitrary instructions.


## Current fuller-day presentation · December 15, 2026

Show the effective sightseeing window, scheduled activities, estimated transit, clearly labeled meal/personal and discretionary breaks, and meaningful uncovered intervals in each day. Explain when a day cannot be filled and offer concrete choices such as adding interests, confirming venue hours or changing pace/window when applicable; do not claim an unsupported cause. Provide a clear break preference and disclose its default. Allow an existing-day fuller-afternoon request through the assistant and structured controls, with a before/after preview, source status, protected-state disclosure and explicit save confirmation. Make controls and warnings keyboard accessible; retain the structured model-offline path.


## U01 correction · December 15, 2026

A pending new-trip suggestion stays separate from the editable trip. Show the differences and an explicit action for adopting supported preferences. Discard preserves all current inputs. A fallback cannot offer adoption. Regenerate from the form after adopting preferences. Keep review and confirmation separate from adoption. Render one Keep control per stop, including stops five and six. Disclose that typed additions search a limited set of matches and the traveler can choose a place directly.

## Implemented map workspace continuation

The direct UI redesign request replaces the document layout with persistent Explore/My Itinerary/Saved panels and a single map. MapWorkspace owns navigation, panel/sheet geometry, memory-only bookmarks and summary presentation. ExplorePanel owns discovery, filters and detail/back state. MapCanvas owns Leaflet lifecycle, markers, clustering, controls and schematic connections. MapInteraction coordinates card and timeline selection. Existing form, job, confirmation, source, journey, revision and protected-storage contracts remain authoritative.

The local assistant and advanced travel controls remain available in compact disclosures, superseding the earlier requirement for a fully expanded assistant form at the top of every saved trip. No arbitrary saved-stop order or time mutations are simulated. Session bookmarks do not introduce browser persistence. New pure properties cover marker-partition conservation and geographic distance invariants. See the [implementation evidence and limitations](../code/map-workspace-verification.md) and [execution plan](../../plans/u01-map-workspace-plan.md).


## Model request status — approved continuation design
Display truthful queued, running, success and failure states for model requests. Continue to distinguish a completed job with an interpretation failure from successful interpretation; preserve cancellation, explicit review and saved-plan confirmation. No estimated completion time or fabricated progress phase is shown.


## Current UI boundaries — December 16, 2026

The map workspace preserves Explore, My Itinerary and Saved panels. It displays queued/running/success/failure request status and exposes proposed effects and unverified request fragments. Destination bookmarks are in-memory for the current session. Direct reorder and per-stop time editing, persistent trip names and public share links are unavailable. Schematic stop connections are not street routes. These are current boundaries, not final acceptance.


## Readable change review — approved display design

Present proposal differences with readable field labels and before/after values, resolving place IDs to existing names only when reliable. Unknown IDs remain identified rather than guessed; unrecognized details remain visible and escaped. Preserve the original data, day summaries, explicit confirmation, applied-state boundaries and the distinction between proposed and unverified requests. This is presentation only; no planner, model, API or persistence change is implied.

## Route steps and validation amendment — 2026-12-16

The approved flow uses Choose places, Plan route and Review and save, preserving draft values across Back and settings pages. Mark required inputs, connect errors to fields, prevent duplicate submissions and show status. Review includes destination, dates, travelers, budget, scheduled stops, estimated travel and costs, and unknowns before a separate save confirmation. Server validation and deterministic scheduling remain authoritative. Saved access moves to the profile menu. Accessibility at zoom may require scrolling to keep controls reachable; responsive rendered verification remains required.

Draft edits use a server-owned preview reference and confirmation rather than a client-authored schedule. Results remain provisional until the traveler reviews and confirms save. Map provider failure remains explicit; live vector rendering and the reported MapLibre error require user inspection because the in-app browser runtime is unavailable.

## Browser-review corrections — 2026-12-16

MapLibre GL 6.22.0 receives the production-bundled worker URL before map creation. The vector map retains visible attribution and an OSM light fallback. The map and place cards maintain separate hover and selection state; Cornell's marker is shown only for the explicitly identified Cornell University origin. Route fit uses available coordinates, and missing coordinates remain disclosed. Profile navigation, compact cards, footer behavior, required-field feedback and unknown-cost displays were revised. Actual rendered appearance, overlap, provider availability and assistive-technology behavior remain for the user's browser review; serving a worker is not proof of a rendered map.
