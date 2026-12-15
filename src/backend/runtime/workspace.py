import subprocess, plistlib, os
from .settings import MOUNT, DATA, HOME


def volume(path):
    return plistlib.loads(
        subprocess.check_output(["/usr/sbin/diskutil", "info", "-plist", str(path)], timeout=10)
    )


def image_encrypted():
    image = HOME / "workspace.sparseimage"
    images = plistlib.loads(
        subprocess.check_output(["/usr/bin/hdiutil", "info", "-plist"], timeout=10)
    )["images"]
    matches = [
        item
        for item in images
        if item.get("image-path") == str(image)
        and any(entry.get("mount-point") == str(MOUNT) for entry in item.get("system-entities", []))
    ]
    return len(matches) == 1 and matches[0].get("image-encrypted") is True


def verify():
    if os.geteuid() == 0 or not MOUNT.is_mount() or MOUNT.is_symlink():
        raise PermissionError("Protected volume required")
    info = volume(MOUNT)
    if (
        not info.get("VolumeUUID")
        or info["VolumeUUID"] != (HOME / "volume.id").read_text().strip()
        or not image_encrypted()
    ):
        raise PermissionError("Verify encrypted workspace")
    for p in [DATA, *[DATA / k for k in ("live", "control", "sources", "recovery", "tls")]]:
        if p.resolve() != p or p.stat().st_uid != os.getuid() or p.stat().st_mode & 0o077:
            raise PermissionError("Unsafe directory")
    return DATA
