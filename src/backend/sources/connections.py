from datetime import timedelta
import time
from .service_time import NY, active, instant


def legs(db, d, origins=None, ends=None):
    key = d.strftime("%Y%m%d")
    if db.execute("select 1 from bounds where start>? or end<?", (key, key)).fetchone():
        return
    for offset in range(5):
        service = d - timedelta(days=offset)
        enabled = active(db, service)
        if not enabled:
            continue
        for trip, s in db.execute("select id,service from trips"):
            if s not in enabled:
                continue
            rows = list(
                db.execute(
                    "select stop,arr,dep,pick,dropoff from times where trip=? order by seq", (trip,)
                )
            )
            for i, (a, _, dep, pick, _) in enumerate(rows):
                if origins and a not in origins:
                    continue
                start = instant(service, dep)
                if pick != "0" or start.astimezone(NY).date() != d:
                    continue
                for b, arr, _, _, drop in rows[i + 1 :]:
                    if (not ends or b in ends) and drop == "0" and arr > dep:
                        yield a, b, start, instant(service, arr), trip, service


def paths(edges, origin, end, minimum, until):
    graph = {}
    for edge in edges:
        if time.monotonic() > until:
            raise TimeoutError()
        if edge[0] == origin or edge[0] in minimum:
            graph.setdefault(edge[0], []).append(edge)
    stack = [(origin, [], {origin})]
    while stack:
        a, path, seen = stack.pop()
        for e in graph.get(a, []):
            if time.monotonic() > until:
                raise TimeoutError()
            if e[1] in seen:
                continue
            if path and (
                a not in minimum
                or (e[2] - path[-1][3]).total_seconds() < minimum[a]
                or any(row[4:] == e[4:] for row in path)
            ):
                continue
            if e[1] == end:
                yield path + [e]
            elif e[1] in minimum:
                stack.append((e[1], path + [e], seen | {e[1]}))
