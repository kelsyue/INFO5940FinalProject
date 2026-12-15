import json, os, threading
from .events import event
from backend.runtime.security import check_log
from backend.runtime.settings import AUDIT
from backend.readiness.alerts import Alerts


class Audit:
    def __init__(self):
        self.alerts = Alerts()
        self.lock = threading.Lock()
        self.healthy = True

    def emit(self, code, outcome):
        payload = (json.dumps(event(code, outcome)) + "\n").encode()
        with self.lock:
            try:
                check_log()
                fd = os.open(AUDIT, os.O_WRONLY | os.O_APPEND | os.O_NOFOLLOW)
                try:
                    if not os.path.samestat(os.fstat(fd), AUDIT.stat()) or os.write(
                        fd, payload
                    ) != len(payload):
                        raise OSError("Audit failure")
                    os.fsync(fd)
                finally:
                    os.close(fd)
                self.alerts.record(code, outcome)
            except OSError:
                self.healthy = False
                raise
