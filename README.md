# BigRedRoutes

BigRedRoutes is a local travel-planning prototype for Cornell students and other travelers. It helps turn a destination, interests, budget, and available time into a reviewable day-by-day itinerary, and helps revise a saved day while protecting places the traveler wants to keep.

Cornell mode adds academic-calendar and campus-departure context for trips beginning in Ithaca. General mode works without Cornell-specific questions. The app supports trips of one to five days for one to four adults, with a daily budget of $25–$300 per adult.

Choose places from local New York City and Washington, D.C. catalogs or search online for other destinations. The planner considers available hours, costs, travel estimates, breaks, and pace; it can leave gaps or explain when constraints cannot be met. Confirm opening hours and travel details with the source before relying on a plan.

A local Qwen3 4B model can interpret requests and use bounded place-search results. The server validates proposed changes against schedule, budget, source, uniqueness, and protected-stop rules. Travelers review the proposed differences before saving. Structured planning and direct place selection remain available without the model.

BigRedRoutes runs on a single Mac. Its React interface talks to a local FastAPI service over HTTPS; confirmed plans are stored in a protected local workspace. Optional online searches, journey lookups, and map tiles send relevant queries or coordinates to their providers. It does not book travel or guarantee schedules, fares, or connections. OpenAI Codex generated the application using AWS AI-DLC v1.0.1.

## Team

| Name | Cornell NetID | Responsibility |
| --- | --- | --- |
| Ananya Jajodia | aj477 | Repository maintenance and AI-DLC session operator |
| Sarah Park | sp2227 | Product, UX, user stories, and accessibility |
| Dyllan Hofflich | drh253 | Transport integrations and data verification |
| Kelly Yue | ky387 | Architecture, test plans, and consistency review |

The team reviewed inputs together over Zoom with a designated workflow driver. Decisions and authorizations are recorded in the [AI-DLC audit](aidlc-docs/audit.md).

## Quick Start

