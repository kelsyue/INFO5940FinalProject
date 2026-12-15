# U01 · Non-functional design patterns

**Approved · CR-01 · December 13, 2026 ET.** Use the existing macOS login. No second account or background collector.

The [seven team decisions](../../plans/u01-nfr-design-plan.md) refine how BigRedRoutes meets the [approved requirements](../nfr-requirements/nfr-requirements.md). The [logical components](logical-components.md) describe ownership. No application, device setup, benchmark or restore test is represented as complete.

## 1. Review findings

All answers give a decision and rationale. Q1–5 and Q7 match option A. Q6 originally matched C. The later request removes the second account and its permission check. The team confirmed Sarah’s permission in Q8. The 24 traveler stories retain their outcomes. US-22 criterion 3 now explicitly checks the protected file under the existing login.

| Decision | What the design requires | Evidence still needed |
|---|---|---|
| Q1 · Local checks | A repeatable candidate build and a separate operator check on the demo Mac | Build revision, lockfile hashes, scan outcomes and observed real model, security and recovery behavior |
| Q2 · Compatible rollback | Retain the previous tested build. Never downgrade stored data to accommodate old code. | Old build reads current test data and honors newer deletion fences, or refuses startup |
| Q3 · Staged switch | Prepare separately. Only one runtime may open the live workspace for writing. | A competing instance cannot start a second coordinator |
| Q4 · Recovery testing | Isolated fault tests on each candidate and an encrypted recovery drill before the demo and after storage or security changes | Recorded observations from each run |
| Q5 · Local response | Private issue record, named owner, reviewed fix and successful retest before reopening | Redacted incident reference and closure evidence |
| Q6 · Setup, revised | Keep the local HTTPS permission check. Use one existing macOS login and a protected append-only log. | Team permission recorded in Q8. Verify browser trust at setup. Test effective storage permissions before readiness or benchmarking. |
| Q7 · Indexed reads | Query validated SQLite indexes independently of inference. No extra application cache. | Idle and loaded lookup measurements on the M1 Pro Mac |

Two claims require evidence. A compatible schema reduces rollback risk but cannot by itself guarantee data integrity. Indexed reads are the selected approach to meeting two seconds. Actual response times remain unmeasured.

### Permission record

The team answered yes on December 13, 2026 ET and cited administrator status. Earlier Q6 identified Sarah as the laptop owner. This is the date reported, not a separate policy inspection. No settings were changed.

| Capability | Responsible person | Policy outcome | If denied |
|---|---|---|---|
| Configure trust for the local HTTPS certificate | Sarah | Permitted per team, December 13, 2026 ET | If device policy prevents setup, pause and review the authorized trust path. |


No additional account is required. HTTPS permission, actual browser trust and effective log protection are distinct checks. A failed storage check blocks protected operations, even if HTTPS works.

## 2. Local release and rollback

**NFR-01, NFR-10, NFR-11 · RESILIENCY-03/04 · SECURITY-10/13**

1. Record the candidate commit, locked dependencies, supported schema versions, source-format versions and expected ledger format. Build in a separate directory. Use the approved Node 22 baseline and Python 3.11 unless a reviewed compatibility change is recorded. Keep private data and credentials outside both builds.
2. Recreate dependencies, verify integrity, scan dependencies, run synthetic scenario and property tests, build the UI and run the isolated fault suite. Record each result against the candidate. A failed stage leaves the running version untouched.
3. Retain the last tested build, lockfiles and manifest. Stop accepting jobs, drain within existing deadlines or cancel, wait for storage work to settle and revoke transient jobs. Stop the old process. Acquire an exclusive runtime lock in the protected workspace before any new writer opens the database. Lock failure means stop. Never delete a lock file merely because startup is slow.
4. Check schema, current deletion ledger, keys, source and snapshot formats without changing data. Refuse incompatible changes. Switch the active build reference while admissions are closed. Start in restricted readiness mode. Confirm one coordinator, protected storage and collector, trusted browser origin and correct local identity before opening private routes.
5. The operator checks the real model and tool result, genuine feed availability, source labels and protected restore against an isolated test workspace on the Mac. Record blocked checks explicitly. Distinguish limited service from a full demo pass.
6. If startup fails, stop the candidate and check the previous build against **current** data, current ledger and current protections. If compatible, switch back and repeat readiness checks. If incompatible, stay closed and retain current state for correction. Never restore an older snapshot as a shortcut to code rollback. A first release without a known-good build stays stopped on failure.

