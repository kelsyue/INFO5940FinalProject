import subprocess, secrets, os
from .settings import DATA, HOME, MOUNT, AUDIT
from .workspace import volume, verify
from backend.storage.repository import Store


def create():
    if os.geteuid() == 0 or MOUNT.exists() or (HOME / "volume.id").exists():
        raise PermissionError()
    os.umask(0o077)
    HOME.mkdir(parents=True, exist_ok=True, mode=0o700)
    image = HOME / "workspace.sparseimage"
    if image.exists():
        raise FileExistsError()
    secret = secrets.token_hex(32)
    for args in [
        [
            "create",
            "-type",
            "SPARSE",
            "-fs",
            "APFS",
            "-size",
            "2g",
            "-volname",
            "BigRedRoutes",
            "-encryption",
            "AES-256",
            "-stdinpass",
            str(image),
        ],
        [
            "attach",
            "-stdinpass",
            "-owners",
            "on",
            "-mountpoint",
            str(MOUNT),
            "-nobrowse",
            str(image),
        ],
    ]:
        subprocess.run(
            ["/usr/bin/hdiutil", *args],
            input=(secret + "\n").encode(),
            check=True,
            capture_output=True,
        )
    uid = volume(MOUNT)["VolumeUUID"]
    from uuid import UUID

    UUID(uid)
    # Pass the password over a pipe, never as a process argument.
    command = f'add-generic-password -s BigRedRoutes.workspace -a {uid} -T "" -w {secret}\n'
    subprocess.run(
        ["/usr/bin/security", "-i"], input=command.encode(), check=True, capture_output=True
    )
    import hmac

    retrieved = subprocess.run(
        [
            "/usr/bin/security",
            "find-generic-password",
            "-s",
            "BigRedRoutes.workspace",
            "-a",
            uid,
            "-w",
        ],
        capture_output=True,
        check=True,
    ).stdout.strip()
    if not hmac.compare_digest(retrieved, secret.encode()):
        raise PermissionError()
    (HOME / "volume.id").write_text(uid)
    for name in ["live", "control", "recovery", "sources", "tls"]:
        (DATA / name).mkdir(parents=True, mode=0o700)
    verify()
    Store(DATA, "Verifier", True)


def audit_instructions():
    import shlex, pwd

    owner = pwd.getpwuid(os.getuid()).pw_name
    if AUDIT.exists():
        raise FileExistsError()
    print(
        "Run separately after inspecting the system-owned parent. Never run the application with sudo."
    )
    print("sudo mkdir -m 755", shlex.quote(str(AUDIT.parent.parent)))
    print("sudo mkdir -m 755", shlex.quote(str(AUDIT.parent)))
    print("sudo touch", shlex.quote(str(AUDIT)))
    print("sudo chmod 600", shlex.quote(str(AUDIT)))
    print("sudo chmod +a", shlex.quote("user:" + owner + " allow append"), shlex.quote(str(AUDIT)))
    print("sudo chflags sappnd", shlex.quote(str(AUDIT)))
