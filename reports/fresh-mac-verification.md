# BigRedRoutes | Fresh Mac verification

**Detailed device evidence remains open for INFO 5940.** A teammate who has never installed BigRedRoutes on that Mac should start from the [public README](../README.md#installation-and-first-launch). Have a second person take notes. Record each point where the tester needs a hint or changes a command. The team should also have each member run the product on their own laptop.

## Clean clone on the original Mac

On December 16, 2026, Kelly reported cloning the repository into a new folder on the original Mac, installing dependencies and running the tests. The clone at `~/Desktop/brr-clean-test` was inspected for this record and points to commit `6ed224a485df94063b42924c274c544cebf3a28c`. Reported results were **46/46 frontend tests passed** and **119 Python tests passed**, with **2 skipped**, **1 warning** and **94.03% coverage**, using **Python 3.11.15**. These results are the user's report; the tests were not rerun for this entry. Protected setup, certificate trust, launch and browser use were **not tested in that clone**. A clean clone on the original Mac is not a fresh-laptop test.

Earlier, the user described a [setup attempt on a new Mac](../aidlc-docs/audit.md#fresh-mac-setup-diagnosis): the audit check passed, but the create and issue commands returned a generic setup-incomplete message. During subsequent diagnosis, existing workspace, certificate and release resources were found on the inspected host, and runtime checks passed outside the sandbox. The user later [reported a successful launch](../aidlc-docs/audit.md#launch-feedback). The original failure's cause and the relationship between that host and a genuinely fresh laptop remain unverified; the record does not establish a complete fresh-laptop setup and browser test.

## 1. Establish the starting point

Use an ordinary macOS login, FileVault, sufficient free disk space, administrator help for the audit destination, Git, Python 3.11 with pip, Node 22 with npm, Chrome and Ollama. Use a new checkout. Keep credentials, account data, Keychain entries, certificates, disk images and transit data from other machines off this Mac.

~~~bash
git clone https://github.com/kelsyue/INFO5940FinalProject.git
cd INFO5940FinalProject
git rev-parse HEAD
git merge-base --is-ancestor 8e538f8 HEAD && echo "Includes the corrections"
git status --short
sw_vers
uname -m
python3.11 --version
node --version
npm --version
~~~

Record the full hash. The tested release is candidate-b46cc78. To reproduce that exact snapshot in a new clean clone, use `git switch --detach b46cc7837bd31626e63b9567bd8085af80afc651`. If testing a newer main, record its commit and check any differences from that snapshot.

## 2. Install and test

Run from the repository root. Stop on unexpected errors and keep redacted logs. Repeat activation and both exports in each new shell.

~~~bash
python3.11 -m venv .venv
source .venv/bin/activate
export PYTHONPATH="$PWD/src:$PWD"
export PYTHONDONTWRITEBYTECODE=1
python -m pip install --require-hashes -r requirements.lock
npm ci --ignore-scripts
python scripts/check_environment.py
npm run build
npm test
python -m pytest -q -rs --cov=backend.domain --cov-fail-under=80
~~~

Reference results on the original Mac were 27 frontend passes and 103 Python passes, with two optional checks skipped, one deprecation warning and 93.59% domain coverage. Explain any difference. Leave the qualified feed test disabled without a separately authorized isolated index.

## 3. Check the model independently

Start Ollama on localhost. If the bundled CLI is missing from PATH, run `export PATH="/Applications/Ollama.app/Contents/Resources:$PATH"`. Use a separate terminal for `ollama serve` only if the service is stopped.

~~~bash
ollama --version
ollama pull qwen3:4b
ollama list
BRR_LIVE_MODEL=yes python -m pytest -q tests/integration/test_model_live.py::test_model
~~~

This checks a tool probe. Save the model ID and result. No cloud API key, scheduled journey account, transit graph or TCAT import is required for this museum test.

## 4. Provision the protected Mac once

First run `python scripts/verify_runtime.py` in a normal Terminal. If it prints `Storage and certificate checks passed`, skip provisioning below and proceed to the release step, or launch the already selected release. Record that this Mac already has setup state; a new clone alone is not a fresh-Mac test. If verification fails, follow [existing or interrupted setup](../docs/operator-guide.md#existing-or-interrupted-setup) before deciding to provision. Failure does not prove that no workspace exists.

For a genuinely new installation, follow [the operator guide](../docs/operator-guide.md#first-setup-after-operator-approval). Run `python scripts/setup_macos.py` and `python scripts/setup_macos.py audit-instructions`. Review the generated append-only audit setup with the administrator. Do not run Python as root. Stop if the paths or ownership are unexpected. Never overwrite existing storage.

After the administrator completes the logging setup, run each step separately. Inspect the certificate fingerprint and expiry before trusting it. Stop at a failed check or unexpected trust warning. If `create` or `issue` prints the generic setup error, use the guide’s [error explanation](../docs/operator-guide.md#generic-setup-error); do not repeat the entire sequence.

~~~bash
python scripts/check_audit.py --append-test
python scripts/setup_macos.py create --apply
python scripts/setup_macos.py issue --slot a --apply
python scripts/setup_macos.py trust --slot a --apply
python scripts/setup_macos.py activate --slot a --apply
python scripts/verify_runtime.py
~~~

## 5. Stage and launch

With the app stopped, use an unused directory and check that staging succeeded before switching. Keep the one-time launch fragment private. Confirm the browser reaches the signed-in screen over HTTPS without a warning.

~~~bash
RELEASE="$HOME/Library/Application Support/BigRedRoutes/releases/candidate-$(git rev-parse --short HEAD)"
python scripts/build_release.py "$RELEASE"
python scripts/switch_release.py "$RELEASE"
python scripts/launch.py
~~~

## 6. Prove the round trip

1. Verify the local model is ready. Create a synthetic General trip to Washington, DC for December 15, 2026, one day and one adult. Use Architecture only, Balanced, Interests first, 9 a.m. to 6 p.m., $75 budget, $25 food and a 45-minute break. Leave travel anchors and must-sees empty. The date is a historical test fixture. Record any new source or date warning.
2. Review the four original stops and times. Choose Review & save, confirm, and record the receipt. Ask the saved-day assistant “Add the National Museum of Natural History to my day.”
3. Record the actual tool status, returned place, checked date, hours and price. Check the preview contains all four originals plus the museum and respects the break and budget. A fallback, infeasible request, omission or manual addition must be logged separately.
4. Choose Review & save and Confirm. Check the save and backup message. Click New trip, select the saved D.C. entry again and compare the five names, times and cost against the preview. If desired, repeat after a graceful restart. Keep failures in the record.
5. Verify keyboard navigation, focus, VoiceOver announcements, 200% zoom and narrow layout separately. Sign out, stop the launcher with Control-C and note any shutdown issue. Preserve existing storage. Do restore and destructive checks only on disposable resources.

## 7. Record the result and close discrepancies

| Evidence | Teammate’s observation |
|---|---|
| Tester, date, fresh setup and macOS / chip | Pending |
| Git hash, Python, Node, npm, Chrome, Ollama and model ID | Pending |
| Build, suites, coverage, skips and probe | Pending |
| Logging, storage, certificate trust and release | Pending |
| Baseline, prompt, tool, result and preview | Pending |
| Confirmation, save, matching reopen and shutdown | Pending |
| README problems, first failure, redacted evidence and retest | Pending |
| Team review and decision | Pending |

Report friction through AI-DLC, reconcile affected instructions or design, and rerun the failed steps before claiming acceptance. A fresh directory on the original Mac cannot close this item.

**Separate performance check.** The unchanged preflight in `python scripts/benchmark.py` found 30 feasible cases out of 40. Ten D.C. cheaper-swap requests have no paid admission to replace and the food allowance is fixed. Zero timed operations ran. NFR-02 is unverified. Review workload feasibility with the team before a live run. Preserve the original fixture and rationale. Follow the [timing protocol](https://github.com/kelsyue/INFO5940FinalProject/blob/main/aidlc-docs/construction/build-and-test/performance-test-instructions.md) for separate generation and revision scores, the 19-of-20 threshold within 120 seconds per operation, the 150-second ceiling, and independent load checks.

## Subsequent user-confirmed second-Mac launch

On 2026-12-16T23:11:03Z the user confirmed testing the revised installation instructions on a separate Mac and successfully launching the application. The assistant did not observe the test, and the user did not specify the test date, tester, device/OS, tested revision, prior machine state, individual command outcomes or browser trust. The earlier reported failures remain historical; this confirmation does not establish their precise cause or a fully documented fresh-provisioning and native-trust check. See the [Build and Test update](../aidlc-docs/construction/build-and-test/build-and-test-summary.md#2026-12-16--user-confirmed-second-mac-installation-and-launch-review-pending), which the user subsequently approved as the presented record.
