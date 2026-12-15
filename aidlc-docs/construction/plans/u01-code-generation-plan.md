# BigRedRoutes · U01 Code Generation plan

**Part 1 · December 14, 2026 · Full sequence approved**

This is the single source of truth for Code Generation. The team approved Infrastructure Design. Generation in progress. The scope is one greenfield application on the designated 16 GB Apple M1 Pro Mac. The 170 distinct planned paths comprise 163 new files and 7 existing files to update. Of those 170, 49 are test or fixture files. Generated build outputs, private runtime state and the three ongoing workflow records are excluded from the count.

## Review guide

| Steps | Deliverable | Prerequisite |
|---|---|---|
| 1–7 | M01 contracts, project layout, local trust and test setup | Approved designs and a working source checkout |
| 8–9 | M07 logging and readiness | M01 typed interfaces |
| 10–12 | M02 real evidence and transit import | M01 plus the Verifier’s source evidence for real data |
| 13–16 | M03 deterministic planner and examples | M01 typed evidence, no I/O from the planner |
| 17–20 | M05 saved plans and deletion-safe recovery | M01, M03 and M07 |
| 21–25 | M04 bounded model jobs, tools and revisions | M01, M02, M03, M05 and M07 |
| 26–28 | API integration and authorization checks | Completed backend interfaces |
| 29–33 | M06 responsive browser, review flows and accessibility tests | M01, M04, M05 and M07 integrated |
| 34–39 | Installation, real-device checks, release documentation and review | All seven packages. Real setup and credentials remain outside the checkout. |

### Decisions that govern implementation

- **One command.** The launcher checks the workspace, reuses a compatible Ollama service or starts its own child, validates Qwen3 4B, starts one backend and opens the browser. Borrowed services survive shutdown.
- **One existing login.** Keep the volume secret in the current user’s Keychain. Denial stops startup. The app runs without elevation. An OS-owned destination and effective append-only permissions protect events. No second account or collector daemon.
- **One browser origin.** Use https://localhost:8443 exclusively. Stop on a conflict, leaving the existing process untouched. Serve the built React UI from FastAPI. Model traffic stays on loopback port 11434 behind the backend.
- **One local owner.** C11 is the sole lifecycle coordinator. C12 owns SQLite plans, versioned receipts and migration state. The independent deletion ledger retains opaque tombstones, reset generations and cleanup markers. Read-only feed indexes are separately versioned. Exclude raw chat, sessions, secrets and job transcripts from persistent plan state.
- **No external business service dependency.** No second delivery unit, account sync, cloud queue, live fare inventory, personal calendar access or booking. Distinguish published schedules, links, user confirmations, estimates and unavailable facts.

### Readiness and constraints

| Dependency | Status before implementation | What to do if missing |
|---|---|---|
| Repository | Approved baseline and design artifacts present. No product source tree yet. | Recheck paths before edits. Do not overwrite incoming team changes. |
| Toolchain | Earlier observation was Python 3.11.1 and Node 24.14.0. Node 22 remains the target. | Verify a compatible environment before committing lockfiles. Record unresolved conflicts. |
| Model | Ollama and qwen3:4b were not verified on the current Mac. | Check availability before model integration. Keep typed offline tests separate and the real model result open. |
| Data | Genuine TCAT permission, dimensions, dates and mapping evidence remain unverified. | Block unsupported transit claims and final importer qualification. Continue unaffected work. No fixtures in rider data. |
| OS controls | Team permission for HTTPS was reported. Trust installation, protected mount, Keychain, effective log permissions and restore remain untested. | Generate provisioning and isolated verification code only within this plan. Run privileged setup separately with authorization. Keep protected readiness closed on failure. |

### Execution discipline

Resolve paths against `/Users/sarah/INFO5940FinalProject`. Every file below is repository-relative. Use the existing root src, tests and config layout conventions. Create parent directories when their first file is generated. All application files stay outside aidlc-docs. Only Markdown summaries belong under the U01 code documentation folder. Reserve `aidlc-docs/aidlc-state.md`, `aidlc-docs/audit.md` and this plan for ongoing progress records. Never rewrite the audit history.

Execute steps in order. Check each box and synchronize state only after completing its listed outputs. If a dependency is blocked, record the reason, leave the step open and proceed only with independent work. Resolve changes to design, contracts or scope upstream through AI-DLC before changing the affected plan and code. Refer to the approved functional, NFR and infrastructure documents under `aidlc-docs/construction/u01/` and the call matrix in `aidlc-docs/inception/application-design/component-dependency.md`.

Each verification statement defines an expected observation. Generate its checks alongside implementation. Record actual results separately. The integrated Build and Test stage follows explicit code review. An unchecked box, generated test or synthetic pass does not establish real-device readiness.

## Implementation sequence

### Step 1 · Qualify the checkout and toolchain

- [x] U01 · M01 · NFR-01/10/13/14

Confirm no conflicting files, capture the working revision, and keep examples untouched. Select Node 22 and Python 3.11. Declare FastAPI, Uvicorn, Pydantic 2, httpx, pytest, pytest-cov, Hypothesis, lint and dependency scanning tools. Resolve compatible versions and hashes from trusted registries. Exclude test caches, local settings, private images, real feeds, TLS material and measured output. Report tool availability without reading secrets.

**Create** `.nvmrc`, `pyproject.toml`, `requirements.in`, `requirements.lock`, `scripts/check_environment.py`

**Update** `.gitignore`

**Verification** — Check clean-environment dependency resolution and lock integrity. Report the observed Node 24 mismatch and missing Ollama until verified. Never invent a lock or declare an untested version working.

### Step 2 · Set up the typed browser build

- [x] M01 → M06 · NFR-04/10/13

Declare React 19, TypeScript 5, Vite, Vitest, React Testing Library, fast-check and local accessibility checks. Pin the tested npm tree. Set src/frontend as build input, dist as generated output, tests/frontend as test root and no public dev server in the demo.

**Create** `package.json`, `package-lock.json`, `tsconfig.json`, `vite.config.ts`, `tests/frontend/setup.ts`

**Verification** — Verify the manifest and lock agree. Require type checking, unit tests and an asset build once the UI is present. No network-loaded UI assets.

