# U01 · Business rules and verification

> **CR-01 · Logging amendment approved December 13, 2026 ET.** Earlier approvals apply to the prior baseline. C15 now runs inside the backend under the existing login. OS permissions protect retained logs.

Functional design for review. [Workflows](business-logic-model.md) · [Records](domain-entities.md) · [UI](frontend-components.md). Examples are test inputs, never rider schedules or measured results.

## R1 · Input and time

Accept General or Cornell, NYC or Washington DC, 1–5 inclusive consecutive local dates, 1–4 adults, $25–$300 per person per day, food between zero and the daily cap, and 1–4 distinct interests from history, art, food, architecture, nature, shopping and pop culture. Require relaxed, balanced or packed pace. Validate must-see and avoid IDs against the destination and reject overlap. Reject invalid fields without clipping values. Require a campus area only for Cornell.

Use America/New_York. Label past dates historical. For user-entered local times reject nonexistent times and ask which offset applies for an ambiguous time. Compare aware instants. Use half-open intervals. First-day lower bound is confirmed arrival plus at least 60 minutes, last-day upper bound confirmed departure minus at least 90. Without the corresponding anchor require an explicit activity window on that boundary day. For an otherwise unbounded edge ask for the remaining activity limit or a confirmed window. Intersect all applicable constraints on one-day trips. Missing bounds are pending, empty intersections infeasible. Interior days default to 09:00–18:00 unless narrowed. User increases can never widen the window.

## R2 · Evidence and campus transport

Only reviewed claims can become published-schedule. A reference-link stays a link, a user-provided time stays attributed, an estimate carries its assumptions and unavailable means unverified. Check each claim against the requested date. A stale or missing fact cannot be filled by a model. Keep the official reference when available.

