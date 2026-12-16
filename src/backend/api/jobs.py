from fastapi import HTTPException, Request
import hashlib
from backend.contracts.operations import DraftRevision, Generate, Revision
from backend.orchestration.planning import run, verify
from backend.domain.inputs import check
from backend.domain.windows import window
from backend.sources.catalog import for_trip
from backend.jobs.guards import current
from .errors import Conflict


def register(a, c):
    def submit(p, req, id=None, source=None, source_confirm=None):
        with c.lock:
            s = c.store
            stamp = s.ledger.state()[:3]
            v = req.version if id else 0
            base = s.get(id)["plan"] if id else None
            if source:
                base, source_id, _, confirm = c.jobs.resolve(p, source)
                if source_id is not None or confirm != source_confirm:
                    raise Conflict()
            if base:
                verify(base)
                if req.expanded:
                    if (
                        req.text
                        or req.drop
                        or req.protected
                        or req.cheaper
                        or req.add
                        or req.order is not None
                        or req.fill
                        or req.target is not None
                        or req.count
                    ):
                        raise Conflict()
                    for field in type(base.trip).model_fields:
                        if field not in (
                            "arrival",
                            "departure",
                            "first",
                            "last",
                            "after",
                            "before",
                            "pace",
                            "budget",
                        ) and getattr(req.expanded, field) != getattr(base.trip, field):
                            raise Conflict()
                    if req.broader:
                        prev = c.jobs.poll(p, req.proposal)["result"]
                        lineage = c.jobs.jobs[req.proposal]
                        if (
                            not prev
                            or not prev["scope"]
                            or lineage.id != id
                            or lineage.v != v
                            or prev["plan"].trip != req.expanded
                        ):
                            raise Conflict()
                elif req.broader or req.proposal:
                    raise Conflict()
            else:
                check(req.trip, for_trip(req.trip))
                for i in range(req.trip.days):
                    window(req.trip, i)

            def guard():
                c.check()
                current(c.sessions, s, p, stamp, id, v)
                if source:
                    _, source_id, _, confirm = c.jobs.resolve(p, source)
                    if source_id is not None or confirm != source_confirm:
                        raise Conflict()

            def work(until, cancel):
                try:
                    result = run(req, c.gateway, until, cancel, base)
                except Exception:
                    c.log.emit("job", "failed")
                    raise
                c.log.emit("job", "ok")
                return result

            # Keep only a digest, not request text, while an identical job is active.
            payload = f"{id or ''}:{source or ''}:{req.model_dump_json()}".encode()
            fingerprint = hashlib.sha256(payload).hexdigest()
            return c.jobs.submit(p, guard, work, id, v, fingerprint=fingerprint)

    @a.post("/planning-jobs", status_code=202)
    def generate(r: Request, req: Generate):
        trip = req.trip
        errors = []
        for field, label in (("budget", "Enter a budget"), ("adults", "Enter the number of travelers")):
            if field not in trip.model_fields_set:
                errors.append({"loc": ["body", "trip", field], "msg": label, "type": "missing"})
        if not (trip.travel_origin or (trip.mode == "Cornell" and trip.campus)):
            errors.append({"loc": ["body", "trip", "travel_origin"], "msg": "Enter a starting location", "type": "missing"})
        if errors:
            raise HTTPException(status_code=422, detail=errors)
        return submit(r.state.user, req)

    @a.post("/itineraries/{id}/revision-jobs", status_code=202)
    def revise(r: Request, id: str, req: Revision):
        return submit(r.state.user, req, id)

    @a.post("/planning-jobs/{source}/revision-jobs", status_code=202)
    def revise_draft(r: Request, source: str, req: DraftRevision):
        if req.version != 1 or req.expanded or req.broader or req.proposal:
            raise Conflict()
        return submit(r.state.user, req, source=source, source_confirm=req.confirm)

    @a.get("/jobs/{id}")
    def poll(r: Request, id: str):
        return c.jobs.poll(r.state.user, id)

    @a.delete("/jobs/{id}")
    def cancel(r: Request, id: str):
        return c.jobs.poll(r.state.user, id, True)
