from tests.backend.api.test_sessions import client


def test_lookup(isolated):
    c = client(isolated)
    for path in [
        "attractions?city=DC",
        "academic-events?start=2026-12-14&end=2026-12-15",
        "transport-options?start=2026-12-15&campus=West&city=NYC",
    ]:
        assert c.get(path).is_success
    assert c.get("attractions?city=X").status_code == 422


def test_availability_reports_closed_and_unknown(isolated):
    from tests.backend.strategies import trip
    c = client(isolated)
    t = trip(city='NYC', start='2026-12-16', days=1, first=['10:00', '17:00'], last=['10:00', '17:00'])
    response = c.post('attractions/availability', json=t.model_dump(mode='json'))
    assert response.status_code == 200
    assert response.json()['met'] == 'unavailable'  # Wednesday closure
    t = t.model_copy(update={'start': __import__('datetime').date(2029, 1, 2)})
    response = c.post('attractions/availability', json=t.model_dump(mode='json'))
    assert response.json()['moma'] == 'unknown'  # hours have become stale
