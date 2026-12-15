# BigRedRoutes · U01 deployment architecture

**December 14, 2026 · Team approved**

The [infrastructure design](infrastructure-design.md) defines the proposed locations and access boundaries. The normal launch path is a single local command. The implementation and command name come after Code Generation plan approval.

## 1. Runtime topology

| From | To | Contract |
|---|---|---|
| Operator | Local launcher | Select tested release, unlock workspace, validate protections, own startup and teardown. |
| Browser | https://localhost:8443 | Built React UI and protected API on one origin. Never connect the browser to Ollama or SQLite directly. |
| API | Process-local coordinator | Enqueue owned model jobs and poll by ID and epoch. No external broker. |
| Worker | Local Ollama through C06 | Bounded typed inference. All proposed tool calls return to the allowlist and deterministic validators. |
| API and worker | Indexed catalogs and C11 lifecycle | Read evidence on a consistent generation. Only C11 can authorize changes to saved state. |
| Backend | C15 audit handler and C13 monitor | Append sanitized events and display safe status. No extra login or daemon. |

An operator command handles import, maintenance and restore. Those actions cannot be invoked by a model or a public browser endpoint. Staged release and test processes do not share live writers.

## 2. Launch sequence

1. **Claim one instance.** Run without elevation. Validate the selected release manifest. Acquire a system-enforced exclusive lock outside the replaceable release directory. Keep it for the whole process lifetime. If another instance owns it, exit without disturbing that instance. A stale pathname is insufficient proof of ownership.
2. **Unlock.** Request the correct Keychain item, verify its workspace binding and mount the registered image if necessary. If already mounted, verify identity and access. A denied request stops startup. Never continue into a plaintext directory or pass the secret in a command line.
3. **Verify before private access.** Check encryption, key permissions, active schema, current deletion ledger, incomplete cleanup markers, protected append rights and TLS identity. Require a real audit readiness receipt. Fence unresolved data operations. Close on an unsafe prerequisite and return a sanitized operator explanation.
4. **Reserve the fixed origin.** Bind the required localhost sockets exclusively before starting new model work. Retain those sockets through transfer to the single app process, with no probe-and-rebind gap. If unavailable, show “Port 8443 is in use. Close the conflicting app yourself and retry.” Do not open the browser, choose a substitute port or signal another process.
5. **Resolve model ownership.** Check the approved local endpoint and model. Reuse a compatible existing service as borrowed. If absent and Ollama is installed, launch the service directly as a tracked child and wait for a bounded readiness check. Record the live process handle and ownership for this launch only. If another service wins the startup race, never attribute it to the launcher. A process name, port or saved PID alone cannot justify termination.
6. **Verify inference.** Check qwen3:4b presence and typed tool behavior with synthetic input. If the runtime, model or capability is unavailable, mark conversational features unavailable. Permit the approved structured path when protection remains healthy. Do not present fallback as a successful model demo.
7. **Open the app.** Start exactly one API process without reloader or additional workers. Confirm the expected release is serving trusted HTTPS and the minimal liveness endpoint. Open the exact origin only after readiness. Use the approved one-use credential exchange via the local launcher and sign-in form. Never embed a credential in the URL or browser storage. A 60-second bootstrap establishes the owner session, with 30-minute idle and eight-hour absolute expiry.
8. **Report status.** Show app, model, feed, storage, backup and audit states separately. Expose only minimal public liveness. Use protected diagnostics for the operator. If a later startup step fails, release resources in reverse order, respecting borrowed ownership.

## 3. Request and data lifecycle

- **Planning.** Accept one running and one waiting job. Reject a third with a busy response. Queue wait, six attempted tool calls at most, 15 seconds per tool, one repair and publication all share the 150-second deadline. A single worker must release blocking work off the API event loop. Suppress late or revoked results and expire completed candidates within five minutes. No automatic replay after restart.
- **Reads.** Keep short indexed queries independent of the inference slot. Test health, attractions, trip summaries and selected records at idle and saturation against the two-second target. Page owner-filtered summaries 20 at a time. A trip switch increments the selection generation so that stale replies cannot replace the active view.
- **Evidence.** Keep the last validated source generation usable during import. The Verifier records feed permission, version, service range and measured dimensions before finalizing the provisional limits. Test 64 entries, 64 MiB compressed, 256 MiB expanded, two million rows and 64 KiB per row against the actual archive. Retain service dates for after-midnight trips. Test DST, 14/15-minute boarding margins and 599/600/601-second ranking boundaries. Never expose synthetic schedules as rider data.
- **Save and recover.** Require explicit save after validation. Recheck ownership, expiry, proposal scope, source generation, plan version and deletion epoch under the same mutation guard. A committed save may still have a failed backup. Acknowledge deletion only after fencing and verified cleanup of all app-managed copies. Restore only in exclusive maintenance mode with current identity and ledger. Reject corrupt or missing protection.
- **Stop.** Stop admissions, drain within deadlines or cancel jobs, revoke sessions and invalidate transient results. Close database handles, finish pending receipt handling and close listeners. Stop only verified launcher-owned children. Never terminate or unload a borrowed Ollama service. Detach only a volume mounted by this launcher after clean closure. Report a busy mount instead of forcing it. Release the lock last. After a crash, revalidate ownership, protected state and durable markers before reopening.

