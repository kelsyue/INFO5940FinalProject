# README installation-guide revision plan

**Status:** Plan and completed README approved; documentation publication authorized. This is a documentation-only continuation of the existing AI-DLC v1.0.1 workflow. No README implementation, commit, push, product-code change, or Operations work is authorized before the plan is approved.

## Goal and scope

Make the README itself a beginner-friendly, sequential guide from cloning the public repository to an authenticated local session on a single macOS account. Retain the project overview, team and NetIDs, Codex and AI-DLC identification, usage, architecture, links to lifecycle artifacts and test evidence, and concise known limitations. Preserve prior audit entries, approvals, failed and blocked benchmark results, and unverified checks. The README may link supporting material, but its normal installation path and common recovery directions must stand alone.

## Proposed README structure

1. Product overview and team.
2. Prerequisites and what first-time setup changes.
3. Numbered installation and first launch, in the order below, with individually runnable commands, expected results, and explicit stop points.
4. Subsequent launches and shutdown.
5. Troubleshooting and interrupted-setup recovery.
6. Usage example and architecture.
7. Limitations, test evidence, and AI-DLC/project links.

## Proposed exact installation sequence

Commands are a concrete draft for the README, subject to the verification below. Use macOS Terminal as the intended ordinary user; do not run Python or the application as root. Stop at any failing command. State clearly that a separate fresh-Mac installation and native browser trust remain unverified.

### 1. Prerequisites and clone

Require network access, sufficient disk space for a 2 GB sparse-image maximum plus packages, build and model, Git, Python 3.11 with `venv`/pip, Node 22/npm, FileVault, a browser, and administrator access for the protected log. Explain how to install missing prerequisites from their official sources, including Git via macOS Command Line Tools if needed, with exact check commands and no unverified claim that every Mac has Homebrew. Ollama installation uses its official macOS download and application, not an assumed package manager. Verify versions and encryption:

```sh
sw_vers
xcode-select -p
git --version
python3.11 --version
node --version
npm --version
fdesetup status
df -h "$HOME"
```

Expected: Python 3.11.x, Node v22.x, installed Git/npm, and `FileVault is On.`; `xcode-select -p` can fail even when Git is independently installed, so it is diagnostic rather than a prerequisite by itself. If tools or encryption are missing, stop and install/enable them; do not state a universal free-space threshold unsupported by the scripts. Clone and navigate:

```sh
cd "$HOME"
git clone https://github.com/kelsyue/INFO5940FinalProject.git
cd "$HOME/INFO5940FinalProject"
git rev-parse --short HEAD
```

Expected: a new `INFO5940FinalProject` directory and a commit hash. If it already exists, stop and choose an unused directory or intentionally use the existing checkout; do not delete it or overwrite local work.

### 2. Python and frontend dependencies

```sh
python3.11 -m venv .venv
source .venv/bin/activate
export PYTHONPATH="$PWD/src:$PWD"
export PYTHONDONTWRITEBYTECODE=1
python -m pip install --require-hashes -r requirements.lock
npm ci --ignore-scripts
python scripts/check_environment.py
npm run build
```

Expected: successful package installation, reported tool paths and Node version, and a completed Vite build including `dist/index.html`. The environment report is informational, not proof of runtime readiness. Explain that activation and both exports must be repeated in a new Terminal; installation/build need network and may take time. Stop and fix missing versions, package/network errors, or failed build before proceeding.

### 3. Ollama and model

Direct users to download and open the official Ollama macOS application. Explain the bundled CLI path and how to start a local service if it is stopped. Do not start a second service if one is already listening. Then:

```sh
export PATH="/Applications/Ollama.app/Contents/Resources:$PATH"
ollama pull qwen3:4b
ollama list
```

Expected: download completes and the model list includes `qwen3:4b`. If the service is stopped, use a separate Terminal for `ollama serve` after checking the app/service; keep it on localhost. Describe unavailable-model fallback accurately: structured planning remains available, but model-assisted requests require a working local model. No API key is needed for that model.

### 4. Detect existing or interrupted protected setup

Explain that a clone does not create a fresh machine state. Check the workspace, volume marker, mount and audit paths without revealing secrets:

```sh
ls -ld "$HOME/Library/Application Support/BigRedRoutes" /Volumes/BigRedRoutes "/Library/Application Support/BigRedRoutes" 2>/dev/null
python scripts/verify_runtime.py
```

