from backend.api.errors import Conflict, Missing


def current(sessions, store, p, stamp, id, v):
    if sessions.get(p.sid, False) != p or store.owner != p.owner:
        raise Missing()
    if store.ledger.state()[:3] != stamp or stamp[2] or (id and store.get(id)["version"] != v):
        raise Conflict()
