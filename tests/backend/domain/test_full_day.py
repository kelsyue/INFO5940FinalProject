from datetime import timedelta
import pytest
from backend.contracts.operations import Revision
from backend.domain.schedule import plan
from backend.domain.validation import validate
from backend.orchestration.revisions import revise
from backend.sources.catalog import catalog
from tests.backend.strategies import trip


def venues():
    return [v.model_copy(update=dict(fee=0, tags=['art'], hours=('09:00','18:00'), duration=60)) for v in catalog('DC')[:8]]

@pytest.mark.parametrize('pace,cap,rest', [('Relaxed',4,30),('Balanced',5,20),('Packed',6,10)])
def test_full_day_respects_pace_meal_and_validation(pace, cap, rest):
    t=trip(days=1, first=('09:00','18:00'), last=('09:00','18:00'), pace=pace, fuller_day=True)
    vs=venues(); day=validate(plan(t,vs,{},'v'),vs).days[0]
    assert 3 <= len(day.visits) <= cap
    assert day.meal_break and day.meal_break[1]-day.meal_break[0] == 45
    for a,b in zip(day.visits,day.visits[1:]):
        assert b.start >= a.end + b.travel + rest
    for x in day.visits:
        assert not (x.start < day.meal_break[1] and x.end > day.meal_break[0])
    assert day.search_limited


def test_short_day_and_disabled_meal():
    vs=venues()
    for t in [trip(first=('14:00','17:00'),last=('14:00','17:00'),fuller_day=True), trip(first=('09:00','18:00'),last=('09:00','18:00'),fuller_day=True,meal_break_minutes=0)]:
        day=validate(plan(t,vs,{},'v'),vs).days[0]
        assert day.meal_break is None


def test_legacy_day_upgrade_preserves_other_day():
    vs=venues(); t=trip(days=2,first=('09:00','18:00'),last=('09:00','18:00'))
    old=plan(t,vs,{},'v')
    revised, diff, question=revise(old,Revision(version=1,day=1,fill=True),vs)
    assert not question and diff and revised.days[1] == old.days[1]
    assert {x.venue.id for x in old.days[0].visits} <= {x.venue.id for x in revised.days[0].visits}
    assert revised.days[0].coverage_version == 1 and revised.days[1].coverage_version == 0
    assert validate(revised,vs) == revised and not old.trip.fuller_day


def test_corrupt_meal_and_gaps_rejected():
    vs=venues(); t=trip(fuller_day=True,first=('09:00','18:00'),last=('09:00','18:00'))
    result=plan(t,vs,{},'v')
    result.days[0].meal_break=(660, 665)
    with pytest.raises(ValueError): validate(result,vs)


def test_missing_hours_and_deadline():
    vs=[v.model_copy(update={'hours': None}) for v in venues()]
    t=trip(fuller_day=True,first=('09:00','18:00'),last=('09:00','18:00'))
    result=validate(plan(t,vs,{},'v'),vs)
    assert not result.days[0].visits and result.days[0].gaps
    with pytest.raises(TimeoutError): plan(t,venues(),{},'v',until=0)
