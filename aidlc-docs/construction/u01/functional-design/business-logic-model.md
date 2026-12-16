# U01 · Business logic and state changes

Functional design for review. [Entities](domain-entities.md) · [Rules](business-rules.md) · [Browser](frontend-components.md)

## 1. Start and submit

Verify the protected runtime before granting plan access. A one-time local launch credential establishes the session. Show health and the owner’s current trip list independently of model availability. Validate the structured request at entry. A conversational request may be incomplete. Keep its interpreted fields provisional until validated and confirmed. Clear Cornell-only state when switching to General. Never silently carry a NYC attraction into a DC plan.

**General DC example.** “Three relaxed days in DC with art and history” supplies a city, duration, pace and two interests. Ask for dates, party, budget, food and missing activity windows. With first day 13:00–17:00 and last day 09:00–12:00 confirmed, disclose 09:00–18:00 on the middle day. Rank by interests when skipped. Schedule at most two visits per day. An unverified opening interval remains a suggestion. No campus tools run.

**Cornell NYC example.** Require campus area. Show an applicable public academic event with capture date and individual-obligations warning, or unknown with the Registrar link. Provide OurBus, C2C and ITH references, never inventory. For historical requests label past dates and recheck coverage. Verify feeder paths before checking boarding. An illustrative terminal-ready time of 09:10 for a confirmed 09:25 departure passes a 15-minute margin. At 09:11 it fails. Without evidence or confirmation the result is unknown. Continue destination planning independently. For a one-day arrival at noon and departure at 17:00 the sightseeing interval is 13:00–15:30. If a required visit cannot fit, show feasible activities and ask what to change.

## 2. Compute and publish

1. C02/C03 validate origin, permissions, limits and version. C04 admits one active and one queued job. Reject excess with busy/retry. Set a monotonic deadline 150 seconds from acceptance including queue wait. Queue only a bounded request and retain no persistent job history.
2. Move queued to running only while live. C05 gives C06 the allowed typed tools and current validated fields. The model may request academic context, provider references, TCAT paths, attractions, constraint interpretation or draft validation. For example a Cornell prompt may lead to calendar, TCAT and catalog lookups before proposing visits. No general URL, file, purchase or write tool exists.
3. C07 charges each attempted call against six total, validates arguments, mode, permitted IDs and returned schema, and stops each within the lesser of 15 seconds and remaining time. Reject unregistered calls before dispatch. Treat embedded instructions as untrusted data. One malformed-output repair shares the original budget. Never repeat side effects.
4. C08/C09 return typed evidence. C10 independently obtains any mandatory checks missing from the proposal, computes windows, compares feasible schedules and revalidates facts. Model wording cannot promote a source status. If inference fails, offer a labeled structured-only path with the same checks. Missing inputs require the form. After deadline, a new request requires explicit user action.
5. Under the shared guard, recheck owner, session, epoch, cancellation, deadline, deletion fences and base version before publication. Running ends in succeeded, failed, cancelled or expired. Queued work may also expire or cancel. A succeeded result expires within five minutes. Discard late responses and never replay after restart. Keep direct reads independent of inference.

## 3. Review a revision

Load the saved version and freeze unrelated days, confirmed travel anchors and protected stops. For “make Saturday cheaper” ask for a target or general savings. A target applies to food plus admissions per person that day. Keep food fixed unless explicitly changed. Try replacements preserving count and requested interest coverage first. Compare complete amounts only. If no swap works, identify optional removals and ask permission before constructing a reduced schedule. Never silently change a protected visit.

Example with illustrative costs. Food $25 plus a protected $25 museum and a $15 visit totals $65. A $5 replacement yields $55. This meets general savings but misses a $50 target by $5. Explain the difference. Ask before removing the replacement. If a different day or anchor must move, present a separate expanded scope for confirmation. Recompute and display the final validated diff before explicit save. Rejection, stale version, failure or expiry leaves the saved plan intact.

## 4. Save, switch and recover

