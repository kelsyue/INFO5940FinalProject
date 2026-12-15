import pytest
from backend.storage.migrate import migrate, connect


def test_version(isolated):
    p = isolated / "db"
    migrate(p)
    migrate(p)
    with connect(p) as db:
        db.execute("pragma user_version=2")
    with pytest.raises(ValueError):
        migrate(p)
