# Automated checks

Follow [build instructions](build-instructions.md) first so the release tests can inspect the built frontend. In the activated environment run the following from the repository root.

~~~sh
npm test
python -m pytest -q -rs --cov=backend.domain --cov-fail-under=80
~~~

The optional `BRR_TEST_INDEX` must reference an isolated qualified local feed database. Leave `BRR_LIVE_MODEL` unset during the ordinary suite. Run the registered tool probe separately. Compare results with the [dated test record](build-and-test-summary.md#section-a-corrections) and record actual skips, warnings and coverage. Never count a separate live probe as part of the ordinary run.
