from datetime import datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")


def seconds(value):
    h, m, s = map(int, value.split(":"))
    if not (0 <= h < 100 and 0 <= m < 60 and 0 <= s < 60):
        raise ValueError("Invalid service time")
    return h * 3600 + m * 60 + s


def instant(d, s):
    return datetime.combine(d, time(12), NY).astimezone(timezone.utc) + timedelta(seconds=s - 43200)


def active(db, d):
    key = d.strftime("%Y%m%d")
    result = {
        k
        for k, mask in db.execute(
            "select id,mask from calendar where start<=? and end>=?", (key, key)
        )
        if mask[d.weekday()] == "1"
    }
    for k, op in db.execute("select id,op from exceptions where day=?", (key,)):
        (result.add if op == "1" else result.discard)(k)
    return result