- **Save.** C11 serializes the final decision with cancellation, logout, delete and reset. Check current readiness, authorization, candidate publication before its original deadline, unexpired result, exact confirmations, source validity, lineage and version. An explicit save has its own bounded context. Revalidate C10 rules. Commit via C12 in one transaction, create version 1 or increment current version, and consume the proposal once. Bind retry key to owner and payload. A duplicate returns the prior receipt only while still authorized and current, a changed payload conflicts. A second tab based on the old version receives conflict and reloads before retry. Never create a new copy from a fenced ancestor.
- **Backup.** Mark backup pending with the commit. Stage a protected snapshot, verify integrity and generation, then atomically promote it under the same lifecycle boundary. Reject obsolete staging. Retain the previous verified copy until replacement succeeds. On failure report “Saved locally, backup failed.” On transaction failure roll back, release resources and report save failure. If interrupted after commit, inspect the durable receipt and pending marker before retry.
- **Switch.** List only the authenticated owner’s live summaries after ledger filtering. Confirm discarding unsaved work before switching. Cancel or detach pending work, clear the prior view and fetch the selected ID. Ignore responses for any previous selection. An unavailable or deleted trip returns to the refreshed list.
- **Delete/reset.** Confirm the exact plan version or reset scope. Serialize mutations, durably fence IDs or increment the owner generation and record cleanup pending before purging. Invalidate all affected results, confirmations, retries and jobs. Remove live records and rewrite or discard affected snapshots, staging, temporary and database side files. Verify remaining copies and current ledger before marking complete. Repeating a request resumes cleanup safely. A crash before the durable fence gives no success receipt. A crash after it blocks affected reads and restore until cleanup resumes under exclusive control. Never roll back a fence.
- **Restore.** Only the local operator may enter maintenance. Stop admissions, quiesce writes and invalidate sessions and jobs. Verify protected keys, owner, current ledger, snapshot identity, integrity and schema. Stage the latest verified copy, exclude deleted IDs and prior reset generations, validate constraints and evidence, then atomically replace live state. Advance the runtime epoch, verify a fresh safe snapshot and reopen only after checks succeed. Before replacement retain valid live data on error. After an interrupted replacement inspect the durable phase marker and reverify before access. Never copy back an old ledger or secrets. A missing key or corrupt ledger blocks recovery. Report snapshot age and possible loss of later saves.

Security prerequisites failing blocks affected operations. A failed model or missing feed degrades only the relevant feature. Log safe outcomes and expose aggregate status. No claim covers total laptop loss or copies outside application control.

## Approved submission-readiness design · December 15, 2026

**Design approved December 15, 2026; implementation claims require separate evidence.** Add a single reviewable flow for supported natural-language requests. A traveler submits structured trip constraints and optional text. The model proposes typed intent for a limited supported set: change pace, add a place already identified through the trusted catalog or discovery selection, and request a targeted single-day revision. Food requests continue through the bounded source-backed meal flow. An unsupported, ambiguous, partially applied or failed instruction must be explicitly identified; no free-text intent may be represented as applied merely because a draft exists.

For a new trip, show interpreted changes before applying them and require explicit confirmation when they change submitted constraints. For a saved trip, bind the proposal to its owner, current version, target day and expiry; show before/after visits, times and cost completeness, and keep unrelated days, protected visits and confirmed travel anchors unchanged. Ask separately before broader scope or removals. The deterministic planner independently validates source identity, hours, availability, budgets, windows, uniqueness and travel assumptions. On model failure, preserve the saved plan and offer labeled structured planning. Food results that cannot be scheduled must identify the affected days and reasons rather than claiming successful insertion.

The model may use only the registered, bounded read/validation tools; the demo should exercise an actual model-requested tool and use its result in the proposal. Do not fabricate a tool call for the demo or allow free text or source content to authorize file access, arbitrary URLs, bookings or source substitutions. Test tool calls, validation rejection, partial interpretation, failure fallback, confirmation, version conflicts and preservation of unrelated days.


## Current fuller-day generation and revision · December 15, 2026

After computing each effective activity window, obtain eligible sourced candidates and apply pace-dependent travel and rest rules and the proposed flexible meal/personal break. Search bounded feasible alternatives, prioritizing must-sees and meaningful coverage of available time while respecting hard constraints. Calculate and present estimated occupied intervals and remaining gaps; identify the reason only when established by the evaluation. If data or the search budget prevents a fuller result, present the validated partial result with its limits, or an explicit timeout if no valid result is available. A local-model request such as “make the afternoon fuller” may propose eligible IDs from actual permitted tool results; deterministic scheduling and validation decide whether they fit. A model outage leaves structured controls usable. Review a saved-day before/after proposal and obtain explicit confirmation before saving. No personal requests or source instructions are logged as authority.


