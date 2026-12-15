from backend.runtime.security import check_log
from backend.audit.append import Audit
import sys

if __name__ == "__main__":
    check_log()
    if sys.argv[1:] == ["--append-test"]:
        Audit().emit("integrity", "ok")
    print("Log checks passed")
