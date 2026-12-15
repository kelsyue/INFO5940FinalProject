from hypothesis import given
from .strategies import trips, trip, Trip
import pytest


@given(trips)
def test_round_trip(t):
    assert Trip.model_validate_json(t.model_dump_json()) == t


@pytest.mark.parametrize(
    "kw",
    [
        {"days": 6},
        {"adults": 0},
        {"first": ["18:00", "09:00"]},
        {"campus": "West"},
        {"food": 9000},
        {"must": ["a"], "avoid": ["a"]},
    ],
)
def test_bad(kw):
    with pytest.raises(ValueError):
        trip(**kw)
