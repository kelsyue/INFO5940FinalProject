"""Conservative checks for a single returned route against a declared stop gap."""
from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo
from math import isfinite


def check_route(route, departure, deadline, source, coverage, zone):
    def unknown(reason):
        return {"status": "unverified", "reason": reason}
    if not source or not coverage or deadline is None:
        return unknown("A source, covered date and both stop times are required.")
    try:
        start = datetime.fromisoformat(route["start"])
        end = datetime.fromisoformat(route["end"])
        duration = route["duration"]
        if not isinstance(route.get("legs"), list) or not route["legs"]:
            return unknown("Route legs are unavailable.")
        if (start.utcoffset() is None or end.utcoffset() is None
                or departure.utcoffset() is None or deadline.utcoffset() is None
                or isinstance(duration, bool) or not isinstance(duration, (int, float))
                or not isfinite(duration) or duration < 0):
            return unknown("The route has invalid or incomplete time data.")
        first, last = (date.fromisoformat(x) for x in coverage)
        if first > last or not (first <= start.astimezone(ZoneInfo(zone)).date() <= last and first <= end.astimezone(ZoneInfo(zone)).date() <= last):
            return unknown("The route falls outside the stated source coverage.")
        start, end = start.astimezone(timezone.utc), end.astimezone(timezone.utc)
        departure, deadline = departure.astimezone(timezone.utc), deadline.astimezone(timezone.utc)
        if deadline < departure or end < start or abs((end - start).total_seconds() - duration) > 1:
            return unknown("The route or stop times are inconsistent.")
        if start < departure:
            return unknown("The returned route starts before the requested departure.")
        if end <= deadline:
            return {"status": "fits", "reason": "The scheduled route fits the provided stop gap; service is not guaranteed."}
        return {"status": "conflicts", "reason": "The scheduled route arrives after the next stop starts."}
    except (KeyError, ValueError, TypeError, OverflowError):
        return unknown("The route has invalid or incomplete time data.")
