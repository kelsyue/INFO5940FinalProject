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
| Visit / DayPlan | attraction ID, start, end, incoming travel estimate, evidence, local date, costs, omissions | A day has zero to four timed visits. Unscheduled suggestions never occupy time. Store the supporting facts needed to explain a saved result. |
| PlanDraft | optional plan ID, base version, request, days, travel evidence, issues and provenance | One to five consecutive day records, including pending days. Keep per-person cents, group cents and a completeness flag. |
| PlanResult | normal or fallback, complete or partial or pending-confirmation, candidate, changes, questions and issues | A successful computation can require further input. A pending proposal cannot be saved. |
| DomainIssue | stable reason, affected field/day/claim, human explanation and permitted action | Example codes include WINDOW_REQUIRED, NO_VERIFIED_PATH, COST_INCOMPLETE and STALE_VERSION. Never expose internal paths or raw model output. |

## Proposals, versions and evidence

An ephemeral job ticket binds a job ID to the server epoch, session, owner, accepted instant, deadline and optional source plan/version. A result carries its publication and expiry instants, all source plan dependencies, deletion generation and the exact candidate. A change request identifies target dates, protected IDs, savings mode and optional target cents. The diff names old and proposed values, affected dates, removals, changes in cost completeness and evidence. A confirmation references the exact proposal, scope, base version, owner, session and expiry. A modified proposal needs fresh confirmation.

A saved record contains the validated structured draft, owner, immutable ID, monotonically checked version, update instant and minimal revision metadata. A summary projects only ID, city, dates, version and update instant. A stable listing orders by descending update instant then ascending ID. A cursor is opaque and tied to one owner and list generation. Restart pagination if the list changed. A selection always fetches the current authorized record.

The non-rollback ledger holds opaque deleted IDs, owner reset generations and unfinished cleanup markers. A snapshot has owner binding, schema, generation, integrity metadata and protected plan contents. It cannot replace the ledger, sessions, credentials or current identity. Save receipts report commit version and backup status independently. Delete receipts distinguish pending cleanup from verified completion.

## Data minimization

Drop transient prose after interpretation. Never store prompts, raw conversations, launch tokens or proposals in saved records, browser storage, backups or logs. Keep source caches separate from private plans. A safe event contains a correlation ID, UTC timestamp, severity, stable event code and safe outcome. The OS-protected local file retains security events for at least 90 days. Only safe aggregate health reaches the browser. Reset removes plans without erasing security events.
