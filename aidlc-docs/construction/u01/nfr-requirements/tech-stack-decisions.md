# BigRedRoutes · U01 technology decisions

> **CR-01 · Logging amendment approved December 13, 2026 ET.** Earlier approvals apply to the prior baseline. C15 now runs inside the backend under the existing login. OS permissions protect retained logs.

**Prior baseline approved · December 13, 2026 ET.** These choices support the [quality requirements](nfr-requirements.md) and [approved component responsibilities](../../../inception/application-design/components.md). Exact dependency pins and installation evidence remain pending. No change to the single-laptop scope is proposed.

## Runtime and data

| Area | Choice and reason | Verification before claiming support |
|---|---|---|
| Browser | React 19, TypeScript 5, Vite and npm. Typed state keeps provisional suggestions, confirmed inputs and saved plans separate. Native form controls support the keyboard flow. | Use Node 22 as the declared baseline. Verify a compatible Vite release in the approved 6 or 7 range and pin the tested toolchain. Build static assets for the local secured origin. |
| API | Python 3.11, FastAPI, Uvicorn, Pydantic 2 and httpx. Validate browser, model and source contracts independently. Use one process-local coordinator to enforce one active and one queued job. | Keep blocking model work off the request loop. Exercise concurrent reads and cancellation. Prevent independent workers from creating duplicate queues. |
| Model | Local Ollama with qwen3:4b. A bounded gateway interprets preferences and offers typed tool calls. The planner retains final authority over schedules, amounts and evidence. | Record runtime version, model identifier and configuration. Demonstrate a real tool invocation, malformed-output handling and fallback before judging latency. No hosted substitute or paid key assumed. |
| Time and transit | Python datetime and zoneinfo, integer service seconds, zipfile and csv for permission-reviewed static GTFS. Preserve service day separately from the normalized instant. | Verify New York timezone data, calendar exceptions, ordered stops and transfer evidence on a valid feed. Keep test fixtures segregated. |
| Planning and money | Deterministic Python planner with integer USD cents, nullable admissions and reviewed zone estimates. Use versioned local catalogs for events, venues and provider references. | Recompute amounts independently. Compare small schedules and transit graphs with exhaustive reference results. No floating-point money or invented facts. |
| Storage | Python sqlite3 with parameterized transactions under a single lifecycle coordinator. Use protected encrypted locations for all private copies and a separate, non-rollback deletion ledger. | SQLite alone does not establish encryption. Verify protected paths, key availability, crash behavior and operator restore on the actual laptop. |
| Local security | Same-origin HTTPS, expiring sessions and an in-process Python logging service. Use the existing account, an encrypted administrator-provisioned append-only destination and no extra daemon. | Team confirmed HTTPS permission in Q8. Verify effective rights using the same unprivileged runtime before benchmarking. |

## Environment reconciliation

The development Mac is now the designated demo and benchmark host. It is a MacBook Pro with Apple M1 Pro, 16 GB RAM and macOS 27.2.1. Observed Python 3.11.1, Node 24.14.0 and npm 11.9.0. The signed-in user belongs to the macOS admin group. This setup role grants no additional application privileges. Keep log ownership outside the ordinary app process. Ollama was unavailable on PATH and in the usual application folders. Verify Qwen3 4B on this Mac before benchmarking. Prior model reports concerned another laptop.

Retain the documented Node 22 baseline until a compatible build is tested. Record any runtime change in the technical environment and build instructions. Use a Python virtual environment, pinned dependency files and an npm lockfile. Validate a clean installation, review dependency scans and record exceptions before claiming repeatability. The secured local origin supersedes illustrative HTTP examples. Hosted identity, remote inference and cloud queues would change the approved trust boundary.

## Property-based testing · PBT-09

Select **Hypothesis with pytest** for Python and **fast-check with Vitest** for TypeScript. Add them to the respective test dependencies during approved Code Generation. Keep pytest-cov for coverage and React Testing Library for UI scenarios. The choices require structured generators, automatic shrinking, reproducible seeds and integration with the existing runners.

| Components | Framework and generated input | Expected property |
|---|---|---|
| C01 | fast-check, form and selection event sequences | Clearing Cornell state twice is stable. Late results cannot replace the selected trip. |
| C02, C03 | Hypothesis, normalized trip records, sessions and ownership changes | Round trips preserve dates, cents and preferences. Consumed credentials and wrong owners remain denied. |
| C04, C05 | Hypothesis state machines, fake clock, queue operations and scoped revisions | Compare admission and expiry against a reference queue. Unrelated dates and anchors survive local edits. |
| C06, C07 | Hypothesis, bounded model streams and typed tool requests | Malformed messages never bypass one repair, six attempts or the shared deadline. Only valid registered tools dispatch. |
| C08, C09 | Hypothesis, permutations of reviewed records and tiny synthetic stop graphs | Preserve keyed provenance under reordering. Compare route selection to exhaustive paths, including 599/600/601-second differences. |
| C10 | Hypothesis, windows, fees, tags and small catalogs | Check each appended visit, calculate independent totals and compare eligible schedules to exhaustive enumeration. |
| C11, C12 | Hypothesis state machines, owner-scoped saves, stale writes, deletes, resets and restores | Compare with a versioned reference map. Repeat deletion safely. Round trips preserve live plans and exclude fenced data. |
| C13, C14, C15 | Hypothesis, readiness combinations and safe event projections | Missing required protection blocks readiness. Unapproved fields never enter the projected event. Unauthorized submissions cannot change retained state. |

Build reusable generators for valid domain objects first. Vary one constraint at a time for negative cases. Include empty collections, exact limits, Unicode, ambiguous times and null amounts. Use deterministic clocks and synthetic evidence for generated tests. Keep shrinking enabled. Retain framework version, seed, minimized counterexample and replay information, including fast-check path where applicable. Use a fixed or logged seed on every automated run. Pair generated tests with concrete traveler scenarios, real model and feed integration checks, protected restore drills and manual accessibility review.

## Handoff to NFR Design

Choose concrete certificate provisioning, protected storage and key handling, append-only access enforcement, timeout enforcement, retention and alert thresholds in design. Resolve release and rollback, incident handling and resilience testing through the scheduled team decisions. Preserve the separate performance targets, local recovery limits and prohibition on reporting unverified readiness. No numeric disaster recovery targets or production availability promises have been added.