### Step 3 · Define shared contracts and defaults

- [x] M01 · C02–C15 · US-01–24

Define mode, windows, anchored instants, ranking, source stamps, transit paths, integer cents, unknown amounts, outcomes and diffs. Bind jobs, guards, confirmations, receipts and issues to typed interfaces. Version the safe-event allowlist. Centralize immutable origin, time limits, payload bounds, catalog tags and configurable import ceilings. Use Python namespace packages rooted at src.

**Create** `config/defaults.toml`, `config/contracts/safe-event.schema.json`, `src/backend/contracts/trip.py`, `src/backend/contracts/evidence.py`, `src/backend/contracts/plan.py`, `src/backend/contracts/operations.py`, `src/backend/contracts/ports.py`, `src/frontend/contracts.ts`

**Verification** — Trace fields to component-methods.md. Reject unknown inputs and over-limit data. Null must survive serialization. Do not allow browser-controlled owner, source trust or confirmation flags.

### Step 4 · Create deterministic test infrastructure

- [x] M01 · PBT-01–10 · US-02/14/18/22

Build reusable typed generators, fake clocks, temporary isolated stores and shared JSON examples. Vary valid trips, sparse windows, Unicode, DST, budgets, ages of evidence, missing claims and invalid single-field mutations. Add seed replay and shrink reporting.

**Create** `tests/backend/conftest.py`, `tests/backend/strategies.py`, `tests/backend/test_contracts.py`, `tests/frontend/generators.ts`, `tests/frontend/contracts.test.ts`, `tests/fixtures/contract-cases.json`

**Verification** — Cross-check Python and TypeScript against the same examples and normalized field names. Fail test startup if paths refer to the live workspace. Never write actual prompts to a fixture.

### Step 5 · Implement protected runtime checks

- [x] M01 · C14 · US-22/23 · INF-02/06

Validate strict local configuration and signed-off bounds. Use a native Keychain adapter with local, non-synchronizing workspace credentials. Bind the expected encrypted image and mounted volume identity to a protected manifest. Deny unsafe ownership, aliases, key leakage and ordinary-directory substitutes. Verify TLS and the audit destination before private operations.

**Create** `src/backend/runtime/settings.py`, `src/backend/runtime/workspace.py`, `src/backend/runtime/keychain.py`, `src/backend/runtime/security.py`

**Verification** — Exercise denied access and wrong mounts using injected ports. No secret in environment, arguments, logs or URL. An unavailable protected volume must never create an unencrypted database.

### Step 6 · Implement identity and request protection

- [x] M01 · C02/C03 · US-19/22/23

Issue a one-use 60-second credential, derive the stable owner server-side, expire sessions after 30 minutes idle or eight hours absolute and fence logout. Implement exact Host and Origin rules, session-bound anti-forgery checks, protected cookies, progressive throttling, body limits, secure response headers and safe issue mapping.

**Create** `src/backend/identity/sessions.py`, `src/backend/identity/guards.py`, `src/backend/api/boundary.py`, `src/backend/api/errors.py`

**Verification** — Reject replay, forged owner, stale capability, cross-origin write and malformed request. No raw trace or private response on an authorization failure.

### Step 7 · Test the trust boundary

- [x] M01 · C02/C03/C14 · US-02/19/22/23

Test 32 KiB and one byte over, 2,000 prose characters and one over, Unicode, encoded IDs, wrong audience, credential reuse, expiry, denied Keychain, invalid certificates and missing controls. Generate session event permutations and readiness combinations.

**Create** `tests/backend/runtime/test_preflight.py`, `tests/backend/identity/test_sessions.py`, `tests/backend/api/test_boundary.py`

**Verification** — Assert the same denied outcome on unknown and foreign resources. A controlled fake runtime is acceptable only in isolated tests. Reserve hardware claims for the Mac checks.

### Step 8 · Build the central audit and readiness services

- [x] M07 · C13/C15 · US-22/23 · INF-06

Use one in-process handler with bounded, allowlisted structured events. Open an existing protected file append-only, check the opened destination and ancestors, and serialize durable writes. Maintain aggregate counters and local alerts for failed auth, model outages, permission drift, ledger and snapshot errors. Fail safely on logging loss.

**Create** `src/backend/audit/events.py`, `src/backend/audit/append.py`, `src/backend/readiness/status.py`, `src/backend/readiness/alerts.py`

**Verification** — No app-side file creation, retention management, log readback or plaintext fallback. Preserve the approved 90-day minimum. Use read-only status ports and avoid recursive logging.

### Step 9 · Verify audit denial and status separation

- [x] M07 · C13/C15 · US-22/23

Generate unexpected fields and sensitive payloads. Simulate full disk, corrupted destination, failed intent and post-commit audit failure. Test five denials in five minutes, three consecutive model failures and immediate integrity alerts.

**Create** `tests/backend/audit/test_events.py`, `tests/backend/audit/test_append.py`, `tests/backend/readiness/test_status.py`

**Verification** — Check absence of private content, preserved true commit outcome and no unsafe retries. Loss of model service alone must leave authorized reads available.

### Step 10 · Curate and load real evidence

- [x] M02 · C08 · US-05/06/10/14

Verify published Registrar events and date ranges, OurBus, C2C, ITH and TCAT references. Curate at least 12 sourced venues per city with stable IDs, interests, duration, fee completeness, dated hours, zones, URL and check date. Keep reviewed estimates distinct from facts. Validate links, provenance, versions and duplicate IDs.

**Create** `config/catalog/academic.json`, `config/catalog/providers.json`, `config/catalog/nyc.json`, `config/catalog/dc.json`, `config/catalog/zones.json`, `src/backend/sources/catalog.py`, `src/backend/sources/provenance.py`

**Update** `docs/data-sources.md`

**Verification** — Count unique eligible venues separately per city. Keep missing hours unscheduled and unknown fees null. No licensed content copied without permission, no synthetic runtime records and no claim about personal obligations, fares or seats.

### Step 11 · Qualify and import local TCAT data

- [x] M02 · C09 · US-07/08 · INF-07

