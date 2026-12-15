from backend.identity.sessions import Sessions
from backend.identity.guards import csrf
import pytest
from hypothesis import given, strategies as st


@given(st.integers(0, 59))
def test_once(seconds):
    t = [0]
    s = Sessions("me", lambda: t[0])
    code = s.bootstrap
    t[0] = seconds
    p = s.exchange(code)
    with pytest.raises(PermissionError):
        s.exchange(code)
    with pytest.raises(PermissionError):
        csrf(p, "invalid")
    t[0] += 1800
    with pytest.raises(PermissionError):
        s.get(p.sid)
