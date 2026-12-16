# U01 second-Mac installation correction — implementation plan

**Status:** README and helper implementation and Build and Test record approved; publication authorized; second-Mac retest pending. This is a scoped AI-DLC v1.0.1 Construction continuation; no README, installer, application, security control, test, commit, push or Operations change is approved by preparing this plan.

## Reported observation and evidence boundary

The user reports that manual installation on a second Mac was difficult to follow around virtual-environment activation, dependencies and `PYTHONPATH`; the observed error was `ModuleNotFoundError: No module named 'cryptography'`, and the team was unsure whether to use `requirements.txt` or `requirements.lock`. The repository has `requirements.in` and hash-pinned `requirements.lock`, but no `requirements.txt`; `cryptography` is in the input and locked as `cryptography==51.0.1` in the current checkout. This identifies a plausible dependency/environment issue, not its proven cause. The actual second-Mac commit, OS/chip, Python/Node/npm versions, command history, environment state, applied remedies and later retry outcome have not been supplied. Do not invent those details or claim an installation passed.

## Goal and affected files

- Reorganize `README.md` around an early, beginner-friendly, sequential **Quick Start** for a fresh Mac, while retaining the complete protected setup/recovery flow, user overview, team and NetIDs, rubric evidence, AI-DLC links, limitations and verification evidence.
- Evaluate and, if this plan is approved, implement exactly one small helper, `scripts/install_dependencies.sh`, for project dependencies and frontend build only. This is a new executable script under the existing application repository structure and therefore needs a code-generation plan and later generated-code review. It must not replace, invoke or bypass macOS protected provisioning, audit setup, Keychain, certificate trust, runtime security checks, release selection or launcher.
- Append the actual user report, approvals, observed tests, failures and later second-Mac results to `aidlc-docs/audit.md`; append current status to `aidlc-docs/aidlc-state.md`. Update the existing `aidlc-docs/construction/build-and-test/acceptance-scenario-matrix.md` and related fresh-Mac evidence only where the exact affected criteria and genuinely observed evidence support it. A report that instructions were unclear or a dependency import failed is not evidence that native TLS, protected storage, a complete scenario, or a successful second-device install passed.

## Proposed Quick Start and commands

Explain that Terminal commands must be run one at a time from the actual checkout and that the user's shell must activate the same `.venv` before running Python scripts. Require macOS, Git, Python 3.11 with pip/venv, Node 22/npm, disk space and network; explain separate administrator participation for security setup. Give installation sources and checks already in the current README. Clone only into a new directory, preserving an existing checkout:

```sh
cd "$HOME"
git clone https://github.com/kelsyue/INFO5940FinalProject.git
cd "$HOME/INFO5940FinalProject"
python3.11 --version
node --version
npm --version
```

Expected: Python 3.11.x, Node v22.x and npm version. If the directory already exists, use the actual checkout path and do not clone over it. The helper would be called from the repository root:

```sh
bash scripts/install_dependencies.sh
```

The helper's subprocess cannot change the invoking shell's environment. Therefore the README must separately and prominently instruct:

```sh
source .venv/bin/activate
export PYTHONPATH="$PWD/src:$PWD"
export PYTHONDONTWRITEBYTECODE=1
python --version
python -c 'import sys, cryptography; print("Python:", sys.executable); print("cryptography:", cryptography.__version__)'
python scripts/check_environment.py
```

Expected: the interpreter path ends in the checkout's `.venv/bin/python`; Python is 3.11, `cryptography` imports and the environment report lists tools. In each new Terminal, repeat `cd` to the checkout, activation and exports. `python scripts/check_environment.py` reports tool availability but is not a dependency, storage, certificate or runtime acceptance check.

The documented **manual equivalent** remains available for diagnosis and avoids ambiguity about the lockfile:

```sh
python3.11 -m venv .venv
source .venv/bin/activate
export PYTHONPATH="$PWD/src:$PWD"
export PYTHONDONTWRITEBYTECODE=1
python -m pip install --require-hashes -r requirements.lock
npm ci --ignore-scripts
npm run build
```

Explain that `requirements.lock` is the exact hash-checked install source; `requirements.in` expresses input dependencies, and this repository has no `requirements.txt`. `npm ci` replaces the checkout's `node_modules`; explain this before invoking the helper or manual equivalent and avoid running it if the user needs to preserve local changes there. Reuse only a pre-existing `.venv` that is a normal directory owned by the user, is not a symlink, contains a working Python 3.11 interpreter and belongs to this checkout; otherwise stop with instructions to inspect, not delete, it. Do not run `python3.11 -m venv .venv` over an unknown existing environment. All commands that can fail must stop the documented sequence before the next step.

After dependencies and build, put the first-time Mac security checks and exact commands in the README itself: check FileVault and current workspace/audit/certificate/Keychain state, then reuse an existing verified setup or, only when genuinely new and reviewed by the operator, print and individually review the administrator-assisted append-only audit commands, verify append, create the encrypted workspace, issue and compare certificate fingerprint, trust and activate it, and run `python scripts/verify_runtime.py`. Preserve the existing stop-on-failure and interrupted-setup recovery instructions, no-sudo-for-Python rule, 90-day log retention, Keychain privacy, and no bypass of browser TLS warnings. `verify_runtime.py` is expected to fail before first provisioning and does not check an active release, browser trust or local model readiness. Explain this before the command, not as a false fresh-install failure.