`ls` can return nonzero when none exist; this is informative, not confirmation of a clean setup. `Storage and certificate checks passed` means reuse the existing setup and skip provisioning and certificate creation; it does not establish a selected release, model readiness, or browser trust. If verification fails, inspect image, `volume.id`, mount, audit location, Keychain and certificate slots; never treat failure as proof that nothing exists. For a known unmounted existing workspace, try the supported remount and verification, accepting any Keychain prompt:

```sh
python -c 'from backend.runtime.keychain import unlock; unlock()'
python scripts/verify_runtime.py
```

If an image, ID, audit file, mount or certificate state already exists and verification/remount fails, stop and preserve it for operator review; do not rerun creation, delete state, reset Keychain or overwrite certificates. Only follow the new-install branch when prior state has been ruled out.

### 5. Administrator-assisted protected audit setup

Explain that the administrator must inspect `/Library/Application Support` and each target before running commands; existing paths or unexpected ownership require stopping rather than overwriting. The following script prints account-specific commands for the administrator, including `sudo`, using the current user's actual name:

```sh
python scripts/setup_macos.py audit-instructions
```

The README will show these six command forms, equivalent to the account-specific generated output, and explain that the administrator reviews and runs each generated line separately, entering their own password when macOS prompts:

```sh
sudo mkdir -m 755 "/Library/Application Support/BigRedRoutes"
sudo mkdir -m 755 "/Library/Application Support/BigRedRoutes/Audit"
sudo touch "/Library/Application Support/BigRedRoutes/Audit/security.jsonl"
sudo chmod 600 "/Library/Application Support/BigRedRoutes/Audit/security.jsonl"
sudo chmod +a "user:$(id -un) allow append" "/Library/Application Support/BigRedRoutes/Audit/security.jsonl"
sudo chflags sappnd "/Library/Application Support/BigRedRoutes/Audit/security.jsonl"
```

Run the ACL command in the ordinary user's Terminal so `id -un` identifies that user. Stop if the parent project directories or file already exist rather than blindly proceeding. No password, launch URL, key or private data should be copied into a report. The script refuses to print the commands if the audit file already exists. Do not promise one generic fixed ACL command works for all accounts. Never run `setup_macos.py` or the app using sudo. The printed operations create the two project directories and audit file, set owner-only mode, grant the current user append-only ACL access and set the system append flag. Describe the system append flag and its administrator implications; preserve the existing 90-day event-retention requirement and distinguish an append check from a complete permissions/retention review.

```sh
python scripts/check_audit.py --append-test
```

Expected: `Log checks passed`; a failure means stop and investigate permissions as administrator. It checks the current log and attempts an append; it does not independently prove all denied operations.

### 6. Create protected workspace and configure certificate

Run the following **one command at a time**, only for a genuinely new setup after the preceding checks:

```sh
python scripts/setup_macos.py create --apply
python scripts/setup_macos.py issue --slot a --apply
python scripts/setup_macos.py trust --slot a --apply
python scripts/setup_macos.py activate --slot a --apply
python scripts/verify_runtime.py
```

Explain that creation provisions a 2 GB maximum APFS encrypted sparse image, mounts it, creates a Keychain item and initializes protected storage. Keychain and certificate-trust prompts may require user or administrator interaction. `create` and `trust` may succeed without a friendly confirmation; stop on any nonzero exit. `issue` and `activate` print the localhost certificate fingerprint and expiry; compare the fingerprint before authorizing trust, do not reveal the private key, and do not bypass TLS warnings. The final command should print `Storage and certificate checks passed`. The generic `Setup incomplete` error is not a diagnosis. An interrupted `create`, existing slot, or existing workspace requires inspection, not another blind attempt. Do not instruct users to use `resume --apply` automatically: it has its own data-existence preconditions.

### 7. Stage, select and launch

Build with the application stopped and use a unique directory. The timestamp includes seconds; if that directory already exists, stop and use a different name rather than overwriting it.

```sh
RELEASE="$HOME/Library/Application Support/BigRedRoutes/releases/candidate-$(date +%Y%m%d-%H%M%S)"
python scripts/build_release.py "$RELEASE"
python scripts/switch_release.py "$RELEASE"
python scripts/launch.py
```

