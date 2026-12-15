import os
from backend.contracts.plan import Draft
from backend.storage.snapshots import stage, snapshot
from backend.storage.purge import filter_db, purge
from backend.storage.migrate import verify_db, connect


def resume(s):
    phase = s.ledger.state()[2]
    if phase == "purge":
        purge(s)
    elif phase == "restore":
        verify_db(s.path)
        filter_db(s, s.path)
        snapshot(s)
        s.ledger.phase("")
    elif phase:
        raise OSError()


def restore(s, validate):
    if s.ledger.state()[2]:
        raise PermissionError()
    verify_db(s.copy)
    tmp = s.path.with_suffix(".stage")
    stage(s.copy, tmp)
    filter_db(s, tmp)
    with connect(tmp) as db:
        for (raw,) in db.execute("select document from plans"):
            validate(Draft.model_validate_json(raw))
    verify_db(tmp)
    s.ledger.phase("restore")
    os.replace(tmp, s.path)
    resume(s)
