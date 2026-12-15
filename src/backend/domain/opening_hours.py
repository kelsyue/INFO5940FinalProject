"""Conservative subset of OSM opening_hours; unknown syntax stays unknown."""
import re

DAYS = ("Mo", "Tu", "We", "Th", "Fr", "Sa", "Su")

def intervals(raw, day):
    if raw == "24/7":
        return [(0, 1439)]
    if not raw:
        return None
    raw = re.sub(r",\s+", ",", raw)
    found = []
    for clause in raw.split(";"):
        match = re.fullmatch(r"\s*((?:(?:Mo|Tu|We|Th|Fr|Sa|Su)(?:-(?:Mo|Tu|We|Th|Fr|Sa|Su))?)(?:,(?:Mo|Tu|We|Th|Fr|Sa|Su)(?:-(?:Mo|Tu|We|Th|Fr|Sa|Su))?)*)\s+((?:[0-2]\d:[0-5]\d-[0-2]\d:[0-5]\d)(?:,[0-2]\d:[0-5]\d-[0-2]\d:[0-5]\d)*)\s*", clause)
        if not match:
            return None
        days = set()
        for part in match[1].split(","):
            ends = part.split("-")
            start, end = DAYS.index(ends[0]), DAYS.index(ends[-1])
            while True:
                days.add(start)
                if start == end: break
                start = (start + 1) % 7
        for pair in match[2].split(","):
            a, b = pair.split("-")
            ah, am = map(int, a.split(":")); bh, bm = map(int, b.split(":"))
            start, end = ah*60+am, bh*60+bm
            if ah > 23 or bh > 24 or end > 1440 or start >= end: return None
            if day.weekday() in days: found.append((start, end))
    return found
