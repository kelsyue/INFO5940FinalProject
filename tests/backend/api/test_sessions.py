from backend.app import create
from backend.identity.sessions import Sessions
from backend.model.gateway import Gateway
from tests.backend.storage.test_repository import fresh
from backend.runtime.settings import ORIGIN
from fastapi.testclient import TestClient
from types import SimpleNamespace as N


def client(root):
    s, _ = fresh(root)
    auth = Sessions("me")
    app = create(
        s,
        auth,
        N(emit=lambda *a: None, alerts=N(flags=set()), healthy=True),
        Gateway(),
        lambda: None,
    )
    c = TestClient(app, base_url=ORIGIN + "/api/v1/", headers={"origin": ORIGIN})
    assert c.get("health/live").json() == {"live": True}
    assert c.get("itineraries").status_code == 401
    login = c.post("session/bootstrap", json={"code": auth.bootstrap})
    assert c.delete("session").status_code == 403
    c.headers["x-csrf"] = login.json()["csrf"]
    return c


def test_logout(isolated):
    c = client(isolated)
    assert c.get("health").status_code == 200
    assert c.delete("session").is_success and c.get("health").status_code == 401


def test_restore_session_requires_valid_cookie(isolated):
    c = client(isolated)
    assert c.get("session").json()["csrf"] == c.headers["x-csrf"]
    assert c.delete("session").is_success
    assert c.get("session").status_code == 401


def test_discovery_requires_session_and_reports_provider_failure(isolated, monkeypatch):
    import httpx
    from backend.api import lookups
    c = client(isolated)
    monkeypatch.setattr(lookups, "search", lambda q: [{"id": "osm_N_1", "name": "Paris", "lat": 48.85, "lon": 2.35}])
    assert c.get("discovery/search", params={"q": "Paris"}).json()[0]["name"] == "Paris"
    def unavailable(q):
        raise httpx.ReadTimeout("offline")
    monkeypatch.setattr(lookups, "search", unavailable)
    assert c.get("discovery/search", params={"q": "Paris"}).status_code == 503
    assert c.get("discovery/search", params={"q": "x"}).status_code == 422
    assert c.delete("session").is_success
    assert c.get("discovery/search", params={"q": "Paris"}).status_code == 401


def test_destination_timezone_lookup(isolated):
    c = client(isolated)
    assert c.get("discovery/timezone", params={"lat": 48.8566, "lon": 2.3522}).json()["timezone"] == "Europe/Paris"
    assert c.get("discovery/timezone", params={"lat": 40.7128, "lon": -74.006}).json()["timezone"] == "America/New_York"
    assert c.get("discovery/timezone", params={"lat": 120, "lon": 0}).status_code == 422
