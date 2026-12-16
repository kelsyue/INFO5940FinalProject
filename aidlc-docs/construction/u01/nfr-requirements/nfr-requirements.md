# BigRedRoutes · U01 non-functional requirements

> **CR-01 · Logging amendment approved December 13, 2026 ET.** Earlier approvals apply to the prior baseline. C15 now runs inside the backend under the existing login. OS permissions protect retained logs.

**Prior baseline approved · December 13, 2026 ET**
Applies to the local application, model integration and in-process logging service. This document defines acceptance criteria. No runtime results have been collected.

## Decisions and prerequisites

Both original answers in the [team plan](../../plans/u01-nfr-requirements-plan.md) are complete. They refine the [Inception requirements](../../../inception/requirements/requirements.md) without changing the approved traveler stories. The [functional rules](../functional-design/business-rules.md) remain the behavior baseline.

| Owner | Evidence needed | Timing and consequence |
|---|---|---|
| Demo Mac administrator | Local HTTPS permission confirmed by the team on December 13, 2026 ET. No additional account under CR-01. | Verify effective browser trust and log permissions at setup before benchmarking. |
| Verifier | Verify feed permission, version, service coverage and actual archive dimensions against proposed ceilings. Check interchange evidence separately. | Before finalizing importer limits for implementation. No real schedule claim without applicable evidence. |
| Team operator | Record build revision, environment, runtime versions, model tag and source versions. Verify actual certificate trust, append-only access enforcement, encrypted paths and readiness after setup. | Before product measurements. Having administrator access alone does not demonstrate any control works. |

## NFR-01 · Local deployment and capacity

Run the UI, FastAPI, local SQLite, reviewed data, Ollama and the in-process logging module on one laptop. External provider links are optional research actions. Core local planning must not depend on a cloud account or remote inference. No remote failover, shared account or device sync. Test one active request, one queued request and a third submission returning busy without displacing either. During inference, exercise direct reads independently. With 21 saved trips for one owner, verify pages of 20 and one, stable order, exclusion of another owner’s trips and refreshed results after deletion. Twenty is a page size.

## NFR-02 · Responsiveness and bounded work

### Scored workload

Use the designated MacBook Pro with Apple M1 Pro, 16 GB RAM and macOS 27.2.1 and warmed local Qwen3 4B. Verify the actual OS and memory at test time. Freeze a reviewed catalog, applicable source versions, test inputs and baseline plans. Complete an unscored warm-up for both operations. Run the 40 predetermined requests individually, alternating modes and operations. Do not replace a failed attempt. A rerun after a fix gets a separate report.

| Operation | General DC | Cornell NYC | Independent pass rule |
|---|---|---|---|
| Generation | 10 three-day plans with confirmed windows, history and art | 10 campus-origin plans with confirmed anchors and provider context | At least 19 of 20 valid results within 120 seconds |
| Revision | 10 cheaper middle-day revisions using explicit general savings and protected visits | 10 targeted revisions preserving travel anchors and unaffected dates | At least 19 of 20 valid results within 120 seconds |

Each mode uses ten fixed cases varying pace, dates and budget within supported ranges. Precheck feasibility and specify expected invariants. Restore each revision’s starting version before submitting. A measured revision ends at the validated proposal, before the traveler reviews or saves. Do not include private prompts or real trips in evidence.

- Measure elapsed monotonic time from server acceptance through validated result publication, including queue time, model work, tools and repair. Report submission failures separately and count them as misses in the assigned workload. No substitution or silent retry.
- A hit requires a valid model-assisted outcome meeting the predefined case expectations in **≤120 seconds**. Failure, timeout, invalid output, unexpected clarification, unexpected partial result or fallback counts as a miss. A correct result after 120 seconds still misses the target.
- Both operations must pass independently. For example, 20 generation hits and 18 revision hits fail despite 38 of 40 overall. Report each hit count, misses by reason, median and nearest-rank p95 of observed completion times with its sample size. Missing times stay missing. Counts determine the score. A partial run is incomplete.
- Record case ID, operation, mode, elapsed time, queue wait, attempted tools, repairs, result category, validation outcome and miss reason. Report cold start, deliberate saturation, unavailable sources and structured fallback separately. Keep the original results after any retest.

