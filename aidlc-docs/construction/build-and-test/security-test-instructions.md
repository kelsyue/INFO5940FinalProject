# Security test instructions

Run from the project root in the activated environment, with `PYTHONPATH="$PWD/src:$PWD"`. These checks are part of Build and Test and do not certify the security of the deployment or live Mac.

```sh
.venv/bin/ruff check src/backend tests/backend --select F
npm audit --audit-level=low
.venv/bin/pip-audit --require-hashes -r requirements.lock
.venv/bin/python -m pytest -q tests/backend/api tests/backend/storage tests/backend/lifecycle tests/backend/tools tests/integration/test_api_journeys.py tests/integration/test_faults.py
```

Dependency audits require network access to their services. Inspect authentication, authorization, cross-session ownership, mutation protection, input validation, grounded tools and failure handling in the individual test results; a suite count alone does not prove every security requirement. The limited pattern scan described in the dated Build and Test record does not replace a complete private-data, secret, license or history review. Do not print suspected secrets in reports.

A machine owner or authorized operator must separately verify actual Keychain protection, encrypted-volume identity, local TLS trust, append-only audit permissions and protected recovery on disposable resources as described in [operator guide](../../../docs/operator-guide.md) and [verification handoff](../../../docs/submission-verification-handoff.md). These checks must not delete or overwrite real user data.
