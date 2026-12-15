import os
from .migrate import connect, verify_db


def stage(src, dst):
    dst.unlink(missing_ok=True)
    with connect(src) as db, connect(dst, True) as copy:
        db.backup(copy)
    verify_db(dst)


def snapshot(store):
    stamp = store.ledger.state()
    tmp = store.copy.with_suffix(".stage")
    stage(store.path, tmp)
    if stamp != store.ledger.state():
        raise OSError()
    os.replace(tmp, store.copy)
    with connect(store.path) as db:
        db.execute("update status set pending=0")
