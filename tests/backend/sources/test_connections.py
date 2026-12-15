import sqlite3, time
from datetime import date
from backend.sources.connections import legs, paths
from backend.sources.gtfs_import import build
from tests.fixtures.gtfs_builder import feed


def test_midnight(tmp_path):
    build(feed(tmp_path / "test.zip"), tmp_path)
    with sqlite3.connect(tmp_path / "feed.sqlite") as db:
        e = list(legs(db, date(2026, 12, 14)))
        assert len(e) == 1 and e[0][-1].day == 13
        assert len(list(paths(e, "a", "b", {}, time.monotonic() + 1))) == 1
        assert not list(paths(e, "b", "a", {}, time.monotonic() + 1))
