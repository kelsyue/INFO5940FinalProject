"""Bounded fuller-day scheduling. All times are destination-local minutes."""
from datetime import datetime, timedelta
import time
from zoneinfo import ZoneInfo
from backend.contracts.plan import Day, Draft, Visit
from .costs import totals
from .inputs import check
from .windows import window
from .schedule import opening

CAP = {"Relaxed": 4, "Balanced": 5, "Packed": 6}
REST = {"Relaxed": 30, "Balanced": 20, "Packed": 10}
CANDIDATES = 18
DAY_BEAM = 40
TRIP_BEAM = 16


def gaps_for(t, w, visits, meal):
    occupied = []
    if meal:
        occupied.append(meal)
    for j, v in enumerate(visits):
        occupied.append((v.start, v.end))
        if j:
            occupied.append((v.start - v.travel - REST[t.pace], v.start))
    last = w[0]
    gaps = []
    for a, b in sorted(occupied):
        a, b = max(a, w[0]), min(b, w[1])
        if a > last and a - last >= 90:
            gaps.append((last, a))
        last = max(last, b)
    if w[1] - last >= 90:
        gaps.append((last, w[1]))
    return gaps


def restaurant_meal(t, d, visits):
    return next(((x.start, x.end) for x in visits if t.requested_meal_days.get(x.venue.id) == d and x.start >= 660 and x.end <= 840 and x.end - x.start >= t.meal_break_minutes), None)


def meal_required(t, w):
    return bool(t.meal_break_minutes and w and w[0] <= 660 and w[1] >= 840)


def day_score(t, d):
    occupied = sum(x.end-x.start+x.travel for x in d.visits)
    if d.meal_break:
        occupied += d.meal_break[1] - d.meal_break[0]
    occupied += max(0, len(d.visits)-1) * REST[t.pace]
    missing = len(set(t.must) - {x.venue.id for x in d.visits})
    return (missing, -occupied, sum(b-a for a,b in d.gaps), sum(x.travel for x in d.visits), tuple(x.venue.id for x in d.visits))


def options(t, i, venues, until=None, cancel=None, requested_order=None):
    d = t.start + timedelta(days=i)
    w = window(t, i)
    if not w or w[0] >= w[1]:
        yield Day(date=str(d), visits=[], known=t.food, group=t.food*t.adults, complete=True, issues=["Confirm both activity limits" if not w else "No time after buffers"], coverage_version=1, activity_window=w, search_limited=True)
        return
    eligible = [(v, h) for v in venues if v.city == t.city and (v.id not in t.requested_meal_days or t.requested_meal_days[v.id] == d) and v.id not in t.avoid and (v.id in t.must or set(t.interests) & set(v.tags)) and (h := opening(v,t,d))]
    eligible.sort(key=lambda item: (item[0].id not in t.must, item[0].id))
    eligible = eligible[:CANDIDATES]
    required = meal_required(t, w)
    duration = t.meal_break_minutes
    # Search a bounded selection of break positions, including either end and noon.
    starts = sorted({660, max(660, min(720, 840-duration)), 840-duration}) if required else []
    meals = [(x,x+duration) for x in starts] if required and duration <= 180 else []
    if not required or any(v.id in t.requested_meal_days for v, _ in eligible):
        meals.append(None)
    out = []
    for meal in meals:
        states = [([], frozenset())]
        for depth in range(CAP[t.pace]+1):
            new = []
            for seq, used in states:
                if (until is not None and time.monotonic() >= until) or (cancel and cancel()):
                    raise TimeoutError()
                k,g,c = totals(t,seq)
                if k > t.budget:
                    continue
                restaurant = restaurant_meal(t,d,seq) if required else None
                if (not required or meal or restaurant) and not (meal and restaurant):
                    actual_meal = None if restaurant and not meal else meal
                    gaplist = gaps_for(t,w,seq,actual_meal)
                    day = Day(date=str(d), visits=seq, known=k, group=g, complete=c, issues=(["No additional places fit this day. Review interests, hours, budget or your window."] if not seq else []) + ([] if c else ["Unknown admission. Check total before relying on budget."]) + (["Travel between these places is an unverified estimate. Check directions before relying on this schedule."] if len(seq)>1 and any(x.venue.estimated_duration for x in seq) else []), coverage_version=1, activity_window=w, meal_break=actual_meal, gaps=gaplist, search_limited=True)
                    out.append(day)
                if depth == CAP[t.pace]:
                    continue
                for v,h in eligible:
                    if requested_order is not None and (depth >= len(requested_order) or v.id != requested_order[depth]):
                        continue
                    if v.id in used:
                        continue
                    travel = 0 if not seq else (15 if seq[-1].venue.zone == v.zone else 45)
                    extra = 0 if not seq else travel + REST[t.pace]
                    start = max(h[0], w[0], (seq[-1].end + extra) if seq else w[0])
                    if meal and start < meal[1] and start + v.duration > meal[0]:
                        start = max(h[0], meal[1] + (travel if seq else 0))
                    if meal and seq and start - travel < meal[1] and start > meal[0]:
                        start = max(start, meal[1] + travel)
                    end = start + v.duration
                    if end <= min(h[1], w[1]):
                        new.append((seq+[Visit(venue=v,start=start,end=end,travel=travel,evidence=h[2])], used | {v.id}))
            def partial_score(item):
                seq, ids = item
                return (-len(ids & set(t.must)), -sum(x.end-x.start+x.travel for x in seq), sum(x.travel for x in seq), tuple(x.venue.id for x in seq))
            states = sorted(new, key=partial_score)[:DAY_BEAM]
            if not states:
                break
    # Preserve diverse place sets to make cross-day uniqueness possible.
    unique = {}
    for day in out:
        if requested_order is not None and [v.venue.id for v in day.visits] != requested_order:
            continue
        key = frozenset(x.venue.id for x in day.visits)
        if key not in unique or day_score(t,day) < day_score(t,unique[key]):
            unique[key] = day
    yield from sorted(unique.values(), key=lambda x: day_score(t,x))[:DAY_BEAM]