First produce a bounded read-only inspection for the Verifier. Confirm permission, actual archive dimensions, feed dates, mappings and interchange evidence before finalizing importer limits. Stage validated files privately, reject unsafe entries and invalid relationships, build service and stop indexes, validate and atomically publish one generation. Support calendars, explicit exceptions and after-midnight service dates.

**Create** `scripts/inspect_feed.py`, `scripts/import_feed.py`, `src/backend/sources/gtfs_import.py`, `src/backend/sources/service_time.py`, `config/catalog/tcat-stops.json`

**Verification** — Compare a permitted archive with provisional 64 entries, 64 MiB compressed, 256 MiB expanded, 2 million rows and 64 KiB per row. If unavailable, leave genuine import qualification open and carry on with independent steps. Never promote a fixture or invent stop IDs.

### Step 12 · Resolve eligible transit paths

- [x] M02 · C09 · US-08/09

Search ordered trip occurrences inside the window, with documented transfer minima, boarding and alighting permissions and verified terminal access. Avoid loops and mixing versions. Keep viable alternatives for the pure planner. Generate tiny synthetic feeds with added and removed dates, previous service days and missing optional metadata.

**Create** `src/backend/sources/connections.py`, `tests/fixtures/gtfs_builder.py`, `tests/backend/sources/test_catalog.py`, `tests/backend/sources/test_import.py`, `tests/backend/sources/test_connections.py`

**Verification** — Compare path sets with an exhaustive small-graph oracle. Pin exact interchange equality, one second short, ambiguous access and an expired date. Check malformed replacement leaves the last valid generation usable. No fastest claim on interrupted search.

### Step 13 · Validate trip, local time and transfers

- [x] M03 · C10 · US-01/02/04/08/09

Validate General and Cornell mode separation, allowed cities and fields, 1–5 days, 1–4 adults and interests, $25–$300 per person and food within cap. Preserve historical labels and aware New York instants. Intersect first/last constraints, default interior days to 09:00–18:00, apply minimum 60/90-minute activity buffers and the 15-minute boarding margin.

**Create** `src/backend/domain/inputs.py`, `src/backend/domain/windows.py`, `src/backend/domain/transfers.py`

**Verification** — Reject nonexistent or unresolved ambiguous local times. Distinguish missing, impossible and feasible windows. Among verified eligible paths within 600 seconds of the fastest, prefer fewer changes then elapsed time, arrival and stable IDs.

### Step 14 · Generate and validate day cards

- [x] M03 · C10 · US-10/11/12/13/14

Use bounded deterministic search, catalog IDs, positive durations, zone allowances, venue hours, must-sees, avoid lists and 2/3/4 pace caps. Preserve hard constraints before optional ranking. At equal required coverage and count, default to distinct interests then travel, or reverse when selected. Calculate known cents and group subtotals. Report unscheduled reasons and actionable partial results.

**Create** `src/backend/domain/schedule.py`, `src/backend/domain/costs.py`, `src/backend/domain/validation.py`

**Verification** — Independently validate the completed draft. For two travelers, $25 food plus $40 admissions must show $65 per person and $130 total. Never claim complete savings on unknown fees. No ordering tie may depend on input order.

### Step 15 · Exercise planner examples and properties

- [x] M03 · C10 · US-02/04/09–14

Generate boundary days and small catalogs. Compare with independent exhaustive permutations. Assert inductive non-overlap, city membership, preserved provenance, narrowing windows and additive known costs. Pin 13:00–15:30 one-day intersection, 14/15-minute margins and 599/600/601-second route alternatives.

**Create** `tests/backend/domain/test_inputs.py`, `tests/backend/domain/test_windows.py`, `tests/backend/domain/test_transfers.py`, `tests/backend/domain/test_schedule.py`, `tests/backend/domain/test_costs.py`, `tests/backend/domain/oracle.py`

**Verification** — Measure pure planner and validator coverage against 80% in Build and Test. Include impossible three-stop relaxed day, historical mismatch, unavailable fee, unknown opening and both ranking orders.

### Step 16 · Summarize business-logic

- [x] M02/M03 · US-01/02/04–14

Describe source verification, ranking, temporal examples, invariant checks and catalog or feed limitations.

**Create** `aidlc-docs/construction/u01/code/business-logic-summary.md`

**Verification** — Link actual files and test IDs. Distinguish generated, exercised, blocked and deferred work. Record deviations and unresolved dependencies.

### Step 17 · Create schema and repository

- [x] M05 · C12 · US-19/20/21

Create versioned schema and indexes for owner-scoped plans, receipts and pending snapshot state. Store structured validated documents, source versions and revision metadata. Maintain authoritative tombstones, reset epochs and interrupted-cleanup markers in a separate protected ledger outside replaceable snapshots. Use parameterized SQL, transactions and read-only compatibility checks.

**Create** `src/backend/storage/migrations/001_initial.sql`, `src/backend/storage/migrate.py`, `src/backend/storage/repository.py`, `src/backend/storage/ledger.py`

**Verification** — Bootstrap a fresh test store idempotently. Reject unsupported versions before writing. Page 21 records as 20 plus one after owner and ledger filtering. No destructive downgrade or chat column.

### Step 18 · Implement recovery and lifecycle coordination

- [x] M05 · C11/C12 · US-15/16/19–21

Serialize explicit save, delete, reset and restore. Recheck owner, deadline at publication, live result, exact confirmation, dependencies, source generation and version. Deduplicate matching retries. Commit first with backup pending. Verify staged snapshots before promotion. Fence before deletion, publish invalidations asynchronously and purge all recoverable copies including side files.

**Create** `src/backend/storage/snapshots.py`, `src/backend/storage/purge.py`, `src/backend/lifecycle/plans.py`, `src/backend/lifecycle/recovery.py`

**Verification** — Refuse stale confirmation and altered payload retry. A failed backup after commit is a warning. Recover only in maintenance with current keys, ledger and schema. Lost or corrupt fences block recovery.

### Step 19 · Test storage and fault transitions

- [x] M05 · C11/C12 · US-19–21 · INF-07/08

Compare generated action sequences against an independent versioned map. Inject failures at transaction, pending-backup, promotion, fence, purge and restore transitions. Exercise competing tabs, deletion during work, repeat deletion, reset cancellation and interrupted restart.

