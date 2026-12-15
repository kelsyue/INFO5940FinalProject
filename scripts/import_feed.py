import argparse, sys
from pathlib import Path
from backend.runtime.security import preflight
from backend.runtime.settings import DATA
from backend.runtime.release import exclusive
from backend.sources.catalog import load
import hashlib
from backend.audit.append import Audit
from backend.sources.gtfs_import import build

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("archive", type=Path)
    p.add_argument("--permission-reviewed", required=True, action="store_true")
    a = p.parse_args()
    try:
        preflight()
        log = Audit()
        log.emit("source", "start")
        with exclusive():
            if (
                a.archive.stat().st_size > 64 * 1024**2
                or hashlib.sha256(a.archive.read_bytes()).hexdigest() != load("tcat-stops")["hash"]
            ):
                raise ValueError("Qualify this version first")
            print(build(a.archive, DATA / "sources"))
            log.emit("source", "ok")
    except Exception:
        sys.exit("Import unavailable. Verify workspace, permissions and feed.")
