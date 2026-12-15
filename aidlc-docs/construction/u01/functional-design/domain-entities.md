# U01 · Domain entities

> **CR-01 · Logging amendment approved December 13, 2026 ET.** Earlier approvals apply to the prior baseline. C15 now runs inside the backend under the existing login. OS permissions protect retained logs.

Functional design for review. [Rules](business-rules.md) · [Workflows](business-logic-model.md) · [Browser](frontend-components.md)

## Identity and relationships

One local owner can open multiple sessions and save many plans. A session owns ephemeral jobs and results. A saved plan belongs to the stable owner across sessions. Switching plans never changes identity. The owner comes from the session, never a form field. All IDs are opaque. Treat dates, instants, service times and durations as distinct types.

| Record | Required information | Meaning and lifetime |
|---|---|---|
| Principal | owner, session, capabilities, idle and absolute expiry | Server-derived. A one-use bootstrap lasts 60 seconds. Expire sessions after 30 minutes idle or eight hours total, whichever comes first. No session data in a plan. |
| TripRequest | mode, city, inclusive dates, adults, daily budget, food allowance, interests, pace, ranking, must-see and avoid IDs | One normalized request per candidate. Store effective ranking even if defaulted. Preserve requested constraints separately from actual visits. |
| CampusContext | North, West or Central, optional transport preference and time window, origin and terminal references | Required only for Cornell. The local area is not a tracked location. DC does not imply a supported TCAT corridor. |
| DayConstraint | local date, optional confirmed activity interval, arrival/departure anchors, selected margins and confirmed venue intervals | One per date. Keep destination anchors distinct from campus boarding time. Each confirmation records its source and scope. |
| SourceStamp | status, approved URL if applicable, capture instant, applicability, version or hash when available | One per claim. User values have no invented URL. Estimates name the reviewed rule or data version. Unknowns carry a reason and verification link where available. |
| AcademicEvent / ProviderOption | name, inclusive dates or supported corridor, source stamp | Public event context only. Reference links do not imply a fare, timetable, seat or ticket. |
| Attraction | stable city ID, tags, zone, duration, dated opening intervals, nullable admission cents, source stamps | Reviewed catalog. Distinguish closed, hours unknown and explicitly free. Preserve venue confirmation separately from published hours. |
| TransitLeg | feed version, service date, trip, ordered boarding and alighting stop occurrences, departure and arrival instants, evidence | A single ride. After-midnight service can belong to the previous service date. |
| TransitPath | ordered nonempty legs, interchange records, verified terminal access, elapsed seconds, changes, boarding outcome | Exactly one interchange per adjacent pair with stop mapping, minimum seconds, actual gap and evidence. Never assemble a path from incompatible feed versions. |
| Visit / DayPlan | attraction ID, start, end, incoming travel estimate, evidence, local date, costs, omissions | A day has zero to six timed visits depending on pace and scheduling policy. Legacy days retain their original caps. Unscheduled suggestions never occupy time. Store the supporting facts needed to explain a saved result. |
| PlanDraft | optional plan ID, base version, request, days, travel evidence, issues and provenance | One to five consecutive day records, including pending days. Keep per-person cents, group cents and a completeness flag. |
| PlanResult | normal or fallback, complete or partial or pending-confirmation, candidate, changes, questions and issues | A successful computation can require further input. A pending proposal cannot be saved. |
| DomainIssue | stable reason, affected field/day/claim, human explanation and permitted action | Example codes include WINDOW_REQUIRED, NO_VERIFIED_PATH, COST_INCOMPLETE and STALE_VERSION. Never expose internal paths or raw model output. |

## Proposals, versions and evidence

An ephemeral job ticket binds a job ID to the server epoch, session, owner, accepted instant, deadline and optional source plan/version. A result carries its publication and expiry instants, all source plan dependencies, deletion generation and the exact candidate. A change request identifies target dates, protected IDs, savings mode and optional target cents. The diff names old and proposed values, affected dates, removals, changes in cost completeness and evidence. A confirmation references the exact proposal, scope, base version, owner, session and expiry. A modified proposal needs fresh confirmation.

A saved record contains the validated structured draft, owner, immutable ID, monotonically checked version, update instant and minimal revision metadata. A summary projects only ID, city, dates, version and update instant. A stable listing orders by descending update instant then ascending ID. A cursor is opaque and tied to one owner and list generation. Restart pagination if the list changed. A selection always fetches the current authorized record.

The non-rollback ledger holds opaque deleted IDs, owner reset generations and unfinished cleanup markers. A snapshot has owner binding, schema, generation, integrity metadata and protected plan contents. It cannot replace the ledger, sessions, credentials or current identity. Save receipts report commit version and backup status independently. Delete receipts distinguish pending cleanup from verified completion.

## Data minimization

Drop transient prose after interpretation. Never store prompts, raw conversations, launch tokens or proposals in saved records, browser storage, backups or logs. Keep source caches separate from private plans. A safe event contains a correlation ID, UTC timestamp, severity, stable event code and safe outcome. The OS-protected local file retains security events for at least 90 days. Only safe aggregate health reaches the browser. Reset removes plans without erasing security events.

## Planned online discovery and transit change

The [online discovery and transit design](online-discovery-and-transit.md) extends TripRequest and Attraction with destination identity, coordinates, time zone and provenance, and adds inter-attraction legs with unavailable and link-only states. Existing NYC/DC records require compatible handling. The current contracts and online-trip integration test exercise these fields. Older snapshots require separate compatibility checks.

## Approved submission-readiness design · December 15, 2026

**Design approved December 15, 2026; implementation status is recorded separately.** Extend the trip model with separately identified outbound and return search inputs, provider results and traveler-confirmed destination anchors. A route option carries direction, source, endpoint identities, zoned departure/arrival instants, coverage/status and caveats; it is not a booking. Separate inferred provider data from a traveler's confirmation and from first/last activity windows. Persist only the structured facts needed to reopen a saved plan and preserve provenance; do not persist raw chat, credentials or transient jobs.

An interpretation or revision proposal records the requested actions, their target day/place, applied and unresolved items, source-backed references, validation issues and explicit confirmation state. Bind saved-plan changes to the current plan version and protect unrelated days. Any migration must preserve existing saved plans, source stamps, security controls and the meaning of existing arrival/departure fields; older plans without new fields remain readable and must not acquire invented confirmed routes.


## Current fuller-day records · December 15, 2026

A candidate day derives its effective activity window, scheduled visit intervals, estimated travel, disclosed pace breaks, optional user-adjusted meal/personal break, and uncovered intervals. Each interval has a type and start/end; provenance distinguishes a visit from an estimate or user preference. Summaries include known/unknown coverage and supported explanations, without claiming unoccupied time is an activity. If persisted, version and migrate optional break preferences compatibly; saved plans without them remain readable and are not rewritten. Exact wire/storage schema is to be specified and reviewed before affected-file generation.


### Approved implementation compatibility clarification

An explicit fuller-day revision can upgrade one day of a legacy saved trip: the trip adopts the new scheduling policy while unmodified days retain coverage version 0 and continue to validate under legacy pace and break rules. The targeted day uses coverage version 1, preserves its existing visits unless otherwise confirmed, and other days and travel anchors remain byte-for-byte unchanged. Mixed-version days must remain readable and validate by each day’s own version. This clarifies existing US-15/FR-17 compatibility without creating a new requirement or story.