**Create** `tests/backend/storage/test_migrations.py`, `tests/backend/storage/test_repository.py`, `tests/backend/storage/test_recovery.py`, `tests/backend/lifecycle/test_state_machine.py`

**Verification** — Confirm constraints and stamps round-trip. In isolated state restore one of two trips after deleting the other, then zero after reset. Never restore a credential, prior ledger or cancelled result.

### Step 20 · Summarize repository

- [x] M05 · US-19/20/21

Describe table ownership, migration compatibility, transaction boundaries, ledger fencing, recovery steps and outstanding operator drills.

**Create** `aidlc-docs/construction/u01/code/repository-summary.md`

**Verification** — Link actual files and test IDs. Distinguish generated, exercised, blocked and deferred work. Record deviations and unresolved dependencies.

### Step 21 · Build the bounded job coordinator

- [x] M04 · C04 · US-17/18/20/23

Keep one active job and one waiting slot in memory. Bind jobs to owner, session, epoch, expected plan and deletion generation. Charge queue time against 150 seconds. Handle queued, running, succeeded, failed, cancelled and expired states. Recheck authority at publication and polling. No replay on restart.

**Create** `src/backend/jobs/coordinator.py`, `src/backend/jobs/guards.py`

**Verification** — Return busy on the third submission. Cancel or expire without publishing late work. Keep direct reads independent of worker saturation. A published candidate lasts at most five minutes and cannot write on its own.

### Step 22 · Connect Ollama and safe tools

- [x] M04 · C06/C07 · US-03/05/06/08/10/17/18

Verify local qwen3:4b and typed capability through a synthetic probe. Handle bounded HTTP responses, cancellation, typed parsing and one repair. Register six approved read or validation tools only. Validate mode, arguments, IDs and return schemas. Treat external text as data. Do not expose arbitrary URL, shell, file, write or booking tools.

**Create** `src/backend/model/gateway.py`, `src/backend/model/prompts.py`, `src/backend/tools/registry.py`, `src/backend/tools/schemas.py`

**Verification** — Count rejected calls against six total and charge at most 15 seconds per tool or the remaining budget. Reject unverified model endpoints. Drop transient prose after interpretation and keep it out of logs.

### Step 23 · Coordinate generation, revision and fallback

- [x] M04 · C05 · US-03/13–18

Interpret provisional fields, ask about missing facts, retrieve evidence, schedule and revalidate. Require target versus general savings clarification, preserve protected interests and count, request permission before dropping visits, separate wider-scope confirmation and produce a full diff. Enforce all constraints in structured fallback.

**Create** `src/backend/orchestration/planning.py`, `src/backend/orchestration/revisions.py`

**Verification** — Pin the $65 to $55 swap and unmet $50 target. A declined proposal leaves the original intact. Neither a new anchor nor another day may change silently. No unsupported price, inventory or provider action.

### Step 24 · Test model and job integration

- [x] M04 · C04–C07 · US-03/15–18/20 · INF-05

Use fake clocks, injected transports and generated action sequences. Check queue wait, one repair, exact tool deadlines, malformed payloads, cancellation, unavailable model, stale results and logout. Test normal and structured paths for both cities. Compare job states with a simple reference model.

**Create** `tests/fixtures/model_steps.json`, `tests/backend/jobs/test_coordinator.py`, `tests/backend/model/test_gateway.py`, `tests/backend/tools/test_registry.py`, `tests/backend/orchestration/test_planning.py`, `tests/backend/orchestration/test_revisions.py`

**Verification** — Unauthorized polls disclose nothing. Expired proposals cannot be committed. The sixth attempt counts even if invalid. Structured mode cannot upgrade unknown evidence. Keep a separate real Ollama validation for release.

### Step 25 · Summarize agent

- [x] M04 · US-03/15–18

Trace one valid model tool sequence, one targeted change, one model outage and the final publication guard. Label synthetic demonstrations clearly.

**Create** `aidlc-docs/construction/u01/code/agent-summary.md`

**Verification** — Link actual files and test IDs. Distinguish generated, exercised, blocked and deferred work. Record deviations and unresolved dependencies.

### Step 26 · Wire the local HTTP surface

- [x] M01 integration · C02–C05/C08/C11/C13 · US-01–23

Compose the approved ports once per process. Implement the route inventory below. Validate request ownership before reading data. Share session and mutation fences. Serve the compiled UI and minimal liveness only as public content apart from credential exchange. Keep operator actions outside the browser. Disable debug and automatic documentation routes for the demo.

**Create** `src/backend/api/sessions.py`, `src/backend/api/lookups.py`, `src/backend/api/jobs.py`, `src/backend/api/itineraries.py`, `src/backend/app.py`

**Verification** — Match method, path, status and schema to the approved API. Bind protected actions to current state. No direct C02 to C09 shortcut, browser database access or unauthenticated plan listing.

### Step 27 · Verify every route and response boundary

- [x] M01 integration · C02/C03 · US-01–24 · INF-04

Exercise every approved method with appropriate positive, invalid, expired and other-owner cases. Verify 202 tickets, 401/403/404 separation, 409 conflicts, 422 fields, 429 busy and 503 readiness. Check liveness privacy, headers, CSRF, stale cursors and logout cancellation.

**Create** `tests/backend/api/test_sessions.py`, `tests/backend/api/test_lookups.py`, `tests/backend/api/test_jobs.py`, `tests/backend/api/test_itineraries.py`, `tests/integration/test_api_journeys.py`

**Verification** — Simulate full General and Cornell flows through authorized API calls. Confirm no privileged setup, import or restore route and no prompt or credential in returned errors.

### Step 28 · Summarize api

- [x] M01 integration · US-01–24

Map routes to contracts and their owning modules. Document private versus public access, error variants and cancellation semantics.

**Create** `aidlc-docs/construction/u01/code/api-summary.md`

**Verification** — Link actual files and test IDs. Distinguish generated, exercised, blocked and deferred work. Record deviations and unresolved dependencies.

### Step 29 · Build the responsive workspace

- [x] M06 · C01 · US-01/19/22–24

Create the local entry, session gate, authenticated client, safe aggregate status, trip list and active selection state. Use native controls, skip links, visible focus, text status and a logical mobile layout. Bind requests to the active selection generation. Put stable component-role data-testid attributes on every interactive element.

