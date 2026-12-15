import sqlite3
from pathlib import Path
from contextlib import contextmanager


@contextmanager
def connect(path, init=False):
    db = sqlite3.connect(path.as_uri() + ("?mode=rwc" if init else "?mode=rw"), uri=True, timeout=1)
    try:
        db.execute("pragma foreign_keys=on")
        db.execute("pragma secure_delete=on")
        with db:
            yield db
    finally:
        db.close()


def verify_db(path):
    db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
    try:
        if db.execute("pragma user_version").fetchone() != (1,) or db.execute(
            "pragma integrity_check"
        ).fetchone() != ("ok",):
            raise ValueError("Invalid database")
        db.execute("select owner,version,document from plans limit 0")
    finally:
        db.close()


def migrate(path):
    if not path.exists():
        with connect(path, True) as db:
            db.executescript((Path(__file__).parent / "migrations/001_initial.sql").read_text())
    verify_db(path)
