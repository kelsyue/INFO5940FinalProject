# BigRedRoutes · U01 NFR Design plan

> **CR-01 change notice.** Earlier questions and team responses below are historical. The current design uses the existing login, an in-process C15 module and OS-enforced append-only storage. A second account and its verification are retired.

**NFR Requirements approved · December 13, 2026 ET**
One local application on the designated 16 GB M1 Pro MacBook Pro. The team is choosing how to meet the approved requirements. No operating system changes, public releases or external notifications are authorized by this worksheet.

## Team response record

All seven answers received. Choices by content are A, A, A, A, A, C, A. The subsequent CR-01 request supersedes the second account in Q6. The team confirmed local HTTPS permission in Q8 on December 13, 2026 ET.

## Question 1 — Build and release checks

How should the team check a version before it runs on the demo Mac? No tracked pipeline was found in the clone.

A) Recommended. Run a repeatable local check for locked dependencies, tests, build and scans. Require the demo operator to check the real model, security and restored data locally before release.

B) Add GitHub Actions for builds and synthetic tests. Keep private data, genuine local feeds, model benchmarks and privileged checks on the Mac.

C) Use an existing team pipeline. Name the tool and the checks already provided.

X) Other (describe the process)

[Answer]: Run a repeatable local check for locked dependencies, tests, builds, and scans, and require the demo operator to verify the real model, security controls, and restored data locally before release. Because no CI pipeline exists and the app relies on local feeds, private data, and local Ollama execution, a repeatable local checklist avoids unnecessary infrastructure overhead while ensuring the actual demo environment is validated end-to-end.

## Question 2 — Rollback after a failed update

Suppose a new version cannot reopen a saved trip. Which recovery path should the operator use? Both options preserve the latest deletion ledger and prohibit silent loss of newer saves.

A) Recommended. Keep the previous tested build and lockfiles. Revert the application only after a compatibility check. Block incompatible schema changes for this MVP and stop safely if the older build cannot read current data.

B) Support database changes across releases. Require a tested reverse migration, protected staging, integrity checks and deletion-safe recovery before allowing each change.

X) Other (describe the last known-good version and how to protect current data)

[Answer]: Keep the previous tested build and lockfiles, revert only after a compatibility check, block incompatible schema changes for this MVP, and stop safely if an older build cannot read current data. Freezing breaking schema changes for the MVP eliminates the risk and complexity of reverse migrations while guaranteeing that newer saves and the deletion ledger are never silently lost or corrupted during a rollback.

## Question 3 — Installing a release

How should the operator switch versions on one laptop where only one application instance can own the job queue and saved data?

A) Recommended. Build and test in a separate directory, finish or cancel work, stop the current instance and switch to the staged build. Check readiness before accepting jobs.

B) Stop the app and update in place during a maintenance window. Preserve the prior tested package and allow extra time for reinstalling dependencies if startup fails.

X) Other (explain how to avoid two simultaneous writers)

[Answer]: Build and test in a separate directory, finish or cancel active work, stop the current instance, switch to the staged build, and verify readiness before accepting new jobs. Staging in an isolated directory ensures a failed build never disrupts the running app, and stopping the old instance before cutover strictly prevents two simultaneous writers from corrupting the shared queue or database.

## Question 4 — Testing failures and recovery

Which testing routine should cover lost model access, queue timeouts, failed imports, interrupted saves, failed backups and delete followed by restore?

A) Recommended. Run automated fault tests on every candidate build using isolated test data. Before the demo, run an operator-led encrypted restore drill and repeat it after storage or security changes. Record observed results in Build and Test.

B) Use an existing team recovery procedure. Identify it, its schedule and where results are tracked. Include the required pre-demo restore check.

X) Other (specify timing, owner and evidence)

[Answer]: Run automated fault tests on every candidate build using isolated test data, and run an operator led encrypted restore drill before the demo and after any storage or security changes, recording results in Build and Test. Automating fault injection catches regressions on every build without risking real data, while manual restore drills verify that encryption keys, deletion ledgers, and recovery steps work end-to-end on the actual demo Mac.

## Question 5 — Responding to incidents

How should the operator handle an integrity alert or failed protection check? Unsafe operations must stop in every option. A model outage alone may use labeled structured fallback.

A) Recommended. Show a local alert and keep a private issue log with impact, safe reproduction steps, owner, cause, fix and successful retest. Review before resuming the affected feature.

B) Use an existing team process. Name it and explain who receives the alert, tracks the correction and confirms recovery.

X) Other (describe triage, tracking and closure without private trip data)

[Answer]: Display a local alert and maintain a private issue log recording impact, safe reproduction steps, owner, cause, fix, and successful retest, requiring review before resuming the affected feature. For a single-laptop local application with no existing team incident system, this lightweight workflow enforces fail-closed safety, keeps private trip data out of tracking records, and ensures issues are verifiably resolved before resuming.

## Question 6 — Administrator setup on the demo Mac

Can the administrator configure each of these on the designated Mac? Membership in the admin group is verified. This question records permissions only. Do not include passwords, keys or personal account details.

- Local HTTPS certificate trust
- A separate operating-system identity for the protected log collector

A) Both are permitted. State the basis for each confirmation, such as device-owner authorization or confirmed device policy.

