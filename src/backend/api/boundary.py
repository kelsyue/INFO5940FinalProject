from fastapi import Request
from backend.runtime.settings import ORIGIN
from backend.identity.guards import csrf
from .errors import error


def install(app, session, log):
    @app.middleware("http")
    async def boundary(r: Request, call_next):
        async def handle():
            if (
                r.headers.get("host") != "localhost:8443"
                or r.url.scheme != "https"
                or r.headers.get("origin", ORIGIN) != ORIGIN
            ):
                return error(403, "Use the local secure origin")
            write = r.method not in ("GET", "HEAD")
            if write:
                if r.headers.get("origin") != ORIGIN:
                    return error(403, "Origin required")
                data = bytearray()
                async for chunk in r.stream():
                    if len(data) + len(chunk) > 32768:
                        return error(413, "Request too large")
                    data.extend(chunk)
                r._body = bytes(data)
            if r.url.path.startswith("/api/") and r.url.path not in (
                "/api/v1/health/live",
                "/api/v1/session/bootstrap",
            ):
                try:
                    r.state.user = session.get(r.cookies.get("brr"))
                except PermissionError:
                    return error(401, "Start a new local session")
                if write:
                    csrf(r.state.user, r.headers.get("x-csrf"))
            return await call_next(r)

        try:
            res = await handle()
            if res.status_code in (401, 403):
                log.emit("access", "denied")
        except PermissionError:
            res = error(403, "Access denied")
        except Exception:
            res = error(503, "Local service unavailable. Check protected storage.")
        res.headers.update(
            {
                "Content-Security-Policy": "default-src 'self'; connect-src 'self' https://tiles.openfreemap.org; worker-src 'self' blob:; img-src 'self' data: blob: https://tile.openstreetmap.org https://tiles.openfreemap.org; frame-ancestors 'none'; object-src 'none'; base-uri 'none'; form-action 'self'",
                "X-Frame-Options": "DENY",
                "X-Content-Type-Options": "nosniff",
                "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
                "Referrer-Policy": "strict-origin-when-cross-origin",
                "Cache-Control": "no-store",
            }
        )
        return res
