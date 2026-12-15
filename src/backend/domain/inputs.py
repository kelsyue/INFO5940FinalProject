from datetime import datetime, time, timezone
from backend.sources.service_time import NY


def local(d, s, zone=NY):
    naive = datetime.combine(d, time.fromisoformat(s))
    matches = {
        x.astimezone(timezone.utc)
        for fold in (0, 1)
        if (x := naive.replace(tzinfo=zone, fold=fold))
        .astimezone(timezone.utc)
        .astimezone(zone)
        .replace(tzinfo=None)
        == naive
    }
    if len(matches) != 1:
        raise ValueError("Ambiguous or nonexistent time. Choose an unambiguous Eastern time.")
    return matches.pop()


def check(t, venues):
    from zoneinfo import ZoneInfo
    zone = ZoneInfo(t.timezone)
    if not (set(t.must + t.avoid) | set(t.confirmed)) <= {v.id for v in venues if v.city == t.city}:
        raise ValueError("Unknown venue")
    if t.terminal and t.terminal not in ("Airport", "Commons", "Schwartz"):
        raise ValueError("Unknown stop")
    if t.board:
        local(t.start, t.board, zone)
    for d, a, b in t.confirmed.values():
        if not 0 <= (d - t.start).days < t.days:
            raise ValueError("Check confirmation date")
        local(d, a, zone)
        local(d, b, zone)