B) One or both are restricted. Identify each outcome and the restriction so the design can address it.

C) One or both are still unknown. Give each current status and who will check. Drafting can continue with an explicit dependency. Both permissions must be verified before NFR Design sign-off or benchmarking, whichever comes first.

X) Other (give both outcomes separately)

[Answer]: Both permissions are currently unknown: (1) local HTTPS certificate trust status is unknown, and (2) permission to create a separate operating-system identity for the protected log collector is unknown; Sarah (demo laptop owner) will verify both against any device or organizational policies before NFR Design sign-off or benchmarking, whichever comes first. Although admin group membership is confirmed, treating both permissions as explicit dependencies until verified prevents ungrounded security assumptions while allowing design drafting to proceed.

## Question 7 — Fast lookups under load

While one model job runs and another waits, how should direct lookups target two seconds without consuming model slots? Both options keep the third submission busy response, one shared coordinator and the 150-second overall deadline.

A) Recommended. Query indexed local data directly. Build indexes during import, switch versions only after validation and avoid additional in-memory caching unless measurements show a need. This leaves more memory for Qwen3.

B) Also maintain a bounded memory cache of public catalog and transit lookups. Key it by source version and applicable inputs, invalidate on import and measure memory pressure. Never cache private plans or chat text in it.

X) Other (describe concurrency, stale-data handling and memory limits)

[Answer]: Query indexed local data directly, build indexes during import, switch versions only after validation, and avoid additional in-memory caching unless benchmarks prove it is necessary. On a 16 GB M1 Pro running Qwen3 4B, reserving RAM for the model is a higher priority than caching, and well-indexed local SQLite queries can comfortably meet the two-second lookup target without introducing cache-invalidation bugs or memory pressure.

## Design work after the answers

| Coverage | Design obligation | Acceptance evidence to carry forward |
|---|---|---|
| NFR-01, NFR-02, NFR-05 | One local coordinator, bounded waits, independent reads and verified fallback. Decide lookup strategy in Q7. | Busy third submission, two-second lookup target, six attempted tools at most, 15 seconds per tool, one repair. At least 19 of 20 within 120 seconds separately for generation and revision. |
| NFR-03, NFR-06 | Versioned source validation, time conversion, input limits and atomic replacement. | Verifier checks permitted feed dimensions. Exercise DST, service exceptions, 599/600/601-second ranking and failed import preservation. |
| NFR-04 | Preserve keyboard flow and clear status during queueing, failure, recovery and trip switching. | Screen-reader checks, focus return, narrow layouts and text warnings. |
| NFR-07, NFR-08, NFR-09 | Design local identity, protected paths and keys, TLS, secure headers, collector separation, retention and aggregate alerts. Q6 identifies setup constraints. | Test owner boundaries, browser trust, denied log modification, at least 90 days of security-event retention and fail-closed behavior. |
| NFR-10 | Document reproducible builds, release method and rollback in Q1–3. | Record tested pins, scans, clean install, rollback checks and no simultaneous writers. |
| NFR-11, NFR-12 | Define failure handling, retry limits, backup rotation, current deletion fences, recovery and incident response in Q2, Q4 and Q5. | Verify that deleted trips stay absent after recovery. Keep commit and backup outcomes separate. No cloud failover or numerical recovery guarantee. |
| NFR-13, NFR-14 | Carry C01–C15 properties and all 72 acceptance criteria into test planning. | Reproducible seeds, minimized cases, explicit observed outcomes and at least 80% coverage target for pure planner and validator modules. |

## Workflow checklist

- [x] Reopen the affected C15 mechanism under CR-01 and reconcile U01 requirements, stories, interfaces and Construction artifacts. Preserve all original answers.

- [x] Record the approval and review both NFR artifacts against the U01 functional design.
- [x] Address resilience, capacity, performance, security and logical components. Preserve the five deferred decisions under RESILIENCY-04, RESILIENCY-14 and RESILIENCY-15.
- [x] Validate all answers, resolve uncertain design choices and trace any scope changes to affected requirements and stories.
- [x] Generate nfr-design-patterns.md covering the selected mechanisms, tradeoffs, failure modes and test obligations.
- [x] Generate logical-components.md mapping responsibilities and dependencies to the approved C01–C15 boundaries.
- [x] Cross-check [patterns](../u01/nfr-design/nfr-design-patterns.md) and [component handoffs](../u01/nfr-design/logical-components.md) against the approved requirements and call matrix.
- [x] Confirm HTTPS trust permission before sign-off or benchmarking. Track actual installation and control verification separately.
- [x] Obtain approval for CR-01 and both NFR Design documents, then assess Infrastructure Design. Stop after Build and Test.

## CR-01 · Revised setup check

Only the local HTTPS trust decision from question 6 remains. An answer here records device policy, without authorizing any system change.

## Question 8
Is Sarah permitted to configure trust for the local HTTPS certificate on the designated demo Mac?

A) Yes. Give the date and basis, such as personal ownership with no applicable restriction.

B) Restricted or unknown. State which restriction applies or what still needs verification.

X) Other (please describe)

[Answer]: yes sarah's account is the administrator.

Team confirmation recorded December 13, 2026 ET. No separate check date supplied. Revised NFR Design and CR-01 approved at 2026-12-14T04:12:38Z. Device setup remains untested.
