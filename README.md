# BigRedRoutes

BigRedRoutes helps travelers revise a day without losing the places they want to keep. It runs on one Mac. **OpenAI Codex** generated the application under **AWS AI-DLC v1.0.1**. **Qwen3 4B** runs locally through Ollama as the traveler’s assistant.

## Why we built BigRedRoutes

A Cornell student can have a free afternoon on the calendar and still miss the last museum entry. Getting from campus to a departure point, boarding, arriving and taking a lunch break all consume time. Cornell mode adds academic dates and campus departure context. General mode works without campus questions. Neither mode books tickets or guarantees a connection.

A request like “Add the National Museum of Natural History and keep my stops” combines a name with a constraint. The model can interpret supported preferences and select a place from a bounded tool result. The server requires a returned ID for a model addition. It checks the proposed schedule against time, source, cost, uniqueness and protection rules. Review the differences before confirming a save. If a request fails, select a place directly or change the constraints. A successful lookup can still produce an infeasible plan.

The app supports one to five days, one to four adults and daily budgets of $25–$300 per adult. NYC and Washington, D.C. have local catalogs. Online search can discover other destinations. Coverage, hours and costs vary. New plans use bounded search with meal breaks, travel estimates and pace rests. Some dates can remain empty. Estimated transit options do not certify a connection. Food and admission estimates exclude transportation and lodging.

The React and TypeScript UI talks to a local Python FastAPI service over HTTPS. The backend coordinates model jobs, validates drafts and stores confirmed plans in a protected workspace. Optional online lookups and map tiles send relevant queries or coordinates to providers. The model runs on loopback. No cloud model key is required.

The interface uses Choose places, Plan route, and Review and save beside a persistent map, with Saved in the profile menu. Within a single day, saved trips and eligible unsaved previews support server-validated stop reordering and removals; eligible additions use the revision flow. Review the candidate before confirming a save. Bookmarked places are session-only, map lines are approximate, and persistent trip names and arbitrary stop-time editing remain unsupported. The user reported manually reviewing and approving the updated UI/UX on December 16; the separately scoped non-UI code and subsequent test record were also reviewed as documented in the audit.

## Team and collaboration

| Full name | Cornell NetID | Responsibility |
|---|---|---|
| Ananya Jajodia | aj477 | Repository maintenance, AI-DLC session operator |
| Sarah Park | sp2227 | Product/UX, user stories, accessibility |
| Dyllan Hofflich | drh253 | Transport integrations and data verification |
| Kelly Yue | ky387 | Architecture, test plans, consistency review |

The team reviewed inputs together over Zoom and chose one shared workflow with a designated driver. During Construction the team supplied design answers, revised the local logging approach, and questioned whether a valid but short day met travelers’ needs. The [audit](aidlc-docs/audit.md) records the decisions and authorizations. The [current state](aidlc-docs/aidlc-state.md) distinguishes baseline approval from later review work.

## Install and test

Use macOS, Python 3.11 with pip, Node 22 with npm, Git and a modern browser. Run from the project root in an ordinary Terminal session. Start with a clean checkout containing `src/`, `tests/` and both lockfiles. Record the commit printed below. Installation requires network access to the package registries.

~~~sh
git rev-parse --short HEAD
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

Build first so the release test can inspect `dist/`. In a new terminal repeat the activation and exports. The normal suites skip the optional real-feed and live-model checks unless configured. See [test evidence and limits](aidlc-docs/construction/build-and-test/build-and-test-summary.md).

### Set up the local model

