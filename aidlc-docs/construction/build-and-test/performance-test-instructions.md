# NFR-02 timing qualification

Use the approved Mac and [workload definition](../u01/nfr-requirements/nfr-requirements.md#scored-workload). Record the host, catalog version, input hashes and commit. Activate Python and export PYTHONPATH as in the build instructions.

1. Run `python scripts/benchmark.py` without a model. It checks the frozen 40 cases with structured requests. A blocked run exits nonzero and has no score. Ten D.C. savings cases are currently infeasible. Resolve that design issue with the team before scoring. Use reviewed source data and preserve earlier runs.
2. Once all 40 are feasible, start local Ollama with qwen3:4b and run `BRR_LIVE_MODEL=yes python -m pytest -q tests/integration/test_model_live.py::test_model`. This checks only ping readiness.
3. Run `python scripts/benchmark.py --live` for separate unscored warm-ups and the frozen 20 generation and 20 revision requests. Retain every attempt. Generation expects a changed pace pending the traveler’s review. D.C. revisions require lower costs with protection. Cornell NYC revisions require a targeted change with confirmed travel anchors and unaffected days preserved.
4. Keep both operation counts, miss reasons, sample sizes, medians and nearest-rank p95. Each operation needs at least 19 of 20 valid results in 120 seconds. Any 150-second hard-limit violation fails independently. Report cold and saturated trials separately. Independently measure health, catalog, list and retrieval against two seconds at idle and under load. No timed claim follows from preflight or one successful model request.
