import json
from datetime import date
from backend.sources import intercity

def query():
    return intercity.JourneyQuery(origin="Ithaca", destination="New York", travel_date=date(2026,12,15), earliest="09:00")

def test_missing_key_is_explicit(monkeypatch):
    monkeypatch.delenv("TRIP_TOPOLOGY_KEY", raising=False)
    monkeypatch.setattr(intercity, "provider_key", lambda: "")
    assert not intercity.journeys(query())["available"]

def test_multimodal_scheduled_journey_is_bounded_and_attributed(monkeypatch):
    class Response:
        status_code = 200
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def raise_for_status(self): pass
        def iter_bytes(self):
            yield json.dumps({"data": [{"departure":"2026-12-15T10:00:00-05:00", "arrival":"2026-12-15T14:00:00-05:00", "legs": [{"mode":"bus", "label":"Bus 1", "from":{"place_id":"Ithaca"}, "to":{"place_id":"SYR"}}, {"mode":"air", "label":"Flight 2", "from":{"place_id":"SYR"}, "to":{"place_id":"JFK"}}]}]}).encode()
    monkeypatch.setenv("TRIP_TOPOLOGY_KEY", "test-secret")
    monkeypatch.setattr(intercity.httpx, "stream", lambda *args, **kwargs: Response())
    result = intercity.journeys(query())
    assert result["available"]
    assert [x["mode"] for x in result["results"][0]["legs"]] == ["bus", "air"]
    assert "test-secret" not in json.dumps(result)
