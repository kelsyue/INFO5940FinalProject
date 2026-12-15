from tests.fixtures.gtfs_builder import feed
from backend.sources.gtfs_import import build
import pytest, zipfile


def test_preserve(tmp_path):
    p = feed(tmp_path / "ok.zip")
    build(p, tmp_path)
    db = tmp_path / "feed.sqlite"
    before = db.read_bytes()
    with zipfile.ZipFile(p, "a") as z:
        z.writestr("../bad.txt", "bad")
    with pytest.raises(ValueError):
        build(p, tmp_path)
    assert db.read_bytes() == before
