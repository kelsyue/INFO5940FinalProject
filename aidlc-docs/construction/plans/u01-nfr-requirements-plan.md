# BigRedRoutes · U01 NFR Requirements plan

> **CR-01 change notice.** Earlier questions and team responses below are historical. The current design uses the existing login, an in-process C15 module and OS-enforced append-only storage. A second account and its verification are retired.

**Functional Design and NFR Requirements approved.** Both responses received December 13, 2026 ET. Q1 selects A and Q2 selects C. **Subsequent host change.** The user designated the current MacBook Pro with Apple M1 Pro, 16 GB RAM and macOS 27.2.1 for administration, demo and benchmarking. This supersedes the original machine references below. Local admin group membership verified. The demo Mac administrator must verify certificate trust and collector identity setup access before the earlier of NFR Design sign-off and benchmarking. Original responses retained.

## Question 1 — How should we measure the 95% response-time target?

All options retain the 120-second target on Kelly’s declared demo laptop and the hard 150-second deadline from acceptance, including queue time. Run equal numbers of General DC and Cornell NYC scenarios for each operation. Use warmed Qwen3 4B, validated inputs and a fixed catalog. Count failures, timeouts, unexpected clarification requests and structured fallback as misses. Report cold start, queue saturation and fallback separately. Never discard a slow run.

A) Measure generation and revision separately. Run 20 of each and require at least 19 of 20 on time for each operation. Recommended because fast initial plans cannot mask slow edits.

B) Use one combined sample of 20 requests, ten of each operation. Require 19 of 20 overall and report separate counts. This takes less demo-laptop time but can hide a weaker operation.

X) Other (give the workload, sample size and pass rule)

[Answer]:  Measure generation and revision separately with 20 runs each, requiring at least 19 of 20 on time per operation. Initial plan generation and iterative revisions handle different prompt sizes and context lengths, so separating them ensures fast initial plans cannot mask slow edits while cleanly enforcing the 95% response-time target for both operations.

## Question 2 — What setup access is available on the demo laptop?

The approved design requires local HTTPS, encrypted storage and an independent log collector running under a separate operating-system identity. This question concerns feasibility only. It grants no permission to modify a laptop. Do not include passwords or keys.

A) An authorized administrator can configure the demo laptop, including local certificate trust and a separate collector identity. Indicate who will handle setup or the responsible team role.

B) The demo laptop is restricted. Identify the restriction and whether another team laptop allows the setup. Any change to the benchmark laptop must be recorded before testing.

C) Access is unconfirmed. Identify who will check and when. Treat secure setup as an unverified prerequisite, keep the controls in scope and block claims of readiness until verified.

X) Other (describe the available setup and constraints)

[Answer]: Access is unconfirmed, and Kelly (the demo laptop owner) will verify local administrator privileges for certificate trust and a separate OS collector identity before NFR Design sign-off or benchmarking begins. Because the demo laptop's actual configuration has not been verified yet, treating secure setup as an unverified prerequisite keeps the required security controls in scope while blocking any premature claims of readiness until admin access is confirmed.

## Assessment and evidence plan

| Area | Existing decision | Verification to specify in the requirements |
|---|---|---|
| Capacity and latency · NFR-01/02 | One laptop, one active job, one waiting. Support multiple saved trips, 20 summaries per page. | Fill both slots, reject a third submission, measure direct reads against two seconds, and test 21 records across two pages. Distinguish a page size from a storage cap. Record accepted-to-publication latency and operation outcome for each trial. |
| Time and data · NFR-03/06 | Preserve service date, aware instants, source provenance and bounded imports. | Check DST, after-midnight service, the inclusive 600-second preference and missing transfer evidence. Measure archive entries, compressed and expanded size, row count and largest row against a permitted TCAT archive before finalizing limits. |
| Accessibility · NFR-04 | Keyboard path, labeled errors, visible focus, textual statuses and responsive cards. | Complete both modes and switch trips without a pointer. Verify screen-reader announcements, dialog focus return and narrow-screen diff layout. |
| Isolation and failure · NFR-05/11 | Six attempted tools, 15 seconds per call, one repair within the same deadline. | Simulate invalid output, unavailable model, queue expiry, cancellation, stale save and failed import. Check that prior records survive and that independent reads remain available when safe. |
| Privacy and local trust · NFR-07/08/09 | Loopback, protected identities, owner checks, same-origin HTTPS, required headers, encrypted stores and independent 90-day security logging. | Check cross-owner listing and retrieval, expired sessions, rejected mutations, missing protection, collector isolation, headers and forbidden log fields. No raw chat in durable state. |
| Reproducibility · NFR-10 | Pin tested dependencies, preserve lockfiles, verify provenance and exclude secrets. | Reproduce installation on another laptop and retain environment versions, dependency scan results and failures. |
| Recovery · NFR-12 | Latest verified encrypted local snapshot, deletion ledger outside snapshots, no promised recovery time or data-loss interval. | Separate commit from backup status. Interrupt deletion, restart, restore and verify removed plans remain absent. Missing ledger or keys must block unsafe recovery. |
| Testing · NFR-13/14 | All 15 component property groups, both modes, 72 scenario criteria and an 80% pure planner/validator coverage target. | Map properties to generated tests and concrete examples. Retain minimized failures, replay seeds and coverage by module. A design mapping alone gives no runtime credit. |

## Stack and dependencies to reconcile

Carry forward React, TypeScript, Vite, FastAPI, Pydantic, Python 3.11, SQLite, local Ollama with Qwen3 4B and static GTFS. For PBT-09, evaluate the existing Hypothesis with pytest and fast-check with Vitest choices against domain generators, shrinking, seed replay and runner integration. Record the dependency and configuration obligations for Code Generation. Exact pins need a verified build.

On the current development Mac the observed versions were macOS 27.2.1 arm64, Python 3.11.1, Node 24.14.0 and npm 11.9.0. Node differs from the documented Node 22 baseline. Ollama was absent from PATH and the standard Applications location. This observation does not establish the demo laptop’s configuration. Verify its runtime, actual model tag, tool behavior and real feed independently.

## Workflow checklist

- [x] Record Functional Design approval and review the four artifacts, approved NFRs, extension decisions and technical environment.
- [x] Separate local runtime constraints from the later deployment, rollback, incident and resilience process decisions.
- [x] Identify the two remaining decisions and map all 14 existing NFRs to evidence.
- [x] Validate both team responses, resolve conflicts and record any upstream changes.
- [x] Generate u01/nfr-requirements/nfr-requirements.md with measurable thresholds, evidence, failure behavior and outstanding prerequisites.
- [x] Generate u01/nfr-requirements/tech-stack-decisions.md with compatibility, rationale and property-testing decisions.
- [x] Cross-check all 14 requirements and C01–C15 against the two artifacts.
- [x] NFR Requirements approved at 2026-12-14T03:55:35Z. See [audit](../../audit.md).
