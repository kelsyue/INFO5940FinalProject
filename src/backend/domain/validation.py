from datetime import timedelta
from .inputs import check
from .windows import window
from .schedule import CAP, opening


def validate(p, venues, *, legacy_snapshot=False):
    t = p.trip
    check(t, venues)
    if len(p.days) != t.days:
        raise ValueError()
    index = {v.id: v for v in venues}
    seen = set(t.avoid)
    for i, day in enumerate(p.days):
        d = t.start + timedelta(days=i)
        w = window(t, i)
        full_day = t.fuller_day and day.coverage_version == 1
        if day.coverage_version not in (0, 1) or (day.coverage_version == 1 and not t.fuller_day):
            raise ValueError("Invalid scheduling policy")
        cap = {"Relaxed": 4, "Balanced": 5, "Packed": 6}[t.pace] if full_day else CAP[t.pace]
        if day.date != str(d) or len(day.visits) > cap:
            raise ValueError()
        if legacy_snapshot:
            seen = set(t.avoid)
        prev = None
        cost = t.food
        complete = True
        for x in day.visits:
            v = x.venue
            h = opening(v, t, d)
            if (
                v.id in seen
                or (v.id in t.requested_meal_days and t.requested_meal_days[v.id] != d)
                or index.get(v.id) != v
                or v.city != t.city
                or not h
                or not w
                or (v.id not in t.must and not set(v.tags) & set(t.interests))
            ):
                raise ValueError()
            gap = 0 if not prev else (15 if prev.venue.zone == v.zone else 45)
            if (
                x.travel != gap
                or x.start < max(w[0], h[0], prev.end + gap + ({"Relaxed": 30, "Balanced": 20, "Packed": 10}[t.pace] if full_day else 0) if prev else 0)
                or x.end != x.start + v.duration
                or x.end > min(w[1], h[1])
                or x.evidence != h[2]
            ):
                raise ValueError()
            seen.add(v.id)
            prev = x
            cost += v.fee or 0
            complete &= v.fee is not None
        if full_day:
            from .full_day import validate_coverage
            validate_coverage(t, i, day)
        if cost > t.budget or (cost, cost * t.adults, complete) != (
            day.known,
            day.group,
            day.complete,
        ):
            raise ValueError()
    return p
