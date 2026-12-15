import os, stat
from .settings import AUDIT
from .workspace import volume, verify


def check_log(path=AUDIT):
    if (
        not (getattr(path.stat(), "st_flags", 0) & getattr(stat, "SF_APPEND", 0x40000))
        or path.resolve() != path
        or not stat.S_ISREG(path.stat().st_mode)
        or path.stat().st_nlink != 1
        or path.stat().st_uid != 0
        or path.stat().st_mode & 0o077
        or os.access(path, os.R_OK)
    ):
        raise PermissionError("Audit permissions")
    for parent in path.parents:
        if parent.stat().st_uid != 0 or os.access(parent, os.W_OK):
            raise PermissionError("Audit parent")


def preflight():
    verify()
    info = volume("/System/Volumes/Data")
    if not (info.get("FileVault") or info.get("Encrypted")):
        raise PermissionError("Encrypted audit storage required")
    check_log()
