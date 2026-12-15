from fastapi import Request, Response
from backend.contracts.trip import Record, ID
from backend.readiness.status import status
from .errors import Busy
import time


class Code(Record):
    code: ID


def register(a, c):
    attempts = []

    @a.get("/health/live")
    def live():
        return {"live": True}

    @a.post("/session/bootstrap")
    def login(payload: Code, response: Response):
        with c.lock:
            attempts[:] = [t for t in attempts if time.monotonic() - t < 60]
            if len(attempts) >= 10:
                raise Busy()
            attempts.append(time.monotonic())
            c.check()
            p = c.sessions.exchange(payload.code)
            c.log.emit("login", "ok")
            response.set_cookie("brr", p.sid, secure=True, httponly=True, samesite="strict")
            return dict(owner=p.owner, csrf=p.csrf)

    @a.get("/session")
    def current_session(r: Request):
        return dict(owner=r.state.user.owner, csrf=r.state.user.csrf)

    @a.delete("/session")
    def logout(r: Request, response: Response):
        with c.lock:
            p = r.state.user
            c.sessions.revoke(p)
            c.jobs.invalidate(p.sid)
            response.delete_cookie("brr")
            c.log.emit("logout", "ok")
            return {"signedOut": True}

    @a.get("/health")
    def health(r: Request):
        return status(
            c.log,
            c.gateway.ready,
            (c.store.root / "sources/feed.sqlite").is_file(),
            c.store.pending(),
            c.jobs.count,
        ) | dict(reset=c.reset)
