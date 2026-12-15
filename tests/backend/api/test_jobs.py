from tests.backend.api.test_sessions import client
from tests.backend.strategies import trip


def test_cancel(isolated):
    c = client(isolated)
    assert c.get("jobs/unknown").status_code == 404
    key = c.post("planning-jobs", json=dict(trip=trip().model_dump(mode="json"))).json()["job"]
    assert c.delete("jobs/" + key).json()["state"] == "cancelled"
