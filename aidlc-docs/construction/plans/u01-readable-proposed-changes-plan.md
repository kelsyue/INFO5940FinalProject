# U01 readable proposed changes — display-only plan

**Status:** The user approved the readable-display fix and approved the Build and Test results as an accurate record, including failures and unverified checks. The benchmark and other unverified acceptance checks remain open. Existing uncommitted cleanup and documentation remain intact; benchmark remains blocked and not passed.

## Problem and boundary

`src/backend/orchestration/revisions.py` produces change strings such as `must · [] → ['natural']`. `src/frontend/AppShell.tsx` displays these in both proposed effects and change lists. The goal is readable review text, with no changes to planner, model, backend/API contracts, persisted data, calculations, confirmation or save behavior. Applies to US-03, US-15/16 and US-24 review and accessibility; no requirement or scope change is proposed.

## Numbered plan

1. [x] Update `aidlc-docs/construction/u01/functional-design/frontend-components.md` to specify human-readable, accessible before/after summaries and explicit handling of unknown values. Preserve all existing review and confirmation boundaries.
2. [x] Add a small presentation-only formatter/component in `src/frontend/components/ChangeSummary.tsx` and integrate it in `src/frontend/AppShell.tsx` for both proposed-effects and changes displays. Use available structured before/after trip data and existing venue/place names where a match is reliable; for example, render a must-see addition as “Must-see places: None → National Museum of Natural History.” Where a name is unavailable, identify it honestly as a place ID; never invent a name. Map known field labels and values to readable text, including empty values. Preserve relevant date/day change details. Do not parse Python literals using evaluation, mutate trip state, alter requests/responses, or hide unrecognized changes: show an explicit readable unknown-change label and safely escaped original detail when necessary. Avoid duplicate display without losing evidence.
3. [x] Add focused frontend tests in `tests/frontend/Workspace.test.tsx` and, if useful, `tests/frontend/Results.test.tsx` or a new `tests/frontend/ChangeSummary.test.tsx`: added and removed must-see IDs with known and unknown names, empty lists, pace and other known fields, date/day summaries, unusual/unrecognized values and safe text rendering. Verify proposed changes remain distinct from applied/saved state, and existing confirmation and discard behavior is unchanged. Use synthetic data.
4. [x] Run the focused frontend tests, production build and frontend suite; record exact results, failures and skips in `aidlc-docs/construction/build-and-test/build-and-test-summary.md`. Update `aidlc-docs/construction/u01/code/frontend-summary.md` and audit with observed display behavior and any limitations. Existing wider Build and Test gaps remain open.
5. [x] Present the exact changes and checks for separate generated-code review. Do not mark code or Build and Test approved, change backend/planner/model/data, commit, push or merge.

**Estimate:** 1–2 hours, depending on how many existing change formats require safe display handling. If structured data is insufficient to explain a change faithfully, preserve the detail and return for review rather than change a backend contract or guess.


## Observed results

The production frontend build passed; 46 frontend tests passed in 14 files. The Python suite passed 119 tests, with two skips (qualified feed and optional live model), one deprecation warning and 94.03% backend-domain coverage. Review candidate `candidate-readable-changes-20261216-010128` was staged and its 113-file manifest verified against the current checkout; the existing release remains active. Rendered-browser acceptance, the blocked benchmark and broader device checks remain open. No generated-code or Build and Test approval is inferred.


## Review decision

At 2026-12-16T06:03:53Z, the user reported checking the proposed changes in the new release and approved this display fix. Their Build and Test decision approves the accuracy of the recorded results including failures and unverified checks; it is not a benchmark pass or proof of unrun checks. Their reference to other browser issues lacks details and remains unverified pending clarification.