**Create** `src/frontend/index.html`, `src/frontend/main.tsx`, `src/frontend/AppShell.tsx`, `src/frontend/api.ts`, `src/frontend/styles.css`, `src/frontend/components/SessionGate.tsx`, `src/frontend/components/HealthPanel.tsx`, `src/frontend/components/SavedTrips.tsx`

**Verification** — Never retain credentials, results or chat in browser persistence. A delayed response cannot replace a newer selection. Sign-out revokes work and returns focus to sign-in.

### Step 30 · Build trip entry and job feedback

- [x] M06 · C01 · US-01–06/10/17/18/23

Expose General and Cornell mode, destination, party, dates, interests, pace, ranking, food, budget and venue constraints. Handle campus, anchor and day-window confirmations. Render interpreted suggestions for review. Implement bounded polling, cancellation, manual retry and labeled fallback.

**Create** `src/frontend/components/TripEditor.tsx`, `src/frontend/components/CampusFields.tsx`, `src/frontend/components/WindowEditor.tsx`, `src/frontend/components/JobProgress.tsx`, `src/frontend/state/trip.ts`, `src/frontend/state/jobs.ts`

**Verification** — Switching to General removes hidden Cornell data. Explain historical mode and default interests-first ranking. Associate errors with fields and announce meaningful status changes once.

### Step 31 · Render evidence, revisions and saved-plan controls

- [x] M06 · C01 · US-05/06/08–17/19/20/24

Show service evidence, time arithmetic, source dates, transit tradeoffs and unsupported actions. Display costs per person and group, unscheduled suggestions and partial reasons. Show before/after changes with explicit acceptance, wider-scope consent and separate save. Distinguish failed, committed and backup-pending receipts.

**Create** `src/frontend/components/JourneyPanel.tsx`, `src/frontend/components/SourceDetails.tsx`, `src/frontend/components/DayCards.tsx`, `src/frontend/components/RevisionReview.tsx`, `src/frontend/components/SaveStatus.tsx`, `src/frontend/components/ConfirmationDialog.tsx`

**Verification** — Preserve Sunday in a Saturday edit. Confirm one delete versus all plans. Dialogs focus Cancel first, support Escape and return focus correctly. Keep all warnings readable at narrow widths.

### Step 32 · Test browser behavior and accessibility

- [x] M06 · C01 · US-01–06/09–20/22–24 · INF-10

Use Vitest, React Testing Library and fast-check with typed fixtures. Generate mode transitions and out-of-order selection events. Pin keyboard navigation, accessible links, status announcements, confirmation focus, no duplicate submit, expired sessions and the backup warning.

**Create** `tests/frontend/TripEditor.test.tsx`, `tests/frontend/Results.test.tsx`, `tests/frontend/Workspace.test.tsx`, `tests/frontend/Accessibility.test.tsx`, `tests/frontend/state.test.ts`

**Verification** — Prove idempotent campus clearing and stale-response isolation. Record manual keyboard, zoom, narrow display and screen-reader checks as unrun until observed on a real browser.

### Step 33 · Summarize frontend

- [x] M06 · US-01–24

Document component tree, endpoint clients, accessibility and test IDs. Distinguish automation coverage from device observations.

**Create** `aidlc-docs/construction/u01/code/frontend-summary.md`

**Verification** — Link actual files and test IDs. Distinguish generated, exercised, blocked and deferred work. Record deviations and unresolved dependencies.

### Step 34 · Prepare operator-controlled setup and maintenance

- [x] M01/M05/M07 · US-07/20–23 · INF-02/04/06/07

Generate explicit preflight and separately invoked setup paths for encrypted APFS provisioning, scoped Keychain item, protected local TLS material, certificate renewal and removal, and system-owned append-only destination. Verify ownership and volume binding. Build isolated restore drill and permission tests. Require explicit operator action before any state change.

**Create** `scripts/setup_macos.py`, `scripts/verify_runtime.py`, `scripts/restore.py`, `scripts/check_audit.py`, `src/backend/runtime/provision.py`, `src/backend/runtime/tls.py`

**Verification** — Default to inspection without mutation. Use disposable test targets for negative tests. Never create a second account or grant elevated app privileges. No elevated operation, trust change, model download or private data mutation happens merely because this plan is approved.

### Step 35 · Implement launcher and release switch

- [x] U01 integration · C04/C06/C14 · US-17/18/22/23 · INF-01/02/03/08

Acquire an exclusive lock, unlock the right volume, check guards and reserve loopback sockets for https://localhost:8443 before starting model work. Reuse healthy Ollama or track the direct child. Validate qwen3:4b. Start one API instance without reload, verify trusted liveness and open the fixed origin without secrets. Stage pinned releases and keep prior manifest for compatibility-gated rollback.

**Create** `scripts/launch.py`, `scripts/build_release.py`, `scripts/switch_release.py`, `src/backend/runtime/launcher.py`, `src/backend/runtime/ollama.py`, `src/backend/runtime/release.py`, `config/release.schema.json`

**Verification** — Fail on port conflict without signaling another process. Release only owned resources in reverse order. Block incompatible releases and concurrent writers. Never restore old data as a code rollback.

### Step 36 · Generate fault, release and benchmark checks

- [x] U01 · US-01–24 · INF-01–10

Generate isolated tests for all ten infrastructure checks. Use twenty predetermined generation and twenty revision cases with equal DC and Cornell NYC representation. Collect monotonic accepted-to-publication durations, waits, tools, repairs, validation and miss reasons. Include explicit live checks separate from synthetic runs. Check dependency hashes, scans, clean build and private-data exclusions.

**Create** `tests/integration/test_launch.py`, `tests/integration/test_release.py`, `tests/integration/test_faults.py`, `tests/integration/test_model_live.py`, `tests/integration/test_feed_live.py`, `tests/fixtures/benchmark_cases.json`, `scripts/benchmark.py`, `scripts/verify_candidate.py`

**Verification** — Require 19/20 on time within 120 seconds for each operation separately. Preserve misses including fallback, report cold and saturated trials separately and fail hard limits independently. Measure direct reads against two seconds. Missing hardware, data or models must produce blocked status.