### Limits that apply to every request

Enforce the 150-second deadline from acceptance, even if queued. At most six attempted tool calls, 15 seconds per call or remaining time if shorter, and one malformed-output repair in the same budget. Prohibit publication after expiry or cancellation. A hard-limit violation fails its own check regardless of benchmark score. Target two seconds per non-model lookup. Report observed durations for health, catalog, saved-trip list and retrieval both idle and under model load.

## NFR-03 · Travel time correctness

Retain the service date and America/New_York zone. Compare aware instants. Exercise nonexistent and ambiguous local times, both DST changes, GTFS hours over 23, reversed dates, explicit service additions/removals and unavailable evidence. Test transfer margins at 14 and 15 minutes, plus route differences of 599, 600 and 601 seconds from the fastest verified eligible route. Only the first two qualify for the fewer-changes preference. Check that a one-day trip intersects both boundaries.

## NFR-04 · Accessible journeys

Complete both modes from entry through revision, save, switch and deletion with a keyboard. Check screen-reader announcements for progress, outcome, cost uncertainty, errors and confirmation. Verify cancellation returns focus, hidden campus fields cannot affect General requests and narrow layouts retain warnings and source links. Record browser, assistive technology, viewport, observed failures and fixes. No essential action may depend on color, mouse or hover alone.

## NFR-05 · Separation and fallback

Only registered read or validation tools may run. The model cannot write plans, invent catalog items or upgrade evidence. Remove model availability and verify authorized reads, official references and deterministic planning remain usable with explicit fallback status. Disable conversational edits while unavailable. Remove transit coverage independently and verify destination planning still works without fabricated trips. Neither failure relaxes authorization, provenance, scheduling or budget checks.

## NFR-06 · Input and resource bounds

Limit browser JSON and each accumulated model step to 32 KiB, natural-language fields to 2,000 characters and trip inputs to the approved domain limits. Test the boundary and one beyond. Validate field types, enums, date ranges, IDs and tool results. Escape untrusted text, parameterize queries and allow only reviewed provider URLs. Reject unsafe or duplicate archive paths and invalid relationships before publishing a feed. Preserve the prior valid version.

Provisional import bounds are 64 entries, 64 MiB compressed, 256 MiB expanded, two million rows overall and 64 KiB per row. Measure streamed totals against a permitted archive. Document remaining per-field and collection bounds during design before coding. If a legitimate feed exceeds a limit, review the limit and retest without disabling validation.

## NFR-07 · Access and ownership

Bind app and model services to loopback. Require approved origins and mutation protection. Use one-time local bootstrap with 60-second lifetime, 30-minute idle and eight-hour absolute session expiry. Derive identity server-side. Check list, read, save, revision, job, delete and reset permissions at each boundary. Reject replay, cross-owner access, expired sessions, stale versions and late results. A completed candidate expires within five minutes or earlier on invalidation. Verify logout clears transient results and leaves the owner’s saved trips accessible only after authentication.

## NFR-08 · Data protection and monitoring

Verify encryption and protected keys for databases, side files, ledgers, snapshots, temporary staging, private caches and security logs. Keep raw chats, tokens, credentials and private plan content out of logs. Emit timestamp, request ID, severity and safe outcome through a central backend logging service with OS-protected append-only storage. Enforce at least 90 days of protected security-event retention. Demonstrate the app cannot read raw events or modify or delete them. Inspect safe aggregate alerts for repeated denials, permission changes, corrupted ledgers and backup or logging failures. Missing required protection blocks affected actions. Never report full success after required audit recording fails.