Install and open [Ollama for macOS](https://ollama.com/download/mac). If the app is installed but its CLI is missing from your shell, add it with `export PATH="/Applications/Ollama.app/Contents/Resources:$PATH"`. Keep it on localhost. If the service is stopped, start `ollama serve` in another terminal. Run these commands once it is ready.

~~~sh
ollama pull qwen3:4b
ollama list
BRR_LIVE_MODEL=yes python -m pytest -q tests/integration/test_model_live.py::test_model
~~~

This probe checks the registered ping call. It cannot establish that a user request will succeed. Structured planning remains available without a model. No API key is needed for local planning. Optional intercity results use a privately configured `TRIP_TOPOLOGY_KEY` or the user’s own Keychain entry. With no key, use provider links and manual travel times. TCAT schedules and local NYC routing need separately authorized data. Do not copy another user’s credentials, workspace, feed or certificates.

### Start the app

Check whether this Mac is already set up before provisioning. From the activated checkout, run:

~~~sh
python scripts/verify_runtime.py
~~~

If it prints `Storage and certificate checks passed`, skip `create`, `issue`, `trust` and `activate`. If a release is already selected, start it with `python scripts/launch.py`; stage a release below only for a first release or an update. Runtime verification does not check the selected release or browser trust.

If verification fails, follow [existing or interrupted setup](docs/operator-guide.md#existing-or-interrupted-setup) before retrying provisioning. A failed check does not mean the workspace is absent. For a genuinely new installation, follow [one-time Mac setup](docs/operator-guide.md#first-setup-after-operator-approval) through `verify_runtime.py`. It covers FileVault checks, administrator-assisted append-only logging, a new encrypted volume, Keychain and local certificate trust. The locked build and tests above can run before provisioning. Feed import is optional.

With the app stopped, stage a fresh release after successful checks. Use an unused directory name on every staging run. The switch changes the selected local release.

~~~sh
RELEASE="$HOME/Library/Application Support/BigRedRoutes/releases/candidate-$(git rev-parse --short HEAD)"
python scripts/build_release.py "$RELEASE"
python scripts/switch_release.py "$RELEASE"
python scripts/launch.py
~~~

For subsequent starts use `python scripts/launch.py` from the activated checkout. The launcher runs the selected release and opens the browser at `https://localhost:8443` with a one-time login. Keep that URL private. A new build alone does not switch releases. If startup fails, check the active manifest, certificate, protected audit file, workspace and port 8443. Sign out and stop the terminal process with Control-C.

### Try a real request

Create a one-day General D.C. trip for **January 9, 2027**. Choose Architecture only, Balanced pace, 9 a.m.–6 p.m., one adult, a $75 daily budget and $25 food allowance. Keep the 45-minute break. Save the initial trip, then ask “Add the National Museum of Natural History to my day.” Inspect the tool activity, source and schedule difference; if feasible, confirm and reopen the saved trip. Otherwise keep the original and review the explanation.

On December 16, 2026, one synthetic API trial using the bundled catalog and local Qwen3 4B produced a grounded preview for this date, confirmed and saved it, and reopened the identical five-stop plan. The catalog's museum source was last checked December 14, 2026; this trial did not independently verify future opening hours or native browser trust. Confirm current hours with the venue. Model output and feasibility can vary.

## Verification status

The recorded tests ran on a working tree based on `f0e03ae`; verify the submitted revision and its contents before relying on the remote. The latest frontend build passed with **53 tests**; the latest full Python suite passed **156 tests**, with **two skips**, one deprecation warning and **94.09%** backend-domain coverage. A separate live-model readiness test passed; the qualified transit-feed test remains unrun. The build reported a large JavaScript chunk. Tests used this Mac; a separate fresh-laptop installation remains unverified. See the [audit](aidlc-docs/audit.md) for the exact scope and timing of these checks.

The user approved the earlier model-reliability code, readable-changes fix and unused-import cleanup, and reviewed those earlier test results as an accurate record. The user has now reported manual review and approval of the updated UI/UX. The user separately authorized the presented non-UI generated code and approved the preceding Build and Test results as an accurate record, including failures; the revision correction was separately approved, and the subsequent Build and Test results were approved as an accurate record, including blocked and unverified checks. Understanding of “fun” remains unverified.

The original NFR-02 workload is **blocked and not passed**: ten D.C. cheaper-swap cases have no paid admission to reduce, and no original timed cases were scored. The separately amended targeted-v2 workload failed **0/20 generation and 0/20 revision**. The earlier targeted-v3 run passed generation **20/20** but failed revision **0/20**. After the approved correction, a separately recorded targeted-v3 run passed **20/20 generation and 20/20 revision**. Neither amended workload establishes the original cheaper-swap requirement. Native browser trust, broader accessibility, a separate fresh-Mac setup, a qualified live feed and the restore drill remain unverified. See the [Build and Test record](aidlc-docs/construction/build-and-test/build-and-test-summary.md) and [coverage map](aidlc-docs/construction/u01/code/coverage-map.md). Build and Test is the course stopping point; no Operations work is claimed.

## Documents and examples

- [`aidlc-docs/aidlc-state.md`](aidlc-docs/aidlc-state.md) — current stage and pending gates.
- [`aidlc-docs/inception/application-design/unit-of-work.md`](aidlc-docs/inception/application-design/unit-of-work.md) — U01, seven work packages, responsibilities and planned code layout.
- [`aidlc-docs/inception/application-design/unit-of-work-dependency.md`](aidlc-docs/inception/application-design/unit-of-work-dependency.md) — dependency matrix and integration checkpoints.
- [`aidlc-docs/inception/application-design/unit-of-work-story-map.md`](aidlc-docs/inception/application-design/unit-of-work-story-map.md) — full story/requirement/extension ownership map.
- [`aidlc-docs/inception/plans/unit-of-work-plan.md`](aidlc-docs/inception/plans/unit-of-work-plan.md) — approved decomposition and completed generation/final-approval checklist.
- [`aidlc-docs/inception/application-design/application-design.md`](aidlc-docs/inception/application-design/application-design.md) — approved consolidated design, links to all five design artifacts, traceability and extension review.
- [`aidlc-docs/inception/plans/application-design-plan.md`](aidlc-docs/inception/plans/application-design-plan.md) — approved design choices/background-job approach and generation checklist.
- [`aidlc-docs/inception/plans/execution-plan.md`](aidlc-docs/inception/plans/execution-plan.md) — approved lifecycle stage decisions, remaining artifacts and the stop before Construction.
- [`aidlc-docs/inception/plans/story-generation-plan.md`](aidlc-docs/inception/plans/story-generation-plan.md) — approved story approach and completed generation/approval checklist.
- [`aidlc-docs/inception/user-stories/stories.md`](aidlc-docs/inception/user-stories/stories.md) — 24 initial stories plus US-25 and US-26 for discovery and routing.
- [`aidlc-docs/inception/user-stories/personas.md`](aidlc-docs/inception/user-stories/personas.md) — four traveler archetypes and supporting local-operator role.
- [`aidlc-docs/inception/plans/user-stories-assessment.md`](aidlc-docs/inception/plans/user-stories-assessment.md) — why this project needs stories and personas.
- [`aidlc-docs/inception/requirements/requirements.md`](aidlc-docs/inception/requirements/requirements.md) — approved requirements, including the local encrypted latest-state backup policy.
- [`aidlc-docs/audit.md`](aidlc-docs/audit.md) — actual workflow request, actions and subsequent decisions.
- [`aidlc-docs/inception/requirements/requirement-verification-questions.md`](aidlc-docs/inception/requirements/requirement-verification-questions.md) — initial team verification answers.
- [`aidlc-docs/inception/requirements/requirements-clarification-questions.md`](aidlc-docs/inception/requirements/requirements-clarification-questions.md) — recorded follow-up details and enabled-extension decisions.
- [`aidlc-docs/inception/requirements/requirements-final-clarification-questions.md`](aidlc-docs/inception/requirements/requirements-final-clarification-questions.md) — recorded meeting/model responses and explicit single-laptop scope change.
- [`docs/vision.md`](docs/vision.md) — product vision, users, requirements seed, feature scope, scenarios and risks.
- [`docs/technical-environment.md`](docs/technical-environment.md) — languages/frameworks, data models, bounded LLM tool use, source-refresh policy, prohibited libraries, security, tests, sample API design.
- [`docs/data-sources.md`](docs/data-sources.md) — **source-by-source feasibility matrix** and official source links for Cornell, TCAT, OurBus, C2C, ITH and places.
- [`docs/demo-scenarios.md`](docs/demo-scenarios.md) — NYC, DC, February Break and missing-schedule examples with expected safe behavior.
- [`docs/team-review-worksheet.md`](docs/team-review-worksheet.md) — real meeting questions; **not an AI-DLC audit**.
- [`docs/ai-dlc-runbook.md`](docs/ai-dlc-runbook.md) — official v1.0.1 setup, suggested first prompt, review gates and GitHub submission.
- [`docs/rubric-checklist.md`](docs/rubric-checklist.md) — historical midterm checklist only.
- [`examples/`](examples/) — endpoint, deterministic function and pytest examples required by the technical-environment input. **Illustrative examples, separate from the application.**
- [`scripts/install-aidlc-v1.0.1.sh`](scripts/install-aidlc-v1.0.1.sh) — installer for **official** AWS v1.0.1 rules on macOS/Linux (Codex by default).

## Official links

- [AWS AI-DLC v1.0.1 release](https://github.com/awslabs/aidlc-workflows/releases/tag/v1.0.1) and [v1.0.1 instructions](https://github.com/awslabs/aidlc-workflows/blob/v1.0.1/README.md)
- [Cornell Registrar 2026–27 calendar](https://registrar.cornell.edu/calendars-exams/academic-calendar/2026-2027)
- [TCAT GTFS feed listing](https://www.transit.land/data/feeds/f-dr997-tompkinsconsolidatedareatransit)
- [OurBus Ithaca–NYC](https://www.ourbus.com/routes/ithaca-to-nyc)
- [Cornell C2C official schedules](https://www.fcs.cornell.edu/departments/transportation-delivery-services/campus-campus-bus-service/c2c-departure-schedule-stop-locations)
- [Ithaca Airport flight status](https://www.flyithaca.com/flights)

**Integrity note:** Inception approvals and the explicit stop before Construction are recorded in the audit. The examples are illustrative. Product code and isolated checks exist. The corrected application was pushed to main and cloned without credentials. The recorded path covers one protected launch on the original Mac. See the [timed demo script](reports/chrome-demo-script.md) and [presentation updates](reports/presentation-handoff.md). Video hosting, Canvas submission and individual evaluations are separate team tasks.
