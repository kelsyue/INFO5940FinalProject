# U01 · Logical components and handoffs

**Approved · December 13, 2026 ET.** The [design patterns](nfr-design-patterns.md) apply to the existing 15 components. The browser, modular API and in-process logging service remain one delivery unit. Ollama is a local dependency. No new cloud service, shared account, persistent job queue or application cache is introduced.

## Ownership and behavior

| Component | Responsibility and handoff | Failure or invariant to check |
|---|---|---|
| C01 BrowserUI | Holds transient forms, session view, selected ID and selection generation. Calls C02 for authorized lists, plans, jobs and mutations. | Switching trips ignores delayed responses. Announce status, preserve focus and clear private state on logout. |
| C02 ApiBoundary | Validates size, schema, origin and mutation protection. Uses C03 and routes to C04, C08, C11 or C13 as authorized. | Reject unknown fields and oversized inputs. Return safe typed errors without revealing another owner’s records. |
| C03 LocalIdentity | Exchanges a one-time launch credential for an expiring session. Derives stable owner and capabilities. Exposes current revocation state to C04 and C11 guards. | Consumed tokens cannot replay. A new session may reopen authorized plans but never revive expired work. |
| C04 JobCoordinator | Owns the single worker, single waiting slot, transient registry, deadlines and cancellation guards. Dispatches to C05. | Saturation returns busy. Queue wait consumes the deadline. Results cannot outlive revocation or deletion. |
| C05 PlanningOrchestrator | Interprets intent through C06, dispatches verified requests through C07 and requires C10 validation. Reads a revision baseline through C11. | An invalid revision leaves the original untouched. Ask about savings scope and protect unrelated days. |
| C06 ModelGateway | Sends bounded in-memory messages to local Qwen3 4B through Ollama. Returns typed proposals or model failure. | No direct database, browser or file authority. At most one repair within the original budget. |
| C07 ToolRegistry | Validates attempted calls and results. Provides bounded academic, provider, transit, attraction, constraint and validation operations through C08–C10. | Count even rejected attempts. Deny unknown calls, arbitrary URLs, provider transactions and file writes. |
| C08 SourceCatalog | Serves versioned events, reference links and venues. Pins one reviewed generation and returns evidence per claim. | Unknown hours remain suggestions. Input order cannot alter attribution. Reference links never become inventory. |
| C09 TcatAdapter | Handles operator-selected archive staging, service indexes and path checks. Returns verified legs through C05 or C07 for C10 validation. | Failed imports leave the previous usable generation. Compare small graphs against exhaustive paths including the ten-minute boundary. |
| C10 DomainPlanner | Applies windows, pace, integer costs, missing fees, source validity and deterministic ranking. Revalidates candidates at save. | Default to interests first. Prefer fewer verified changes within 600 seconds of the fastest eligible path. Recompute totals independently. |
| C11 PlanLifecycle | Sole owner of authorized list, read, save, delete, reset and operator recovery. Serializes final checks with C04 invalidation and uses C12. | Stale tabs cannot overwrite. A reset blocks later saves derived from earlier data. Repeat deletion does not recreate a trip. |
| C12 ProtectedStore | Executes parameterized transactions, ledger updates, protected snapshots, purge and staged recovery under C11 control. | Failed backup leaves a distinct warning. A valid restore preserves provenance and respects the current deletion ledger. |
| C13 ReadinessMonitor | Combines safe status from jobs, model, sources, storage, C14 and C15. Supplies aggregate data to C02. | Public liveness stays minimal. Model loss and unsafe storage have different consequences. Never expose raw logs. |
| C14 RuntimeSecurity | Checks exclusive runtime ownership, local origin, certificate, protected paths, keys and effective append-only access before private access. | Missing required protection denies access to affected operations. Recheck on sensitive transitions. |
| C15 ProtectedLogCollector | One in-process backend handler under the existing macOS account. Canonical safe events and aggregate counters only. | Reject private fields. Confirm append succeeds and existing records cannot be read, altered, replaced or removed by the app. |

## Direct dependency check

Preserve the [approved call matrix](../../../inception/application-design/component-dependency.md). Direct browser reference requests go through C02 to C08. Timed TCAT work runs through the planning job and C05 or C07. C02 never invokes C09 directly. The only C12 access outside lifecycle operations is the read-only health port for C13.

## End-to-end interactions

### A. An active revision while the traveler switches trips

C01 submits the saved ID, base version and requested change. C02 and C03 establish authority. C04 accepts the job, starts its deadline and delegates to C05. C05 obtains the baseline through C11. C06 proposes only typed actions. C07 validates each request, C08 and C09 supply evidence and C10 validates the diff.

A switch increments the browser selection generation. C02 sends the list request directly to C11, bypassing the model queue. C11 filters by owner and ledger before C12 returns at most 20 summaries. The browser asks before discarding edits, cancels or detaches earlier work and rejects outdated responses. A completed proposal is never an automatic save.

### B. Publish a reviewed feed without disrupting planning

The Verifier records permission, dates and source identity. The operator selects the local archive. C14 checks the staging boundary and C09 validates and indexes a new generation. C13 exposes success or a safe failure. C05 binds one coherent source version to the candidate. At save, C11 checks that version against the active generation under the publication guard and calls C10 with typed evidence. C10 performs no I/O. In-flight readers finish against their pinned generation. If evidence no longer supports the proposed connection, request review instead of silently changing the itinerary.

### C. Reset during a delayed model response

C03 authenticates the exact reset confirmation. Under the shared mutation guard, C11 advances the durable owner generation through C12 and publishes an invalidation event for C04. There is no synchronous callback while holding a write lock. C04 independently checks authoritative guards before exposing a result, even if the event is delayed. C12 cleans live and recoverable copies. A model result carrying the old generation fails publication even after restart. C15 records a sanitized outcome. C01 displays completion only after verified cleanup, otherwise an incomplete status.

### D. Start a candidate with an unavailable collector

C14 checks exclusive access and protected dependencies before opening private routes. Failure to establish the central logging service leaves private functionality unavailable. C13 gives the operator a safe readiness reason through an authorized diagnostic path. Public liveness cannot reveal private details. The operator uses the private issue process and verifies recovery before admitting work. Switching builds cannot bypass this check.

## Boundaries and next-stage evidence

| Boundary | Required evidence | Responsible role |
|---|---|---|
| Demo Mac policy | Team confirmed local HTTPS trust permission on December 13, 2026 ET. Verify real browser trust after provisioning. | Sarah |
| Local infrastructure | Exclusive runtime lock, trusted local origin, encrypted mounted locations, protected keys, effective append-only log permissions | Demo administrator and operator after authorized setup |
| Data verification | Feed permission and dimensions, supported stops and interchanges, calendar and venue provenance | Verifier before relying on the data |
| Application and tests | Locked build, current and previous format compatibility, negative access tests, property seeds, benchmarks and protected recovery results | Team operator during Construction |

Infrastructure Design should specify concrete filesystem locations, protected file provisioning, certificate lifecycle, startup order and permission verification. Keep OS setup separate from design approval. Implementation stays under the repository root after the Code Generation plan receives approval.
