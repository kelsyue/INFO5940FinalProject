import hashlib
from threading import RLock
from backend.storage.snapshots import snapshot
from backend.storage.purge import purge
from backend.api.errors import Conflict, IncompletePlan

SAFE_WARNINGS = {
    "Unknown admission. Check total before relying on budget.",
    "Travel between these places is an unverified estimate. Check directions before relying on this schedule.",
}


class Plans:
    def __init__(self, store, validate):
        self.store = store
        self.validate = validate
        self.lock = RLock()

    def save(self, request, resolve):
        with self.lock:
            s = self.store
            digest = hashlib.sha256(request.model_dump_json().encode()).hexdigest()
            prior = s.retry(request.job, digest)
            if prior:
                return prior
            p, id, v, confirm = resolve()
            if request.confirm != confirm:
                raise Conflict()
            warnings = [issue for day in p.days for issue in day.issues]
            if (p.issues or any(not day.visits for day in p.days)
                    or any(issue not in SAFE_WARNINGS for issue in warnings)
                    or ((warnings or any(not day.complete for day in p.days)) and not request.accept_partial)):
                raise IncompletePlan()
            self.validate(p)
            resolve()
            receipt = s.put(p, request.job, digest, id, v)
            try:
                snapshot(s)
            except Exception:
                return receipt | dict(pending=True)
            return receipt | dict(pending=False)

    def remove(self, id, v, invalidate):
        with self.lock:
            s = self.store
            if id and id in s.ledger.state()[3]:
                if s.ledger.state()[2]:
                    purge(s)
                return
            if id and s.get(id)["version"] != v:
                raise Conflict()
            s.ledger.fence(id)
            invalidate()
            purge(s)