def plan(t, venues, evidence, version, until=None, cancel=None):
    check(t, venues)
    states = [([], frozenset())]
    for i in range(t.days):
        next_states = []
        for days, used in states:
            available = [v for v in venues if v.id not in used]
            for day in options(t,i,available,until,cancel):
                next_states.append((days+[day], used | {x.venue.id for x in day.visits}))
        if not next_states:
            raise ValueError("No validated schedule could be produced")
        def score(item):
            days, ids = item
            coverage = sum(sum(x.end-x.start+x.travel for x in day.visits) + (day.meal_break[1]-day.meal_break[0] if day.meal_break else 0) + max(0,len(day.visits)-1)*REST[t.pace] for day in days)
            tags = {tag for day in days for x in day.visits for tag in x.venue.tags if tag in t.interests}
            travel = sum(x.travel for day in days for x in day.visits)
            preference = (-len(tags), travel) if t.ranking == "Interests" else (travel, -len(tags))
            return (-len(ids & set(t.must)), -coverage, sum(sum(b-a for a,b in day.gaps) for day in days), preference, sum(len(day.visits)**2 for day in days), tuple(tuple(x.venue.id for x in day.visits) for day in days))
        states = sorted(next_states,key=score)[:TRIP_BEAM]
    days, ids = states[0]
    issues = [f"{v.name} missing. No validated placement was found in the bounded search; review hours, pace, budget and windows." for v in venues if v.id in t.must and v.id not in ids]
    return Draft(trip=t,days=days,issues=issues,historical=t.start < datetime.now(ZoneInfo(t.timezone)).date(),evidence=evidence,version=version)


def validate_coverage(t, i, day):
    w = window(t,i)
    if day.coverage_version != 1 or day.activity_window != w:
        raise ValueError("Invalid activity window")
    if not w or w[0] >= w[1]:
        if day.meal_break or day.gaps or day.visits:
            raise ValueError("Invalid empty day")
        return
    meal = day.meal_break
    if meal:
        if not meal_required(t,w) or meal[1]-meal[0] != t.meal_break_minutes or not (660 <= meal[0] < meal[1] <= 840):
            raise ValueError("Invalid meal break")
        for x in day.visits:
            if x.start < meal[1] and x.end > meal[0] or x.travel and x.start-x.travel < meal[1] and x.start > meal[0]:
                raise ValueError("Meal overlaps a visit or travel")
    if meal_required(t,w) and not meal and not restaurant_meal(t,t.start+timedelta(days=i),day.visits):
        raise ValueError("Missing meal break")
    if day.gaps != gaps_for(t,w,day.visits,meal):
        raise ValueError("Invalid gap summary")
