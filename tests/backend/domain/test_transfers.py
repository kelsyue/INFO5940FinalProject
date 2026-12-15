from datetime import datetime, timedelta, timezone
from backend.domain.transfers import select


def test_tolerance():
    now = datetime.now(timezone.utc)

    def ride(n, k):
        return [("a", "b", now, now + timedelta(seconds=n), "id")] * k

    for n in (599, 600, 601):
        assert len(select([ride(1800, 3), ride(1800 + n, 1)], now + timedelta(hours=1), 0)) == (
            1 if n <= 600 else 3
        )
    for m in (14, 15):
        assert bool(select([ride(60, 1)], now + timedelta(minutes=m + 1), 0)) == (m == 15)
