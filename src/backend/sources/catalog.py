import json, hashlib
from datetime import timedelta
from backend.runtime.settings import ROOT
from backend.contracts.evidence import Venue
from .provenance import trusted


def load(name):
    return json.loads((ROOT / "config/catalog" / f"{name}.json").read_text())


def catalog(city):
    if city not in ("NYC", "DC"):
        raise ValueError()
    venues = [Venue.model_validate(v) for v in load(city.lower())]
    if (
        len({v.id for v in venues}) != len(venues)
        or len(venues) < 12
        or not all(v.city == city and trusted(v.source.url) for v in venues)
    ):
        raise ValueError()
    return venues


def for_trip(t):
    from datetime import date
    venues = catalog(t.city) if t.city in ("NYC", "DC") else []
    existing = {v.id for v in venues}
    for place in t.places:
        if place.id in existing:
            raise ValueError("Duplicate venue")
        code = place.id.split("_")[1]
        kind = {"N": "node", "W": "way", "R": "relation"}.get(code, code)
        osm_id = place.id.rsplit("_", 1)[1]
        venues.append(Venue.model_validate(dict(
            id=place.id, city=t.city, name=place.name, tags=[], zone="online",
            duration=place.duration, fee=None, hours=None, lat=place.lat, lon=place.lon,
            estimated_duration=True, source=dict(url=f"https://www.openstreetmap.org/{kind}/{osm_id}", checked=place.checked, status="reference-link" if place.id in t.requested_meal_days else "user-provided")
        )))
    return venues


def blocked(v, d):
    if v.id == "met":
        return (
            d.weekday() == 2
            or (d.month, d.day) == (1, 1)
            or (d.month == 5 and d.day <= 7 and d.weekday() == 0)
            or (d.month == 11 and 22 <= d.day <= 28 and d.weekday() == 3)
        )
    return False


def closed(v, d):
    return blocked(v, d) or (
        (d.month, d.day) == (12, 25)
        and v.id in ("met", "moma", "chelsea", "natural", "american", "hirshhorn", "africa", "asia")
    )


def references(t):
    if t.mode == "General":
        return {"events": [], "links": [], "connection": ""}
    end = t.start + timedelta(days=t.days - 1)
    events = [x for x in load("academic") if x["start"] <= str(end) and x["end"] >= str(t.start)]
    links = load("providers") if t.city == "NYC" else load("providers")[:1]
    if not all(trusted(x["url"]) for x in links + events):
        raise ValueError()
    return dict(
        events=events,
        links=links,
        connection="Unknown · verify service with TCAT"
        if t.city == "NYC"
        else "No supported Cornell–DC connection",
    )


def version():
    return hashlib.sha256(
        json.dumps(
            [load(n) for n in ["nyc", "dc", "academic", "providers", "zones", "tcat-stops"]],
            sort_keys=True,
        ).encode()
    ).hexdigest()


def version_before_highline():
    data = [load(n) for n in ["nyc", "dc", "academic", "providers", "zones", "tcat-stops"]]
    data[0] = [v for v in data[0] if v["id"] != "highline"]
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()
