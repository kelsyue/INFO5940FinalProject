import subprocess, time, os, shutil
from pathlib import Path
from contextlib import contextmanager
from backend.model.gateway import Gateway, request


@contextmanager
def service():
    child = None
    gateway = Gateway()
    try:
        try:
            request("/api/tags", None, 2)
        except ConnectionRefusedError:
            try:
                executable = shutil.which("ollama")
                bundled = Path("/Applications/Ollama.app/Contents/Resources/ollama")
                if not executable and bundled.is_file():
                    executable = str(bundled)
                if not executable:
                    raise FileNotFoundError("Ollama unavailable")
                child = subprocess.Popen(
                    [executable, "serve"],
                    env={**os.environ, "OLLAMA_HOST": "127.0.0.1:11434"},
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                for _ in range(30):
                    if child.poll() != None:
                        break
                    time.sleep(0.3)
                    try:
                        request("/api/tags", None, 1)
                        break
                    except OSError:
                        pass
            except OSError:
                pass
        except Exception:
            pass
        try:
            gateway.probe()
        except Exception:
            gateway.ready = False
        yield gateway
    finally:
        if child and child.poll() is None:
            child.terminate()
            try:
                child.wait(5)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()