1. Accept only an operator-selected, permission-reviewed local static feed. Proposed ceilings for review are 64 archive entries, 64 MiB compressed, 256 MiB expanded, 2 million rows total and 64 KiB per row. Count actual streamed bytes and rows, refuse duplicate/unsafe names, links, malformed rows and missing required relationships. Validate stops, routes, trips, stop times, agency zone and service calendars or explicit dates. Stage privately and atomically publish after full validation. Preserve the previous import on failure. These ceilings are provisional until measured against a permitted TCAT archive. Synthetic fixtures must never reach rider data.
2. Select service dates from actual trip times intersecting the requested range, including earlier service days with hours above 23. Apply weekday and calendar bounds, then explicit additions/removals. Reject contradictory records. Respect declared feed bounds when present. Do not invent optional metadata. Follow the [GTFS Schedule Reference](https://gtfs.org/documentation/schedule/reference/) for time conversion. Convert service-date local noon to an instant, subtract 12 elapsed hours and add the complete service seconds. Preserve the service date separately. Check both daylight-saving transitions.
3. Search time-ordered stop occurrences in the requested window. Check mapped endpoints, direction, pickup/drop-off permissions, increasing sequence, actual scheduled times and terminal access. Never infer an interchange from similar names. Reject prohibited transfers, missing minimums or inadequate gaps. A documented interchange with 300 seconds required accepts 300 and rejects 299. Include waits and verified access in elapsed journey time from initial boarding to terminal readiness.
4. Expand eligible paths in time order without repeating a stop as a new interchange or reboarding the same trip instance. No fixed change cap. Retain competing arrivals with different boarding times or transfer counts. A connection must satisfy its own evidence before it can extend a path. Never use estimated or missing service as a bridge. Bound expansion by the job/tool budget. If interrupted, disclose incomplete search, avoid fastest claims and show a separately verified direct option if one exists. Otherwise show unknown and link to TCAT.
5. Where a departure is confirmed, eligible paths must be terminal-ready plus the chosen boarding margin (minimum 15 minutes) no later than departure. Report a verified miss as infeasible and missing evidence as unknown. Without departure, allow research but no feasibility claim. A scheduled pass never implies guaranteed service or inventory.
6. Find minimum elapsed seconds T among eligible paths. Retain only elapsed ≤ T + 600. Minimize changes, then elapsed seconds, then earlier arrival, then stable trip/stop IDs. Always compare against T, never chain tolerances. A 30-minute two-change ride, 40-minute direct ride and 41-minute direct ride select the 40-minute ride. If the 40-minute ride disappears, the 30-minute ride wins. An unverified interchange cannot set T.

## R3 · Activity selection

Maintain at least 12 sourced, varied venues in each city. Match requested interests plus explicit must-sees. Exclude avoided IDs, wrong city and duplicate visits across the entire new itinerary. Unknown hours allow a suggestion only until a specific venue window is confirmed. Never override a known closure with guessed hours. For each ordered visit sequence, choose the earliest opening interval that fits the entire positive visit after the previous end plus the reviewed zone travel allowance. Missing travel data cannot be treated as zero. Prune any branch exceeding the applicable pace cap (4/5/6 on new days and 2/3/4 on legacy days), known daily cost, closing time or activity window.

Across dates consider feasible combinations covering all required venues before optional preferences. Keep a partial alternative with most required visits when no complete combination works. Explain each omission, including a request for five required stops on one relaxed day. Ask which constraint to change. Never increase pace automatically.

Compare alternatives with equal required coverage and equal feasible stop count. Favor filling requested slots up to the pace cap with relevant visits, without adding unrelated filler. Use distinct requested tags covered across the trip and total estimated inter-visit travel minutes. Default sorts by descending coverage then ascending minutes for every pace. Less travel reverses the priority, minimizing minutes then maximizing coverage. Break ties by ordered date and stable venue IDs. Example at equal count, two tags with 35 minutes beats one with 10 by default. Less travel chooses the latter. Use bounded enumeration with pruning and deterministic iteration. If time expires label an available validated result partial before the deadline or expire the job. Never claim optimality from an incomplete search.

## R4 · Costs, revisions and outputs

Use integer USD cents. Known subtotal per person equals daily food plus known admissions. Group subtotal multiplies by party size. Unknown fees stay null, even when the known subtotal is zero. Mark totals incomplete and withhold within-budget and savings claims until both relevant totals are complete. Exclude transport and lodging. A known subtotal above cap fails. Display costs separately from itinerary completeness. Revalidate every accepted proposal including original constraints, unchanged scope and evidence. See [revision and lifecycle transitions](business-logic-model.md).

Invalid requests return field errors. Pending confirmation takes precedence over partial if a decision is required before a usable draft exists. Missing facts on independent days may leave a labeled partial draft with pending days. Save only a validated complete or explicitly accepted partial result. Fallback is a separate execution label. Limit browser JSON and each model step to 32 KiB, prose fields to 2,000 characters. Reject excess before processing. Do not allow unsupported operations through fallback.

## Testable Properties

Each row is a future generated-test obligation. Include the reference cases above alongside generated boundary, invalid and stateful cases. Keep minimized failing examples and reproducible seeds. Carry these IDs into the code plan.

| Component | Category | Property and check |
|---|---|---|
| C01 BrowserUI | Idempotence | Clearing campus fields twice leaves the same General payload. A late old selection never replaces the active trip. |
| C02 ApiBoundary | Round-trip | Accepted normalized requests survive encoding and decoding without changing cents, dates or ranking. Reject oversized variants. |
| C03 LocalIdentity | Invariant | Replaying a consumed credential or changing the owner cannot authorize a resource. |
| C04 JobCoordinator | Oracle | Compare generated submit, wait, cancel, logout and expire sequences to a one-running, one-waiting reference machine. No late publication. |
| C05 PlanningOrchestrator | Invariant | Day-local edits preserve all other days and anchors. Failed or rejected edits never mutate saved state. |
| C06 ModelGateway | Invariant | Malformed streams admit at most one repair within the shared deadline and bounded output. |
| C07 ToolRegistry | Invariant | Across any attempted call sequence, dispatch only validated registered calls and never more than six. |
| C08 SourceCatalog | Commutativity | Permuting unique valid source rows leaves keyed evidence and applicability unchanged. Reject duplicate keys. |
| C09 TcatAdapter | Oracle | Compare to exhaustive small time graphs including exceptions, midnight, unverified gaps and T + 599/600/601 seconds. |
| C10 DomainPlanner | Induction, easy verification and oracle | Empty schedule is valid. Appending a valid visit preserves order, cap and window checks. Independently recompute each result and compare tiny catalogs with exhaustive permutations. |
| C11 PlanLifecycle | Idempotence and oracle | Generate save, stale edit, reset, restart and restore against a versioned map with tombstones. Repeated deletion never revives a plan. |
| C12 ProtectedStore | Round-trip | Save and restore with unchanged ledger preserves constraints and provenance. An advanced ledger only removes fenced content. |
| C13 ReadinessMonitor | Invariant | Removing a required protection never yields ready. Isolated model loss preserves authorized reads. |
| C14 RuntimeSecurity | Invariant | Any missing required readiness input denies protected operations. |
| C15 ProtectedLogCollector | Invariant | Generated private fields never survive the event allowlist or aggregate projection. Unauthorized submissions do not alter retained events. |

## Acceptance review

Each row follows the three numbered criteria in the [story set](../../../inception/user-stories/stories.md) in order. W1–W4 refer to [workflow sections](business-logic-model.md). This maps obligations, not test results.

| Story | Criterion 1 | Criterion 2 | Criterion 3 |
|---|---|---|---|
| US-01 | W1 General isolation | R1 campus required | UI clears incompatible inputs |
| US-02 | R1 valid ranges | R1 field errors | R2 historical applicability |
| US-03 | W1 provisional DC fields | W2 ambiguity confirmation | W2 reject invented facts |
| US-04 | R1 missing boundary | W1 13:00–15:30 | R1 intersection |
| US-05 | W1 event evidence | W1 personal caveat | R2 missing coverage |
| US-06 | W1 reference-only links | W2 no transactions | R1 DC restriction |
| US-07 | R2 reviewed import | R2 reject unsafe feed | R2 no runtime fixtures |
| US-08 | R2 service/path checks | R2 unknown plus link | R2 service date and optional metadata |
| US-09 | W1 exact margin | R2 absent evidence | R2 reject short margin and guarantees |
| US-10 | R3 catalog coverage | R3 suggestions only | R3 city and hours |
| US-11 | R3 order and ranking | R3 pace and uniqueness | R1/R3 buffers and estimates |
| US-12 | W3 $65 × 2 = $130 | R4 incomplete fees | R1/R4 food limit and exclusions |
| US-13 | R3 feasible subset | W3 explicit changes | R4 pending versus invalid |
| US-14 | UI SourceDetails | R2 immutable attribution | R2 unsupported claims |
| US-15 | W3 freeze unaffected days | W3/R4 validate diff | W3 reject without overwrite |
| US-16 | W3 scope escalation | W3 decline unchanged | W3 confirm then revalidate |
| US-17 | W2 labeled fallback | UI model status and reads | R4 same checks |
| US-18 | W2 registered calls | W2 tool and repair counts | W2 bounded deadlines |
| US-19 | W4 local list and reopen | W4 owner checks | W4 rollback and receipt |
| US-20 | W4 all-copy fence | UI cancel and W4 reset | W4 repeat-safe deletion |
| US-21 | W4 verified rotation | W4 restore filtering | W4 fail closed |
| US-22 | Local readiness below | UI authorization and R4 limits | Entity retention and W4 protection |
| US-23 | UI HealthPanel | UI typed errors | W4 rollback and R2 staging |
| US-24 | UI keyboard path | UI textual diff and links | UI reflow |

## Requirements handoff

- FR-01–03 map to R1 and W1. FR-04–08 map to R2 and JourneyPanel. FR-09–14 map to R1/R3/R4. FR-15–18 map to W2/W3. FR-19–22 map to R2, W4 and browser errors.
- NFR-01, NFR-07, NFR-08 and NFR-09 require one local laptop, loopback services, trusted local HTTPS, approved origins, restrictive CSP, one-year HSTS minimum, anti-framing, nosniff and referrer policy. Require protected keys and encrypted runtime stores. Require OS-enforced append-only security logging with safe aggregate access. Fail closed when required controls are missing. Collector failure cannot produce a false success receipt. NFR and Infrastructure Design must define and verify the mechanisms.
- NFR-02 requires a warmed 95% within 120 seconds target and two-second non-model lookup target alongside W2 deadlines. NFR-03 uses R1/R2 time rules. NFR-04 uses browser interaction checks. NFR-05 separates model, evidence, validation and storage. NFR-06 bounds all inputs, escapes displayed text, restricts URLs and uses parameterized storage access.
- NFR-10 carries pinned dependencies, trusted sources, integrity checks, scanning and reviewed pipeline changes to the build plan. NFR-11 uses W2/W4 and staged import failures. NFR-12 requires an observed encrypted restore drill. NFR-13 carries the 15 property rows into generated tests. NFR-14 retains both-mode scenario testing and at least 80% coverage target on pure planning and validation modules.

## Later scheduling change · December 14, 2026

The implemented planner prioritizes scheduled must-sees, then total scheduled visits, then a balanced distribution across days, followed by the selected interests/travel ranking and stable tie-breaking. This changes the earlier ranking description where it implies that the selected preference takes priority over distribution. A day may remain short when no further distinct, feasible venues are available. Day-local revisions reserve venues used on unaffected days. Existing saved plans with repeats remain readable and can be replanned.

## Planned online discovery and transit change

See [online discovery and transit design](online-discovery-and-transit.md) for online provenance, destination-local time zones, unknown hours and fees, route validity, source limits and trip-wide uniqueness. The present zone estimates do not establish verified transit.

## Approved submission-readiness design · December 15, 2026

**Design approved December 15, 2026; earlier approved rules remain in force except where refined here.** Outbound and return transport are separately sourced, selected and reviewed. Only traveler-confirmed arrival/departure anchors constrain sightseeing; compare aware instants and intersect the 60/90-minute minimum buffers with the selected first/last day windows. Reject or explain inconsistent chronology without inventing departures, prices, source freshness or automatic transfers. Keep dates, time zones, assumptions, estimates and unknown facts visible. Never change a confirmed anchor or an unrelated day without consent.

Requests to add a place must resolve to a trusted selected catalog or bounded discovery record and pass the same opening-hour, duration, budget, uniqueness, date and pace rules as every other visit. A request that cannot fit yields an actionable unscheduled reason, not a fictitious visit. Supported model interpretations are provisional until checked; unsupported or partial instructions must be called out individually. Food visits are scheduled only with supported hours and constraints and unknown prices do not become zero. Existing model-tool limits, authorization and failure handling remain applicable.


## Current fuller-day scheduling refinement · December 15, 2026

**Implemented for new UI trips.** This section supersedes earlier fixed-cap and count-first descriptions. Legacy days retain their earlier policy until upgraded. An available activity window is the existing, date-aware intersection of traveler-confirmed windows and travel-anchor buffers; do not enlarge it to fill a day. Eligible visits still require trusted identity, applicable source-supported or user-confirmed hours, valid duration, interests or explicit selection, uniqueness, budget and travel allowances. Unknown admission remains unknown and unknown hours are not invented.

Pace controls a disclosed minimum discretionary break between visits: defaults Relaxed 30, Balanced 20, Packed 10 minutes, in addition to the current estimated inter-stop travel allowance. Use at most 4/5/6 attraction visits per day respectively as computational safety bounds, not targets or guarantees; existing explicit requested counts and protected stops remain honored. These proposed values replace the old 2/3/4 model and require team review. A discretionary break is free time, not a source-backed attraction or a verified transit duration.

For a sightseeing window containing the full 11:00–14:00 period, reserve a 45-minute flexible meal/personal break within that interval by default. The traveler may explicitly remove or adjust it; for narrower windows do not assume a meal is required. If a source-supported requested restaurant visit is scheduled within that period, count it as satisfying the break without adding a second reservation. The break does not establish a restaurant, price or reservation; retain the existing food allowance and unknown-fee semantics. Clearly label estimated travel, meal/personal break and unscheduled time.

After hard constraints and maximum feasible must-see coverage, evaluate feasible schedules by useful occupied time (verified/user-confirmed visit durations plus disclosed travel estimates and the specified break) and by large uncovered gaps, while respecting pace and preserving relevant interests. Do not count waiting for an opening or empty time as an activity, and do not fabricate or extend durations to meet a target. For otherwise comparable plans prefer coverage of the requested window, then the existing interests/less-travel preference, balanced distribution and stable tie-breaking. Propose a visible warning when a contiguous uncovered interval of at least 90 minutes remains within the available window, including before the first or after the last activity. Label intentional meal/personal and pace breaks separately; a shorter day can be appropriate and is not automatically invalid. Explain only supported blocking reasons; when an exact cause cannot be isolated, say so and suggest user choices rather than guessing.

Bound candidate counts, enumeration, memory and deadline. Raising caps can make the current exhaustive search infeasible: design and test a bounded search with explicit partial/timeout behavior, never claim global optimality after pruning, and retain a validated structured fallback. A targeted day revision uses the same window, occupancy and validation rules; preserve other days, protected stops and anchors unless the user explicitly confirms wider scope. Existing saved plans remain readable and are not silently regenerated.


### Approved fuller-day generation details · December 15, 2026

The team approved affected-file generation. Preserve old saved plans by treating missing fuller-day policy as legacy; new frontend requests explicitly enable the revised policy. Store a meal-break duration preference (0 disables it; otherwise 15–120 minutes, default 45), with default placement inside 11:00–14:00 when that full interval is available. Store derived interval metadata on new days with a version marker so validation can distinguish old and new snapshots. A sourced requested restaurant satisfies the break only if its visit lies within that interval and is at least the selected break duration. A bounded candidate/beam search may return a validated result labeled as limited; it must check cancellation/deadline. This elaborates the approved FR-09–14/17 and US-04/10–13/15 refinements; old plans are not rewritten.


### Bounded search implementation clarification

The initial bounded implementation samples three meal-break positions and caps local and cross-day beam widths. It reports that search was limited rather than claiming an optimal schedule. Where a requested sourced restaurant itself satisfies the meal preference, do not add a second break. For a legacy saved trip, enable the new policy only through an explicit preview; unaffected legacy days retain their original day-level validation. These details refine the existing approved requirements and stories.
