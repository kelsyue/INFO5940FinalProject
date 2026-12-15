from datetime import date
import pytest
from backend.contracts.trip import Trip
from backend.sources.catalog import for_trip
from backend.domain.schedule import plan
from backend.domain.validation import validate

def trip(**extra):
    values = dict(city="osm_N_123", destination_name="Paris, France", destination_lat=48.85, destination_lon=2.35, timezone="Europe/Paris", start=date(2027, 5, 2), days=1, interests=["art"], first=("09:00", "18:00"), last=("09:00", "18:00"), places=[dict(id="osm_node_456", name="Museum", lat=48.86, lon=2.34, category="museum", checked="2026-12-14")], must=["osm_node_456"])
    values.update(extra)
    return Trip(**values)

def test_online_place_needs_user_confirmation_and_roundtrips():
    t = trip()
    venues = for_trip(t)
    assert venues[0].fee is None and venues[0].hours is None
    p = plan(t, venues, {}, "v")
    assert not p.days[0].visits and p.issues
    t = trip(confirmed={"osm_node_456": (date(2027, 5, 2), "10:00", "17:00")})
    venues = for_trip(t)
    p = plan(t, venues, {}, "v")
    assert len(p.days[0].visits) == 1 and not p.days[0].complete
    assert p.days[0].visits[0].evidence == "user-provided"
    from backend.contracts.plan import Draft
    restored = Draft.model_validate_json(p.model_dump_json())
    assert validate(restored, for_trip(restored.trip))

def test_unrecognized_timezone_and_invalid_place_are_rejected():
    with pytest.raises(ValueError): trip(timezone="Invalid/Zone")
    with pytest.raises(ValueError): trip(places=[dict(id="not-osm", name="Place", lat=0, lon=0)])
