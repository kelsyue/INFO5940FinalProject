import os, pytest
from backend.model.gateway import Gateway


@pytest.mark.skipif(os.getenv("BRR_LIVE_MODEL") != "yes", reason="Requires authorized local model")
def test_model():
    g = Gateway()
    g.probe()
    assert g.ready
