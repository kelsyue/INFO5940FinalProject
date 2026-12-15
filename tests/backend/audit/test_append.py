import pytest
from backend.audit import append


def test_failure(monkeypatch):
    def denied():
        raise PermissionError()

    monkeypatch.setattr(append, "check_log", denied)
    a = append.Audit()
    with pytest.raises(PermissionError):
        a.emit("login", "start")
    assert not a.healthy
