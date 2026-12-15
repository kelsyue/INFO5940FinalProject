from datetime import timedelta
from .inputs import local


def minute(s):
    h, m = map(int, s.split(":"))
    return 60 * h + m


def window(t, i):
    from zoneinfo import ZoneInfo
    zone = ZoneInfo(t.timezone)
    d = t.start + timedelta(days=i)
    lows = []
    highs = []
    if i and i < t.days - 1:
        lows.append(540)
        highs.append(1080)
    for applies, w in [(i == 0, t.first), (i == t.days - 1, t.last)]:
        if applies and w:
            a, b = w
            local(d, a, zone)
            local(d, b, zone)
            lows.append(minute(a))
            highs.append(minute(b))
    if i == 0 and t.arrival:
        local(d, t.arrival, zone)
        lows.append(minute(t.arrival) + t.after)
    if i == t.days - 1 and t.departure:
        local(d, t.departure, zone)
        highs.append(minute(t.departure) - t.before)
    # Compare instants on the timeline, then convert the buffered boundary to the
    # destination's calendar day. A later arrival or earlier departure makes
    # dates outside the available travel interval unschedulable.
    for instant, buffer, is_arrival in ((t.arrival_instant, t.after, True), (t.departure_instant, -t.before, False)):
        if instant:
            from datetime import timezone
            local_boundary = (instant.astimezone(timezone.utc) + timedelta(minutes=buffer)).astimezone(zone)
            boundary_date = local_boundary.date()
            if is_arrival:
                if d < boundary_date: lows.append(1440)
                elif d == boundary_date:
                    n = local_boundary.hour * 60 + local_boundary.minute
                    lows.append(n + (1 if local_boundary.second or local_boundary.microsecond else 0))
            else:
                if d > boundary_date: highs.append(0)
                elif d == boundary_date: highs.append(local_boundary.hour * 60 + local_boundary.minute)
    if not lows or not highs:
        return None
    return max(lows), min(highs)
