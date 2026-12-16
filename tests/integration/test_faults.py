from backend.runtime.security import check_log
from tests.backend.api.test_sessions import client
from tests.backend.storage.test_repository import fresh
from backend.lifecycle.plans import Plans
from backend.lifecycle.recovery import resume
import pytest


def test_unprotected(tmp_path):
    dest = tmp_path / "test.log"
    dest.touch()
    with pytest.raises(PermissionError):
        check_log(dest)


def test_dependency(tmp_path):
    c = client(tmp_path)
    assert "Content-Security-Policy" in c.get("health").headers
    c.app.state.context.check = lambda: (_ for _ in ()).throw(OSError())
    assert c.get("health").status_code == 503
    assert c.get("health/live").status_code == 200


def test_purge_failure(tmp_path, monkeypatch):
    s, p = fresh(tmp_path)
    id = s.put(p, "a", "b")["id"]
    monkeypatch.setattr("backend.lifecycle.plans.purge", lambda s: (_ for _ in ()).throw(OSError()))
    with pytest.raises(OSError):
        Plans(s, None).remove(id, 1, lambda: None)
    with pytest.raises(OSError):
        s.get(id)
    resume(s)
    assert s.page()["items"] == []


def test_saturated_reads(tmp_path):
    from threading import Event
    import time
    from tests.backend.strategies import trip

    c = client(tmp_path)
    ctx = c.app.state.context
    sid = next(iter(ctx.sessions.sessions.values()))
    hold = Event()
    try:
        for i in range(2):
            ctx.jobs.submit(sid, lambda: None, lambda *args: hold.wait(5) and {})
        assert (
            c.post("planning-jobs", json=dict(trip=trip(travel_origin="Ithaca").model_dump(mode="json"))).status_code
            == 429
        )
        for path in ["health", "itineraries", "attractions?city=DC"]:
            at = time.monotonic()
            assert c.get(path).is_success
            assert time.monotonic() - at < 2
    finally:
        hold.set()
        ctx.jobs.pool.shutdown()
