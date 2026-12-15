"""Find actual food venues with usable reported hours; no fabricated schedules."""
from concurrent.futures import ThreadPoolExecutor
from datetime import date
import math
from backend.contracts.trip import OnlinePlace
from backend.sources.discovery import recommendations, place_details
from backend.domain.opening_hours import intervals
from backend.domain.windows import window

CENTERS = {"NYC": (40.758, -73.985), "DC": (38.89, -77.03)}

def add_food(t, initial):
    points = []
    for day in initial.days:
        venue = next((v.venue for v in day.visits if v.venue.lat is not None and v.venue.lon is not None), None)
        points.append((venue.lat, venue.lon) if venue else ((t.destination_lat, t.destination_lon) if t.destination_lat is not None and t.destination_lon is not None else CENTERS.get(t.city)))
    def find(point):
        if not point: return []
        try:
            nearby = recommendations(point[0], point[1], ("food",))
            def distance(p):
                y = math.radians(p["lat"] - point[0]); x = math.radians(p["lon"] - point[1])
                a = math.sin(y / 2) ** 2 + math.cos(math.radians(point[0])) * math.cos(math.radians(p["lat"])) * math.sin(x / 2) ** 2
                return 12742 * math.asin(min(1, math.sqrt(a)))
            return sorted((p for p in nearby if distance(p) <= 3), key=distance)[:24]
        except Exception: return []
    with ThreadPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(find, points))
    choices = {p["id"]: p for day in results for p in day if p.get("id", "").startswith("osm_")}
    def details(item):
        try: return item[0], place_details(item[0])
        except Exception: return item[0], {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        info = dict(pool.map(details, list(choices.items())[:24]))
    places, must, meal_days = list(t.places), list(t.must), dict(t.requested_meal_days)
    used = {p.id for p in places} | set(t.avoid)
    missed = []
    for i, day in enumerate(initial.days):
        d = date.fromisoformat(day.date); w = window(t, i); chosen = None
        for candidate in results[i]:
            ident = candidate["id"]
            if ident in used or ident not in info or len(places) >= 24 or len(must) >= 24: continue
            raw = info[ident].get("opening_hours")
            hours = intervals(raw, d)
            if not w or not hours or not any(min(w[1], b) - max(w[0], a) >= 60 for a,b in hours): continue
            try:
                chosen = OnlinePlace(id=ident, name=candidate["name"], lat=candidate["lat"], lon=candidate["lon"], category=candidate.get("category", ""), duration=60, opening_hours_info=raw, admission_info=info[ident].get("charge"))
            except ValueError: continue
            break
        if not chosen:
            missed.append(day.date); continue
        places.append(chosen); must.append(chosen.id); meal_days[chosen.id] = d; used.add(chosen.id)
    return t.model_copy(update={"places": places, "must": must, "requested_meal_days": meal_days, "food_suggestions": True}), missed
