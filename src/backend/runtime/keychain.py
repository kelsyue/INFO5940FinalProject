import subprocess
from .settings import HOME, MOUNT


def unlock():
    secret = subprocess.run(
        [
            "/usr/bin/security",
            "find-generic-password",
            "-s",
            "BigRedRoutes.workspace",
            "-a",
            (HOME / "volume.id").read_text().strip(),
            "-w",
        ],
        capture_output=True,
        timeout=60,
        check=True,
    ).stdout
    if not secret.strip():
        raise PermissionError("Keychain access required")
    if MOUNT.is_mount():
        return False
    subprocess.run(
        [
            "/usr/bin/hdiutil",
            "attach",
            "-stdinpass",
            "-owners",
            "on",
            "-nobrowse",
            "-mountpoint",
            str(MOUNT),
            str(HOME / "workspace.sparseimage"),
        ],
        input=secret,
        check=True,
        timeout=60,
        capture_output=True,
    )
    return True
