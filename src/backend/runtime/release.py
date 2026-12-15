from contextlib import contextmanager
import fcntl, os, hashlib, json, shutil
from .settings import HOME


@contextmanager
def exclusive(home=HOME):
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    if home.resolve() != home or home.stat().st_uid != os.getuid() or home.stat().st_mode & 0o077:
        raise PermissionError()
    with (home / "runtime.lock").open("a") as f:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def hashes(root, *, include_legacy_env=False):
    return {
        str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
        for tree in [
            "src/backend",
            "config",
            "dist",
            "scripts",
            "requirements.lock",
            "package-lock.json",
        ]
        for p in ([root / tree] if (root / tree).is_file() else sorted((root / tree).rglob("*")))
        if p.is_file()
        and "__pycache__" not in p.parts
        and (include_legacy_env or not {".venv", "venv", "node_modules"}.intersection(p.relative_to(root).parts))
        and p.suffix in (".py", ".sql", ".json", ".toml", ".html", ".css", ".js", ".lock", ".jpg", ".jpeg", ".png", ".webp")
    }


def stage(root, dest):
    files = hashes(root)
    if "dist/index.html" not in files:
        raise ValueError()
    dest.mkdir(parents=True, exist_ok=False)
    for name in files:
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / name, target)
    (dest / "manifest.json").write_text(json.dumps(dict(schema=1, files=files), sort_keys=True))
    verify(dest)


def verify(root):
    for file in (root / "dist").rglob("*"):
        if file.is_symlink() or (file.is_file() and file.suffix not in (".html", ".css", ".js", ".jpg", ".jpeg", ".png", ".webp")):
            raise ValueError("Unexpected public artifact")
    manifest = json.loads((root / "manifest.json").read_text())
    # Earlier candidates bundled scripts/.venv. Always verify every file present in a release.
    if manifest != {"schema": 1, "files": hashes(root, include_legacy_env=True)} or not (root / "dist/index.html").is_file():
        raise ValueError("Incompatible release")


def switch(root, home=HOME):
    root = root.resolve()
    verify(root)
    active = home / "active"
    marker = home / "switch.pending"
    marker.write_text(str(root))
    if active.exists():
        (home / "previous").write_text(active.read_text())
    os.replace(marker, active)