A release interruption must leave a recoverable build reference and a durable transition marker. On restart, reconcile the marker and compatibility before advertising readiness. This local deployment has no cloud orchestration, remote failover or numerical uptime guarantee.

## 3. Bounded inference and independent reads

**NFR-01, NFR-02, NFR-05, NFR-06 · RESILIENCY-05/06/07/09/10**

A single process owns one active job and one waiting job. A third submission receives a busy response with a manual retry action. Use one monotonic deadline from acceptance. Queue residence consumes the same 150 seconds. Restrict attempts to six registered calls, each with the smaller of 15 seconds and remaining time, and one malformed-output repair. No background retries of writes or automatic restart replay.

Keep model work off the request loop. On expiry, close the outstanding call, invalidate its publication guard and release workers only when work has stopped. If a worker cannot be reclaimed, report degraded readiness rather than creating another active worker. A late response cannot publish, save or restart a timer. Expire published results within five minutes. An explicit save rechecks the still-live candidate independently.

An unavailable model disables conversational work and exposes labeled structured planning. Use one controlled health probe after failure before resuming model traffic. As a proposed default, wait 30 seconds between failed probes, allow one probe at a time and require a valid typed response. Do not silently resubmit a trip. A failed probe cannot change evidence, cost, authorization or scheduling rules.

### Direct reads under load

Use short read transactions on dedicated read connections. Keep inference outside database transactions. Index saved summaries by owner, update time and immutable ID. Filter current deletion fences before returning a page of up to 20. Tie cursors to list generation. Index attractions by city and tag, service exceptions by service ID and date, and stop occurrences by stop, service and departure. Verify plans with representative query plans and measurements.

The Verifier checks a permitted feed and its actual dimensions. Construct indexes in private staging, validate relationships, times and applicability, then atomically publish one source generation. Readers pin one generation for a request. Retire old files only after readers finish. Reject stale evidence at save. Failed imports leave the prior valid generation available only for covered dates. No additional in-memory result cache, raw text cache or cross-owner sharing.

Test lookups for health, attractions, summaries and selected trips while idle and while both slots are occupied. Report each duration against the two-second target. Investigate slow queries, lock waits and memory pressure first. Adding a cache requires measured need and a design revision. Run generation and revision as separate warmed samples of 20, ten DC and ten Cornell NYC each. At least 19 valid results per operation must arrive within 120 seconds. Record missed cases, fallback and overruns without replacement. A hard deadline violation fails separately.

## 4. Input, evidence and accessible failure

**NFR-03, NFR-04, NFR-06 · SECURITY-05/11/15**

Enforce 32 KiB browser JSON and model-step caps before parsing, 2,000 characters per instruction, 1–5 days, 1–4 adults, 1–4 distinct supported interests and pace caps of 4/5/6 for new trips or 2/3/4 for legacy days. Use integer cents and preserve unknown fees. Reject malformed fields instead of trimming them into valid inputs. Proposed implementation bounds for review are 128 characters per opaque identifier, 24 distinct IDs per venue constraint list, five day-window records and a maximum of 30 timed visits across five packed days. A revision protects up to six unique IDs on its selected day. Validate membership and cross-field constraints independently. Keep unknown attributes outside typed contracts.

Use a reviewed import manifest and streaming counts. Provisional ceilings remain 64 entries, 64 MiB compressed, 256 MiB expanded, two million total rows and 64 KiB per row. Verify these against the permitted archive before implementation. Do not loosen limits automatically. Preserve service dates and aware instants across midnight and DST. Test exact boarding margins and verified route differences of 599, 600 and 601 seconds. Unverified paths cannot set the reference time.

Keep focus on the active trip. Ignore old selection generations, announce state changes once and restore focus after a dismissed dialog. Show field-specific corrections, pending windows, partial outcomes, estimated costs and source status in text. Distinguish a verified missed connection from missing evidence. Verify the full keyboard journey and screen-reader announcements at narrow width, including rejected edits, busy queue and failed backup.

## 5. Security boundaries and local evidence

**NFR-07, NFR-08, NFR-09 · SECURITY-01 to SECURITY-09 and SECURITY-11 to SECURITY-15**

