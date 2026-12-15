from hypothesis import given, strategies as st
from backend.domain.schedule import plan
from backend.domain.validation import validate
from tests.backend.strategies import trip
from backend.sources.catalog import catalog
from tests.backend.domain.oracle import max_count


@given(
    st.lists(st.integers(20, 180), min_size=3, max_size=4), st.sampled_from(["Travel", "Interests"])
)
def test_search(ns, r):
    vs = [
        v.model_copy(update=dict(duration=n, hours=("09:00", "18:00"), fee=0))
        for v, n in zip(catalog("DC"), ns)
    ]
    t = trip(must=[v.id for v in vs], pace="Relaxed", ranking=r)
    p = validate(plan(t, vs, {}, "v"), vs)
    assert p.issues and len(p.days[0].visits) == max_count(vs, 360, 2)
    assert plan(t, vs[::-1], {}, "v") == p


def test_old():
    v = catalog("DC")[0]
    assert not plan(trip(start="2000-12-15", must=[v.id]), [v], {}, "v").days[0].visits


def test_default_two_day_trip_has_six_unique_places():
    import pytest

    for city in ["NYC", "DC"]:
        t = trip(
            city=city,
            days=2,
            start="2026-12-14",
            interests=["art", "history"],
            first=("09:00", "18:00"),
            last=("09:00", "18:00"),
        )
        vs = catalog(city)
        p = validate(plan(t, vs, {}, "v"), vs)
        assert [len(d.visits) for d in p.days] == [3, 3]
        assert len({x.venue.id for d in p.days for x in d.visits}) == 6
        p.days[1] = p.days[0].model_copy(update={"date": p.days[1].date})
        with pytest.raises(ValueError):
            validate(p, vs)
        assert validate(p, vs, legacy_snapshot=True) == p
