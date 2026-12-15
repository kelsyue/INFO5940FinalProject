import os, pytest
from pathlib import Path
from tests.backend.strategies import trip
from backend.orchestration.planning import lookup


@pytest.mark.skipif(
    not os.getenv("BRR_TEST_INDEX"), reason="Requires qualified local isolated index"
)
def test_schedule():
    path = Path(os.environ["BRR_TEST_INDEX"]).resolve()
    t = trip(mode="Cornell", city="NYC", campus="North", terminal="Commons")
    assert "service 2026-12-14" in lookup(t, path)["connection"]
    assert "feed" not in lookup(t.model_copy(update={"start": t.start.replace(day=23)}), path)