- Bind application and model to loopback. Serve the built UI and API from one local HTTPS origin with TLS 1.2 or newer. Provision a dedicated local certificate with the exact endpoint name and restricted private key. Require approved trust, validate endpoint and expiry, and block unsafe startup. Keep the model endpoint backend-only. No network intermediary is planned. If one is introduced, review its access logging and redaction first.
- Serve a public shell and minimal liveness response only. Authenticate private routes using a one-use 60-second launch credential and server-maintained opaque session. Use Secure, HttpOnly and SameSite=Strict cookies, explicit origin checks and a session-bound anti-forgery token for mutations. Enforce 30-minute idle and eight-hour absolute expiry. Never place credentials in URLs, prompts, browser persistence or logs.
- Recheck owner, capability, version, cancellation, deletion generation and exact confirmation at mutation time. For example, a second tab submitting a proposal after reset must receive a stale or unavailable response. It must never recreate the removed trip under a new ID.
- Require restrictive CSP starting with `default-src 'self'`, deny framing, set `nosniff`, HSTS `max-age=31536000; includeSubDomains` and `strict-origin-when-cross-origin`. Escape text, restrict links to approved sources, parameterize SQL and disable debug, examples and directory listings.
- Use an encrypted, owner-restricted runtime location with OS-protected keys for SQLite, side files, snapshots, manifests, source staging and ledger. Keep the encrypted log file and its parent under system ownership. Before private access, verify mount identity, effective access, key availability and effective log permissions. Never fall back to plaintext temporary storage. Infrastructure Design must specify and test the actual paths and provisioning.
- Route all backend entry points through C15 using a single structured logging handler. Allow only UTC timestamp, correlation ID, severity, stable event code and safe outcome. Reject unknown fields and never interpolate prompts, trip details, credentials or private paths. Maintain aggregate counters in memory and display only safe health data. No separate service, socket, login or log administration UI.

### CR-01 · One-account logging