## NFR-09 · Local browser protection

Verify trusted same-origin HTTPS with TLS 1.2 or newer. Inspect HTML responses for restrictive CSP starting with `default-src 'self'`, HSTS `max-age=31536000; includeSubDomains`, `nosniff`, framing denial and `strict-origin-when-cross-origin`. Verify no debug traces, directory listing or example routes. Record browser trust and actual header evidence independently.

## NFR-10 · Reproducible builds

Pin resolved dependencies and retain lockfiles, trusted registry and integrity evidence. Review pipeline changes. Document dependency scans, findings and dispositions. Repeat installation and tests on another laptop using the README. Exclude keys, runtime data, real prompts and unlicensed archives from Git. Record tested versions separately from intended versions.

## NFR-11 · Failure containment

Inject model, tool, archive, storage, network and collector faults. Verify bounded cleanup, actionable safe errors and preservation of prior valid state. A stale revision conflicts without overwriting. Distinguish failed save from committed save with failed backup. Cancel queued and running work, restart the process and confirm no replay. Health must distinguish unavailable features from an unsafe runtime.

## NFR-12 · Recovery and deletion

After each committed save, verify a new encrypted snapshot before replacing the previous known-good copy. Exercise interrupted save, failed snapshot, delete, reset and operator restore. The independent deletion ledger must survive restoration. Check all retained application-managed copies, including staging and side files. Incomplete purge remains fenced. Verify restored constraints, versions and provenance and prove deleted plans remain absent. Corrupt ledger, lost keys or invalid snapshots must fail safely. Require an observed restore drill before the demo. No numeric recovery time, recovery point, remote failover or laptop-loss guarantee is assumed.

## NFR-13 · Property-based verification

Carry C01–C15 from the functional property matrix into the code plan. Use generated valid and invalid inputs, shrinking, replayable seeds, reference models and stateful sequences as specified in the [stack decisions](tech-stack-decisions.md). Preserve minimal synthetic counterexamples as regression cases. Keep example tests alongside generated tests.

## NFR-14 · Acceptance evidence

Trace all 72 criteria across the 24 stories to test IDs or observed manual checks. Include both modes, unknown costs and hours, stale data, model/tool failures, authorization and recovery. Target at least 80% coverage on pure planner and validator modules. Report executed and total statements by module, the combined percentage and any uncovered critical branches. Keep benchmark, correctness, security and usability outcomes separate. Record pass, fail, blocked or unrun with evidence for each. The eventual Build and Test summary must disclose gaps even if overall coverage meets target.

## NFR-02 workload amendments and original boundary

The scored workload table above remains the original requirement and is blocked, not passed: the ten D.C. cheaper-swap baselines have no paid admission to reduce. The separately approved [targeted workload amendment](nfr02-amended-workload-proposal.md) substitutes a different optional-removal scenario and does not prove cheaper-swap performance. Targeted-v2 was run and failed 0/20 for generation and 0/20 for revision. After that run, targeted-v3 was approved with revised generation preference scoring while retaining revision checks, frozen fixtures, separate operation scores and the 19/20 within 120 seconds and 150-second hard limits. Its live execution was authorized on 2026-12-16 at 15:54:02 UTC: generation passed 20/20, revision failed 0/20, and the [workload failed overall](../../build-and-test/nfr02-targeted-v3-live-20261216.md). No benchmark result weakens or replaces the original requirement.

### Targeted-v3 after correction — 2026-12-16

After explicit code and live-run authorization, a separate run of the same frozen targeted-v3 workload passed 20/20 generation and 20/20 revision under the unchanged thresholds; see the [full output](../../build-and-test/nfr02-targeted-v3-correction-live-20261216.md). The prior failed targeted-v3 and targeted-v2 runs remain valid historical results. The original cheaper-swap workload is still blocked and not passed; the amended scenario is not a substitute for it.