BigRedRoutes runs on macOS. You need Git, Python **3.11** with pip and `venv`, Node.js **22** with npm, a modern browser, network access, and enough disk space for packages, the model, the frontend build, and an encrypted sparse image with a 2 GB maximum size. First-time protected setup also requires FileVault and an administrator. Install the prerequisites from [Git](https://git-scm.com/downloads), [Python for macOS](https://www.python.org/downloads/macos/) and [Node.js 22](https://nodejs.org/download/release/latest-v22.x/) if needed. For Apple Command Line Tools, run `xcode-select --install` and follow the prompt.

Open **Terminal** as the ordinary macOS user who will use the app. Run the commands below one at a time and **stop if any command fails**. Do not run Python, the dependency helper, or the app with `sudo`. The specifically identified audit-log commands in step 6 require administrator help.

The team reports successfully following the revised instructions and launching on a separate Mac. Exact device, setup-state and browser-trust details were not reported; a fully documented fresh-provisioning and native-trust check remains **unverified**. A second-Mac tester reported `ModuleNotFoundError: No module named 'cryptography'`; the steps below show which environment and lockfile to use, but the exact cause and corrective steps on that device were not reported.

## Installation and first launch

### 1. Check prerequisites

```sh
sw_vers
git --version
python3.11 --version
node --version
npm --version
fdesetup status
df -h "$HOME"
```

Confirm Python reports `3.11.x`, Node reports `v22.x`, Git and npm print versions, and FileVault reports `FileVault is On.` If a tool is missing or the version is wrong, install the required version and repeat the checks. Enable FileVault with the Mac owner's authorization and wait for encryption to finish before protected setup. Check that enough disk space is available; downloads and builds need network access.

### 2. Clone and enter the repository

```sh
cd "$HOME"
git clone https://github.com/kelsyue/INFO5940FinalProject.git
cd "$HOME/INFO5940FinalProject"
git rev-parse --short HEAD
```

The final command prints the checkout's commit. If `INFO5940FinalProject` already exists, stop and inspect it instead of overwriting it. For an existing or differently named checkout, use its actual path in this and later `cd` commands.

### 3. Install locked dependencies and build

From the repository root, run:

```sh
bash scripts/install_dependencies.sh
```

The helper creates `.venv` if absent, installs Python packages from `requirements.lock` with hash checking, runs `npm ci --ignore-scripts`, and builds the frontend. **`npm ci` replaces this checkout's `node_modules`**; preserve any needed local changes there before running it. The helper stops if it encounters an unsafe or incompatible existing virtual environment and does not delete it. It does not configure FileVault, audit logging, Keychain, certificates, releases, or browser trust.

On success it prints the Python interpreter and `cryptography` version, confirms the frontend build, and shows the commands below. The helper runs in a child shell: it **cannot activate your current Terminal**. Run these separately in this same Terminal:

```sh
source .venv/bin/activate
export PYTHONPATH="$PWD/src:$PWD"
export PYTHONDONTWRITEBYTECODE=1
python --version
python -c 'import sys, cryptography; print("Python:", sys.executable); print("cryptography:", cryptography.__version__)'
python scripts/check_environment.py
```

Check that Python is 3.11 and its path ends in this checkout's `.venv/bin/python`. The import should print a version without `ModuleNotFoundError`. The final command lists available tools; it does not prove protected runtime, browser trust, or model readiness. Each new Terminal needs the `cd`, `source`, and two `export` commands again; see [Subsequent launches](#subsequent-launches-and-shutdown).

**Lockfile:** install from `requirements.lock`, which contains pinned, hash-checked packages including `cryptography`. `requirements.in` describes input dependencies; this repository has no `requirements.txt`. Do not run pip against a guessed filename or a different Python environment.

If you prefer the manual dependency steps, first confirm that an existing `.venv` is the intended, working Python 3.11 environment. **Only if `.venv` does not exist**, create it with `python3.11 -m venv .venv`; do not overwrite an unknown environment. Then run:

```sh
source .venv/bin/activate
export PYTHONPATH="$PWD/src:$PWD"
export PYTHONDONTWRITEBYTECODE=1
python -m pip install --require-hashes -r requirements.lock
npm ci --ignore-scripts
npm run build
```

A successful build creates `dist/index.html`. If Python cannot import `cryptography`, check the printed `sys.executable`, reactivate this checkout's `.venv`, rerun the locked pip command, and report the exact error if it persists. Do not run `verify_runtime.py` yet on a genuinely new Mac: it expects the protected workspace, audit log and active certificate to exist. Continue in order with the local model and existing-state checks below.

### 4. Install the local assistant

Download and open [Ollama for macOS](https://ollama.com/download/mac). With the Ollama app or service running, return to Terminal and run:

```sh
export PATH="/Applications/Ollama.app/Contents/Resources:$PATH"
ollama pull qwen3:4b
ollama list
```

Wait for the download to complete. `ollama list` should include `qwen3:4b`. If the CLI reports that the service is unavailable, open Ollama and try again. If it is still stopped, start it in a **separate** Terminal with:

```sh
export PATH="/Applications/Ollama.app/Contents/Resources:$PATH"
OLLAMA_HOST=127.0.0.1:11434 ollama serve
```

Keep that Terminal open. If a service is already listening, use it rather than starting another. No cloud model key is needed. If the model is unavailable, structured planning remains available, while assistant requests need a working local model.

### 5. Check for an existing or interrupted setup

A new clone does not reset resources already on the Mac. From the activated repository Terminal, inspect the project locations and run runtime verification:

```sh
ls -ld "$HOME/Library/Application Support/BigRedRoutes" /Volumes/BigRedRoutes "/Library/Application Support/BigRedRoutes" 2>/dev/null
python scripts/verify_runtime.py
```

The `ls` command may return a nonzero status if paths do not exist; that alone does not prove the Mac has never been set up. If verification ends with **`Storage and certificate checks passed`**, reuse that setup: skip steps 6 and 7 and continue to step 8. This check does not establish browser trust, model readiness, or a selected release.

If verification fails, inspect the following locations without displaying private keys or passwords:

```sh
ls -la "$HOME/Library/Application Support/BigRedRoutes"
ls -ld /Volumes/BigRedRoutes
ls -ld "/Library/Application Support/BigRedRoutes" "/Library/Application Support/BigRedRoutes/Audit" "/Library/Application Support/BigRedRoutes/Audit/security.jsonl"
ls -la /Volumes/BigRedRoutes/private/tls
```

Missing paths can produce errors. Look for `workspace.sparseimage`, `volume.id`, the mounted volume, the audit file, and certificate slot directories; also check for a `BigRedRoutes.workspace` item in Keychain Access. If this is a known existing installation whose workspace is simply unmounted, try:

```sh
python -c 'from backend.runtime.keychain import unlock; unlock()'
python scripts/verify_runtime.py
```

Allow the Keychain prompt if appropriate. If the remount or verification fails, or if there is existing or partial workspace, audit, Keychain, or certificate state whose status is uncertain, **stop and have the operator inspect it**. Do not delete or recreate the image, ledger, Keychain item, audit file, or certificate slots. Only use steps 6 and 7 when you have established that this is a genuinely new installation and no prior state needs preserving.

### 6. Create the protected audit log — administrator required

The administrator should inspect `/Library/Application Support` and each BigRedRoutes target before proceeding. Stop if either project directory or the audit file already exists, or if ownership is unexpected; do not overwrite or repurpose an existing path. From the ordinary user's activated Terminal, print the account-specific commands:

```sh
python scripts/setup_macos.py audit-instructions
```

The script prints six commands using the current account name. If the audit file exists, it refuses to print them. After reviewing each target, an administrator can run the printed commands one at a time in the ordinary user's Terminal. The equivalent commands for this account are:

```sh
sudo mkdir -m 755 "/Library/Application Support/BigRedRoutes"
sudo mkdir -m 755 "/Library/Application Support/BigRedRoutes/Audit"
sudo touch "/Library/Application Support/BigRedRoutes/Audit/security.jsonl"
sudo chmod 600 "/Library/Application Support/BigRedRoutes/Audit/security.jsonl"
sudo chmod +a "user:$(id -un) allow append" "/Library/Application Support/BigRedRoutes/Audit/security.jsonl"
sudo chflags sappnd "/Library/Application Support/BigRedRoutes/Audit/security.jsonl"
```

Enter the administrator password only in the macOS prompt; do not share it. Run the ACL command in the ordinary user's Terminal so `id -un` names that user. These commands create the project log location, give the user append access, and set a system append-only flag; later changes to that protected flag require administrator handling. Do not run the application itself with `sudo`.

Now check the log and attempt an append as the ordinary user:

```sh
python scripts/check_audit.py --append-test
```

Expected: `Log checks passed`. If it fails, stop and have the administrator inspect permissions and flags. This check does not prove every denied operation or establish the retention procedure.

### 7. Create the workspace and trust the local certificate

Only on a genuinely new installation, run **each command separately**, stopping immediately on failure:

```sh
python scripts/setup_macos.py create --apply
python scripts/setup_macos.py issue --slot a --apply
```

The first command creates and mounts a 2 GB maximum AES-256 encrypted APFS sparse image, creates a Keychain item, and initializes storage. It may not print a success message. Allow Keychain access if prompted. The second creates a `localhost` certificate in slot `a` and prints its SHA-256 fingerprint and expiry. Record the fingerprint without sharing any private key. Compare it with the public certificate before trusting it:

```sh
openssl x509 -in /Volumes/BigRedRoutes/private/tls/a/cert.pem -noout -fingerprint -sha256
```

The OpenSSL fingerprint uses uppercase letters and colons; compare the same hexadecimal digits with the lowercase, unseparated fingerprint printed by the setup script. If they differ, stop. After reviewing the certificate and any macOS trust prompt, run separately:

```sh
python scripts/setup_macos.py trust --slot a --apply
python scripts/setup_macos.py activate --slot a --apply
python scripts/verify_runtime.py
```

Trust may succeed without a message. Activation prints the fingerprint and expiry again. Verification should finish with **`Storage and certificate checks passed`**. If any step reports `Setup incomplete`, stop: that generic message does not identify the cause. An interrupted create or existing certificate slot needs inspection, not a blind retry. Never bypass a browser certificate warning.

### 8. Build, select, and launch a release

With the app stopped and runtime verification passed, run these commands separately:

```sh
RELEASE="$HOME/Library/Application Support/BigRedRoutes/releases/candidate-$(date +%Y%m%d-%H%M%S)"
python scripts/build_release.py "$RELEASE"
python scripts/switch_release.py "$RELEASE"
python scripts/launch.py
```

The build stages a release with a verified manifest; the switch validates it and makes it active. Both may finish silently. If the release directory already exists or either command fails, stop; choose a new directory name rather than overwriting it, and do not switch a failed build. Building alone does not select a release.

The launcher must run in an interactive Terminal as the ordinary user. It checks the selected release, storage, audit log and certificate, and opens `https://localhost:8443` in your browser. A short-lived, one-use credential in the launch URL is exchanged automatically; the app should open signed in. **Keep that URL private.** If the browser shows a certificate warning, stop and investigate trust instead of bypassing it. Native trust on a separate Mac remains unverified.

## Subsequent launches and shutdown

In a new Terminal, use the same checkout path you chose when cloning:

```sh
cd "$HOME/INFO5940FinalProject"
source .venv/bin/activate
export PYTHONPATH="$PWD/src:$PWD"
export PYTHONDONTWRITEBYTECODE=1
python scripts/launch.py
```

The launcher can request Keychain access to remount the existing workspace after a reboot. It normally leaves the encrypted workspace mounted after shutdown, so the signed-in macOS account can access it until it is unmounted. You do not need to rebuild or switch releases for a normal restart. To stop, sign out in the app and press **Control-C** in the launcher Terminal. A consumed or expired launch credential requires a launcher restart.

## Troubleshooting and recovery

- **Missing tools or wrong version:** Repeat the checks in step 1 after installing Python 3.11, Node 22, Git, or the Command Line Tools. For dependency or model download errors, check network access and available space, then rerun the failed installation command from the activated checkout.
- **Ollama unavailable:** Run `ollama list` after setting the PATH in step 4. Open the Ollama app or start the local service as shown there. If the port is already in use, do not start a second service. Structured planning can still be used without the model.
- **Storage or Keychain error:** Follow step 5 to inspect existing state. If a known workspace is unmounted, use the remount command there and rerun verification. Preserve partial installations and seek operator help rather than deleting or recreating data.
- **Audit log check fails:** Stop and have the administrator inspect ownership, append ACL, system append flag and parent permissions. Do not reset or replace an existing audit log.
- **Certificate warning or expired certificate:** Do not continue through the warning. Stop the app and have the operator inspect the active certificate, fingerprint, expiry and local trust. Do not overwrite an existing slot; renewal requires a reviewed unused slot and trust procedure.
- **Launch fails or login expires:** Confirm the checkout environment is activated and run `python scripts/verify_runtime.py`. Check that a release is selected and port 8443 is free; `lsof -nP -iTCP:8443 -sTCP:LISTEN` shows listeners. Do not stop an unfamiliar process. Restart the launcher for a new one-use credential. If no valid release is selected, follow step 8 with the app stopped.
- **No journey or transit results:** Optional feed and provider coverage vary. Use the available provider links, enter manual travel times, and independently confirm schedules.
- **Recovery:** A protected restore drill has not been verified. Preserve the existing workspace and ledger for operator inspection. Do not run `restore.py --replace-live` on real data: it can replace live contents and needs separate authorization and disposable resources for testing.


## Using BigRedRoutes

1. Choose General or Cornell mode, a destination and dates, and enter travelers, daily budget, interests, pace, and available hours.
2. Use **Choose places** to explore or search; select places you want to include. Bookmarks last for the current session.
3. Use **Plan route** to generate an itinerary, then inspect travel estimates, breaks, sources, and gaps alongside the map.
4. In **Review and save**, inspect the plan and save it. Reopen saved trips through the profile menu. Eligible single-day plans support stop reordering, removal, and additions through validated revision flows.

For example, create a one-day General trip to Washington, D.C., choose Architecture, Balanced pace, one adult, a $75 daily budget and a $25 food allowance, and keep the 45-minute break. After saving, ask the assistant: “Add the National Museum of Natural History to my day.” Review the source and proposed schedule changes, then confirm only if the result fits. If a request fails or cannot fit, use direct place selection or adjust the constraints. See [demo scenarios](docs/demo-scenarios.md) for more examples.

## Architecture

The React/TypeScript frontend provides the map, place discovery, itinerary review, and assistant controls. A local Python/FastAPI backend coordinates planning, validates model suggestions, manages optional source and routing adapters, and stores confirmed plans in the encrypted workspace. Ollama serves the model on loopback. External place, map, and optional journey providers are separate dependencies; their results are subject to availability and source quality. See the [application design](aidlc-docs/inception/application-design/application-design.md) and [technical environment](docs/technical-environment.md) for component boundaries and safeguards.

## Limitations and verification

- Hours, fees, transit, and online place data may be incomplete or stale. Map lines are approximate; transport and lodging are excluded from food and admission estimates. The app does not book tickets or guarantee connections.
- The original NFR-02 benchmark is **blocked and not passed**. Targeted-v2 failed, and an earlier targeted-v3 run failed revision. The corrected, separately amended targeted-v3 workload passed 20/20 generation and 20/20 revision; it does not establish the original requirement.
- The team reports a successful separate-Mac launch; fully documented fresh provisioning, native browser trust, a qualified live feed, a protected restore drill, and broader accessibility/device checks remain unverified. Model results and schedule feasibility can vary; interpretation of “fun” remains unverified.

The [Build and Test record](aidlc-docs/construction/build-and-test/build-and-test-summary.md) contains the full results, failures, skips, environment, and evidence; the [coverage map](aidlc-docs/construction/u01/code/coverage-map.md) maps stories and requirements to evidence and gaps.

## Project documentation

- [Requirements](aidlc-docs/inception/requirements/requirements.md), [user stories](aidlc-docs/inception/user-stories/stories.md), and [personas](aidlc-docs/inception/user-stories/personas.md)
- [Application design](aidlc-docs/inception/application-design/application-design.md), [unit of work](aidlc-docs/inception/application-design/unit-of-work.md), [dependencies](aidlc-docs/inception/application-design/unit-of-work-dependency.md), and [story map](aidlc-docs/inception/application-design/unit-of-work-story-map.md)
- [AI-DLC state](aidlc-docs/aidlc-state.md), [execution plan](aidlc-docs/inception/plans/execution-plan.md), and [audit](aidlc-docs/audit.md)
- [Operator guide](docs/operator-guide.md), [data sources](docs/data-sources.md), [vision](docs/vision.md), and [technical environment](docs/technical-environment.md)
- [Build and Test evidence](aidlc-docs/construction/build-and-test/build-and-test-summary.md), [coverage map](aidlc-docs/construction/u01/code/coverage-map.md), [final submission evidence](docs/final-submission-evidence.md), and [historical rubric checklist](docs/rubric-checklist.md)
- [Illustrative examples](examples/README.md), [AI-DLC runbook](docs/ai-dlc-runbook.md), and [v1.0.1 installer](scripts/install-aidlc-v1.0.1.sh)