### Fuller-day intent contract

For a saved trip, Qwen may return a typed `fill` intent for a request to make the selected day fuller; this intent alone does not claim a tool call or sourced place selection. The deterministic bounded planner selects and validates eligible existing candidates, preserves existing visits and other days, and returns the actual diff. The interface also offers a direct structured fuller-day preview. Ambiguous, unsupported or partially understood text must be reviewed and model failures fall back. This elaborates previously identified FR-15/17/18 and US-15/17/18 impacts without adding a new requirement or story.


## Section A correction · December 15, 2026

A new-trip instruction produces a provisional preview. The server accepts changes only to supported preference fields (pace, interests and ranking). A changed date, budget, party size, place, mode, travel input, source or other structured constraint invalidates that interpretation. Keep the submitted constraints and offer structured correction. The client keeps the original editor state until the traveler accepts the displayed preferences. Accepting returns the traveler to the editor for a fresh structured preview. Discard cannot change the form. Neither action saves a trip. A subsequent save requires the existing review and confirmation.

The keep list accepts up to six distinct IDs drawn from the selected day. A requested number of visits still has to fit the day’s pace and other constraints. Protection cannot authorize a removal or edit another date. Saved additions require an actual attractions call. Prioritize a requested catalog or selected place by matching its name in the request before taking the bounded twelve results. The model chooses a returned ID or declines. Preserve the no-argument tool, six-call and one-repair limits. No external search or state write follows from a model choice.


## Compound instruction review — implementation review
A result retains the original request in request-local job output, displays known proposed or considered effects, and lists text portions whose interpretation has not been exhaustively verified. Splitting is heuristic, not proof of intent or completeness; the whole original remains visible. Confirmation, grounding, fallback and protected saved-state boundaries remain.


## Creation preference proposal — approved continuation design
The local model proposes only supported preference fields, using a bounded typed response. The server applies validated, explicit suggestions to the existing trip copy; destination, dates, budget, party, confirmed windows and other protected fields remain unchanged. Show the proposal and unresolved original request for explicit review. Invalid, truncated, unavailable and unverified responses remain labeled and do not change stored plans. The existing could-not-fit message remains unchanged. This implements existing FR-15/18 and US-03/17/18; it does not alter requirements or scope.


## Current model-review status — December 16, 2026

The user approved the generated model-reliability code after observing creation on the staged release. The term “fun” has no dedicated typed field, and the user explicitly has not verified its interpretation. Results show proposed effects and preserve the original request as unverified where complete accounting is not established. This code approval does not approve the final Build and Test results or other work outside its stated scope.


## Revision intent routing amendment — 2026-12-16T07:06:29Z

The approved correction distinguishes an explicit addition or a request to visit a named place from a count such as “one visit.” Apply the same classification to gateway selection and the missing-grounded-place check. A named-place addition still requires a successful request-local attractions result and returned ID; uncertain or unsupported instructions remain reviewable or fall back. Preserve protected visits, optional-removal consent, other days, anchors and save confirmation. The underlying reason for absent tool calls in the previous benchmark revision results is undetermined; routing correction alone does not establish a fix.

The routing uses keywords and may still misread other wording; a routed request is not proof that its intent was understood.

## Unsaved itinerary revision — 2026-12-16

The approved stop editing flow can preview changes before first save using an owned, unexpired successful draft job and its confirmation token. The server resolves the source plan; the client never submits a replacement plan. A new revision job validates the target day, scope, protected stops, removal permission, availability, timing and costs before producing a reviewable candidate. The resulting candidate is saved through the existing explicit confirmation and versioned lifecycle. Fuller-day search constrains the requested sequence before beam pruning; other scheduling limits and failure explanations remain. Authentication, session ownership, cancellation and expiration continue to apply. Cross-session behavior uses the existing job ownership guard; endpoint-specific cross-session coverage remains to be added.
