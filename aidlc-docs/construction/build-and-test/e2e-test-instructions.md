# End-to-end test instructions

Use synthetic data and an isolated test environment. From the activated repository root with `PYTHONPATH="$PWD/src:$PWD"`, run:

```sh
.venv/bin/python -m pytest -q -rs tests/integration/test_api_journeys.py tests/integration/test_online_journey.py tests/integration/test_faults.py
npm test -- --reporter=dot
```

These automated API and component checks do not establish a rendered, physical-device journey. For a separate Mac and browser, follow the [verification handoff](../../../docs/submission-verification-handoff.md#fresh-mac-browser-trust-and-user-journey): create a synthetic trip, validate incomplete inputs, preview, review, save and reopen, exercise keyboard/VoiceOver and record browser trust and map behavior. Preserve failures and skips; do not record launch tokens or private data. The previous user UI/UX approval is scoped evidence, not a substitute for each unobserved check.