### Step 37 · Summarize deployment

- [x] U01 · NFR-01–14 · INF-01–10

Summarize operator entry points, locked release, evidence locations, rollback boundaries and unverified machine prerequisites. Preserve the distinction between provisioning scripts and actual installation.

**Create** `aidlc-docs/construction/u01/code/deployment-summary.md`

**Verification** — Link actual files and test IDs. Distinguish generated, exercised, blocked and deferred work. Record deviations and unresolved dependencies.

### Step 38 · Document and reconcile the release candidate

- [x] U01 · US-01–24 · all extensions

Document actual install, model, workspace, feed, launch, test, recovery and teardown commands. Preserve team names and NetIDs, Codex and AI-DLC version. Map each of the 72 existing criteria to concrete tests or manual observations, plus the ten infrastructure checks and all component properties. Review design drift through a recorded change before altering requirements or stories.

**Create** `docs/api.md`, `docs/operator-guide.md`, `aidlc-docs/construction/u01/code/coverage-map.md`

**Update** `README.md`, `docs/technical-environment.md`, `docs/vision.md`, `docs/demo-scenarios.md`, `reports/recording-guide.md`

**Verification** — Check all paths and links, untracked source inclusion, secret exclusions and version consistency. Keep examples out of the application. No invented results, measurements, approvals, video or peer feedback.

### Step 39 · Review the full generated unit

- [x] U01 · readiness for Build and Test

Compare the created and modified file inventory to this plan. List tests generated, any actual checks run, blocked items, open risks and unimplemented behavior. Reconcile each story checkbox below. Update the state and append the code review request to the audit.

**Create** `aidlc-docs/construction/u01/code/generation-summary.md`

**Verification** — Wait for explicit code approval before Build and Test. Then run the prescribed build and verification stage, report true outcomes including failures and stop before Operations. A plan or successful compilation alone cannot close a story test.

## Story completion register

