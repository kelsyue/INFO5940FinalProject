# BigRedRoutes · U01 Infrastructure Design

**Team worksheet · December 13, 2026 ET**

The revised NFR Design is approved. Use the existing macOS login on the 16 GB M1 Pro MacBook Pro. No additional user, collector daemon, cloud service or shared team database is planned. The team confirmed permission for local HTTPS. Installation, trust checks and application tests are still pending.

All three answers reviewed December 14 ET. They select A, A and A by content. The single launcher, Keychain and fixed origin refine NFR-01/05/07/08/09/11. No user story or feature scope changes. This worksheet does not install anything or grant permission to change the Mac.

## Question 1 · Launch and compute

How should a teammate start the app and local model after initial setup? Both options use a single FastAPI process serving the built UI, one active job and one waiting slot. A third submission gets a busy response. Model failure leaves structured planning available when the required security checks pass.

A) Recommended for the demo. Use one local launcher to check the protected workspace, start Ollama if needed, verify Qwen3 4B, start the app and open the browser. Reuse a compatible running model service. Stop only processes the launcher started.

B) Start Ollama manually, then run the app launcher. Let the launcher report model status without starting or stopping Ollama. This gives an operator who already uses Ollama control over model memory.

X) Other (describe startup, failure handling and shutdown)

[Answer]: Use one local launcher to check the protected workspace, start Ollama if needed, verify Qwen3 4B, launch the app, and open the browser, while reusing any compatible running model service and stopping only processes the launcher started. Consolidating startup into a single repeatable command reduces operator error during demos, guarantees the required model and workspace checks run in order, and safely respects any pre-existing Ollama session.

## Question 2 · Storage, audit logging and test isolation

How should the encrypted workspace be unlocked? Keep SQLite, imported feeds, temporary data and snapshots inside a dedicated protected volume. Keep the live deletion ledger outside replaceable snapshots. Use a system-owned append-only destination for security events and a separate disposable test workspace with test keys. Keep both workspaces outside Git. Verify encryption, ownership enforcement and effective log rights on the actual Mac before using private data.

A) Recommended for repeat demos. Use the current user’s macOS Keychain for the encrypted workspace unlock secret, subject to local access controls. The launcher requests access and fails safely if the user declines.

B) Have the operator unlock the encrypted workspace through macOS before launch each time. The launcher checks the mounted location and permissions. No saved workspace unlock secret is needed.

X) Other (describe how to unlock, separate test data and protect the audit file)

[Answer]: Store the encrypted workspace unlock secret in the current user’s macOS Keychain under local access controls, having the launcher request access and fail safely if declined. Leveraging macOS Keychain streamlines repeated demo launches while keeping the secret protected by native OS security boundaries and enforcing fail-closed behavior if authorization is denied.

## Question 3 · HTTPS and local connections

How should the local app handle a port conflict? Use one loopback HTTPS origin for the UI and API. Only the backend calls local Ollama. Keep the origin, certificate name, browser checks and allowed origins consistent. No public listener, reverse proxy, gateway or load balancer is needed.

A) Recommended for repeatability. Use https://localhost:8443 and stop with a clear port-in-use message if unavailable. Leave the other process untouched.

B) Use 8443 by default and permit an explicit alternate port through local configuration. Validate it and use only that exact origin for the session. This adds a configuration and test case for teammates with a conflict.

X) Other (describe the local origin and how to handle a conflict)

[Answer]: Bind strictly to https://localhost:8443 and exit with a clear port-in-use message if the port is unavailable, leaving the conflicting process untouched. Fixing a single loopback origin keeps certificate trust, allowed-origin rules, and browser security checks completely deterministic for the MVP without adding extra configuration paths or test cases.

## Mapping and evidence checklist

| Infrastructure area | Decision basis | Verification for the next artifacts |
|---|---|---|
| Deployment environment | Q1 and approved staged local release | Keep candidate build separate, stop the prior writer before switching, check compatibility before rollback and preserve the ledger. |
| Compute | Q1, C01–C07, C10 | Verify Python 3.11, Node baseline, Ollama model and memory behavior on the designated laptop. Record cold start separately from the two warmed 20-run samples. |
| Storage | Q2, C08–C12 | Map protected paths, mount checks, source index publication, SQLite side files, latest verified backup, ledger, cleanup and restore staging. The Verifier must measure a permitted feed. |
| Messaging | Q1 and approved C04 process-local queue | Bind queue lifetime to the application process. Check busy admission, cancellation, expiry and no restart replay. No external broker or raw job persistence. |
| Networking | Q3, C02, C03, C06, C14 | Map certificate generation, trust, expiry, renewal and removal. Verify exact origin, loopback bindings, secure cookies, required headers and private model access. |
| Monitoring | Q2 and CR-01, C13–C15 | Keep one in-process handler and safe aggregate alerts. Check append success, blocked alteration and deletion, 90-day minimum retention, full disk and permission loss using disposable fixtures. |
| Shared infrastructure | Q1–2, one unit and local owner | No cross-unit infrastructure or multi-tenancy. Isolate test storage, keys, logs and sessions. Reuse only a compatible local model service, with explicit ownership of shutdown. |

## AI-DLC progress

- [x] Record NFR Design approval and the HTTPS permission response. Activate local Infrastructure Design in the execution plan.
- [x] Review the functional and non-functional design, map all seven infrastructure areas and preserve the approved single-account scope.
- [x] Validate the three team choices and record any upstream impact.
- [x] Generate infrastructure-design.md with paths, runtime dependencies, access boundaries, setup and verification.
- [x] Generate deployment-architecture.md with startup, shutdown, job flow, failure recovery and staged rollback. A separate shared-infrastructure document is inapplicable to the current single unit.
- [x] Both documents approved at 2026-12-14T05:17:03Z. See [audit](../../audit.md). Implementation still requires separate code plan approval.
