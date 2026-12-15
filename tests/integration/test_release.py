from backend.runtime.settings import ROOT
import pytest
from backend.runtime.release import exclusive, stage, switch


def test_release(tmp_path):
    with exclusive(tmp_path):
        with pytest.raises(BlockingIOError):
            with exclusive(tmp_path):
                pass
        dest = tmp_path / "candidate"
        if not (ROOT / "dist/index.html").exists():
            pytest.skip("Build frontend first")
        stage(ROOT, dest)
        switch(dest, tmp_path)
        (dest / "manifest.json").write_text('{"schema":2}')
        with pytest.raises(ValueError):
            switch(dest, tmp_path)


def test_stage_omits_embedded_environments_and_checks_old_manifests(tmp_path):
    import json
    from backend.runtime.release import hashes, verify

    root = tmp_path / "source"
    for name in ["scripts/.venv/bin/helper.py", "scripts/venv/lib/x.py", "dist/index.html", "scripts/launch.py"]:
        path = root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text("example")
    dest = tmp_path / "candidate"
    stage(root, dest)
    assert set(hashes(dest)) == {"dist/index.html", "scripts/launch.py"}
    assert not (dest / "scripts/.venv").exists()
    (root / "manifest.json").write_text(json.dumps({"schema": 1, "files": hashes(root, include_legacy_env=True)}))
    verify(root)
    (root / "scripts/.venv/bin/helper.py").write_text("edited")
    with pytest.raises(ValueError):
        verify(root)
