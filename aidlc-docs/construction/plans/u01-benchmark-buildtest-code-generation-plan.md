# U01 benchmark and Build and Test correction plan

**Status:** User approved steps 1, 4, 5 and 6 only; steps 2 and 3 are skipped. Fixtures, catalog prices and pass mark must remain unchanged. Finish within one hour, then stop for separate code and Build and Test reviews. Base: pushed code `11b7217` plus the existing uncommitted documentation updates. Code and final Build and Test remain separate review decisions.

**Finding:** The current D.C. catalog contains 12 venues with admission fee zero. The ten blocked D.C. revision cases ask for a cheaper same-count swap while preserving a stop. `scripts/benchmark.py` rejects their baseline when day-two known cost is no more than its food allowance, because there is no paid admission to replace. Previous preflight found 30 feasible and 10 blocked. The scored workload also requires a successful tool call; missing calls remain misses, even if a preference looks correct.

1. [x] Remove only the seven identified unused imports in `src/backend/contracts/trip.py`, `domain/schedule.py`, `orchestration/planning.py`, `runtime/launcher.py`, `sources/catalog.py`, `sources/transit_router.py` and `tests/backend/domain/test_full_day.py`. Run the same Ruff check and relevant regressions.
2. [—] **Skipped by user.** Inspect the ten D.C. revision cases, catalog provenance, protected-stop requirements and structured oracle in `tests/fixtures/benchmark_cases.json`, `scripts/benchmark.py` and `tests/integration/test_model_live.py`. Prepare defensible, reproducible cases with a genuinely cheaper valid alternative while retaining the approved D.C./NYC, generation/revision counts and protected-stop constraints. Prefer reviewed source-backed data; any test-only synthetic cost must be explicitly labeled and isolated, with no claim it is a real admission price or silent modification to production data. Do not fabricate source facts or alter product data just to pass. Record the case and catalog hashes and add regression checks for preflight, preserved constraints and an actually cheaper outcome. If suitable cases cannot be constructed without a requirements or workload change, stop and present the evidence for team review.
3. [—] **Skipped by user.** Run preflight and, only if all 40 cases are valid, run `python scripts/benchmark.py --live` on the approved local model and laptop. Retain warmups, all 40 results, elapsed times, failed tool calls, repairs, timeouts, protected-field checks and misses. Preserve **19/20 valid results within 120 seconds for each operation**, the 150-second hard limit, source constraints and tool-call requirement. Do not exclude failures, reduce the pass mark, substitute mock model responses or claim an NFR pass from preflight. Report the score even if it fails.
4. [x] Rerun the frontend build/tests, backend suite with coverage and recorded skips/warnings, Ruff, npm audit and pip-audit where available. Record exact commit/working-tree identity, environment, commands and failures in `construction/build-and-test/build-and-test-summary.md`. Do not mark Build and Test approved. Earlier results remain historical.
5. [x] Check create, model-assisted revision, preview/confirmation, save/reopen and card/marker map synchronization in a rendered browser using disposable synthetic data. The browser runtime was unavailable during prior review; if still unavailable, provide exact safe manual steps for the team and mark the check unverified until results are actually reported. Do not interrupt the user's active release or touch real saved trips without their direction.
6. [x] Update affected plan checkboxes and audit entries at actual times, record the benchmark fixture/provenance and results, and present changes and remaining gaps for a separate generated-code review followed by Build and Test review. Leave fresh-Mac, broader accessibility, restore and other unrun checks open. Do not commit, push, merge or begin Operations.

**Estimate:** approximately 4–8 hours, including fixture investigation, tests and review preparation; the 40 model requests can take 20–100+ minutes under the existing per-request deadline. Real-source access, browser access or failed cases may extend this estimate. Stop rather than weaken the workload or pass mark.


## Manual browser check — not yet performed

The browser runtime was unavailable. The following is a team-performed check, not a passing result. Save any current work and stop the running launcher first. In Terminal from this checkout:

```sh
cd /Users/jellies/Desktop/INFO5940FinalProject
source .venv/bin/activate
export PYTHONPATH="$PWD/src:$PWD"
REVIEW_RELEASE="$HOME/Library/Application Support/BigRedRoutes/releases/candidate-import-review-$(date +%Y%m%d-%H%M%S)"
python scripts/build_release.py "$REVIEW_RELEASE"
python scripts/switch_release.py "$REVIEW_RELEASE"
python scripts/launch.py
```

1. In Explore, search for a place; select a destination card and its marker, and verify each highlights the other. Switch tabs and check that map position and selection remain.
2. Using synthetic information, create a General Washington, D.C. day with Architecture, Balanced pace, 09:00–18:00, one traveler, $75 budget, $25 food and a 45-minute break. Review and save; reopen it. This creates a synthetic trip in the local workspace.
3. Ask the local model to add the National Museum of Natural History. Inspect the tool result and preview; if a feasible preview is produced, confirm, save and reopen. Compare the reopened plan to the preview. If it fails, record the visible status rather than repeatedly changing the request to force success.
4. Report the release path, date, browser, what happened and any errors. Native browser trust, broader accessibility and fresh-Mac acceptance are not established by this single check.


## Review decision

At 2026-12-16T06:03:53Z, the user approved the unused-import changes and approved the Build and Test results as an accurate record including failures and unverified checks. The 40-case benchmark remains blocked and not passed; steps 2 and 3 remain skipped.
