from tests.backend.storage.test_repository import fresh
from backend.lifecycle.recovery import restore, resume
from backend.storage.snapshots import snapshot
from backend.api.errors import Missing
import pytest


def test_recovery(isolated):
    s, p = fresh(isolated)
    a = s.put(p, "a", "data")["id"]
    s.put(p, "b", "data")
    snapshot(s)
    s.ledger.fence(a)
    with pytest.raises(PermissionError):
        restore(s, lambda p: p)
    resume(s)
    restore(s, lambda p: p)
    assert len(s.page()["items"]) == 1
    with pytest.raises(Missing):
        s.get(a)
    s.ledger.fence()
    resume(s)
    restore(s, lambda p: p)
    assert not s.page()["items"]


def test_corrupt(isolated):
    s, p = fresh(isolated)
    s.put(p, "j", "data")
    s.copy.write_bytes(b"corrupt")
    with pytest.raises(Exception):
        restore(s, lambda p: p)
    assert s.page()["items"]
