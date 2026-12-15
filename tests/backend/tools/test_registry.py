import pytest, time
from tests.backend.strategies import trip
from backend.tools.registry import Registry


def test_limits():
    r = Registry(trip(), [], {}, lambda: {}, time.monotonic() + 5)
    for _ in range(6):
        with pytest.raises(ValueError):
            r.call("calendar", {})
    with pytest.raises(TimeoutError):
        r.call("validate", {})
    with pytest.raises(TimeoutError):
        Registry(trip(), [], {}, lambda: {}, 0).call("validate", {})
