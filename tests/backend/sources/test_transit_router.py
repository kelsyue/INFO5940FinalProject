from datetime import date
from backend.sources.transit_router import TransitRequest, routes

def test_unconfigured_router_and_out_of_coverage(monkeypatch):
    request = TransitRequest(from_lat=40.7, from_lon=-74, to_lat=40.8, to_lon=-73.9, departure_date=date(2027, 1, 2), departure_time="10:00", timezone="America/New_York")
    monkeypatch.delenv("BRR_OTP_ENABLED", raising=False)
    assert routes(request)["available"] is False
    monkeypatch.setenv("BRR_OTP_ENABLED", "yes")
    monkeypatch.setenv("BRR_OTP_FEED_START", "2026-01-01")
    monkeypatch.setenv("BRR_OTP_FEED_END", "2026-12-31")
    monkeypatch.setenv("BRR_OTP_FEED_SOURCE", "Test feed")
    assert "does not cover" in routes(request)["reason"]

def test_configured_router_returns_in_app_steps(monkeypatch):
    import json
    from backend.sources import transit_router
    class Response:
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def raise_for_status(self): pass
        def iter_bytes(self):
            yield json.dumps({"data": {"planConnection": {"edges": [{"node": {"start": "2026-12-15T10:00:00-05:00", "end": "2026-12-15T10:30:00-05:00", "duration": 1800, "legs": [{"mode": "SUBWAY", "from": {"name": "A"}, "to": {"name": "B"}, "route": {"shortName": "1"}, "startTime": 1, "endTime": 2}]}}]}}}).encode()
    monkeypatch.setattr(transit_router.httpx, "stream", lambda *args, **kwargs: Response())
    monkeypatch.setenv("BRR_OTP_ENABLED", "yes")
    monkeypatch.setenv("BRR_OTP_FEED_START", "2026-01-01")
    monkeypatch.setenv("BRR_OTP_FEED_END", "2026-12-31")
    monkeypatch.setenv("BRR_OTP_FEED_SOURCE", "Test feed")
    request = TransitRequest(from_lat=40.7, from_lon=-74, to_lat=40.8, to_lon=-73.9, departure_date=date(2026, 12, 15), departure_time="10:00", timezone="America/New_York")
    result = routes(request)
    assert result["available"] and result["routes"][0]["legs"][0]["route"] == "1"
    assert result["routes"][0]["validation"]["status"] == "unverified"
    checked = routes(request.model_copy(update={"arrival_deadline": "10:30"}))
    assert checked["routes"][0]["validation"]["status"] == "fits"

def test_ambiguous_or_nonexistent_local_departure_rejected():
    import pytest
    req = TransitRequest(from_lat=40.7, from_lon=-74, to_lat=40.8, to_lon=-73.9, departure_date=date(2026, 11, 1), departure_time="01:30", timezone="America/New_York")
    with pytest.raises(ValueError):
        routes(req)