**Provision once.** The existing administrator uses an approved setup step to pre-create an encrypted, OS-owned log location outside the checkout and application-writable directories. Use the built-in system owner for the file and parent. No new account or privileged application process. On an ownership-enforcing local volume, grant the existing user directory traversal and file append only through an access control list. Exclude readback, ordinary write, truncation, permission changes, deletion, rename and replacement, including via parent directories and inherited group permissions. Apple documents distinct [file and directory access rights](https://developer.apple.com/library/archive/documentation/FileManagement/Conceptual/FileSystemProgrammingGuide/FileSystemDetails/FileSystemDetails.html). Actual enforcement on the demo volume remains to be tested.

**Run normally.** Start FastAPI without elevation. Open only a pre-existing regular file in append mode with no symlink following. Verify the opened file identity, ownership and protection before use. Never create a missing log in a writable fallback location. Serialize bounded single-line events. Require successful durable intent logging before sensitive changes. If outcome logging fails after commit, preserve the true transaction result, mark degraded and stop further unsafe mutations. Surface errors through a non-recursive operator status indicator.

**Keep retention simple.** No automatic app rotation or purge. Retain security records for at least 90 days, separately from itinerary deletion and backups. Alert on low space. Only an authorized maintenance action outside the application may archive closed files or retire them after the newest entry reaches 90 days. Do not overwrite evidence on disk exhaustion.

**Verify before use.** Use a disposable file with identical protections in a dedicated test location. Under the real non-elevated runtime, append must succeed. Reading, overwriting, truncating, renaming, deleting, replacing the file or changing its permissions must fail. Verify prior bytes through an independent authorized inspection. Check missing, full, misowned and redirected destinations. Never test destructive operations on real audit records. If any check fails, report SECURITY-14 unmet and stop protected operations until corrected. An application-owned file or a checksum chain alone is insufficient.

**Limit.** Processes sharing the login could append misleading entries. This design protects retained entries against ordinary application modification and deletion. It cannot attribute every writer or withstand a privileged administrator. No operating-system change has been performed.

## 6. Persistence, deletion and recovery

**NFR-08, NFR-11, NFR-12 · RESILIENCY-01/02/11/12/13/14**

Serialize writes through the lifecycle coordinator. Check idempotency and authorization together. Commit a new version and pending-backup status in one transaction. Use the [SQLite backup API](https://www.sqlite.org/backup.html) to stage a consistent snapshot inside protected storage. Verify schema, integrity, version and deletion generation before promotion. Retain the previous verified copy until replacement succeeds. A failed snapshot reports committed data and a backup warning separately.

Delete and reset durably record the fence in a protected ledger outside replaceable snapshots before removing data. Invalidate pending results and old confirmations. Purge or rewrite affected live records, staging files, recovery copies, retry data and database side files. Recheck retained copies before acknowledging completion. On interruption resume cleanup under exclusive access. An unreadable ledger or incomplete purge blocks affected reads and restore.

Operator recovery closes admissions and quiesces writers. Verify keys, owner, schema, integrity and the current ledger. Stage the latest valid snapshot, filter fenced records and validate surviving constraints and evidence. Replace live state only after validation. Verify a new safe snapshot before reopening. Never restore credentials, job epochs or an earlier ledger. Report snapshot age and possible loss of later saves. No recovery-time or recovery-point guarantee covers laptop loss.

### Required exercises

| Trigger | Isolated exercise | Expected result |
|---|---|---|
| Every candidate | Remove model access, exceed tool deadline, cancel queued work, return a late result | Structured fallback or safe failure, no late writes or extra worker |
| Every candidate | Reject an oversized feed, interrupt indexing or submit stale source evidence | Previous valid feed retained, no unsupported schedule promoted |
| Every candidate | Interrupt save, snapshot creation, deletion and reset at each durable transition | No false success, recoverable prior state where promised, outstanding deletions remain fenced |
| Every candidate | Deny collector access or simulate missing keys and damaged ledger | Protected actions blocked, safe local alert, no plaintext fallback |
| Before demo and after storage or security changes | Operator restores two synthetic saved trips after deleting one, then repeats after reset | Surviving trip matches original constraints and evidence, deleted trip absent, reset restores no trips |

Use a dedicated encrypted test workspace and test keys. Keep an isolated pre-deletion fixture for the stale-restore challenge. Never run fault injection against personal trips. Record candidate, case, observed result, missing evidence and retest outcome in Build and Test.

## 7. Local incident response and closure

**NFR-11, NFR-13, NFR-14 · RESILIENCY-15**

Proposed alert thresholds for review are five failed bootstrap or authorization attempts in five minutes, three consecutive model failures, and immediate alerts for append-only access enforcement loss, integrity or ledger failures, unexpected permission changes and failed backups. Required protection failures block the affected operation on the first occurrence, regardless of notification thresholds. A model outage alone permits structured planning.

The operator records a private issue ID, time, affected capability, impact, safe reproduction, assigned owner, cause, correction and retest. Keep it outside the shared repository. Provide only sanitized results to Build and Test. Stop unsafe actions, preserve safe evidence, review the correction through the affected design and code stages, rerun the failing case plus regressions and require review before re-enabling the feature. No automatic external messages.

Use Hypothesis and fast-check for the approved property groups. Keep shrinking enabled, record replay seeds and preserve minimized synthetic failures. Map all 72 criteria to test or manual evidence, report coverage by module against the 80% planning and validation target and keep performance results separate. No test passes are inferred from this design.

## 8. CR-01 · Review and evidence

| Rule or scope | Design effect | Verification still required |
|---|---|---|
| SECURITY-01, SECURITY-06 | Keep encryption and least privilege. System ownership of the destination replaces collector identity isolation. | Inspect volume, full parent path, effective rights and absence of elevated app privileges. |
| SECURITY-03, RESILIENCY-05 | One backend service centralizes structured security events. C13 monitors safe counters. | Exercise all entry points with private test values and examine the authorized redacted output. |
| SECURITY-14 | Protected append, ≥90-day retention and alerts for access denials, unusual origins, privilege attempts, repeated login failures and storage faults. | Run the negative permission checks, age-boundary retention tests and verify each alert. |
| SECURITY-15, RESILIENCY-06 | Protected activity stays closed on unsafe storage. | Force failed append, full volume and missing destination without reporting a false success. |
| PBT-01, PBT-07, PBT-08 | Keep the C15 property group. Generate event projections, unexpected fields and bounded strings. | Verify the allowlist and retain minimized test cases and replay seeds. OS permission tests remain separate. |

The historical Q6 answer remains in the audit. This amendment changes a mechanism only. It does not disable any extension or alter the scoring protocol. The team confirmed permission and approved the amended design. Device configuration and runtime verification belong to later Construction work.
