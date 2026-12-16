from tests.backend.api.test_sessions import client
from tests.backend.strategies import trip


def test_cancel(isolated):
    c = client(isolated)
    assert c.get("jobs/unknown").status_code == 404
    key = c.post("planning-jobs", json=dict(trip=trip(travel_origin="Ithaca").model_dump(mode="json"))).json()["job"]
    assert c.delete("jobs/" + key).json()["state"] == "cancelled"


def test_new_plan_requires_explicit_budget_travelers_and_origin(isolated):
    c = client(isolated)
    body = trip().model_dump(mode="json")
    body.pop("budget")
    body.pop("adults")
    result = c.post("planning-jobs", json={"trip": body})
    assert result.status_code == 422
    assert {entry["loc"][-1] for entry in result.json()["detail"]} == {"budget", "adults", "travel_origin"}
