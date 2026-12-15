from datetime import datetime, timedelta
from backend.contracts.plan import Visit, Day, Draft
from backend.sources.service_time import NY
from backend.sources.catalog import closed
from .windows import minute, window
from .inputs import check
from .costs import totals

CAP = {"Relaxed": 2, "Balanced": 3, "Packed": 4}


def opening(v, t, d):
    if closed(v, d):
        return
    c = t.confirmed.get(v.id)
    if c and c[0] == d:
        return minute(c[1]), minute(c[2]), "user-provided"
    online = next((place for place in t.places if place.id == v.id), None)
    if online and online.opening_hours_info and 0 <= (d - online.checked).days <= 365:
        from .opening_hours import intervals
        reported = intervals(online.opening_hours_info, d)
        if reported:
            w = window(t, (d - t.start).days)
            if w:
                start, end = max(reported, key=lambda h: max(0, min(h[1], w[1]) - max(h[0], w[0])))
                return start, end, "OpenStreetMap reported hours · verify exceptions"
    if v.hours and 0 <= (d - v.source.checked).days <= 365:
        return minute(v.hours[0]), minute(v.hours[1]), "regular hours · verify exceptions"


def options(t, i, venues):
    if t.fuller_day:
        from .full_day import options as full_options
        yield from full_options(t, i, venues)
        return
    d = t.start + timedelta(days=i)
    w = window(t, i)
    if not w or w[0] >= w[1]:
        yield Day(
            date=str(d),
            visits=[],
            known=t.food,
            group=t.food * t.adults,
            complete=True,
            issues=["Confirm both activity limits" if not w else "No time after buffers"],
        )
        return
    pool = [
        (v, h)
        for v in sorted(venues, key=lambda v: v.id)
        if v.city == t.city
        and (v.id not in t.requested_meal_days or t.requested_meal_days[v.id] == d)
        and v.id not in t.avoid
        and (v.id in t.must or set(t.interests) & set(v.tags))
        and (h := opening(v, t, d))
    ]

    def extend(seq, used, at):
        k, g, c = totals(t, seq)
        if k > t.budget:
            return
        yield Day(
            date=str(d),
            visits=seq,
            known=k,
            group=g,
            complete=c,
            issues=(
                []
                if seq
                else ["No additional places fit this day. Try more interests or longer hours."]
            )
            + ([] if c else ["Unknown admission. Check total before relying on budget."])
            + (["Travel between these places is an unverified estimate. Check directions before relying on this schedule."] if len(seq) > 1 and any(x.venue.estimated_duration for x in seq) else []),
        )
        if len(seq) >= CAP[t.pace]:
            return
        for v, (a, b, source) in pool:
            if v.id in used:
                continue
            gap = 0 if not seq else 15 if seq[-1].venue.zone == v.zone else 45
            start = max(a, at + gap)
            end = start + v.duration
            if end <= min(b, w[1]):
                yield from extend(
                    seq + [Visit(venue=v, start=start, end=end, travel=gap, evidence=source)],
                    used | {v.id},
                    end,
                )

    yield from extend([], set(), w[0])


def plan(t, venues, evidence, version, until=None, cancel=None):
    if t.fuller_day:
        from .full_day import plan as full_plan
        return full_plan(t, venues, evidence, version, until, cancel)
    check(t, venues)

    # Keep only the cheapest travel order per set. Future dates depend on coverage alone.
    # For the same set of stops, spread visits over the available days.
    def quality(value):
        n, gap, order, _ = value
        return n, sum(len(day) ** 2 for day in order), gap, order

    states = {(frozenset(), frozenset()): (0, 0, (), [])}
    for i in range(t.days):
        choices = {}
        for day in options(t, i, venues):
            ids = tuple(x.venue.id for x in day.visits)
            key = (
                frozenset(ids),
                frozenset(tag for x in day.visits for tag in x.venue.tags if tag in t.interests),
            )
            val = (-len(ids), sum(x.travel for x in day.visits), ids, day)
            if key not in choices or val[:3] < choices[key][:3]:
                choices[key] = val
        new = {}
        for (m, tags), (n, gap, order, days) in states.items():
            for (extra, cover), (cnt, cost, ids, day) in choices.items():
                if not m.isdisjoint(extra):
                    continue
                key = (m | extra, tags | cover)
                val = (n + cnt, gap + cost, order + (ids,), days + [day])
                if key not in new or quality(val) < quality(new[key]):
                    new[key] = val
        if len(new) > 4096:
            raise ValueError("Narrow required visits")
        states = new

    def rank(item):
        (m, tags), (n, gap, order, _) = item
        return (
            -len(m & set(t.must)),
            n,
            sum(len(day) ** 2 for day in order),
            (-len(tags), gap) if t.ranking == "Interests" else (gap, -len(tags)),
            -len(m),
            order,
        )

    (m, _), (_, _, _, days) = min(states.items(), key=rank)
    issues = []
    for x in sorted(set(t.must) - m):
        venue = next(v for v in venues if v.id == x)
        reason = (
            "Admission plus food exceeds the cap"
            if (venue.fee or 0) + t.food > t.budget
            else "No slot within opening times, travel, pace and daily budget"
        )
        issues.append(f"{venue.name} missing. {reason}. Adjust a constraint to retry.")
    for v in sorted(venues, key=lambda v: v.id):
        if (
            v.id not in t.avoid
            and (v.id in t.must or set(v.tags) & set(t.interests))
            and not any(opening(v, t, t.start + timedelta(days=i)) for i in range(t.days))
        ):
            issues.append(v.name + " · closed or hours unavailable. Check the venue before adding.")
    return Draft(
        trip=t,
        days=days,
        issues=issues,
        historical=t.start < datetime.now(__import__("zoneinfo").ZoneInfo(t.timezone)).date(),
        evidence=evidence,
        version=version,
    )
