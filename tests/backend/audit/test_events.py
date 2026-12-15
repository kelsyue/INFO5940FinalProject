import pytest
from hypothesis import given, strategies as st
from backend.audit.events import event


@given(st.text().filter(lambda x: x not in ("start", "ok", "failed", "denied")))
def test_no_free_text(text):
    with pytest.raises(ValueError):
        event("login", text)