See the [current story review](../u01/code/coverage-map.md#story-review). A checked generation row identifies implemented paths and evidence for the three criteria. Acceptance limitations remain separate. Empty rows indicate partial evidence. US-25/26 are later extensions.

Each row covers criteria 1, 2 and 3 of its numbered story in `aidlc-docs/inception/user-stories/stories.md`. The step numbers identify the main generation and verification work. Check a story only after all three criteria have implementation and evidence paths. Step 38 expands these into 72 individual evidence entries. Record actual test outcomes independently.

| Generated | Story | Primary package | Outcome | Core steps | Test steps |
|---|---|---|---|---|---|
| [ ] | US-01 | M06 | Choose General/Cornell mode | 13,30 | 15,32 |
| [ ] | US-02 | M03 | Submit valid trip and historical dates | 13,30 | 15,27 |
| [ ] | US-03 | M04 | Interpret conversational preferences | 22–23,30 | 24,32 |
| [x] | US-04 | M03 | Confirm activity-day windows | 13,30 | 15,32 |
| [ ] | US-05 | M02 | Public academic context | 10,31 | 12,27 |
| [ ] | US-06 | M02 | Official transport research | 10,31 | 12,27 |
| [ ] | US-07 | M02 | Import permitted local TCAT data | 11 | 12,36 |
| [ ] | US-08 | M02 | Date/path-applicable TCAT schedules | 11–13,31 | 12,15 |
| [ ] | US-09 | M03 | Boarding-buffer feasibility | 13,31 | 15,32 |
| [x] | US-10 | M02 | Sourced city venues and usable hours | 10,14 | 12,15 |
| [x] | US-11 | M03 | Valid chronological day cards | 14,31 | 15,32 |
| [x] | US-12 | M03 | Honest food/admission costs | 14,31 | 15,32 |
| [ ] | US-13 | M03 | Partial-plan constraint choices | 14,23,31 | 15,24,32 |
| [ ] | US-14 | M06 | Inspect evidence/status | 10,31 | 12,32 |
| [x] | US-15 | M04 | Targeted revision and diff | 18,23,31 | 19,24,32 |
| [x] | US-16 | M04 | Confirm broader revision | 18,23,31 | 19,24,32 |
| [ ] | US-17 | M04 | Structured fallback on model failure | 22–23,30 | 24,36 |
| [ ] | US-18 | M04 | Bounded safe tool-assisted work | 21–23 | 24,27 |
| [x] | US-19 | M05 | Authorized local save/reopen | 17–18,29 | 19,27,32 |
| [x] | US-20 | M05 | Delete/reset without resurrection | 18,31 | 19,24,32 |
| [ ] | US-21 | M05 | Latest-state encrypted restore | 18,34 | 19,36 |
| [ ] | US-22 | M01 | Secured local application | 5–8,26,34–35 | 7,9,27,36 |
| [ ] | US-23 | M07 | Readiness and safe failure | 8,29,35 | 9,32,36 |
| [ ] | US-24 | M06 | Accessible complete journey | 29–31 | 32,36 |
| [ ] | US-25 | M02/M06 | Destination discovery | Discovery extension | See US-25.1–3 in coverage map |
| [ ] | US-26 | M02/M06 | Map and travel guidance | Discovery extension | See US-26.1–3 in coverage map |

## Public contracts to implement

Use the following approved surface from `aidlc-docs/inception/application-design/component-methods.md`. Step 26 connects it and Step 27 checks each operation. Setup, import, release and recovery remain operator-only. No examples or debug endpoints.

| Method and route | Input and output | Boundary |
|---|---|---|
| GET `/` and bundled assets | None → static UI shell | Explicitly public shell; no private embedded data, model HTML or CDN scripts |
| GET `/api/v1/health/live` | None → minimal live/not-live | Public, no dependency versions/paths/details |
| POST `/api/v1/session/bootstrap` | One-use launch token → session cookie + safe owner context | Credential-gated public entry, same-origin/rate-limited; token never URL query/logged/stored in browser persistence |
| DELETE `/api/v1/session` | Auth + CSRF/origin → invalidated | Cancels unfinished session jobs, clears transient results and cookie |
| GET `/api/v1/health` | Auth → aggregate readiness | No raw logs, credentials or private prompts |
| GET `/api/v1/academic-events` | DateRange → stamped events/issues | Protected typed lookup |
| GET `/api/v1/transport-options` | Cornell context/date → stamped options/issues | No live inventory; invalid unsupported corridor explicit |
| GET `/api/v1/attractions` | City/interests → stamped catalog | No invented IDs/hours |
| POST `/api/v1/planning-jobs` | TripRequest plus optional transient natural language → 202 JobTicket | Queue admission and deadline established at acceptance |
| POST `/api/v1/itineraries/{id}/revision-jobs` | Expected version, target, transient instruction or structured change, optional exact proposal reply → 202 JobTicket | Ownership and current version checked at submit and any eventual save |
| GET `/api/v1/jobs/{id}` | Auth + epoch → JobView | Owner/session guard; status/result polling |
| DELETE `/api/v1/jobs/{id}` | Auth + mutation guard → cancellation outcome | Cannot claim rollback of an already completed commit |
| POST `/api/v1/itineraries` | Candidate reference + Confirmation/validated structured plan → SaveReceipt | Explicit save, revalidate candidate ownership/version/expiry and all invariants |
| GET `/api/v1/itineraries` | Auth + optional opaque cursor → up to 20 owner summaries and next cursor | C11.list_owned applies current ledger and owner filter before pagination |
| GET `/api/v1/itineraries/{id}` | Auth → saved PlanDraft | Read applies current deletion ledger |
| DELETE `/api/v1/itineraries/{id}` | Expected version + auth → DeleteReceipt | Cancel affected jobs and purge/fence recoverable copies |
| POST `/api/v1/local-plans/reset` | Current reset confirmation + auth → DeleteReceipt | Explicit reset-all confirmation, owner-scoped data only |

## Property test obligations

PBT-01 identifies the properties below. PBT-02 through PBT-06 require round trips, invariants, idempotence, reference oracles and stateful tests. For PBT-07 and PBT-08 centralize realistic generators, retain shrinking and log seeds, paths and minimized synthetic failures. PBT-09 selects Hypothesis with pytest and fast-check with Vitest. PBT-10 pairs each critical property with concrete examples, including denial and recovery paths. Use fake clocks and independent small oracles in tests, and reserve genuine hardware or source claims for integration evidence.

| Component | Category | Approved check | Step |
|---|---|---|---|
| C01 BrowserUI | Idempotence | Clearing campus fields twice leaves the same General payload. A late old selection never replaces the active trip. | 32 |
| C02 ApiBoundary | Round-trip | Accepted normalized requests survive encoding and decoding without changing cents, dates or ranking. Reject oversized variants. | 4 |
| C03 LocalIdentity | Invariant | Replaying a consumed credential or changing the owner cannot authorize a resource. | 7 |
| C04 JobCoordinator | Oracle | Compare generated submit, wait, cancel, logout and expire sequences to a one-running, one-waiting reference machine. No late publication. | 24 |
| C05 PlanningOrchestrator | Invariant | Day-local edits preserve all other days and anchors. Failed or rejected edits never mutate saved state. | 24 |
| C06 ModelGateway | Invariant | Malformed streams admit at most one repair within the shared deadline and bounded output. | 24 |
| C07 ToolRegistry | Invariant | Across any attempted call sequence, dispatch only validated registered calls and never more than six. | 24 |
| C08 SourceCatalog | Commutativity | Permuting unique valid source rows leaves keyed evidence and applicability unchanged. Reject duplicate keys. | 12 |
| C09 TcatAdapter | Oracle | Compare to exhaustive small time graphs including exceptions, midnight, unverified gaps and T + 599/600/601 seconds. | 12 |
| C10 DomainPlanner | Induction, easy verification and oracle | Empty schedule is valid. Appending a valid visit preserves order, cap and window checks. Independently recompute each result and compare tiny catalogs with exhaustive permutations. | 15 |
| C11 PlanLifecycle | Idempotence and oracle | Generate save, stale edit, reset, restart and restore against a versioned map with tombstones. Repeated deletion never revives a plan. | 19 |
| C12 ProtectedStore | Round-trip | Save and restore with unchanged ledger preserves constraints and provenance. An advanced ledger only removes fenced content. | 19 |
| C13 ReadinessMonitor | Invariant | Removing a required protection never yields ready. Isolated model loss preserves authorized reads. | 9 |
| C14 RuntimeSecurity | Invariant | Any missing required readiness input denies protected operations. | 7 |
| C15 ProtectedLogCollector | Invariant | Generated private fields never survive the event allowlist or aggregate projection. Unauthorized submissions do not alter retained events. | 9 |

## Infrastructure and release verification

The ten checks below carry forward the approved deployment architecture. Step 36 generates the repeatable checks. The operator records observed outcomes in Build and Test, including anything blocked.

| ID | Exercise | Passing observation |
|---|---|---|
| INF-01 | Start once with compatible Ollama running and once with no running service | Reused process survives shutdown. Only the child created by the launcher is stopped in the second case. |
| INF-02 | Deny Keychain access or supply a different mount | No private database access, new plaintext store, leaked secret or browser launch. |
| INF-03 | Occupy port 8443 or start a second launcher | Clear failure, no alternate port, no second writer and no interference with the original listener. |
| INF-04 | Inspect browser trust, origin, TLS and headers. Try an expired credential and another owner’s record. | Verified HTTPS and required headers, denied access and no private response leakage. |
| INF-05 | Remove model access, saturate queue and submit a late result | Structured fallback clearly labeled. Third request rejected. Direct reads remain independently measurable. No late save. |
| INF-06 | Test disposable protected logs, denied writes, collector alert and missing storage | Append-only boundary demonstrated. Unhealthy protection blocks affected actions. No sensitive event fields. |
| INF-07 | Interrupt import, save, deletion and restore | Previous valid feed preserved. Correct commit status. One surviving test trip after deleting its sibling, zero after reset and restore. |
| INF-08 | Switch releases and attempt incompatible rollback | At most one writer. No silent data downgrade. Incompatible release remains stopped. |
| INF-09 | Run warmed generation and revision independently | For each operation, ten General DC and ten Cornell NYC cases, at least 19 of 20 valid results within 120 seconds. Count failures and fallback as misses. Report cold start and saturation separately. |
| INF-10 | Reproduce on another laptop and complete both accessible journeys | Document actual setup gaps, keyboard focus, announced status, readable evidence, narrow-screen behavior, seeds and coverage. |

## Security and resiliency coverage

These are planning dispositions, not implementation results. Retain all enabled rules. Infrastructure Design’s applicability decisions remain in force.

| Rules | Planned coverage |
|---|---|
| SECURITY-01, SECURITY-03, SECURITY-04, SECURITY-05 | Steps 3–9, 26–27 and 34. Protect transport, stores, log output and validated requests. |
| SECURITY-02 | N/A without a gateway or intermediary. Reassess if the topology changes. |
| SECURITY-06, SECURITY-07, SECURITY-08, SECURITY-09, SECURITY-10 | Steps 1–7, 26–27 and 34–36. Verify least privilege, loopback, ownership, hardening and dependency provenance. |
| SECURITY-11, SECURITY-12, SECURITY-13, SECURITY-14, SECURITY-15 | Steps 5–9, 17–19 and 34–36. Check abuse cases, one-use credentials, integrity, retention, alerts and safe failure. |
| RESILIENCY-01, RESILIENCY-02, RESILIENCY-04, RESILIENCY-05, RESILIENCY-06, RESILIENCY-07 | Steps 8–9, 18–19 and 34–36. Critical paths, restore behavior, staged releases and aggregate alerts. No numerical recovery guarantee. |
| RESILIENCY-03, RESILIENCY-08 | N/A under the formal organizational process exemption and single-laptop topology. Retain Git and AI-DLC records. |
| RESILIENCY-09, RESILIENCY-10, RESILIENCY-11, RESILIENCY-12, RESILIENCY-13, RESILIENCY-14, RESILIENCY-15 | Steps 17–24 and 34–38. Bound workload, isolate outages, test deletion-safe snapshots and rollback, and document private incident closure. |

## Approval boundary

Approval authorizes the 39-step generation sequence and files above. It does not approve a release, OS changes, external publication or claimed test results. After generation, present the actual file inventory, evidence and remaining issues for a separate team decision before Build and Test.

## Affected-file submission-readiness continuation · December 15, 2026

User approved the proposed design and directly requested regeneration of affected files. The original full plan approval remains historical. Stories US-02–06, US-10–19, US-23–26 are affected; this continuation preserves existing unit boundaries and protections.

1. [x] Implement separate outbound and return journey searches, sourced route display and explicit confirmation of applicable destination-local anchors in the journey panel. Preserve unsupported/no-result fallback.
2. [x] Validate traveler-confirmed dated anchor chronology and derive first/last sightseeing windows with 60/90-minute buffers, cross-midnight/zone-aware comparisons and backward-compatible saved-trip defaults.
3. [ ] Improve inspectable, validated model interpretation for supported requests and protect other days and confirmed anchors; explicitly identify unsupported instructions and retain structured fallback.
4. [x] Add focused tests for both travel directions, anchors, time zones and overnight windows, model interpretation and failure behavior, and existing saved-trip compatibility.
5. [ ] Build and run affected and full appropriate checks, document observed results and limitations, and update affected summaries and operator instructions. Stage and launch only a verified release.

No requirement or story is considered passed until supported by observed tests.

Continuation status after review. Step 3 now covers bounded preference adoption, returned IDs and protected dates. Compound instructions still need individual unresolved-field checks. Step 5 remains open for the corrected release’s browser and fresh-laptop checks. Confirmed anchors currently retain timestamp and provider label, not the full provider journey snapshot.


## Approved grounded revision continuation · December 15, 2026

The user approved the design direction and explicitly requested affected-file generation and Build and Test.

- [x] Add bounded, accurately described attractions tool evidence and request-local grounding for model-proposed saved-plan additions, including truthful call outcomes.
- [x] Preserve existing structured and non-addition flows, deterministic revision and validation, protected state, deadlines and fallback.
- [x] Display source-backed tool evidence, outcomes and reviewable changes without claiming generated claims are verified.
- [x] Add meaningful grounding/failure/confirmation tests, run applicable backend/frontend checks and a live local model workflow where feasible.
- [x] Record observed results and outstanding gaps; Build and Test review remains pending and Operations is not started.


## Model-first interface continuation · December 15, 2026

User requested a much larger website focus on the LLM. Update the design and affected FR-15/16/18 and US-03/15/17/18/23, then make existing local-model planning and saved-day revision prominent, retaining structured controls and honest status. Generate affected UI files only, test interactions and build, and record actual verification. No new model permissions or external providers.


## Approved fuller-day affected-file generation · December 15, 2026

- [x] Add compatible versioned request and day interval fields and break controls; keep legacy snapshots readable.
- [x] Implement bounded coverage-oriented scheduling with pace and meal breaks, safe gap explanations, validation and protected revisions.
- [x] Show activity windows, breaks, gaps and applicable limitations; preserve explicit save confirmation and structured fallback.
- [x] Exercise full/short windows, pace, meals, source and budget restrictions, bounds, legacy snapshots and revision safety; run applicable builds/tests and record observed results.


## Review corrections within approved steps · December 15, 2026

The Section A review found deviations in existing U01 responsibilities. The steps below track targeted repairs in the existing unit. No new provider, schema migration, deployment or external publication is part of this sequence.

- [x] R1. Review the original design, affected upstream requirements and story impacts. Amend the functional and logical design first.
- [x] R2. Steps 22–24 and 29–32. Correct input ownership, six-stop protection and bounded name matching in src/backend/orchestration/planning.py, contracts/operations.py, tools/registry.py and src/frontend/AppShell.tsx, components/AssistantRevision.tsx. Exercise tests/backend/orchestration/test_planning.py, test_revisions.py, test_grounded_revision.py and tests/frontend/Workspace.test.tsx. US-03/11/15–18.
- [x] R3. Steps 34–36. Correct environment exclusion in src/backend/runtime/release.py and tests/integration/test_release.py. Align scripts/benchmark.py, tests/fixtures/benchmark_cases.json and tests/integration/test_model_live.py with NFR-02. US-18/22/23.
- [x] R4. Steps 37–39. Reconcile affected summaries, traceability, instructions, README, operator and presentation materials with the actual results. Report remaining verification separately.
