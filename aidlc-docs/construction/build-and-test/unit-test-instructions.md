# Unit tests

Activate the virtual environment and set `PYTHONPATH="$PWD/src:$PWD"`. Run `npm test` and `python -m pytest -q --cov=backend.domain --cov-fail-under=80`. For the locally qualified feed check, supply `BRR_TEST_INDEX` pointing to the isolated local feed index. Do not add the feed to the repository. The current run passed six frontend tests and 53 Python tests with one live-model test skipped. Domain coverage was 89.02%. FastAPI emitted a TestClient deprecation warning.
