from tests.backend.strategies import trip
from backend.domain.windows import window
from hypothesis import given, strategies as st


@given(st.integers(60, 1440))
def test_intersection(n):
    t = trip(arrival="12:00", departure="17:00")
    assert window(t, 0) == (780, 930)
    t.after = n
    assert window(t, 0)[0] >= 780
    assert window(trip(first=None, last=None), 0) is None
    assert window(trip(days=3), 1) == (540, 1080)


def test_confirmed_source_anchors_use_destination_timezone_and_buffers():
    t = trip(start='2026-12-15', days=1, first=['09:00','18:00'], last=['09:00','18:00'], arrival_instant='2026-12-15T09:00:00-08:00', arrival_source='Trip Topology', departure_instant='2026-12-15T22:00:00+00:00', departure_source='Trip Topology')
    assert window(t, 0) == (780, 930)


def test_overnight_arrival_blocks_previous_day():
    t = trip(start='2026-12-15', days=2, first=['09:00','18:00'], last=['09:00','18:00'], arrival_instant='2026-12-16T00:30:00-05:00', arrival_source='Trip Topology')
    assert window(t, 0)[0] >= window(t, 0)[1]
    assert window(t, 1) == (540, 1080)


def test_anchors_and_dates_are_validated():
    import pytest
    from pydantic import ValidationError
    with pytest.raises(ValidationError):
        trip(arrival_instant='2026-12-15T12:00:00', arrival_source='Trip Topology')
    with pytest.raises(ValidationError):
        trip(travel_date='2026-12-16', return_date='2026-12-15')
    with pytest.raises(ValidationError):
        trip(arrival_instant='2026-12-15T16:00:00-05:00', arrival_source='Trip Topology', departure_instant='2026-12-15T15:00:00-05:00', departure_source='Trip Topology')
