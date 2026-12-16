# Submission verification handoff

This is a checklist for the team, not evidence that any item passed. Record the date, operator, machine/OS, tested commit plus dirty-tree state, commands, observations and failures in the Build and Test summary and audit. Use synthetic data; do not record passwords, API keys, launch URLs, plans belonging to real people or private feed contents. The tests were run on a working tree based on `f0e03ae`; use the final reviewed submission commit on a second laptop and verify its contents against the Build and Test record.

## Fresh Mac, browser trust and user journey

1. On an unconfigured teammate's Mac, clone the final authorized repository revision. From its root record `git rev-parse HEAD`, `git status --short`, `sw_vers`, `python3.11 --version`, `node --version` and `npm --version`. If prerequisites are missing, follow [operator setup](operator-guide.md#prepare-the-checkout); its documented baseline is Python 3.11 and Node 22. Do not represent this as tested until actually done.
2. Follow the existing-state checks and first-setup instructions in [operator-guide.md](operator-guide.md#existing-or-interrupted-setup). Initial provisioning, Keychain changes and certificate trust require the machine owner's authorization; stop on conflicts and preserve prior state. Do not bypass browser security warnings. Capture the visible browser trust result without the one-time launch URL.
3. Run the build, frontend tests and Python suite exactly as listed in the guide; record counts, skips, warnings and exit statuses. Run the separate opt-in live-model readiness test if Ollama and `qwen3:4b` are available. Do not present a model ping as the benchmark.
4. Start the app via the guide and, using synthetic inputs, select destinations, enter valid settings, preview, review, confirm, save and reopen. Repeat with missing required fields, invalid dates and an infeasible edit; verify the error, retained inputs, and absence of duplicate saves. Record actual behavior. Check the vector map, marker/card interaction, worker loading, attribution and fallback in the browser; distinguish what was actually observed from the user's previous general UI/UX approval.
5. Repeat essential actions keyboard-only; inspect focus and control names, use VoiceOver, 200% zoom and a narrow viewport. Record OS, browser/version, screen dimensions and every failure. This scoped check is not comprehensive accessibility certification.

## Qualified feed

Only use a feed whose source, permission, digest, date and stop mappings have been qualified by the project owner. On the isolated copy, set `BRR_TEST_INDEX` to its absolute `feed.sqlite` path and run `python -m pytest -q -rs tests/integration/test_feed_live.py`. Record the permitted dataset identity and result without including private contents. If no qualified feed is available, retain the skip; pytest fixture databases do not qualify.

## Recovery and security controls

Run `python -m pytest -q tests/backend/storage tests/backend/lifecycle tests/integration/test_faults.py` for isolated automated checks; this does not prove a live protected restore. A separately authorized operator should follow [Measurements and recovery](operator-guide.md#measurements-and-recovery) on a disposable encrypted test workspace, saving two synthetic plans, deleting one, restoring and verifying the survivor, then testing reset and restore. Verify actual Keychain, encrypted volume and protected audit permissions with the guide. `python scripts/restore.py --replace-live` replaces live contents: use it only after explicit operator authorization on disposable resources, never on real user data. Record success, failures and recovery limitations.

## Presentation, demo, and peer evaluations

The team should time the final recording: a 5–7 minute presentation followed by a 5–7 minute demo, and verify all required speakers participate. Use [presentation script](../reports/presentation-script.md), [handoff](../reports/presentation-handoff.md), and [demo scenarios](demo-scenarios.md); update spoken claims to match actual benchmark failures and current evidence. Verify submission access and successful playback. Each teammate must complete their own Canvas peer evaluation; record completion without sharing private responses. No recording, delivery, speaker attendance or evaluation is inferred from a script.

## Publication handoff

The corrective plan, code and final Build and Test record have separate approvals. Before publishing later documentation changes, review `git status --short`, `git diff --check`, tracked and untracked content, ignored private data, and a full secret/license review. Compare the exact intended commit and release manifest with the tested state. The user authorized the submission commit and push on December 16. A public clone of the submission commit was verified as recorded in the audit; verify the final documentation-only changes as well. Preserve the existing failed benchmark reports and frozen inputs. Do not start Operations.
