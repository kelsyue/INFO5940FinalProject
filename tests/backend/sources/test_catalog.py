from backend.sources.catalog import catalog, references
from tests.backend.strategies import trip
from datetime import date


def test_coverage():
    for city in ["NYC", "DC"]:
        assert len(catalog(city)) >= 12
    assert references(trip())["links"] == []
    assert references(trip(mode="Cornell", campus="West", start=date(2027, 2, 14)))["events"]
