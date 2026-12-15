import pytest
from datetime import date
from backend.domain.inputs import local, check
from tests.backend.strategies import trip


def test_dst():
    for d, s in [(date(2026, 3, 8), "02:10"), (date(2026, 11, 1), "01:20")]:
        with pytest.raises(ValueError):
            local(d, s)
    with pytest.raises(ValueError):
        check(trip(must=["missing"]), [])
