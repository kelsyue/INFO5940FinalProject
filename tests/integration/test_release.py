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
