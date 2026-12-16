from tests.backend.storage.test_repository import fresh
from backend.lifecycle.plans import Plans, Conflict
from backend.contracts.operations import Save
import pytest
from hypothesis import given, strategies as st, settings
from tempfile import TemporaryDirectory
from pathlib import Path


@given(st.lists(st.booleans(), max_size=8))
@settings(max_examples=8, deadline=None)
def test_map(actions):
    with TemporaryDirectory() as tmp:
        s, p = fresh(Path(tmp))
        service = Plans(s, lambda p: p)
        live = {}
        for i, add in enumerate(actions):
            if add:
                r = s.put(p, str(i), "x")
                live[r["id"]] = 1
            elif live:
                key, _ = live.popitem()
                for _ in range(2):
                    service.remove(key, 1, lambda: None)
            else:
                service.remove(None, None, lambda: None)
            assert live == {id: v for id, v, _, _ in s.rows()}


def test_failed_snapshot(isolated, monkeypatch):
    s, p = fresh(isolated)
    service = Plans(s, lambda p: p)
    monkeypatch.setattr(
        "backend.lifecycle.plans.snapshot", lambda s: (_ for _ in ()).throw(OSError())
    )
    req = Save(job="a", confirm="x", accept_partial=True)
    r = service.save(req, lambda: (p, None, 0, "x"))
    assert r["pending"] and service.save(req, None) == r
    with pytest.raises(Conflict):
        service.save(req.model_copy(update={"confirm": "y"}), None)
    with pytest.raises(Conflict):
        s.put(p, "b", "data", r["id"], 2)


def test_unrecognized_issue_and_empty_day_cannot_be_acknowledged(isolated):
    s, p = fresh(isolated)
    service = Plans(s, lambda p: p)
    req = Save(job="a", confirm="x", accept_partial=True)
    p.days[0].issues = ["Unknown unexpected issue"]
    with pytest.raises(Conflict):
        service.save(req, lambda: (p, None, 0, "x"))
    p.days[0].issues = []
    p.days[0].visits = []
    with pytest.raises(Conflict):
        service.save(req, lambda: (p, None, 0, "x"))
