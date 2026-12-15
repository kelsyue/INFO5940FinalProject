from .migrate import connect
from .snapshots import snapshot


def filter_db(store, path):
    epoch, _, _, dead = store.ledger.state()
    with connect(path) as db:
        if db.execute("select 1 from plans where owner<>?", (store.owner,)).fetchone():
            raise PermissionError()
        db.execute("delete from plans where epoch<>?", (epoch,))
        db.executemany("delete from plans where id=?", [(x,) for x in dead])
        db.execute("delete from receipts")
        db.execute("insert or replace into status values(?,1)", (store.owner,))
        db.commit()
        db.execute("vacuum")


def purge(store):
    filter_db(store, store.path)
    for directory in [store.copy.parent, store.path.parent]:
        for file in directory.iterdir():
            if file != store.path and file.name.startswith(
                ("latest.", "plans.stage", "plans.sqlite-")
            ):
                file.unlink()
    snapshot(store)
    store.ledger.phase("")
