"""Start only the locally installed NYC router and clean up our child."""
from contextlib import contextmanager
import json, os, shutil, socket, subprocess, time
from .settings import HOME

@contextmanager
def service():
    directory = HOME / "transit/nyc"
    child = None
    previous = {key: os.environ.get(key) for key in ("BRR_OTP_ENABLED", "BRR_OTP_FEED_START", "BRR_OTP_FEED_END", "BRR_OTP_FEED_SOURCE")}
    os.environ.pop("BRR_OTP_ENABLED", None)
    try:
        java = shutil.which("java")
        metadata = json.loads((directory / "feed.json").read_text()) if (directory / "feed.json").is_file() else None
        if java and metadata and (directory / "otp.jar").is_file() and (directory / "graph.obj").is_file():
            with socket.socket() as probe:
                probe.bind(("127.0.0.1", 8080))
            child = subprocess.Popen([java, "-Xmx3G", "-jar", str(directory / "otp.jar"), "--load", "--bindAddress", "127.0.0.1", str(directory)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            for _ in range(120):
                if child.poll() is not None: break
                try:
                    with socket.create_connection(("127.0.0.1", 8080), timeout=0.2): break
                except OSError: time.sleep(0.25)
            else:
                raise OSError("Transit router startup timed out")
            if child.poll() is None:
                os.environ.update(BRR_OTP_ENABLED="yes", BRR_OTP_FEED_START=metadata["start"], BRR_OTP_FEED_END=metadata["end"], BRR_OTP_FEED_SOURCE=metadata["source"])
    except (OSError, ValueError, KeyError, TypeError):
        if child and child.poll() is None:
            child.terminate()
            try: child.wait(5)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()
        child = None
    try:
        yield
    finally:
        for key, value in previous.items():
            if value is None: os.environ.pop(key, None)
            else: os.environ[key] = value
        if child and child.poll() is None:
            child.terminate()
            try: child.wait(5)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()
