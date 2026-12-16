from backend.jobs.coordinator import Jobs, Busy, Missing
from threading import RLock, Event
from types import SimpleNamespace as N
import pytest


def test_queue():
    clock = [0]
    q = Jobs(RLock(), lambda: clock[0])
    event = Event()
    p = N(sid="a")

    def submit():
        return q.submit(p, lambda: None, lambda *a: event.wait(2) and {})["job"]

    a = submit()
    b = submit()
    with pytest.raises(Busy):
        submit()
    with pytest.raises(Missing):
        q.poll(N(sid="b"), a)
    q.poll(p, b, True)
    clock[0] = 150
    event.set()
    q.pool.shutdown()
    assert q.poll(p, a)["state"] == "expired" and q.poll(p, b)["state"] == "cancelled"


def test_result_expiry():
    q = Jobs(RLock(), lambda: now[0])
    now = [0]
    p = N(sid="x")
    key = q.submit(p, lambda: None, lambda *args: {})["job"]
    q.pool.shutdown()
    assert q.poll(p, key)["state"] == "succeeded"
    now[0] = 300
    assert q.poll(p, key) == dict(state="expired", result=None)


def test_duplicate_active_request_is_rejected_per_session():
    from backend.api.errors import Conflict
    q = Jobs(RLock())
    event = Event()
    p = N(sid="a")
    key = q.submit(p, lambda: None, lambda *a: event.wait(2) and {}, fingerprint="same")["job"]
    with pytest.raises(Conflict):
        q.submit(p, lambda: None, lambda *a: {}, fingerprint="same")
    q.poll(p, key, True)
    q.submit(p, lambda: None, lambda *a: {}, fingerprint="same")
    event.set()
    q.pool.shutdown()
