from fastapi import Request
from backend.contracts.operations import Save, Reset
from backend.identity.sessions import token
from .errors import Conflict


def register(a, c):
    @a.get("/itineraries")
    def page(cursor: str | None = None):
        with c.lock:
            return c.store.page(cursor)

    @a.get("/itineraries/{id}")
    def get(id: str):
        with c.lock:
            return c.store.get(id)

    @a.post("/itineraries")
    def save(r: Request, req: Save):
        with c.lock:
            c.sessions.get(r.state.user.sid)
            c.log.emit("save", "start")
            receipt = c.plans.save(req, lambda: c.jobs.resolve(r.state.user, req.job))
            c.reset = token()
            c.log.emit("backup", "failed" if receipt["pending"] else "ok")
            return receipt

    @a.delete("/itineraries/{id}")
    def remove(r: Request, id: str, version: int):
        with c.lock:
            c.sessions.get(r.state.user.sid)
            c.log.emit("delete", "start")
            c.plans.remove(id, version, c.jobs.invalidate)
            c.reset = token()
            return dict(deleted=True)

    @a.post("/local-plans/reset")
    def reset(r: Request, req: Reset):
        with c.lock:
            c.sessions.get(r.state.user.sid)
            if req.confirmation != c.reset:
                raise Conflict()
            c.log.emit("reset", "start")
            c.plans.remove(None, None, c.jobs.invalidate)
            c.reset = token()
            return dict(reset=True)
