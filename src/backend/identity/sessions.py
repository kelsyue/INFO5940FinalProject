from dataclasses import dataclass
import time, secrets
from threading import RLock


def token():
    return secrets.token_urlsafe(24)


@dataclass
class Principal:
    owner: str
    sid: str
    csrf: str
    issued: float
    seen: float


class Sessions:
    def __init__(self, owner, clock=time.monotonic):
        self.lock = RLock()
        self.owner = owner
        self.clock = clock
        self.sessions = {}
        self.bootstrap = token()
        self.at = clock()

    def exchange(self, code):
        with self.lock:
            now = self.clock()
            if (
                not self.bootstrap
                or now - self.at >= 60
                or not secrets.compare_digest(code.encode(), self.bootstrap.encode())
            ):
                raise PermissionError()
            self.bootstrap = None
            p = Principal(self.owner, token(), token(), now, now)
            self.sessions[p.sid] = p
            return p

    def get(self, sid, touch=True):
        with self.lock:
            p = self.sessions.get(sid)
            now = self.clock()
            if not p or now - p.issued >= 28800 or now - p.seen >= 1800:
                self.sessions.pop(sid, None)
                raise PermissionError()
            if touch:
                p.seen = now
            return p

    def revoke(self, p):
        with self.lock:
            self.sessions.pop(p.sid, None)
