# BigRedRoutes · U01 infrastructure design

**December 14, 2026 · Team approved**

This is the deployment specification for one local application. The [three answers](../../plans/u01-infrastructure-design-plan.md) resolve the questions about launch, workspace access and networking. The [deployment architecture](deployment-architecture.md) describes the order of operations. No software, certificates, accounts, volumes or secrets were created during this design review.

## 1. Host and boundaries

Use the designated 16 GB M1 Pro MacBook Pro running macOS 27.2.1. Run under the existing login without elevation. Restrict administrative work to separately authorized provisioning and maintenance. No second account or log daemon. No public listener, shared backend, cloud queue or external database. One independently running local model service may be reused. No cross-unit infrastructure document is needed because U01 is the sole delivery unit.

The backend serves the compiled UI and API together. Keep Node out of the running demo. Target Node 22 for the frontend build, React 19, TypeScript 5, and Python 3.11 with FastAPI and Uvicorn. The earlier Node 24 observation needs reconciliation with the build baseline. Pin the versions verified during implementation. The prior machine check did not locate Ollama. Verify the installed runtime and local qwen3:4b model before scoring any model demo.

## 2. Component mapping

| Component | Location and dependency | Required behavior |
|---|---|---|
| C01 BrowserUI | Compiled static assets served from the selected release | Same-origin API calls. Keep private drafts and job handles in memory only. |
| C02 ApiBoundary | Single Uvicorn process on loopback port 8443 | Validate host, origin, session, schema and mutation protections. No production debug routes. |
| C03 LocalIdentity | Backend session registry and protected local owner configuration | Stable owner across launches, new session per authentication. No credentials in a launch URL. |
| C04 JobCoordinator | One process-local worker and one waiting slot | Own deadlines and cancellation. Return busy on a third submission. No durable queue. |
| C05 PlanningOrchestrator | Backend job execution context | Request evidence and validation before publishing. Never save implicitly. |
| C06 ModelGateway | Backend-only client to Ollama on 127.0.0.1 port 11434 | Check local tag and typed tool behavior. Fall back safely on unavailable inference. |
| C07 ToolRegistry | In-process allowlist, shared call counter and deadline | No arbitrary file, shell, URL or provider transaction capability. |
| C08 SourceCatalog | Reviewed local records and versioned read indexes | Pin one source generation. Show unknowns and reference links accurately. |
| C09 TcatAdapter | Operator import and private indexed SQLite feed generations | Stage, validate and switch atomically. Keep fixtures out of the rider workspace. |
| C10 DomainPlanner | Pure Python functions using supplied evidence | No network or storage authority. Preserve timezone, schedule and cost invariants. |
| C11 PlanLifecycle | Exclusive lifecycle guard inside the backend | Serialize writes, deletion fences, snapshot promotion and operator recovery. |
| C12 ProtectedStore | Encrypted workspace containing live SQLite, ledger and recovery files | Use separate short read transactions and bounded writes. Never restore an old ledger. |
| C13 ReadinessMonitor | Authorized health endpoint and local alert view | Aggregate status only. Keep liveness minimal and distinguish degraded service from unsafe startup. |
| C14 RuntimeSecurity | Launcher preflight and backend rechecks | Verify mount, keys, owner, certificate, listener and effective log permissions. |
| C15 ProtectedLogCollector | Shared backend logging handler, protected OS-owned destination | Append only. No raw log readback, replacement, deletion or browser management API. |

## 3. Filesystem and secrets

The following paths are proposed implementation defaults. Resolve the home directory for the current user. Restrict private directories to that owner. Verify canonical paths and volume identity before opening files. Never treat a similarly named ordinary directory as an unlocked volume.