`build_release.py` stages a manifest-verified release and refuses an existing target; `switch_release.py` validates it and selects it. They may produce no success text. Stop on failure and do not switch if the build fails. The launcher requires an ordinary interactive Terminal, checks the active release, protected workspace, audit, TLS and port 8443, and opens the browser with a short-lived one-use launch credential. It exchanges the credential automatically; confirm that the app opens signed in without a certificate warning. Do not copy or share the URL. If the token expires or is consumed, restart the launcher. This flow cannot guarantee native browser trust without a physical browser check.

### 8. Later launches and shutdown

For an existing checkout in a new Terminal:

```sh
cd "$HOME/INFO5940FinalProject"
source .venv/bin/activate
export PYTHONPATH="$PWD/src:$PWD"
export PYTHONDONTWRITEBYTECODE=1
python scripts/launch.py
```

Explain that the launcher may request Keychain access to remount after a reboot, and that the workspace normally stays mounted after shutdown. Sign out and press Control-C in the launcher Terminal. Do not rebuild or switch for ordinary restarts; rebuilding does not by itself select a release.

### 9. Troubleshooting and recovery

Provide inline symptom/action entries for missing tools or wrong versions; network/package/model failures; an unavailable Ollama service; existing or interrupted protected storage; failed log checks; certificate trust/expiry; occupied port 8443; stale/consumed login; no active or invalid release; and missing optional feed/provider results. Include safe diagnostic commands where useful and the remount procedure above. Never suggest bypassing certificate warnings, deleting or recreating an existing image/ledger/Keychain item, running the app as root, or using `restore.py --replace-live` on real data. Explain that the protected restore drill and fresh-device setup are unverified; recovery requiring destructive replacement requires separate operator authorization and disposable resources.

## Script findings and points to verify

- `setup_macos.py` rejects root and prints a generic error on exceptions. `audit-instructions` refuses an existing audit file; its generated ACL is specific to the invoking account. `create` refuses an existing mount, volume ID or image; it creates the Keychain item and directories. `issue` refuses an existing slot. `trust` invokes macOS `security`; `activate` validates the certificate before selecting it.
- `check_audit.py --append-test` checks and appends; `verify_runtime.py` checks storage, log prerequisites, active TLS and repository integrity, but not browser trust, model readiness or an active release.
- The launcher requires a TTY and non-root user, verifies the active release and protected prerequisites, tries Keychain unlock when unmounted, and serves `https://localhost:8443` with automatic one-use browser bootstrap.
- Release staging requires `dist/index.html`, creates a new directory and verifies its manifest; switching verifies the release. Verify every proposed expected output against the actual scripts; lack of output is not a guarantee of success unless exit status is zero.
- Existing full test records, blocked original NFR-02 workload, failed amended runs, successful corrected amended run, and unverified acceptance checks must remain accurate and linked.

## Affected files and execution checklist

- [x] Inspect relevant scripts, operator instructions, existing AI-DLC state and enabled extensions; prepare this reviewable plan.
- [x] Obtain explicit user approval of this plan before changing README content.
- [x] Revise `README.md` per the approved sequence, retaining team, rubric evidence, architecture and limitations.
- [x] Append approval, documentation changes and actual verification observations to `aidlc-docs/audit.md`; update `aidlc-docs/aidlc-state.md` only as needed to reflect the documentation review without rewriting historical entries.
- [x] Validate every README local link and anchor, external install links, shell-block parsing (`bash -n` and, where available, `zsh -n`), exact commands against implementations and operator guidance, correct branching, and Markdown rendering. Check `git diff --check` and inspect the final diff and audit-prefix preservation.
- [x] Use read-only or isolated checks for commands where safe. Do not run provisioning, certificate trust, privileged audit changes, release switching or destructive recovery on the existing Mac merely to test documentation. A separate unconfigured Mac and operator would be needed for a full end-to-end acceptance run; record it as unverified until actually performed. Do not rerun product tests solely for documentation.
- [x] Present the finished README and actual verification results for separate user review/approval. Do not commit or push without subsequent authorization for this revision.

## Applicable gates and extension review

This is a scoped documentation change in the existing Construction continuation, not a restart of Inception or Operations. The user explicitly requires plan approval before editing; this plan is the first gate. After implementation, present the README and verification for separate approval under the established documentation review practice. Security applies to safe audit, Keychain, credential and TLS instructions; resiliency applies to existing-state detection and non-destructive recovery guidance. Property-based testing is not applicable because no implementation or generated behavior changes. Preserve all other existing extension obligations and earlier approval records. The prior Build and Test approval remains an approval of its recorded results, not a fresh-Mac acceptance claim.
