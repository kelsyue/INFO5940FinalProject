from datetime import datetime, timezone
import pytest
from backend.domain.route_validation import check_route

UTC = timezone.utc
DEPART = datetime(2026, 12, 15, 15, 0, tzinfo=UTC)
DEADLINE = datetime(2026, 12, 15, 15, 30, tzinfo=UTC)
COVERAGE = ["2026-12-01", "2026-12-31"]

def check(route, **kw):
    return check_route(route, kw.get("departure", DEPART), kw.get("deadline", DEADLINE), kw.get("source", "feed"), kw.get("coverage", COVERAGE), "America/New_York")["status"]

def test_exact_boundary_and_conflict():
    route = {"start": "2026-12-15T10:00:00-05:00", "end": "2026-12-15T10:30:00-05:00", "duration": 1800, "legs": [{"mode": "WALK"}]}
    assert check(route) == "fits"
    assert check({**route, "end": "2026-12-15T10:31:00-05:00", "duration": 1860}) == "conflicts"

@pytest.mark.parametrize("patch", [
    {"start": "2026-12-15T09:59:00-05:00", "duration": 1860},
    {"start": "2026-12-15T10:00:00"},
    {"end": "invalid"}, {"duration": 1}, {"duration": -1},
])
def test_unreliable_route_never_fits(patch):
    route = {"start": "2026-12-15T10:00:00-05:00", "end": "2026-12-15T10:30:00-05:00", "duration": 1800, "legs": [{"mode": "WALK"}]}
    assert check({**route, **patch}) == "unverified"

def test_missing_window_or_coverage_is_unverified():
    route = {"start": "2026-12-15T10:00:00-05:00", "end": "2026-12-15T10:30:00-05:00", "duration": 1800, "legs": [{"mode": "WALK"}]}
    assert check(route, deadline=None) == "unverified"
    assert check(route, source="") == "unverified"
    assert check(route, coverage=["2026-12-01", "2026-12-14"]) == "unverified"


def test_missing_legs_never_fits():
    route = {"start": "2026-12-15T10:00:00-05:00", "end": "2026-12-15T10:30:00-05:00", "duration": 1800, "legs": []}
    assert check(route) == "unverified"

def test_cross_midnight_and_feed_end():
    departure = datetime(2026, 12, 16, 4, 50, tzinfo=UTC)
    deadline = datetime(2026, 12, 16, 5, 20, tzinfo=UTC)
    route = {"start": "2026-12-15T23:50:00-05:00", "end": "2026-12-16T00:20:00-05:00", "duration": 1800, "legs": [{"mode": "WALK"}]}
    assert check(route, departure=departure, deadline=deadline) == "fits"
    assert check(route, departure=departure, deadline=deadline, coverage=["2026-12-01", "2026-12-15"]) == "unverified"
