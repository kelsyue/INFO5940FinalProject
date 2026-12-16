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

## Prerequisites

- macOS with FileVault enabled, Python 3.11 with pip, Node.js 22 with npm, Git, and a modern browser.
- Network access to install dependencies; Ollama and its model are needed for assistant features. No cloud model API key is required.
- An administrator to help establish the protected audit log during first-time setup. The [operator guide](docs/operator-guide.md) describes storage, Keychain, certificate, and release requirements.

## Installation

Clone the repository, open a terminal in its root, and run:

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

Activate the environment and repeat the two exports in each new terminal. The environment check reports available tools; it does not provision the Mac.

### Local assistant

Install and open [Ollama for macOS](https://ollama.com/download/mac), then pull the model:

```sh
ollama pull qwen3:4b
ollama list
```

If Ollama is installed but its command is unavailable, run `export PATH="/Applications/Ollama.app/Contents/Resources:$PATH"`. Start Ollama before using assistant features. Keep it on localhost. The operator guide describes optional journey-provider and transit-feed configuration; without those integrations, use the available provider links and manual travel times.

## First-time setup and launch

First check for an existing installation from the activated environment:

```sh
python scripts/verify_runtime.py
```

If it reports `Storage and certificate checks passed`, reuse the existing setup. If verification fails, follow [existing or interrupted setup](docs/operator-guide.md#existing-or-interrupted-setup) and preserve existing workspace and certificate data. For a genuinely new installation, complete [first setup](docs/operator-guide.md#first-setup-after-operator-approval), including administrator-assisted audit setup, encrypted storage, Keychain, certificate trust, and runtime verification. Run each provisioning step separately and stop on failure. A fresh-Mac walkthrough remains unverified.

Once setup passes, stage and select a release with the app stopped. Use a new, unused directory for each build:

```sh
RELEASE="$HOME/Library/Application Support/BigRedRoutes/releases/candidate-$(git rev-parse --short HEAD)"
python scripts/build_release.py "$RELEASE"
python scripts/switch_release.py "$RELEASE"
python scripts/launch.py
```

For later launches, activate the environment and run `python scripts/launch.py`. The launcher opens `https://localhost:8443` with a short-lived, one-use sign-in credential. Keep the launch URL private. Sign out and stop the terminal process with Control-C. See [release instructions](docs/operator-guide.md#optional-feed-and-release) for updates and optional feed import.

## Using BigRedRoutes

1. Choose General or Cornell mode, a destination and dates, and enter travelers, daily budget, interests, pace, and available hours.
2. Use **Choose places** to explore or search; select places you want to include. Bookmarks last for the current session.
3. Use **Plan route** to generate an itinerary, then inspect travel estimates, breaks, sources, and gaps alongside the map.
4. In **Review and save**, inspect the plan and save it. Reopen saved trips through the profile menu. Eligible single-day plans support stop reordering, removal, and additions through validated revision flows.

For example, create a one-day General trip to Washington, D.C., choose Architecture, Balanced pace, one adult, a $75 daily budget and a $25 food allowance, and keep the 45-minute break. After saving, ask the assistant: “Add the National Museum of Natural History to my day.” Review the source and proposed schedule changes, then confirm only if the result fits. If a request fails or cannot fit, use direct place selection or adjust the constraints. See [demo scenarios](docs/demo-scenarios.md) for more examples.

## Troubleshooting

- **Setup verification fails:** Follow the [existing setup checks](docs/operator-guide.md#existing-or-interrupted-setup); a failed check does not establish that the workspace is absent. Do not recreate or delete existing storage, certificates, or Keychain items to retry.
- **Assistant unavailable:** Check that Ollama is running locally and `ollama list` includes `qwen3:4b`. Restart the launcher after resolving the issue; structured planning remains available.
- **Launch fails or sign-in expires:** Check the selected release, workspace, audit permissions, certificate, and port 8443. Restart the launcher for a fresh credential. Never bypass a browser certificate warning.
- **No journey or transit results:** Provider coverage and optional configuration vary. Use the provider links and check schedules independently. See [data sources](docs/data-sources.md) and the [operator guide](docs/operator-guide.md#optional-scheduled-journey-service).

## Architecture

The React/TypeScript frontend provides the map, place discovery, itinerary review, and assistant controls. A local Python/FastAPI backend coordinates planning, validates model suggestions, manages optional source and routing adapters, and stores confirmed plans in the encrypted workspace. Ollama serves the model on loopback. External place, map, and optional journey providers are separate dependencies; their results are subject to availability and source quality. See the [application design](aidlc-docs/inception/application-design/application-design.md) and [technical environment](docs/technical-environment.md) for component boundaries and safeguards.

## Limitations and verification

- Hours, fees, transit, and online place data may be incomplete or stale. Map lines are approximate; transport and lodging are excluded from food and admission estimates. The app does not book tickets or guarantee connections.
- The original NFR-02 benchmark is **blocked and not passed**. Targeted-v2 failed, and an earlier targeted-v3 run failed revision. The corrected, separately amended targeted-v3 workload passed 20/20 generation and 20/20 revision; it does not establish the original requirement.
- Fresh-Mac setup, native browser trust, a qualified live feed, a protected restore drill, and broader accessibility/device checks remain unverified. Model results and schedule feasibility can vary; interpretation of “fun” remains unverified.

The [Build and Test record](aidlc-docs/construction/build-and-test/build-and-test-summary.md) contains the full results, failures, skips, environment, and evidence; the [coverage map](aidlc-docs/construction/u01/code/coverage-map.md) maps stories and requirements to evidence and gaps.

## Project documentation

- [Requirements](aidlc-docs/inception/requirements/requirements.md), [user stories](aidlc-docs/inception/user-stories/stories.md), and [personas](aidlc-docs/inception/user-stories/personas.md)
- [Application design](aidlc-docs/inception/application-design/application-design.md), [unit of work](aidlc-docs/inception/application-design/unit-of-work.md), [dependencies](aidlc-docs/inception/application-design/unit-of-work-dependency.md), and [story map](aidlc-docs/inception/application-design/unit-of-work-story-map.md)
- [AI-DLC state](aidlc-docs/aidlc-state.md), [execution plan](aidlc-docs/inception/plans/execution-plan.md), and [audit](aidlc-docs/audit.md)
- [Operator guide](docs/operator-guide.md), [data sources](docs/data-sources.md), [vision](docs/vision.md), and [technical environment](docs/technical-environment.md)
- [Build and Test evidence](aidlc-docs/construction/build-and-test/build-and-test-summary.md), [coverage map](aidlc-docs/construction/u01/code/coverage-map.md), [final submission evidence](docs/final-submission-evidence.md), and [historical rubric checklist](docs/rubric-checklist.md)
- [Illustrative examples](examples/README.md), [AI-DLC runbook](docs/ai-dlc-runbook.md), and [v1.0.1 installer](scripts/install-aidlc-v1.0.1.sh)
