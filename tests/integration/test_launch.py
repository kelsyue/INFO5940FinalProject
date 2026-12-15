from contextlib import ExitStack
from backend.runtime.launcher import reserve
from backend.runtime import ollama
from backend.runtime.tls import issue, inspect
import pytest


def test_conflict():
    with ExitStack() as stack:
        s = reserve(stack, 0)[0]
        port = s.getsockname()[1]
        with pytest.raises(OSError):
            reserve(stack, port)
        assert s.fileno() >= 0


def test_tls(tmp_path):
    root = tmp_path / "tls"
    assert issue(root) == inspect(root)
    (root / "server.key").chmod(0o644)
    with pytest.raises(PermissionError):
        inspect(root)


@pytest.mark.parametrize("borrowed", [True, False])
def test_ownership(monkeypatch, borrowed):
    stopped = []

    class Child:
        def terminate(self):
            stopped.append(True)

        def poll(self):
            return None

        def wait(self, *a):
            pass

    def request(*a):
        if not borrowed:
            raise ConnectionRefusedError()

    monkeypatch.setattr(ollama, "request", request)
    monkeypatch.setattr(ollama.shutil, "which", lambda name: "/test/ollama")
    monkeypatch.setattr(ollama.Gateway, "probe", lambda self: None)
    monkeypatch.setattr(ollama.time, "sleep", lambda t: None)
    monkeypatch.setattr(ollama.subprocess, "Popen", lambda *a, **k: Child())
    with ollama.service():
        pass
    assert bool(stopped) != borrowed