| Location | Purpose and constraints |
|---|---|
| Repository root | Source, tests, non-secret configuration templates and reviewed public inputs. Exclude private and generated runtime material. |
| ~/Library/Application Support/BigRedRoutes/ | Per-user launcher root outside Git. Store non-secret release references, instance lock, expected volume identifier and encrypted disk image here. |
| releases/&lt;revision&gt;/ under the launcher root | Immutable tested package, built UI, Python environment and manifest. Keep previous known-good release separately. |
| /Volumes/BigRedRoutes/ | Proposed mount for an encrypted, ownership-enforcing APFS image. Require matching registered volume identity and exact mount. Refuse conflicting mounts or an unlocked substitute. |
| private/live/ on that volume | SQLite plans and side files, owner record, transaction receipts. Keep sensitive temporary files on the protected volume. |
| private/control/ | Current non-rollback deletion ledger, reset epochs and interrupted-operation markers. Exclude them from replaceable snapshots. |
| private/sources/ | Validated catalog and GTFS generations, active manifest and bounded import staging. A failed generation never replaces current data. |
| private/recovery/ | Verified latest snapshot, pending snapshot and isolated restore staging. Retain the previous valid copy until promotion succeeds. |
| private/tls/ | Per-machine localhost certificate and protected server key. Exclude secrets from the build, Git, snapshots and operator reports. |
| /Library/Application Support/BigRedRoutes/Audit/security.jsonl | Proposed system-owned file on verified encrypted storage, independently protected from changes to the user workspace. Require protected ancestors, append-only app rights and at least 90 days of retention. If the destination does not meet these conditions, stop protected startup. |
| Dedicated test image and test audit destination | Different volume identity, Keychain item, keys, logs and synthetic data. Refuse test operations if any resource resolves to the live destination. |

**Unlock contract.** Use a non-synchronizing local [macOS Keychain](https://developer.apple.com/documentation/security/keychain-services) item scoped to the launcher and workspace identifier. Keep the volume secret separate from browser sessions and TLS keys. Request access explicitly through the OS. Pass the secret through a protected process channel, never arguments, environment variables, config, browser, logs or temporary files. Minimize memory lifetime. On denial, cancellation or missing item, stop and explain how to retry. Do not generate a replacement volume over existing data.

**Ownership and recovery.** Keep release changes outside private state. Take transaction-consistent snapshots using the [SQLite backup interface](https://www.sqlite.org/backup.html). Verify integrity, schema, owner and generation before promotion. Preserve the current ledger during code rollback and recovery. Test interrupted cleanup with disposable data. A snapshot on the same laptop cannot protect against total device loss. No numerical recovery objective is implied.

## 4. Provisioning and network

1. During authorized setup, verify host prerequisites, release integrity and available storage. Create the dedicated encrypted workspace and register its identity. Provision the separate OS-owned audit location with administrator assistance. Run the application only as the ordinary login.
2. Provision a dedicated local certificate valid for the DNS name localhost, with a protected matching key. Scope trust to the intended local certificate. Record expiration and fingerprint without private material. Verify the actual browser accepts the chain without a warning. Before expiry, stage and verify the replacement, update the service and remove only the obsolete project trust entry. Remove project-specific trust during authorized teardown.
3. Reserve port 8443 exclusively on loopback for the app. Account for IPv4 and IPv6 localhost resolution. Require the listener set to cover the local addresses used by the browser. If any required bind fails, release all acquired listeners and stop. Never bind a wildcard, substitute a port or stop the conflicting application.
4. Accept the browser origin https://localhost:8443 only. Restrict Host, require same-origin mutation checks and anti-forgery protection, use Secure, HttpOnly, SameSite=Strict cookies and TLS 1.2 or newer. Require restrictive CSP, HSTS for at least one year with includeSubDomains, framing denial, nosniff and strict-origin-when-cross-origin. No permissive CORS or remote scripts.
5. The model connection is private loopback HTTP, separate from the HTTPS origin. Verify the local listener, expected runtime and model inventory using the [Ollama model list](https://docs.ollama.com/api/tags), then perform a synthetic validated tool check. Do not send user content to an unidentified endpoint, use cloud inference or silently download a missing model. External provider pages open only through user-selected official links.

## 5. Monitoring and evidence boundaries

Keep protected audit events separate from the AI-DLC workflow history. Permit timestamp, correlation ID, severity, stable event code and safe outcome only. Aggregate counters expose availability, queue wait, timeouts, failed authentication, feed coverage, backup state and audit failures. Use the approved [alert thresholds and incident procedure](../nfr-design/nfr-design-patterns.md). Do not store prompts, trip details, session secrets or raw responses.

Test append, denied read, overwrite, truncate, rename, replacement, deletion and permission changes against a disposable target with identical protection. Check parent directories as well as the file. A missing or writable substitute, denied audit append, full destination or compromised permissions blocks affected operations. A private file owned by the application alone would not satisfy this design. Keep the retention and low-space maintenance role outside the app.

No installer, actual ACL enforcement, certificate trust, model execution or recovery drill has been verified by this document.
