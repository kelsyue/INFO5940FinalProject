# Code Generation review

## Current review · December 15, 2026

Commit 8e538f8 corrects provisional preferences, protected stop counts, bounded venue lookup, release staging and performance preflight. See the [test summary](../../build-and-test/build-and-test-summary.md) and [coverage map](coverage-map.md) for actual evidence. Historical machine and availability statements below describe earlier runs.

## Earlier implementation record

The generated implementation includes the React workspace, FastAPI API, bounded jobs, structured planner, local catalog, TCAT importer, protected storage, recovery, model gateway, operator scripts and tests. The full inventory is listed in the approved plan. Code review and formal Build and Test remain open.

Preliminary checks on December 14, 2026 used isolated data. The frontend build succeeded and six frontend tests passed. Python had 53 passing and one skipped when the locally qualified TCAT index was supplied. A subsequent default run had 52 passing and two live checks skipped. Planner-domain coverage was 89%. npm audit and pip-audit reported no known vulnerabilities. FastAPI emitted a TestClient deprecation warning.

The public TCAT archive was used locally with permission and excluded from the repository. Its reviewed service interval ends December 19, 2026. Terminal walks and interchange minima are unverified. A future feed requires fresh mapping.

Outstanding work before claiming acceptance:
- Ollama and qwen3:4b are unavailable on this Mac. Real tool calling, normal-language interpretation and the 40-case latency benchmark remain unverified.
- Encrypted volume, Keychain, append-only audit ACL, trusted local TLS, launcher, restore and release switching have not been exercised on the actual Mac. Setup scripts require an operator review and a disposable end-to-end trial. In particular, verify macOS Keychain access and certificate trust semantics before use.
- The generated coverage map identifies candidate evidence, not 72 passing acceptance results. Several property obligations and manual accessibility checks remain open. No claim of full rubric compliance is supported yet.
- The generated planner can ask users to narrow a large search. Transport remains direct schedule examples with unknown transfer feasibility. Venue calendars are limited. The wider-scope revision implementation permits a defined subset of trip fields.
- A presentation, live demonstration, public repository verification and peer evaluations still require the team. Nothing was committed or published.

Review the generated code and this report before approving Build and Test. Stop before Operations.

## Later status · December 14, 2026

The team approved generated code and requested Build and Test. Subsequent implementation and verification are recorded in the build-and-test summary. The earlier paragraphs describe the state at generation review and should not be read as the current installation or approval status. Acceptance and rubric completeness remain unverified.

## Affected-file submission-readiness continuation

The approved continuation adds separate outbound/return source queries and explicit source-labeled arrival/departure anchors, buffered destination-local window validation and a preview, reviewable model interpretation, and a single-day add-place proposal that preserves existing visits and other days. The supported model tool interaction remains unproven in a real demo: one live request returned no tool calls. The current implementation stores the confirmed timestamp and provider label, not a full persisted provider journey snapshot. Live return coverage, full natural-language intent recognition, and fresh browser acceptance remain unverified. See the latest Build and Test entry; this section is not a claim of complete acceptance.
