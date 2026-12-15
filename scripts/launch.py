from backend.runtime.settings import ROOT
import sys, os
from pathlib import Path
from backend.runtime.release import HOME, verify

if __name__ == "__main__":
    try:
        path = Path((HOME / "active").read_text())
        verify(path)
        if path != ROOT:
            os.execve(
                sys.executable,
                [sys.executable, "-B", str(path / "scripts/launch.py")],
                {**os.environ, "PYTHONPATH": str(path / "src")},
            )
        from backend.runtime.launcher import launch

        launch()
    except Exception:
        sys.exit(
            "Launch blocked. Check release, single instance, storage, TLS and audit readiness."
        )
