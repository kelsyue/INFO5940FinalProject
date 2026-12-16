# Build and Test results

## Map workspace redesign continuation

The requested map-based frontend redesign is implemented and staged as `candidate-map-workspace-20261216-final`, with its manifest verified. TypeScript and the production build passed; 36 frontend tests passed. Backend regression checks passed 103 tests with two optional live checks skipped, one existing TestClient deprecation warning and 93.59% domain coverage. The socket check required execution outside the sandbox. There is no separate lint command; targeted Prettier and diff checks passed.

Chrome verified 1440, 1280, 1024, 768 and 390 pixel widths without page overflow. Actual FastAPI/SQLite requests through an isolated synthetic TestClient bridge generated, confirmed, saved and reopened the same four D.C. stops. Markers, card selection, clusters, map controls, area search, bookmarks, undo, copy summary, collapse/resize and mobile dragging passed. axe-core found no WCAG A/AA violations in the three tested tab views. Real Ithaca discovery returned two source-labeled museum results. New geometry/partition property tests use seed 5940 and 100 examples each.

See [screenshots, detailed checks, release instructions, extension applicability and API limitations](../u01/code/map-workspace-verification.md). No backend contracts, database or business logic changed. The older real app was not stopped or switched; no personal saved plans were used in browser testing. Native TLS trust, VoiceOver, optional live model/feed checks, fresh-device acceptance and the outstanding performance benchmark are not established by this run. No new team approval, commit, push or Operations work is implied. Earlier results below remain historical.

