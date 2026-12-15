from backend.domain.costs import totals
from types import SimpleNamespace as N
from tests.backend.strategies import trip


def test_group():
    for fee, expected in [(4000, (6500, 13000, True)), (None, (2500, 5000, False))]:
        assert totals(trip(adults=2), [N(venue=N(fee=fee))]) == expected
