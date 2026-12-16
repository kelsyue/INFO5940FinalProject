# Human and environment-dependent acceptance verification

These are instructions, not claims that checks passed. Record the date, operator, exact commit and dirty status, Mac/OS, browser and assistive technology, scenario IDs, sanitized input, expected and actual behavior, and failures. Do not record launch credentials, personal itineraries, passwords, API keys or restricted feed contents. Use synthetic plans. If a prerequisite, permission or source is unavailable, leave the corresponding matrix rows unverified. Report results for separate Build and Test review and formal team acceptance; do not treat a team review as proof of an unobserved check.

## 1. Separate fresh Mac, authenticated launch and browser trust

A teammate using an unconfigured Mac should use the current [README](../../../README.md) from clone through the first authenticated launch, including the existing-state decision, administrator audit setup, Keychain and local certificate trust. Record each prompt, failure and deviation; do not share the one-use launch URL. Once the checkout is available, capture:

```sh
git rev-parse HEAD
git status --short
sw_vers
python3.11 --version
node --version
npm --version
```

In the browser record whether a native certificate warning appears, whether the app opens authenticated, and whether a synthetic plan can be previewed, confirmed, saved and reopened unchanged. This can contribute to US-01, 02, 03, 04, 13–17, 19, 22 and 23 only for the specific behavior observed. A fresh clone on the original Mac is not a substitute for another device. Do not bypass a trust warning. Note that the current README setup itself is unverified on a fresh Mac.

## 2. Complete accessible user journey

On the recorded browser/device, without using a pointer: choose General and Cornell modes, enter trip inputs and activity windows, select places, inspect source and budget cards, preview a revision, cancel and confirm, and exercise deletion confirmation on a synthetic plan. Record tab order, visible focus, labels, errors, warnings and whether each action is reachable (US-24.1–24.2). Repeat at 200% zoom and narrow viewport, and use VoiceOver to read cards, map-adjacent list, status and confirmation controls; record browser, viewport, VoiceOver behavior, text/contrast issues, attribution and any unmapped-place explanation (US-24.3, US-26.1). Do not call an automated axe scan a complete screen-reader or keyboard acceptance test.

## 3. Qualified transit feed and actual provider results

The project owner must first identify a genuine, permitted archive and review redistribution terms, digest, service interval, campus/terminal mapping and applicability. Keep the archive and resulting index outside Git. In an isolated, authorized workspace, the operator may inspect and import the qualified archive using the project procedures in the [operator guide](../../../docs/operator-guide.md#optional-feed-and-release). Do not use synthetic fixtures as rider schedules. After qualifying an isolated `feed.sqlite` for the conditions of the existing test, set its full path locally without sharing its contents and run:

```sh
export BRR_TEST_INDEX="/absolute/path/to/qualified-isolated/feed.sqlite"
PYTHONPATH="$PWD/src:$PWD" PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -rs tests/integration/test_feed_live.py
```

Replace the example path with the actual private path. This test uses the specific December 2026 North/Commons fixture expectations; a different feed or date requires a separately designed applicable check, not an assumed pass. Record source identity, permission decision, digest, service validity, expected and actual results, and any skipped case. Verify uncovered dates, service exceptions, direction, every interchange, mapping, 24+ hour and DST cases, and official fallback as applicable (US-07–09).

For US-25–26 and US-06, using synthetic place queries and a permitted source, record actual provider availability, ambiguous matches, time-zone failure, duplicate identity, unknown fees/hours, route source/interval and unavailable fallback. For a configured, permitted local router, inspect an applicable trip's actual returned route, source, local times, stop gap and conflicting or uncovered cases. A route check for one adjacent-stop gap does not by itself revalidate the entire itinerary. Do not disclose keys, endpoints containing secrets, or private feed records.

## 4. Protected recovery, authorization and logging

An authorized operator must separately approve a **disposable encrypted test workspace and its replacement operations** before any destructive recovery exercise. Do not perform this on the real user's data. With the app stopped, follow the [operator recovery procedure](../../../docs/operator-guide.md#measurements-and-recovery): create two synthetic plans, verify the current snapshot and ledger, delete one, restore and confirm only the survivor returns; then test confirmed reset and restore without resurrection. Compare constraints and provenance, test missing keys/corrupt snapshot failure and confirm no bypass of encryption. Record exactly what was observed (US-19–22).

With administrator participation, independently verify the actual workspace encryption, Keychain protection, local certificate trust, append-only audit path, permitted append and denied read/overwrite/truncate/replacement/removal on a disposable equivalent. Inspect only safe event fields and a documented minimum 90-day retention arrangement; do not disclose event contents. A single append test does not establish denial of other operations or prove 90 days have elapsed. Stop if existing state or permissions are unexpected.

## 5. Model, benchmark and team review

The original NFR-02 workload remains blocked before scoring. Do not silently modify the original fixture, catalog, target or script. If the team wants a new workload or implementation correction, first approve a scoped proposal identifying exact frozen inputs, feasibility, protected invariants, pass criteria and whether it tests the original requirement or an amended one. Preserve prior failures and corrected amended results. Use the [performance instructions](performance-test-instructions.md); record every result, timeout and fallback, with a separately identified live-model environment. A model ping or a single successful preview is not the benchmark.

After approved verification and any separately approved fixes, reconcile every affected row of the [acceptance matrix](acceptance-scenario-matrix.md), present actual Build and Test results for review, then request a separate formal team decision on the matrix. Retain Failed, Partially Verified or Not Tested where evidence is incomplete. Do not start Operations.
