from concurrent.futures import ThreadPoolExecutor
from backend.identity.sessions import token
from backend.api.errors import Busy, Conflict, Missing
import time


class Jobs:
    def __init__(self, lock, clock=time.monotonic):
        self.clock = clock
        self.lock = lock
        self.jobs = {}
        self.pool = ThreadPoolExecutor(1)
        self.count = 0

    def expire(self, j):
        now = self.clock()
        if (j.state in ("running", "queued") and now >= j.until) or (
            j.state == "succeeded" and now >= j.expires
        ):
            j.state = "expired"
            j.result = None

    def submit(self, p, guard, work, id=None, v=0, fingerprint=None):
        from types import SimpleNamespace

        with self.lock:
            for existing in self.jobs.values():
                self.expire(existing)
                if (fingerprint is not None and existing.sid == p.sid
                        and existing.state in ("queued", "running")
                        and existing.fingerprint == fingerprint):
                    raise Conflict()
            if self.count >= 2:
                raise Busy()
            guard()
            now = self.clock()
            key = token()
            for k, j in list(self.jobs.items()):
                self.expire(j)
                if now > j.until + 360:
                    del self.jobs[k]
            j = SimpleNamespace(
                sid=p.sid, state="queued", guard=guard, result=None, id=id, v=v, until=now + 150,
                fingerprint=fingerprint,
            )
            self.jobs[key] = j
            self.count += 1
            self.pool.submit(self.run, j, key, work)
            return dict(job=key, state="queued")

    def run(self, j, key, work):
        try:
            with self.lock:
                self.expire(j)
                if j.state != "queued":
                    return
                j.guard()
                j.state = "running"
            result = work(j.until, lambda: j.state != "running")
            with self.lock:
                j.guard()
                self.expire(j)
                if j.state == "running":
                    j.result = dict(**result, job=key, confirm=token())
                    j.state = "succeeded"
                    j.expires = self.clock() + 300
        except Exception:
            with self.lock:
                if j.state in ("queued", "running"):
                    j.state = "failed"
                    self.expire(j)
        finally:
            with self.lock:
                self.count -= 1

    def poll(self, p, k, cancel=False):
        with self.lock:
            j = self.jobs.get(k)
            if not j or j.sid != p.sid:
                raise Missing()
            if cancel:
                j.state = "cancelled"
                j.result = None
            self.expire(j)
            if j.state != "cancelled":
                j.guard()
            return dict(state=j.state, result=j.result)

    def invalidate(self, sid=None):
        for j in self.jobs.values():
            if not sid or j.sid == sid:
                j.state = "cancelled"
                j.result = None

    def resolve(self, p, k):
        result = self.poll(p, k)["result"]
        j = self.jobs[k]
        if not result or result.get("pending"):
            raise Conflict()
        return result["plan"], j.id, j.v, result["confirm"]
