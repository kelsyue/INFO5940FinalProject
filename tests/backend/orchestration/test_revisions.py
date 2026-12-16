from backend.orchestration.revisions import revise
from backend.domain.schedule import plan
from backend.sources.catalog import catalog
from backend.contracts.operations import Revision
from tests.backend.strategies import trip


def test_order_is_validated_and_removal_requires_consent():
    vs = [v.model_copy(update=dict(fee=0, tags=["art"], hours=("09:00", "18:00"), duration=30, zone="A")) for v in catalog("DC")[:2]]
    for fuller in (False, True):
        p = plan(trip(days=1, pace="Relaxed", fuller_day=fuller, first=("09:00", "18:00"), last=("09:00", "18:00")), vs, {}, "v")
        ids = [v.venue.id for v in p.days[0].visits]
        assert len(ids) == 2
        out, diff, message = revise(p, Revision(version=1, day=1, order=ids[::-1]), vs)
        assert not message and diff and [v.venue.id for v in out.days[0].visits] == ids[::-1]
        unchanged, _, message = revise(p, Revision(version=1, day=1, order=ids[:1]), vs)
        assert unchanged == p and "Confirm" in message
        unchanged, _, message = revise(p, Revision(version=1, day=1, order=ids[:1], drop=True, protected=ids[1:]), vs)
        assert unchanged == p and "protected" in message


def test_swap():
    vs = [
        v.model_copy(update=dict(fee=f, tags=["art"], hours=("10:00", "16:00"), duration=30))
        for v, f in zip(catalog("DC"), [2500, 1500, 500])
    ]
    p = plan(
        trip(days=2, last=("09:00", "09:15"), must=[vs[0].id], pace="Relaxed"), vs[:2], {}, "v"
    )
    for target in (5000, 5500):
        out, diff, q = revise(p, Revision(version=1, day=1, target=target), vs)
        assert (p.days[0].known, out.days[0].known) == (6500, 5500)
        assert bool(q) == (target == 5000) and out.days[1] == p.days[1]


def test_count():
    vs = [
        v.model_copy(update=dict(fee=0, tags=["art"], hours=("10:00", "16:00"), duration=30))
        for v in catalog("DC")[:9]
    ]
    p = plan(trip(days=3), vs, {}, "v")
    for drop in (False, True):
        updated, diff, q = revise(p, Revision(version=1, day=2, count=2, drop=drop), vs)
        assert len(updated.days[1].visits) == (2 if drop else 3)
        assert updated.days[::2] == p.days[::2] and bool(q) != drop


def test_swap_respects_other_days():
    vs = [
        v.model_copy(update=dict(fee=f, tags=["art"], hours=("10:00", "16:00"), duration=30))
        for v, f in zip(catalog("DC"), [2000, 100, 500])
    ]
    p = plan(trip(days=2), vs[:2], {}, "v")
    day = next(i for i, d in enumerate(p.days) if d.known == 4500)
    out, _, question = revise(p, Revision(day=day + 1, version=1, cheaper=True), vs)
    assert not question
    assert out.days[day].known == 3000
    assert out.days[1 - day] == p.days[1 - day]


def test_add_place_keeps_other_days_and_existing_visits():
    vs = [v.model_copy(update=dict(fee=0, tags=['art'], hours=('09:00', '18:00'), duration=30)) for v in catalog('DC')[:4]]
    original = plan(trip(days=2, pace='Balanced'), vs[:2], {}, 'v')
    out, diff, message = revise(original, Revision(version=1, day=1, add=vs[2].id), vs)
    assert not message and diff
    assert out.days[1] == original.days[1]
    assert {v.venue.id for v in original.days[0].visits} <= {v.venue.id for v in out.days[0].visits}
    assert vs[2].id in {v.venue.id for v in out.days[0].visits}


def test_add_place_does_not_remove_existing_visits_if_full():
    vs = [v.model_copy(update=dict(fee=0, tags=['art'], hours=('09:00', '18:00'), duration=30)) for v in catalog('DC')[:5]]
    original = plan(trip(days=1, pace='Relaxed'), vs[:2], {}, 'v')
    out, diff, message = revise(original, Revision(version=1, day=1, add=vs[2].id), vs)
    assert out == original and not diff and 'cannot fit' in message


def test_fuller_day_can_protect_five_and_six_stops():
    import pytest
    from pydantic import ValidationError

    vs = [v.model_copy(update=dict(fee=0, tags=["art"], hours=("09:00","18:00"), duration=30, zone="A"))
          for v in catalog("DC")[:7]]
    for pace, count in (("Balanced", 5), ("Packed", 6)):
        t = trip(pace=pace, fuller_day=True, first=("09:00","18:00"), last=("09:00","18:00"))
        p = plan(t, vs[:count], {}, "v")
        ids = [x.venue.id for x in p.days[0].visits]
        assert len(ids) == count
        request = Revision(day=1, version=1, protected=ids, count=count)
        out, _, msg = revise(p, request, vs)
        assert not msg and {v.venue.id for v in out.days[0].visits} == set(ids)
        with pytest.raises(ValueError):
            revise(p, Revision(day=1, version=1, protected=["absent"], count=count), vs)
    for bad in ([v.id for v in vs], ["natural", "natural"]):
        with pytest.raises(ValidationError):
            Revision(day=1, version=1, protected=bad)


def test_order_rejects_duplicate_ids():
    import pytest
    from pydantic import ValidationError
    with pytest.raises(ValidationError):
        Revision(version=1, day=1, order=["one", "one"])


def test_order_permutations_preserve_other_days_and_scope():
    from hypothesis import given, settings, strategies as st
    vs = [v.model_copy(update=dict(fee=0, tags=["art"], hours=("09:00", "18:00"), duration=30, zone="A")) for v in catalog("DC")[:4]]
    original = plan(trip(days=2, pace="Relaxed", first=("09:00", "18:00"), last=("09:00", "18:00")), vs, {}, "v")
    ids = [v.venue.id for v in original.days[0].visits]
    assert len(ids) >= 2

    @settings(max_examples=12, deadline=None)
    @given(st.permutations(ids))
    def check(order):
        result, _, message = revise(original, Revision(version=1, day=1, order=list(order)), vs)
        assert result.days[1] == original.days[1]
        assert result.trip == original.trip
        if not message:
            assert [v.venue.id for v in result.days[0].visits] == list(order)
        else:
            assert result == original
    check()


def test_fuller_day_expands_requested_order_before_beam_pruning():
    from backend.domain.full_day import options
    vs = [v.model_copy(update=dict(fee=0, tags=["art"], hours=("09:00", "18:00"), duration=30, zone="A")) for v in catalog("DC")[:10]]
    t = trip(days=1, pace="Packed", fuller_day=True, first=("09:00", "18:00"), last=("09:00", "18:00"))
    wanted = [v.id for v in vs[-3:]][::-1]
    choices = list(options(t, 0, vs, requested_order=wanted))
    assert choices
    assert all([v.venue.id for v in day.visits] == wanted for day in choices)
