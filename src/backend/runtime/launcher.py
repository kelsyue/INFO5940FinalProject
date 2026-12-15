import socket, ssl, subprocess, threading, time, os, webbrowser, sys
from contextlib import ExitStack
from http.client import HTTPSConnection
import uvicorn
from backend.runtime.settings import HOME, MOUNT, DATA, ROOT, ORIGIN
from backend.runtime.release import exclusive, verify
from backend.runtime.security import preflight, check_log
from backend.runtime.keychain import unlock
from backend.runtime.tls import active
from backend.runtime.ollama import service
from backend.runtime.otp import service as transit_service
from backend.storage.repository import Store
from backend.lifecycle.recovery import resume
from backend.app import create
from backend.identity.sessions import Sessions
from backend.audit.append import Audit


def reserve(stack, port=8443):
    sockets = []
    for family, host in [(socket.AF_INET, "127.0.0.1"), (socket.AF_INET6, "::1")]:
        s = stack.enter_context(socket.socket(family, socket.SOCK_STREAM))
        if family == socket.AF_INET6:
            s.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)
        s.bind((host, port))
        s.listen(32)
        sockets.append(s)
    return sockets


def launch():
    os.umask(0o077)
    if os.getuid() == 0 or not sys.stdout.isatty():
        raise PermissionError()
    with ExitStack() as stack:
        stack.enter_context(exclusive())
        verify(ROOT)
        if (HOME / "active").read_text() != str(ROOT):
            raise ValueError()
        if not MOUNT.is_mount():
            unlock()
        preflight()
        tls = active()
        log = Audit()
        log.emit("startup", "start")
        store = Store(DATA, "Verifier")
        resume(store)
        sockets = reserve(stack)
        gateway = stack.enter_context(service())
        stack.enter_context(transit_service())
        device = DATA.stat().st_dev

        def guard():
            if DATA.stat().st_dev != device or not MOUNT.is_mount() or not log.healthy:
                raise OSError()
            check_log()
            active()

        auth = Sessions("Verifier")
        app = create(store, auth, log, gateway, guard)
        stack.callback(app.state.context.jobs.pool.shutdown)
        server = uvicorn.Server(
            uvicorn.Config(
                app,
                access_log=False,
                log_config=None,
                log_level="critical",
                proxy_headers=False,
                ssl_keyfile=str(tls / "server.key"),
                ssl_certfile=str(tls / "cert.pem"),
            )
        )

        def open_when_ready():
            try:
                ctx = ssl.create_default_context(cafile=str(tls / "cert.pem"))
                c = HTTPSConnection("localhost", 8443, timeout=8, context=ctx)
                c.request("GET", "/api/v1/health/live")
                if c.getresponse().status != 200:
                    raise OSError()
                c.close()
                log.emit("startup", "ok")
                auth.at = time.monotonic()
                webbrowser.open(ORIGIN + "/#launch=" + auth.bootstrap)
            except Exception:
                server.should_exit = True

        threading.Thread(target=open_when_ready, daemon=True).start()
        server.run(sockets=sockets)
