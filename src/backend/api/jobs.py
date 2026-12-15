from fastapi import Request
from backend.contracts.operations import Generate, Revision
from backend.orchestration.planning import run, verify
from backend.domain.inputs import check
from backend.domain.windows import window
from backend.sources.catalog import for_trip
from backend.jobs.guards import current
from .errors import Conflict


def register(a, c):
    def submit(p, req, id=None):
        with c.lock:
            s = c.store
            stamp = s.ledger.state()[:3]
            v = req.version if id else 0
            base = s.get(id)["plan"] if id else None
            if base:
                verify(base)
                if req.expanded:
                    if (
                        req.text
                        or req.drop
                        or req.protected
                        or req.cheaper
                        or req.add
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

            def work(until, cancel):
                try:
                    result = run(req, c.gateway, until, cancel, base)
                except Exception:
                    c.log.emit("job", "failed")
                    raise
                c.log.emit("job", "ok")
                return result

            return c.jobs.submit(p, guard, work, id, v)

    @a.post("/planning-jobs", status_code=202)
    def generate(r: Request, req: Generate):
        return submit(r.state.user, req)

    @a.post("/itineraries/{id}/revision-jobs", status_code=202)
    def revise(r: Request, id: str, req: Revision):
        return submit(r.state.user, req, id)

    @a.get("/jobs/{id}")
    def poll(r: Request, id: str):
        return c.jobs.poll(r.state.user, id)

    @a.delete("/jobs/{id}")
    def cancel(r: Request, id: str):
        return c.jobs.poll(r.state.user, id, True)
