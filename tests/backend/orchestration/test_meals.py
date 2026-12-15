import time
from datetime import date, timedelta
from backend.contracts.operations import Generate
from backend.model.gateway import Gateway
from backend.orchestration.planning import run
from backend.domain.opening_hours import intervals
from tests.backend.strategies import trip


def test_simple_hours_are_conservative():
    monday = date(2026, 12, 14)
    assert intervals('Mo-Fr 09:00-18:00; Sa-Su 10:00-16:00', monday) == [(540, 1080)]
    assert intervals('Mo-Fr 09:00-18:00; PH off', monday) is None
    assert intervals('Mo 22:00-02:00', monday) is None


def test_food_request_adds_real_visits_and_respects_dates(monkeypatch):
    start = date.today() + timedelta(days=1)
    places = [dict(id=f'osm_node_{n}', name=f'Cafe {n}', lat=38.89, lon=-77.03, category='restaurant') for n in (1, 2, 3)]
    monkeypatch.setattr('backend.orchestration.meals.recommendations', lambda *a: places)
    monkeypatch.setattr('backend.orchestration.meals.place_details', lambda *a: {'opening_hours': '24/7'})
    request = Generate(trip=trip(start=start, days=2), text='food suggestions for each day')
    result = run(request, Gateway(), time.monotonic()+30, lambda: False)
    plan = result['plan']
    for day in plan.days:
        meals = [v for v in day.visits if plan.trip.requested_meal_days.get(v.venue.id) == date.fromisoformat(day.date)]
        assert len(meals) == 1
        assert 'OpenStreetMap' in meals[0].evidence
        assert meals[0].venue.fee is None
    assert not result['pending']


def test_unknown_hours_are_not_invented(monkeypatch):
    monkeypatch.setattr('backend.orchestration.meals.recommendations', lambda *a: [dict(id='osm_node_4', name='Cafe', lat=38.89, lon=-77.03, category='restaurant')])
    monkeypatch.setattr('backend.orchestration.meals.place_details', lambda *a: {'opening_hours': None})
    result = run(Generate(trip=trip(start=date.today()), text='food suggestions'), Gateway(), time.monotonic()+30, lambda: False)
    assert not result['plan'].trip.requested_meal_days
    assert any('Could not schedule' in issue for issue in result['plan'].issues)
