import sys
from backend.runtime.release import exclusive
from backend.runtime.security import preflight
from backend.runtime.settings import DATA
from backend.storage.repository import Store
from backend.lifecycle.recovery import restore
from backend.orchestration.planning import verify
from backend.audit.append import Audit
from datetime import datetime

if __name__ == "__main__":
    with exclusive():
        preflight()
        s = Store(DATA, "Verifier")
        print("Snapshot time", datetime.fromtimestamp(s.copy.stat().st_mtime))
        if sys.argv[1:] == ["--replace-live"]:
            log = Audit()
            log.emit("restore", "start")
            try:
                restore(s, lambda plan: verify(plan, legacy_snapshot=True))
            except Exception:
                log.emit("restore", "failed")
                sys.exit("Recovery failed")
            log.emit("restore", "ok")