## 4. Candidate release and rollback

Build in a separate release directory. Verify lockfiles and package integrity, perform dependency scans and run tests with isolated synthetic data. Keep previous artifacts and runtime manifests. Do not run the test suite against the live workspace. Record candidate identity and results locally.

For cutover, close admissions, quiesce the old runtime and transfer exclusive control to the maintenance operator. Validate that the candidate can read the current database, ledger and source formats before switching the active reference. Use an atomic switch with a durable transition marker. Start with readiness checks. A replacement may not open the live store concurrently with the old writer.

If startup fails, roll back only to a known-good release compatible with current state. Never downgrade the schema or replace newer saves or the deletion ledger with a release snapshot. If compatibility is uncertain or this is the first build, remain stopped and preserve state. Require safe retest and review before reopening an affected feature.

## 5. Acceptance checks for Build and Test

All entries are planned and unrun. Keep sanitized evidence tied to the build revision.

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

## 6. Extension review at design scope

“Compliant” below means the infrastructure specification addresses the rule. Runtime checks are outstanding. No extension was disabled.

| Rules | Status | Design basis |
|---|---|---|
| SECURITY-01, SECURITY-03, SECURITY-04, SECURITY-05 | Compliant in design | Encrypted paths, centralized structured events, mandatory browser headers and bounded validated inputs. |
| SECURITY-02 | N/A | No external gateway, reverse proxy, CDN or load balancer. Reassess if one is introduced. |
| SECURITY-06, SECURITY-07, SECURITY-08, SECURITY-09, SECURITY-10 | Compliant in design | Non-elevated runtime, loopback restriction, owner checks, hardened serving and locked builds. |
| SECURITY-11, SECURITY-12, SECURITY-13, SECURITY-14, SECURITY-15 | Compliant in design | Stale or forged requests denied. One-use credentials, protected keys, integrity checks, append-only retention, alerts and safe failures. No application admin or password accounts. |
| RESILIENCY-01, RESILIENCY-02, RESILIENCY-04, RESILIENCY-05, RESILIENCY-06, RESILIENCY-07 | Compliant in design | Critical local data and access paths, explicit absence of numeric recovery guarantees, staged rollback, correlated diagnostics and readiness. |
| RESILIENCY-03, RESILIENCY-08 | N/A | Prior formal organizational process exemption and single-laptop scope. Git and AI-DLC reviews remain. No cloud zones. |
| RESILIENCY-09, RESILIENCY-10, RESILIENCY-11, RESILIENCY-12, RESILIENCY-13, RESILIENCY-14, RESILIENCY-15 | Compliant in design | Bounded local capacity instead of cloud scaling, failure isolation, snapshots, manual recovery, candidate fault checks and private incident follow-up. No remote failover. |
| PBT-01, PBT-09 | Compliant in design | Preserve the C01–C15 properties and Hypothesis plus fast-check choices. Dependency installation remains future work. |
| PBT-02, PBT-03, PBT-04, PBT-05, PBT-06, PBT-07, PBT-08, PBT-10 | N/A to infrastructure authoring | Carry property checks, domain generators, shrinking, replay and complementary tests into Code Generation and Build and Test. Use isolated resources. |

The next approval covers these two design artifacts. Code Generation begins with a separate file-by-file plan. Approval of that plan precedes implementation.

## Requested startup change · December 14, 2026

The user requested removal of repeated macOS password and one-time-code entry. The user approved the stated tradeoffs and the implementation now follows this design. One proposed approach would deliver the one-use credential through a browser URL fragment and keep the encrypted workspace mounted after app exit. This would expose the temporary credential to the browser environment and leave workspace contents accessible to the signed-in macOS account until unmounted. The automatic security review initially rejected the change. The user subsequently explicitly approved these tradeoffs for the demo laptop and implementation proceeded. macOS controls Keychain access and may require authorization after reboot, unmount or policy changes. This amendment affects the local authentication and protected-storage requirements and the stories for local sessions and saved-trip access.