Then present the actual existing release and launch sequence, only after runtime verification passes:

```sh
RELEASE="$HOME/Library/Application Support/BigRedRoutes/releases/candidate-$(date +%Y%m%d-%H%M%S)"
python scripts/build_release.py "$RELEASE"
python scripts/switch_release.py "$RELEASE"
python scripts/launch.py
```

Require an unused release directory and stopped app; explain the build must already have produced `dist/index.html`, stage/switch can be silent, and launch runs interactively without sudo. The one-use browser sign-in URL is private. Include Ollama setup and a separate existing-installation/restart path with the same activation and `PYTHONPATH` commands. Do not claim actual authenticated startup until observed on that device.

## Proposed helper design

1. Start with `#!/usr/bin/env bash`, strict error handling, determine repository root from the script's own location, change to that root within the subprocess, reject root execution and symlinked/unsafe pre-existing `.venv` state.
2. Require and clearly check Python 3.11, Node 22, npm, `requirements.lock` and `package-lock.json`; fail clearly when a prerequisite is absent or incompatible. Do not silently install system tools or modify shell startup files.
3. For an absent `.venv`, create it with `python3.11 -m venv .venv`; for an existing environment verify its owner, type and interpreter version before reuse. Do not remove, replace or repair unknown state automatically. Run `.venv/bin/python -m pip install --require-hashes -r requirements.lock`, `npm ci --ignore-scripts`, and `npm run build`, stopping on failure. Explain that package registry access is needed and `npm ci` replaces existing `node_modules`. Do not auto-upgrade pip or ignore hash failures.
4. Verify the venv's interpreter and `cryptography` import, verify `dist/index.html` exists, and report what succeeded and how to activate/export in the **parent** shell. The helper does not claim macOS runtime/security readiness or open the browser. It performs no `sudo`, no workspace or Keychain mutation, no trust operations, no release switching and no data deletion beyond npm's documented replacement of `node_modules`.
5. Reconcile the Quick Start with `scripts/setup_macos.py`, `check_audit.py`, `verify_runtime.py`, `build_release.py`, `switch_release.py`, `launch.py`, and runtime provision/security/workspace/TLS/launcher modules. If a safe helper cannot satisfy these constraints, stop and propose a narrower documentation-only alternative rather than weakening controls.

## Implementation and verification gates

- [x] Record the exact user-reported second-device findings; inspect lockfiles, README and actual setup/launcher/security code. No root cause or subsequent success inferred.
- [x] Prepare this reviewable plan and proposed command sequence, and identify enabled extension obligations.
- [x] Obtain explicit approval of this implementation plan before editing README or creating the helper. If requirements or scope must change, record and obtain approval for the amendment first.
- [x] Implement the approved README and helper, retaining all existing security controls and historical evidence. Update plan checkboxes in the same interaction as each completed step.
- [x] Present generated helper and README for separate implementation/code review and approval; record the actual decision. Do not assume this approval authorizes a new real-Mac provisioning or test run.
- [x] Record explicit authorization for command verification in the implementation request; second-device verification remains reserved for the user’s retest and separate approval. The team can run the direct retest sequence separately; record actual commands, OS/chip, commit, results, failures and corrective actions with sensitive information excluded.
- [ ] After verification authorization, check shell syntax in Bash/Zsh, script behavior from inside/outside the repository and spaces-in-path, absent/wrong Python/Node, existing or unsafe `.venv`, pip hash/network failures, npm/build failure, nonzero exit propagation, and that helper never calls security setup, sudo, release switching or the launcher. Use disposable isolated directories and controlled dependencies; distinguish mocked command-failure checks from a real clean dependency install. Compare documented commands to actual scripts; check links, CommonMark rendering, `git diff --check`, and audit-prefix integrity. Do not modify live protected resources to test the helper.
- [ ] Test a fresh dependency install and build on an authorized clean environment where feasible; report exact OS, Python, Node, npm, commit, exit codes and output. An original-Mac test is not a second-Mac result. An actual second-Mac protected setup, native browser trust, authenticated launch, Keychain and administrator actions require the owner/operator and their applicable permissions; stop on conflicting existing state.
- [ ] Update matrix and Build and Test records only from actual observations. Present new Build and Test results and documented failures for separate review, then request any applicable formal acceptance decision. Preserve the earlier accepted implementation, failed US-01.1, incomplete scenarios and blocked original NFR-02; no new pass follows from approval alone.
- [x] Obtain separate authorization before publishing this correction; do not start Operations.

## Extension applicability

Security: helper preserves hash-checked dependencies, non-root runtime, encrypted workspace, append-only audit, Keychain and localhost TLS; it must not disclose tokens or alter trust. Resiliency: inspect/reuse existing resources safely, stop on failure and preserve interrupted installations; do not overwrite data or logs. PBT: not applicable to a simple shell wrapper with no new algorithm or serialization; meaningful success/failure-path and isolation checks remain required. Existing project-level property obligations remain intact. Single-laptop scope makes production cloud topology rules N/A; no enabled rule is waived.
