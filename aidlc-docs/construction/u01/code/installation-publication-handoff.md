# Installation correction — publication handoff

**Status:** The user approved the README/helper implementation, the Build and Test record and the publication request. The second-Mac retest remains pending. Publication and remote verification are not asserted until observed.

## Intended contents

- `README.md` and `scripts/install_dependencies.sh`: beginner Quick Start and scoped dependency/build helper.
- `aidlc-docs/audit.md`, `aidlc-docs/aidlc-state.md`, `aidlc-docs/construction/build-and-test/build-and-test-summary.md`: request, approvals, actual observations, warnings and current gates.
- `aidlc-docs/construction/u01/code/installation-helper-review.md` and `aidlc-docs/construction/plans/u01-second-mac-installation-correction-plan.md`: implementation, tests, limits and approved plan.
- Existing uncommitted acceptance evidence from the preceding approved workflow: the 78-scenario matrix, human verification and targeted test records, blocked preflight and Playwright run, their two plans, and five reviewed synthetic screenshots under `aidlc-docs/construction/build-and-test/screenshots/`. These preserve the earlier accepted current implementation and documented scenario limitations.
- This handoff.

The published base is commit `cf50c3a901a0273ca78adf35ce20a8c1d81380fc`. Recheck actual `git status`, the staged diff, remote main and artifact paths immediately before any subsequently authorized publication. Do not include `.venv`, `node_modules`, local databases, secrets, real itineraries, Keychain material, certificates or restricted transit feeds.

## Review and open checks

The [implementation review](installation-helper-review.md) records a successful real locked dependency install/build in a disposable checkout on the original Mac after a sandbox DNS failure, along with seven mocked failure-path checks and warnings. It does not establish a complete helper failure matrix or a fresh-Mac installation, native browser trust or protected launch. The user's second-Mac `cryptography` failure remains unverified as resolved. The user approved the [Build and Test summary](../../build-and-test/build-and-test-summary.md) as the presented record; the second-Mac retest remains open.

The current [acceptance matrix](../../build-and-test/acceptance-scenario-matrix.md) keeps two Passed, one Failed, 73 Partially Verified and two Not Tested; team acceptance of the current implementation did not convert those evidence statuses to passes. The original NFR-02 workload remains blocked; historical benchmark failures and the corrected amended pass are preserved.

The changed-file scan before preparation found no matches for four common key/token patterns and no paths outside the README, helper and AI-DLC documentation. This is a limited check, not a comprehensive private-data, image-rights, license or Git-history review. Inspect the exact final staged contents and any newly supplied data before publication. The prior committed audit is preserved as an exact prefix. No Operations work has started.