See [Section A corrections](#section-a-corrections) for the automated results on 8e538f8 and the [corrected Chrome walkthrough](#corrected-chrome-walkthrough) for the later public and browser checks. The following entries preserve the original results in chronological order.

## Initial baseline

The team approved generated code and requested Build and Test. On this Mac the frontend compiled, six frontend tests passed, and 53 Python tests passed with one skipped when the locally qualified TCAT index was supplied. Planner-domain coverage was 89.02%. Production npm audit reported zero vulnerabilities and Ruff's selected correctness checks passed. Python tests emitted a FastAPI TestClient deprecation warning.

The live Ollama test was skipped and the benchmark reported blocked because Ollama is missing. The protected workspace, Keychain, append-only audit, browser TLS trust, real launcher, restore drill, second laptop and manual accessibility checks remain unverified. The public TCAT archive was used locally only, and the reviewed schedule covers September 22 through December 19, 2026. Provider boarding walks and interchange minima remain unverified.

The recorded automated checks do not establish all 72 acceptance criteria or full rubric compliance. The code-generation coverage map identifies proposed evidence and outstanding property checks. The recording, demo, public repository verification and individual peer evaluations remain team deliverables. No OS provisioning or public submission was performed. Resolve or explicitly record these gaps before claiming release readiness. Stop before Operations.

## Laptop validation follow-up

The user authorized installation and local verification. The signed official Ollama app was installed at /Applications/Ollama.app, and qwen3:4b was downloaded to the default local model store. Homebrew installation failed because it did not recognize this macOS version. The live model probe failed because the runner could not create a Metal command queue or allocate its backend. An explicit CPU-layer request encountered the same failure in this execution environment. The launcher now locates the installed app bundle when ollama is absent from PATH. Its four isolated launch tests passed after that change.

Protected workspace provisioning failed at hdiutil image creation with “Device not configured.” The diskutil DiskManagement framework is unavailable in this execution environment. The privileged audit destination does not exist, and sudo execution was denied by the environment. Only an empty project runtime.lock was created in the application-support directory. No workspace image, Keychain item, audit file, or TLS trust entry was created. Full protected launch, real-browser verification, live benchmark and second-device accessibility checks remain blocked or unrun. No successful live model result is claimed.

## Mounted-image and model probe fixes

The operator's real Terminal output showed that the image was mounted and `hdiutil isencrypted` could not reopen the mounted file. The workspace verifier now uses the `image-encrypted` field in the `hdiutil info -plist` record for the exact image and mount, while continuing to require the registered volume UUID. Ollama returned a valid `ping` call with an additional `index` field. The probe now validates the name and arguments while accepting provider metadata. The live model probe passed against the operator-started service. The default Python suite passed 54 tests with two live checks skipped and 89.02% planner-domain coverage. A guarded `resume` setup action initializes only an otherwise empty verified workspace and checks the existing Keychain item. Its execution on the actual mounted workspace remains pending because DiskManagement is unavailable in the agent's sandbox. Audit setup and HTTPS trust remain unverified.

## Subsequent interface and scheduling checks · December 14, 2026

After the duplicate-stop and interface changes, the reported automated run passed 56 Python tests with two live integration checks skipped, and nine frontend tests passed. Planner-domain coverage was reported at 90%. A later frontend build and nine frontend tests passed. The live application was switched to candidate-design-06 and its local HTTPS health endpoint returned 200. This verifies startup, not the full browser workflow, visual layout, accessibility, model behavior or rubric acceptance.

Ollama and qwen3:4b were installed on the laptop, and the model probe was reported passing in the operator-started service. The protected workspace was resumed in the operator's Terminal. A later candidate-design-07 containing one additional credited photo was built and staged; it has not been switched on. A comprehensive live benchmark, restore drill, second-device check and manual accessibility review remain unverified.

## Photo update · December 14, 2026

The photo update mapped distinct credited local images to all 24 current venues. The frontend build and nine frontend tests passed, and the staged candidate-design-08 manifest was verified against the checkout. The running candidate-design-06 remains active. Visual inspection in the app has not yet been performed.

## Startup update · December 14, 2026

After the approved startup change, the frontend build succeeded, 11 frontend tests passed, and five targeted backend session and workspace tests passed. The staged candidate-design-09 matches the checkout. The previous release is still running, so the new startup flow and images have not yet been verified in the actual browser.

## Session recovery fix

The current release restores a valid session after browser reload. Twelve frontend tests and two backend session tests passed. Candidate-design-10 started and its HTTPS liveness endpoint returned 200. Browser sign-in could not be visually verified because computer access was denied. Requirements and stories are unaffected by this recovery fix.

## Discovery change in progress

The backend suite passed 61 tests with two skipped, and 14 frontend tests and the frontend build passed. The current checkout includes response-size checks, discovery endpoint authorization tests and a local interest-recommendation carousel. These checks do not establish online destination planning, live Overpass availability, a map or in-app transit. The new checkout has not been released.

## Online discovery and transit continuation

The frontend build and 16 frontend tests passed. The backend suite passed 66 tests with two live checks skipped. These include simulated provider and local-router tests and a test generating, saving and reopening a Paris trip with a user-confirmed attraction window. A live Photon lookup returned results in the prior run; Overpass timed out. The Leaflet map and full browser workflow have not been visually verified. OpenTripPlanner code is disabled by default and has not been validated against a real graph or feed. Current map coverage excludes existing catalog venues without coordinates. Candidate-design-11 was staged and its manifest matched the checkout; candidate-design-10 was still running at staging.

## NYC transit pilot and online discovery follow-up

The team approved local use of the MTA feed under its terms. The regular subway GTFS and a NYC OpenStreetMap extract were used to build a local OpenTripPlanner 2.8.1 graph. Feed calendar rows span November 1, 2026 to May 15, 2027. A live local test for December 15, 2026 returned walking and B/C subway alternatives between Midtown and the Upper West Side. The feed is scheduled service and can omit temporary changes. Router startup took 9.4 seconds in one isolated test; its graph was built with a 4 GB Java heap and the launcher uses a 3 GB heap. This is not a full resource or reliability benchmark.

The latest frontend build and 16 frontend tests passed. The backend suite passed 68 tests with two skipped. A prior real Overpass recommendation request timed out, and a later location-biased Photon fallback returned nine NYC recommendations. The fallback is limited to the first interest and nearby results. Browser interaction, full network behavior, routing alongside active Ollama and second-laptop setup are not verified. Twenty-one of 24 original catalog venues have matched approximate coordinates; three Central Park places remain unmapped. The new build is staged and is not yet active.

## Map travel and time-zone checks

The frontend build and 16 frontend tests passed. The backend suite passed 69 tests with two skipped. Dependency checks passed after updating timezonefinder to a version compatible with the existing encryption dependency. Paris and New York zone lookup tests passed. Map travel is grouped by day. Browser visual verification is pending.

## Travel and model feedback checks

The frontend build and 17 frontend tests passed. The backend suite passed 72 tests with two skipped. The live local model probe passed with a retry-capable readiness check, and a real request for a relaxed pace was interpreted as Relaxed using the schema-constrained repair. This does not establish reliability for all natural-language requests. The daily food path and duplicate filtering have isolated tests; live per-day suggestions and actual bus/flight combinations remain unverified. A locally curated High Line entry cites NYC's free-admission reference; hours remain unknown and require user confirmation. Existing prior catalog hash remains accepted for saved plans.

## Attraction details and intercity continuation

The frontend build and 17 frontend tests passed. The backend suite passed 73 tests with two skipped before the additional two intercity adapter tests, which passed separately. A live OpenStreetMap High Line lookup returned an hours tag and no fee/charge tags. Mocked bus-plus-flight data was accepted and a missing API key produced an explicit unavailable response. Trip Topology was not tested with real credentials, so coverage, result shape and behavior on the demo laptop remain unverified.

## Free scheduled-journey provider live check

The team approved creation of a free Trip Topology account under its terms. An anonymous provider identity and access token were stored in the local Keychain. A live Ithaca-to-New York search for December 15, 2026 returned an empty result; this does not prove service does not exist. A live Cologne-to-Tokyo search for December 20, 2026 returned rail-plus-flight options, demonstrating that the adapter can parse a real multimodal result. Results are best-effort schedules and do not establish availability, price, airport access or guaranteed transfers. The frontend build and 17 tests passed, and the backend suite passed 75 tests with two skipped. Browser end-to-end verification remains outstanding.

## Submission-readiness affected-file checks · December 15, 2026

The frontend build succeeded and 21 frontend tests passed. The full Python test suite passed 85 tests with two skipped and one TestClient deprecation warning. Added coverage exercises return search with reversed endpoints, explicit selection of a returned departure, buffered same-day/time-zone and overnight windows, and single-day addition without silently removing existing visits. These are automated checks, not a complete browser acceptance or fresh-laptop walkthrough.

A real local Qwen request interpreted a relaxed pace and returned a reviewable proposal in 43.3 seconds, but invoked no registered tool despite being asked; it does not establish a working tool-assisted demo or the full NFR-02 benchmark. Live return provider coverage has not been verified, and the tested Ithaca outbound previously returned no provider options. Source schedule/seat/fare limitations remain. The currently active candidate-design-21 answered its local HTTPS liveness check with 200. This proves startup, not end-to-end user acceptance, full 72-story-criteria traceability, accessibility, recovery drill, fresh-laptop installation, recording or submission. Build and Test approval remains pending; Operations is not started.


## Grounded single-day model revision · December 15, 2026

The frontend production build succeeded and 21 frontend tests passed. The backend suite passed 87 tests, with two live checks skipped and one existing TestClient deprecation warning. An initial sandboxed backend run had 86 passed, two skipped and one local-socket permission failure; the full suite passed when rerun with local socket permission. Targeted simulated tests cover a returned place ID leading to a validated single-day diff, preservation of the other day and original object, and fallback for no tool, invented ID and no choice. These tests do not prove every security, accessibility or source case.

A real synthetic DC itinerary request to local qwen3:4b asked to add the National Museum of Natural History. After the no-argument tool refinement, Qwen called the registered attractions tool, received real catalog records, selected returned ID natural through one schema repair, and the deterministic revision produced two diff entries with no pending question. Elapsed time was 43.3 seconds. This was a direct orchestration trial with a synthetic baseline, not a browser, API save/reopen, fresh installation or 40-case benchmark. Earlier two trials returned structured fallback without a tool call (46.2 and 28.3 seconds); a diagnostic trial showed Qwen believed IDs were required. One success does not establish reliability or NFR-02. The model is free and local, and the test sent no personal trip details.

The interface includes tool outcomes, returned place provenance and structured place selection; it has not been visually tested in a browser. The lookup currently exposes at most 12 candidates, prioritizing selected online places, and an unresolved or unsupported instruction may require structured correction. Live browser acceptance, save/reopen for this feature, prompt-injection and broader natural-language evaluation, full benchmark, manual accessibility, fresh-laptop setup, restore drill and prior live return journey gaps remain open. The running app has not been switched to this checkout. Build and Test remains open for team review; Operations is not started.


## Model-first interface · December 15, 2026

Prominent local Qwen controls were added at the start of new-trip planning and above the saved-trip result, with day-specific revision and model readiness. The frontend production build succeeded and 24 frontend tests passed, including tests for example selection, revision submission and offline status. Five targeted backend model and grounding tests passed. These are automated checks, not browser visual acceptance or a new live Qwen trial. The earlier live synthetic tool-assisted revision and its limitations remain recorded above. Manual accessibility, browser save/reopen, full benchmark and remaining prior Build and Test gaps remain open.


## Fuller-day affected-file checks · December 15, 2026

The frontend production build succeeded and 24 tests passed. The Python suite passed 95 tests, with two live checks skipped and one existing TestClient deprecation warning. New focused tests cover pace limits/rest, meal reservation, short windows, disabled meal break, unknown hours, deadline, invalid break rejection and legacy day upgrade. A simulated authenticated API integration exercised preview, unchanged saved state before confirmation, save and reopen with the unrelated day preserved. These do not establish browser acceptance, a real source/restaurant workflow, prompt-injection resistance, comprehensive search optimality or full performance requirements.

A synthetic one-day DC sample with a 09:00–18:00 window ended at 16:55 Relaxed, 18:00 Balanced and 17:50 Packed; source freshness and results are specific to the fixture. Synthetic five-day NYC and DC runs completed in 0.02 and 0.21 seconds respectively, with later empty days after exhausting 6 and 12 distinct eligible venues; this is not a benchmark or proof of broader coverage. The new algorithm samples meal positions and uses bounded candidate and beam sizes; its output is explicitly labeled search-limited. It may miss feasible alternatives, and it cannot claim a complete-day guarantee or global optimum. Existing saved days use legacy rules until a fuller-day preview is explicitly requested. Live Qwen fuller-day interpretation, browser/keyboard acceptance, restaurant break handling against live sources, stress/deadline behavior under load, and NFR-02 benchmark remain unverified. Build and Test remains open; Operations is not started.


## Fuller-day Build and Test review · 2026-12-15T06:31:07Z

### Tested checkout and running app
The automated build and test commands below were run from `/Users/sarah/INFO5940FinalProject`. No commit identifier is recorded with these results. The app identity is unclear in the existing notes. This section records `candidate-fuller-day-01` as running, while the earlier “Fuller-day affected-file checks” section says the app had not been switched to that checkout. Author clarification is needed to establish which exact release was running during testing and whether it contained the tested checkout.

### Build
Command `npm run build` succeeded. Vite generated `dist/index.html` and JavaScript and CSS bundles. Build time was under one second after TypeScript checking.

### Automated tests
The frontend command `npm test` passed 24 tests across 12 files. The Python command `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD/src:$PWD" .venv/bin/python -m pytest -q -p no:cacheprovider tests` passed 95 tests, with two skipped and one existing Starlette TestClient/httpx deprecation warning.

The simulated API workflow test is `tests/integration/test_api_journeys.py::test_fuller_day_preview_save_and_reopen`. It checks that a fuller-day preview leaves the saved trip unchanged before confirmation, then saves and reopens the revised trip with the unrelated day preserved. This test is simulated API coverage and does not constitute browser acceptance. It is part of the Python test suite count above.

### Targeted live-model probe
The separate targeted command `BRR_LIVE_MODEL=yes PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD/src:$PWD" .venv/bin/python -m pytest -q -p no:cacheprovider tests/integration/test_model_live.py` passed in 9.80 seconds against local Ollama with `qwen3:4b`. It verified model availability and that Qwen produced the registered `ping` tool call accepted by the probe. This probe is separate from the 95-test Python suite total. It does not establish a live, end-to-end fuller-day request, preview, confirmation, and save workflow.

### Exploratory planner fixture
An exploratory synthetic DC fixture with a 09:00–18:00 window produced 3 Relaxed, 4 Balanced and 4 Packed stops. This is an observation for that fixture only. It is not acceptance evidence that a full day meets product requirements. Synthetic five-day runs completed quickly but produced empty later days after exhausting unique eligible venues. Search candidate and beam caps can exclude feasible combinations. Results carry a search-limited indicator.

### Remaining verification
The 40-case warmed-model performance benchmark was not run. NFR-02's requirement of at least 19/20 valid operations within 120 seconds and a 150-second hard limit remains unverified. Live natural-language fuller-day requests, live restaurant results, browser visual and keyboard acceptance, VoiceOver checks, fresh-laptop setup, encrypted restore drill and source freshness remain unverified. Two Python tests were skipped as configured, and one deprecation warning remains.

### Stage status
The recorded frontend build and automated test commands passed with the stated skips and warning. The exact tested release versus running app remains unresolved as described above. Performance and device acceptance remain open. The user approved the Build and Test results. AI-DLC v1.0.1 Operations is a placeholder and defines no follow-on execution. The workflow status is recorded accordingly in `aidlc-state.md`.


## Section A corrections

**December 15, 2026 · U01 · source commit 8e538f8.** The course stopping point is Build and Test. Baseline approval is retained above. These subsequent corrections have independent test results. No new team sign-off, release switch or Operations activity is claimed.

### Build and automated evidence

The source checkout and a separate clean export of commit 8e538f8 on the same Mac produced matching counts. The export used a new Python 3.11.1 virtual environment and Node 22.24.0 with npm 11.9.0 on macOS 27.2.1 arm64. We installed the locked dependencies in the export. The offline npm cache lacked Leaflet. A normal registry install succeeded. A sandbox write restriction prevented one preliminary run from starting. The reported suites ran with workspace writes and loopback access.

~~~sh
python3.11 -m venv .venv
source .venv/bin/activate
export PYTHONPATH="$PWD/src:$PWD"
export PYTHONDONTWRITEBYTECODE=1
npm ci --ignore-scripts --no-audit --no-fund
python -m pip install --require-hashes -r requirements.lock
python scripts/check_environment.py
npm run build
npm test
python -m pytest -q -rs --cov=backend.domain --cov-fail-under=80
~~~

- TypeScript and the production Vite build succeeded. Vitest passed **27 tests in 12 files**.
- Python passed **103 tests**, with **two skips** and **one Starlette/httpx deprecation warning**. Backend domain coverage was **93.59%**. The isolated qualified feed and live model tests were disabled for this run. The CLI check did not find ollama on PATH. The application can also use the installed macOS binary.
- This includes simulated editor discard, preference adoption, structured fallback, protection of five and six visits, the High Line lookup and release exclusions. The simulated API test `tests/integration/test_api_journeys.py::test_fuller_day_preview_save_and_reopen` is included in the Python total. It is separate from recorded browser evidence.

### Separate local model observation

With the same corrected application source, the local service context started or borrowed Ollama, passed its readiness probe and used qwen3:4b. In memory we generated a General D.C. trip on 2026-12-15 for one adult, Architecture only, Balanced, 09:00–18:00, a 45-minute break, $75 budget and $25 food allowance. The revision asked “Add the National Museum of Natural History to my day.” Two attractions calls succeeded, the model returned the catalog ID natural, and verify accepted a five-visit preview with all four originals. The additional visit ran 12:30–14:00 and known costs stayed $25. Revision elapsed time was 38.83 seconds. No browser save, reopen, benchmark hit or new release launch is inferred. The model context cleans up its own service.

The pre-existing Chrome video shows candidate-fuller-day-01, where a different D.C. trip could not fit the addition. Its New York example used a manual selection after fallback and showed a confirmed save and reopen. The original test-time release ambiguity remains historical. The new build was tested separately. The video does not show 8e538f8.

### Live model with isolated API confirmation and reopen

A separate FastAPI TestClient run used the clean export of `8e538f8`, the real local Ollama service, the project session fixture and a temporary SQLite workspace. The same Architecture scenario produced a saved four-stop baseline and two successful attractions calls. A revised preview arrived in 39.28 seconds. A GET before confirmation returned the unchanged original. After submitting the job-specific confirmation, a GET returned version 2 with all four original IDs plus natural. The reopened plan exactly matched the preview. The elapsed time is for the revision through preview only. See the [reproduction procedure](integration-test-instructions.md#live-model-and-temporary-api-workspace).

This standalone run is outside the suite counts. The test client uses fixture authentication and stubbed OS readiness and audit hooks. No claim is made about the browser, real Keychain, TLS, protected on-disk installation, restore or performance distribution.

### Benchmark and open acceptance

`python scripts/benchmark.py` ran the structured preflight only. The fixture SHA-256 was `8c5bffb0fc5d9fb839dde4b40f092d9cb75095d833f559e0c196cae64a7cdf4b`. Thirty cases were feasible. Cases 4, 8, 12, 16, 20, 24, 28, 32, 36 and 40 could not produce a cheaper D.C. middle day because every catalog admission is free and the food allowance is fixed. The runner exited blocked before scoring. **Zero timed cases ran. NFR-02 is unverified.** No score is assigned to the preflight. Do not substitute different requests or invent venue fees.

Open items include the qualified feed rerun, idle and loaded direct reads, cold and saturated behavior, browser and keyboard acceptance, VoiceOver, narrow layout, source freshness and restaurant hours, live natural-language fuller-day intent, a teammate’s fresh-laptop launch, and the encrypted restore drill. Route guidance remains separate from validating inter-stop travel. The team must review this revised evidence before representing it as accepted.

## Corrected Chrome walkthrough

**December 15, 2026.**

Public main at `b46cc78` included `8e538f8`. A separate unauthenticated clone matched the local commit and the corrected source, tests, configuration, scripts and locks. This Mac reproduced the build, 27 frontend passes, 103 Python passes, two skips, one warning and 93.59% backend domain coverage. The unchanged preflight again blocked ten savings cases before scoring. No timed trials ran.

The 112-file staged release matched the checkout and passed the project verifier. The sandbox shell could not access DiskManagement. The operator used an ordinary Terminal for the protected checks and switch. After an initial helper stdout issue, the production launcher started `candidate-b46cc78` with local Ollama and Qwen3 4B. Playwright drove the installed Google Chrome 159 in a temporary headless profile. A local HTTPS transport verified the active certificate while forwarding the profile’s requests to the real server. No application responses were mocked. Browser-native certificate trust on a clean profile remains unverified.

The recording used a new synthetic trip with the December 15 D.C. inputs described above. The app saved the four-stop baseline. On the first request to add the National Museum of Natural History, Chrome showed two successful attractions calls, the Smithsonian reference checked December 14, published 10:00–17:00 hours and $0 admission. The five-stop preview kept the original visits and the 11:00–11:45 break. The proposed museum visit ran 12:30–14:00. Food and admission remained $25 per adult. The first and last visits changed to Lincoln at 09:00 and Jefferson ending at 17:50.

The traveler chose Review & save and accepted the confirmation dialog. The app reported a local save with backup. After choosing New trip, the automation selected the newly saved record by its own ID. Its rendered day text matched the preview exactly. This compares the schedule, sources, costs and break visible on the day card. The original and reopened counts were four and five. About 39.3 seconds elapsed from the recorded Ask Qwen click until the preview controls were observed. This is one UI observation. It supplies no NFR-02 score.

The recording exposed two usability issues worth reviewing. The preview runs the internal must-see identifier into the date in a dense comparison. Two saved trips with the same destination, date and duration have identical labels. The walkthrough selects the newest entry. No application code was changed to conceal these issues. This check covers a single successful path. Team review, a new machine, native trust, accessibility, source freshness, route validation, recovery and the performance work above remain open. The save receipt alone cannot establish recovery.


## Route and compound-request continuation — code review pending
On the working tree based on commit `2a82e5c`, `npm run build` passed, `npm test` passed 37 tests in 13 files, and `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD/src:$PWD" .venv/bin/python -m pytest -q -rs -p no:cacheprovider` passed 117 tests with 2 skips (qualified feed and authorized live model) and one Starlette/httpx deprecation warning. The backend run used loopback permission. These are synthetic/automated results, not live router or model acceptance. The route check covers only the submitted adjacent-stop gap; clause splitting is heuristic and the complete original request remains unverified. The benchmark, broader accessibility, fresh-Mac and restore checks remain open. No generated-code or final Build and Test approval is claimed.


## Model reliability targeted checks — code review pending
On the working tree based on `a790611`, `npm run build` passed, `npm test` passed 41 tests in 13 files, and `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD/src:$PWD" .venv/bin/python -m pytest -q -rs -p no:cacheprovider` passed 119 tests with 2 skips (qualified feed and authorized live model) and one Starlette/httpx deprecation warning. Separately, actual local-model API trials using isolated synthetic data passed 5/5 creation and 5/5 revision, with no protected-field changes and exact preview/save/reopen matching. Creation elapsed 1.03–1.04 seconds and revision elapsed 24.93–36.19 seconds; the same fixed requests and one warmed model were used. These results meet the requested small-sample gate, not the separate 40-case NFR-02 benchmark. The existing could-not-fit explanation remains a limitation. Real rendered-browser verification, broader accessibility, fresh-Mac and restore remain open. No code or final Build and Test approval is implied.


## Pushed commit 11b7217 — Build and Test review pending · December 16, 2026

**Environment and scope.** Tested an isolated `git archive` of pushed commit `11b72171bf2100e5d8a17861d009bf5e4ec16dba` on macOS 26.5.2 arm64, Python 3.11.15, Node 26.11.1 and npm 11.20.0. Existing Python and copied Node dependencies were reused; this was not a clean installation or Node 22 verification. Local test data and build output were isolated from the protected workspace.

**Observed checks.** `npm run build` passed; `npm test` passed 41 tests in 13 files. `python -m pytest -q -rs --cov=backend.domain --cov-fail-under=80 -p no:cacheprovider` passed 119 tests with 2 skips and 94.05% domain coverage, with one Starlette/httpx deprecation warning. The skips were the qualified local feed and the ordinary optional live-model test. A separate `BRR_LIVE_MODEL=yes ... test_model_live.py::test_model` probe passed in 9.01 seconds. A separate actual FastAPI TestClient run against local Qwen and temporary synthetic storage passed one new-trip preference proposal and one grounded museum revision, each with confirmation/save/exact reopen. Generation took 2.06 seconds and revision 25.42 seconds; these are single observations, not a benchmark.

**Failures and security checks.** `python scripts/benchmark.py` preflight exited 1: 30 of 40 fixtures were feasible and ten D.C. savings cases had no paid visit to replace. No timed cases were scored; `--live` was not run because preflight was blocked. `ruff check src/backend tests/backend --select F` failed with seven F401 unused-import findings: `contracts/trip.py`, `domain/schedule.py`, `orchestration/planning.py`, `runtime/launcher.py`, `sources/catalog.py`, `sources/transit_router.py`, and `tests/backend/domain/test_full_day.py`. No automatic fixes were applied. `npm audit --audit-level=low` found 0 vulnerabilities and `pip-audit --require-hashes -r requirements.lock` found no known vulnerabilities at this check.

**Not run or not established.** Qualified-feed live integration; a real rendered-browser end-to-end journey and map synchronization on this commit; full keyboard, zoom and VoiceOver acceptance; separate fresh-Mac installation and native certificate trust; protected-device restore/failure drill; and the full scored NFR-02 benchmark remain open. The real local model trial used FastAPI TestClient and temporary databases, not the production launcher or browser. The user has not verified that “fun” was understood. Current per-place route checks are limited to the supplied stop gap and available source data. No Build and Test approval, release switch, push of these documentation changes or Operations work is implied.


## Limited unused-import cleanup — review pending · December 16, 2026

Working tree based on `11b7217`: removed seven unused imports only. `ruff check src/backend tests/backend --select F` now passes. `npm run build` passed; `npm test` passed 41 tests; Python suite passed 119 tests with 2 skips, one Starlette/httpx deprecation warning and 94.03% backend-domain coverage. The skipped tests require a qualified local feed and authorized live model respectively. A separate synthetic TestClient/local-Qwen probe passed and one creation and one revision passed confirmation/save/exact reopen in 2.07 and 37.19 seconds. `npm audit` found zero vulnerabilities; `pip-audit` found no known vulnerabilities. Existing dependencies and Node 26 were used; clean Node 22 setup was not tested.

The full 40-case benchmark was not run and is **blocked and not passed**. Ten D.C. cheaper-swap cases are invalid for this workload because the D.C. catalog admissions are zero and there is no paid visit to reduce. The fixtures, D.C. catalog and benchmark script hashes match their pre-cleanup values; the pass mark and prices were not changed. The prior preflight observed 30 feasible and 10 blocked. The in-app browser execution tool remained unavailable, so the rendered browser check was not run; manual steps are in the limited correction plan. Live feed, broad accessibility, fresh Mac, native trust and restore remain open. No code or Build and Test approval inferred.


## Readable proposed changes — code review pending · December 16, 2026

On the working tree based on `11b7217`, `npm run build` passed, `npm test` passed 46 tests in 14 files, and `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD/src:$PWD" .venv/bin/python -m pytest -q -rs --cov=backend.domain --cov-fail-under=80 -p no:cacheprovider` passed 119 tests, skipped the qualified-feed and optional live-model tests, emitted one Starlette/httpx deprecation warning and recorded 94.03% backend-domain coverage. Existing dependencies were reused. Frontend tests cover readable additions/removals, unknown/conflicting names, safe unknown text, values, non-mutation and review/discard boundaries. Candidate `candidate-readable-changes-20261216-010128` was staged; its 113-file manifest was verified against the current checkout. The previously active release was not switched. No rendered-browser acceptance or new live model claim is made. The benchmark remains blocked and not passed; broader device, accessibility, fresh-Mac and restore checks remain open. No code or Build and Test approval is inferred.


## Team review of recorded results

At 2026-12-16T06:03:53Z, the user reported running the new release and checking proposed changes, approved the display fix and unused-import changes, and approved the Build and Test results as an accurate record including failures and unverified checks. This is not evidence of a passing benchmark or unrun device tests. The user referred to other browser issues but did not identify them; their details are **Unverified**, and clarification has been requested. Existing limitations including native trust, broader browser/accessibility acceptance, fresh-Mac and restore remain open.


## 2026-12-16T06:41:46Z — NFR-02 benchmark continuation — stopped before preflight

Full Python suite on the working tree based on `f0e03aeefcfd7cb02ff2d6705abbbef06dada478`, including the approved but uncommitted benchmark changes:

`env PYTHONDONTWRITEBYTECODE=1 COVERAGE_FILE=/tmp/brr-benchmark-coverage-20261216 PYTHONPATH="$PWD/src:$PWD" .venv/bin/python -m pytest -q -rs --cov=backend.domain --cov-fail-under=80 -p no:cacheprovider`

Result: exit 1; 128 passed, 1 failed, 2 skipped, 1 warning in 22.83 seconds; domain coverage 94.03%, above the 80% threshold. `tests/integration/test_launch.py::test_conflict` failed when binding `127.0.0.1` with `PermissionError: [Errno 1] Operation not permitted` in `src/backend/runtime/launcher.py:25`; the command ran in the sandbox. The qualified local feed and authorized local model tests were skipped. The warning concerns Starlette's deprecated httpx TestClient integration.

The requested sequence stopped at this failure. The original preflight and targeted-v2 live workload were not run in this sequence, and no benchmark score was obtained. Earlier original-workload evidence remains blocked and not passed; earlier targeted structured feasibility is not a live benchmark. No retry or frozen-input update occurred. Build and Test review remains pending.


## 2026-12-16T06:43:23Z — Loopback rerun and original benchmark preflight

With permission for loopback binding, the full Python suite was rerun on the working tree based on `f0e03aeefcfd7cb02ff2d6705abbbef06dada478`:

`env PYTHONDONTWRITEBYTECODE=1 COVERAGE_FILE=/tmp/brr-benchmark-coverage-loopback-20261216 PYTHONPATH="$PWD/src:$PWD" .venv/bin/python -m pytest -q -rs --cov=backend.domain --cov-fail-under=80 -p no:cacheprovider`

Result: exit 0; 129 passed, 2 skipped, 1 warning in 22.32 seconds; domain coverage 94.03%. Skips require a qualified local feed and an authorized local model; the warning is the Starlette/httpx deprecation. This does not erase the previous sandboxed failure recorded above.

`env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD/src:$PWD" .venv/bin/python scripts/benchmark.py --workload original` exited 1: 30 feasible, 10 blocked (cases 4, 8, 12, 16, 20, 24, 28, 32, 36, 40), each because day two has no paid visit to replace. Original fixture SHA-256 `8c5bffb0fc5d9fb839dde4b40f092d9cb75095d833f559e0c196cae64a7cdf4b`; catalog version `743bc2edcbd7c0215937dc4be09f746f508593c26aa77e3456b73676265598a0`. The original workload remains blocked and not passed, with no scored cases. Under the instruction to stop if anything blocks, the targeted-v2 live workload was not run in this sequence; no frozen values were updated and no Build and Test approval is inferred.


## 2026-12-16T06:59:38Z — Targeted-v2 live benchmark, failed

The user explicitly authorized proceeding despite the expected original-workload block. Ran `env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD/src:$PWD" .venv/bin/python -u scripts/benchmark.py --workload targeted-v2 --live` once on macOS 26.5.2 arm64, Python 3.11.15, working tree based on `f0e03aeefcfd7cb02ff2d6705abbbef06dada478`. The hash checks passed and structured preflight reported 40 feasible, zero blocked. Both unscored warmups missed. All 40 scored cases completed; generation 0/20, revision 0/20, both failed the unchanged 19/20 within 120 seconds criterion; exit status 1. All scored cases emitted empty tool outcome lists and the combined reason `fallback or unmet case expectation`. No scored hard-deadline violations were reported. Generation median 1.337 s, p95 1.512 s; revision median 42.444 s, p95 53.907 s. Some records report an internal `repairs: 1`; no manual case retries or substitutions were made. These results do not diagnose each miss. The [full per-case output](nfr02-targeted-v2-live-20261216.md) includes both warmups, every case, timings, tool outcomes and score. The original cheaper workload remains separately blocked and not passed. Build and Test approval remains pending.

## 2026-12-16 — Latest recorded checks and scoped UI review

The local candidate `candidate-map-worker-20261216-review` was staged and served its built MapLibre worker with HTTP 200 and `text/javascript`; the received SHA-256 matched the staged manifest. The recorded frontend production build passed, with a large-chunk warning, and 53 frontend tests passed in 15 files. The last full Python suite, before the subsequent frontend-only correction, returned 148 passed, 2 skipped and one deprecation warning, with 94.09% domain coverage. The skips require a qualified local feed and authorized live model. These are historical observations from the audit, not a new full Build and Test run.

The user now reports manual review and approval of the updated UI/UX. This does not itself establish all accessibility, performance or integration acceptance criteria, or approve the remaining non-UI generated code or final revised Build and Test. Original NFR-02 remains blocked and not passed; the separate targeted-v2 scored 0/20 generation and 0/20 revision; targeted-v3 remains unscored. Fresh-device, native trust, qualified feed, recovery drill and broader accessibility remain open unless separately evidenced. The current working tree is uncommitted and differs from the recorded Git HEAD.

## 2026-12-16 — Targeted-v3 live results

After user authorization, the frozen workload passed hash checks and preflight (40 feasible, zero blocked). Both warmups and all 40 scored cases completed. Generation passed 20/20 within 120 seconds (median 1.414 s, p95 1.775 s). Revision failed 0/20 (median 52.609 s, p95 56.435 s): every scored revision recorded empty tool outcomes and the combined reason `fallback or unmet case expectation`. No scored hard-deadline violation was reported. The overall workload failed its independent 19/20-per-operation criterion. The [full per-case output](nfr02-targeted-v3-live-20261216.md) records environment, hashes and every result; it does not determine why tool calls were absent.

The original cheaper workload remains blocked and not passed because its ten D.C. scenarios have no paid admission to reduce. The earlier separately identified targeted-v2 live run failed generation 0/20 and revision 0/20; it remains unchanged. The targeted-v3 generation pass does not replace or prove either prior workload. Final Build and Test approval remains pending.

## 2026-12-16 — Final continuation checks; approval pending

On macOS 26.5.2 arm64 with Python 3.11.15, Node 26.11.1 and npm 11.20.0, using the uncommitted working tree based on `f0e03aeefcfd7cb02ff2d6705abbbef06dada478`:

- Frontend production build passed; 53 tests passed across 15 files. Vite reported a roughly 1.79 MB JavaScript chunk and `use client` notices. The fallback test deliberately logs unavailable WebGL.
- The full Python suite with loopback permission passed: 149 passed, 2 skipped, 1 Starlette/httpx deprecation warning, 23.39 seconds. Backend-domain coverage was 398/423 statements, 94.09%, above the 80% threshold. The skips were the qualified isolated feed and opt-in live model; a separate authorized live-model readiness test passed (1 test, 9.04 seconds). A new cross-session draft-revision regression is included in the 149.
- `ruff check src/backend tests/backend --select F` passed. `npm audit --audit-level=low` and `pip-audit --require-hashes -r requirements.lock` reported no known vulnerabilities after network-authorized reruns; initial sandboxed dependency-audit attempts failed on network access. A limited pattern scan found no matching common private-key, AWS access-key or long `sk-` token patterns in the scanned tracked and non-ignored files; this is not a comprehensive secrets review.
- A separate isolated synthetic TestClient check took one sample each for health, catalog, list and retrieval: idle 1.695, 1.870, 1.977 and 2.006 ms; during one actual model inference with one queued job 1.905, 1.850, 1.793 and 1.903 ms. All returned HTTP 200 and inference overlapped all reads. This is not a network, cold-start, multi-user or saturation benchmark.
- One separate synthetic revision diagnostic, not a scored benchmark case or rerun, fell back in 54.988 seconds with no tool calls. The first model response ended at the length limit and failed proposal-schema validation; a second response also failed proposal validation at `trip`. This observation narrows investigation but does not establish the cause of all 20 scored misses. No product code or frozen benchmark inputs were changed in response.

Original NFR-02 remains blocked, targeted-v2 failed, and targeted-v3 failed overall as detailed above. A qualified private feed, separate fresh-laptop setup, native TLS trust, broader assistive-technology/device review and an observed protected restore drill remain unverified. Current uncommitted files are not established as published submission contents. These results are presented for final Build and Test review; no final approval or Operations activity is inferred.

## 2026-12-16 — Record approval and subsequent diagnostic

The user approved the latest Build and Test results as an accurate record, including failed and unverified checks. This does not pass NFR-02, approve later changes or authorize Operations. A subsequent isolated synthetic revision diagnostic ran the existing code with local Qwen3 4B; it was not a frozen benchmark rerun. The first response used the entire 1,024-token `num_predict` budget, had `done_reason=length`, contained invalid JSON and had zero tool calls (35.992 seconds). The schema-constrained repair used 272 tokens, ended normally, had no tools supplied, and failed Pydantic validation at `trip` with `Select a destination` (20.848 seconds). The request fell back in 56.863 seconds. It reported zero completed repairs because the gateway raised rather than returning the local counter. No raw synthetic request or output was persisted in this record. This reproduces a concrete failure mechanism; the benchmark's aggregate records cannot establish the same individual cause for every scored miss. The [proposed correction plan](../plans/u01-revision-model-correction-plan.md) is pending approval.

## 2026-12-16 — Revision correction Build and Test

The user approved the revision-correction generated code and authorized a new frozen targeted-v3 live benchmark. On macOS 26.5.2 arm64, Python 3.11.15, Node 26.11.1 and npm 11.20.0, with uncommitted changes based on Git HEAD `f0e03aeefcfd7cb02ff2d6705abbbef06dada478`:

- `npm run build` passed (Vite 7.3.8); worker asset was generated. Vite reported ignored `use client` directives and a 1,792.91 kB main chunk warning.
- `npm test -- --reporter=dot` passed 53 tests in 15 files. The WebGL-unavailable fallback test deliberately emitted its diagnostic.
- `env COVERAGE_FILE=/private/tmp/brr-correction-final-coverage PYTHONPATH=src:. PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -rs --cov=backend.domain --cov-fail-under=80 -p no:cacheprovider` passed with loopback permission: **156 passed, 2 skipped, 1 warning in 23.47 seconds**, domain coverage **398/423 statements, 94.09%**. Skips: qualified isolated feed and opt-in live model; warning: Starlette/httpx deprecation. Prior separate real synthetic model diagnostics are described above and are not counted in this run.
- `.venv/bin/ruff check src/backend tests/backend --select F` passed. With network authorization, `npm audit --audit-level=low` reported zero vulnerabilities and `.venv/bin/pip-audit --require-hashes -r requirements.lock` reported no known vulnerabilities. Security and ownership/failure tests executed in the full suite; these checks are not a penetration test.
- A limited non-printing scan of 352 tracked or non-ignored files under 2 MB for private-key delimiters, AWS AKIA-shaped keys and long `sk-` token patterns found zero file/pattern matches. It does not inspect all secret types, ignored files, Git history or files over the limit and is not a complete secrets review.

The [security](security-test-instructions.md) and [end-to-end](e2e-test-instructions.md) instructions distinguish automated checks from actual physical-device, browser trust, accessible technology, protected storage and restore evidence. The user has reviewed UI/UX, but separate-device and full accessibility checks, qualified-feed acceptance, an observed protected restore and cold-start/saturation measurement remain unverified. The working tree is not yet a published final commit. Final results require the user's separate approval; Operations has not started.

### Targeted-v3 after the approved correction

The user-authorized live run used unchanged fixture, catalog and script identities. Preflight: 40 feasible, zero blocked; both warmups passed. All scored cases completed. Generation passed **20/20**, median **1.215 s**, p95 **1.321 s**. Revision passed **20/20**, median **5.809 s**, p95 **5.953 s**, with a successful constraints call in each case. There were no scored hard-deadline violations; exit 0. [Full raw output, hashes and environment](nfr02-targeted-v3-correction-live-20261216.md) are preserved. This is a pass for the separately amended workload, not the original cheaper-swap requirement, which remains blocked and not passed. The first targeted-v3 and targeted-v2 failures remain separate historical observations. This latest Build and Test record awaits user review.

### Final approval

On 2026-12-16T16:49:13Z the user approved these results as an accurate record, expressly including the successful targeted-v3 result, blocked original workload, historical failures and remaining unverified checks. This is not acceptance of those blocked or unverified requirements as passed. The user authorized preparation, commit and push of the submission; no Operations work was authorized. See [audit](../../audit.md).

## 2026-12-16 — Targeted acceptance verification; review pending

Following approval of the corrective verification plan, 20 new isolated synthetic checks were run against HEAD `cf50c3a901a0273ca78adf35ce20a8c1d81380fc`: the first successful run passed 12 checks with one Starlette/httpx deprecation warning, and the second passed seven additional checks with 12 deselected, and a third passed one additional check with 19 deselected; both reported the same warning. An earlier attempt failed during collection because the sandbox denied access to an unrelated `/private/tmp` directory; no test ran in that attempt. Exact commands, code, outputs, environment and scenario scope are in the [targeted verification record](acceptance-targeted-verification-20261216.md).

These focused results do not change the 78-scenario matrix's conservative counts: one Passed, 75 Partially Verified and two Not Tested. They do not establish native trust, a separate fresh Mac, qualified feed, physical restore, broader accessibility or unobserved provider behavior. The original NFR-02 remains blocked; earlier amended workload failures and the corrected amended pass remain recorded separately. The [matrix](acceptance-scenario-matrix.md) links each strengthened clause, and [human instructions](acceptance-human-verification.md) identify outstanding checks. No product code was changed and no Operations work occurred. These results await separate user review as an accurate record; formal acceptance of scenarios is a further team decision.

## 2026-12-16 — Playwright preflight blocked; independent backend checks

The approved Playwright plan stopped before application launch because a Python process was already listening on both loopback addresses at port 8443. It was not stopped, the origin was not changed, and no browser, model or provider was invoked. Six independent isolated synthetic backend/TestClient checks passed with two warnings in 0.34 seconds; their scope, code, commands and warnings are recorded in the [preflight record](acceptance-browser-preflight-20261216.md). These are not browser or production-protection results.

The 78-scenario [matrix](acceptance-scenario-matrix.md) now records two Passed, 74 Partially Verified and two Not Tested: the new synthetic 25-hour service-date and missing-feed_info check supports US-08.3. Formal team acceptance has not been granted. Prior NFR-02 blocking and benchmark failures remain distinct from the corrected amended pass. Native browser trust, separate Mac, physical restore, qualified feed, live-model browser and broader accessibility remain unverified. These results await review; no Operations work started.

## 2026-12-16 — Isolated real-application Playwright continuation; review pending

After port 8443 became free, an isolated export of `cf50c3a` built successfully. Chrome/Playwright exercised the real frontend, FastAPI app, synthetic SQLite and real session flow with synthetic audit/readiness adapters, temporary TLS and a redirected empty feed path. The browser observed a General/D.C. itinerary that retained Cornell University as its starting location (US-01.1 mismatch), six-day field validation, confirmation/save/reopen of one synthetic plan, and responsive initial views. A named-museum request remained running when its browser context closed; the subsequent identical request showed a conflict, and a separate fuller-day request returned an explicit unverified manual-planning fallback. A real local Gateway was configured and its readiness probe passed, but no per-request tool trace was captured. Environment failures, test-script errors, screenshots and exact boundaries are in the [Playwright run record](acceptance-playwright-run-20261216.md).

The [78-scenario matrix](acceptance-scenario-matrix.md) records two Passed, one Failed, 73 Partially Verified and two Not Tested. Not every scenario or planned journey was executed; no complete acceptance claim is made. Production launcher, native TLS trust, Keychain/encryption/audit controls, physical recovery, qualified feed, full accessibility and fresh-Mac checks remain open. Original NFR-02 remains blocked and historical amended failures and the later corrected amended pass remain separate. No product changes or Operations occurred. Results and matrix require separate team review.

### Team decision on the latest results

On 2026-12-16T22:37:17Z, the user stated that the team approves the latest Build and Test results as an accurate record and accepts the current implementation with its documented limitations, including the failed and partially verified scenarios. This decision does not convert failed, partially verified, untested or blocked criteria into passes. The original NFR-02 workload remains blocked and historical failures and the corrected amended pass remain distinct. The exact decision is recorded in the [audit](../../audit.md). No Operations work was started.

## 2026-12-16 — Installation helper command verification; review pending

The approved README Quick Start and dependency helper were generated. On this original Mac, Bash/Zsh syntax and README link/Markdown checks passed, and seven isolated mocked helper behavior checks passed. An actual helper run under host Node 26 rejected the unsupported version before installation. In a disposable clean checkout, the first real dependency attempt failed because the sandbox could not resolve PyPI; a network-authorized retry with Python 3.11.15 and Node 22.24.0 installed the hash-locked Python dependencies and npm lockfile packages, built the frontend and imported `cryptography` 51.0.1. Vite's `use client` and large-chunk warnings remain; npm's automatic audit reported zero vulnerabilities. Exact scope and remaining failure cases are in the [implementation review](../u01/code/installation-helper-review.md).

This was not a second-Mac installation or protected runtime, Keychain, TLS, browser or launch test. The reported second-Mac `ModuleNotFoundError` remains unresolved until the user retests and reports the result. The original blocked NFR-02 workload and prior acceptance results remain unchanged. Generated implementation and these verification results require separate review; Operations has not started.

### Installation implementation approval and results review

On 2026-12-16T22:51:26Z the user approved the README and dependency helper implementation and requested Build and Test review. The recorded command checks above, including the initial sandbox DNS failure and Vite warnings, are presented for review as actual observations, not a second-Mac or protected-runtime pass. Further helper failure cases and the user's second-Mac retest remain open. No separate Build and Test approval is inferred. See the [audit](../../audit.md).

### Installation command-check record approval

On 2026-12-16T22:53:21Z, the user approved the presented Build and Test results and publication request. This is approval of the record, including the sandbox DNS failure, warnings and open checks, not evidence of a successful second-Mac retest or protected launch. See the [audit](../../audit.md).

## 2026-12-16 — User-confirmed second-Mac installation and launch; review pending

On 2026-12-16T23:11:03Z the user confirmed that they tested the revised installation instructions on a separate Mac and successfully launched BigRedRoutes. This is a **user-confirmed fresh-device observation**; the assistant did not observe the run. The user did not provide the date of the test, tester identity, exact revision, hardware/OS or runtime versions, whether the Mac had prior BigRedRoutes state, commands and intermediate results, or browser trust and security-control observations. Do not infer those details, a fresh provisioning path, individual test passes, native TLS trust or a proven cause of the earlier `cryptography` exception. The earlier failure and prior test records remain unchanged.

This observation improves evidence for installation and launch on another device but does not establish every clause of any full acceptance scenario. The [matrix](acceptance-scenario-matrix.md) retains two Passed, one Failed, 73 Partially Verified and two Not Tested. The original NFR-02 remains blocked, historical failures remain recorded, and qualified-feed, protected-restore, native browser-trust and broader accessibility checks remain unverified. See the [audit](../../audit.md) for the user's exact confirmation. This updated record awaits user approval before commit or push; Operations has not started.

### Approval of the updated second-Mac record

On 2026-12-16T23:12:56Z the user approved these updated Build and Test results, including the user-confirmed successful second-Mac launch and documented limitations, and authorized publication and remote verification. This approval does not supply the unreported test details or change the status of failed, partial or untested acceptance scenarios. The exact response is in the [audit](../../audit.md).
