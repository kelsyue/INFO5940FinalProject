"""Bounded read-only adapters for public place discovery."""
from functools import lru_cache
import math
import re
import time
import json
import unicodedata
import httpx

PHOTON = "https://photon.komoot.io/api/"
OVERPASS = "https://overpass-api.de/api/interpreter"
HEADERS = {"User-Agent": "BigRedRoutes student project/1.0"}
TAGS = {
    "art": (("tourism", "museum"), ("tourism", "gallery")),
    "history": (("tourism", "museum"), ("historic", "memorial"), ("historic", "monument")),
    "nature": (("leisure", "park"), ("tourism", "viewpoint")),
    "food": (("amenity", "restaurant"), ("amenity", "cafe")),
    "architecture": (("historic", "building"), ("tourism", "attraction")),
    "shopping": (("shop", "mall"), ("amenity", "marketplace")),
    "pop culture": (("tourism", "attraction"), ("tourism", "museum")),
}

MAX_RESPONSE = 1024 * 1024

def _request(method, url, **kwargs):
    with httpx.stream(method, url, headers=HEADERS, timeout=httpx.Timeout(8, connect=4), follow_redirects=False, **kwargs) as response:
        response.raise_for_status()
        data = bytearray()
        for chunk in response.iter_bytes():
            if len(data) + len(chunk) > MAX_RESPONSE:
                raise httpx.DecodingError("Provider response exceeds limit")
            data.extend(chunk)
    try:
        parsed = json.loads(data)
        if not isinstance(parsed, dict):
            raise ValueError("Expected an object")
        return parsed
    except (ValueError, UnicodeDecodeError) as exc:
        raise httpx.DecodingError("Invalid provider response") from exc

def _number(value, low, high):
    n = float(value)
    if not math.isfinite(n) or not low <= n <= high:
        raise ValueError("Invalid coordinate")
    return n

def _result(id, name, lat, lon, detail="", category=""):
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", id) or not name or len(name) > 120:
        return None
    return dict(id=id, name=name, lat=_number(lat, -90, 90), lon=_number(lon, -180, 180), detail=detail[:200], category=category[:80])

def deduplicate(places):
    unique = []
    for place in places:
        key = re.sub(r"[^a-z0-9]+", "", unicodedata.normalize("NFKD", place["name"]).casefold())
        if any(key == old_key and abs(place["lat"] - old["lat"]) < 0.002 and abs(place["lon"] - old["lon"]) < 0.002 for old_key, old in unique):
            continue
        unique.append((key, place))
    return [place for _, place in unique]

def search(query):
    return _search(query, int(time.monotonic() // 300))

@lru_cache(maxsize=128)
def _search(query, bucket):
    query = query.strip()
    if not 2 <= len(query) <= 100:
        raise ValueError("Search must have 2 to 100 characters")
    body = _request("GET", PHOTON, params={"q": query, "limit": 10})
    results = []
    for item in body.get("features", [])[:10]:
        try:
            p = item["properties"]
            lon, lat = item["geometry"]["coordinates"][:2]
            kind = {"N": "node", "W": "way", "R": "relation"}.get(str(p["osm_type"]), str(p["osm_type"]))
            ident = "osm_" + kind + "_" + str(p["osm_id"])
            detail = ", ".join(str(p[k]) for k in ("city", "state", "country") if p.get(k))
            place = _result(ident, str(p.get("name", "")), lat, lon, detail, str(p.get("osm_value", "")))
            if place: results.append(place)
        except (KeyError, TypeError, ValueError):
            continue
    return deduplicate(results)

def recommendations(lat, lon, interests):
    return _recommendations(lat, lon, interests, int(time.monotonic() // 300))

@lru_cache(maxsize=128)
def _recommendations(lat, lon, interests, bucket):
    lat, lon = _number(lat, -90, 90), _number(lon, -180, 180)
    if not interests or len(interests) > 4 or any(x not in TAGS for x in interests):
        raise ValueError("Invalid interests")
    pairs = sorted({pair for interest in interests for pair in TAGS[interest]})
    clauses = "".join(f'nwr["{key}"="{value}"](around:5000,{lat:.6f},{lon:.6f});' for key, value in pairs)
    query = "[out:json][timeout:8];(" + clauses + ");out center 50;"
    try:
        body = _request("POST", OVERPASS, data={"data": query})
    except httpx.HTTPError:
        terms = {"art": "museum", "history": "historic", "nature": "park", "food": "restaurant", "architecture": "architecture", "shopping": "shop", "pop culture": "attraction"}
        body = _request("GET", PHOTON, params={"q": terms[interests[0]], "lat": lat, "lon": lon, "limit": 50})
        fallback = []
        for item in body.get("features", [])[:50]:
            try:
                p = item["properties"]
                x, y = item["geometry"]["coordinates"][:2]
                x, y = _number(x, -180, 180), _number(y, -90, 90)
                dy = math.radians(y - lat)
                dx = math.radians(x - lon)
                a = math.sin(dy / 2) ** 2 + math.cos(math.radians(lat)) * math.cos(math.radians(y)) * math.sin(dx / 2) ** 2
                if 12742 * math.asin(min(1, math.sqrt(a))) > 10: continue
                kind = {"N": "node", "W": "way", "R": "relation"}.get(str(p["osm_type"]), str(p["osm_type"]))
                place = _result("osm_" + kind + "_" + str(p["osm_id"]), str(p.get("name", "")), y, x, "Limited search result", str(p.get("osm_value", "")))
                if place: fallback.append(place)
            except (KeyError, TypeError, ValueError): continue
        return deduplicate(fallback)
    results = []
    for item in body.get("elements", [])[:50]:
        try:
            tags = item.get("tags", {})
            center = item.get("center", item)
            name = tags.get("name", "")
            category = next((tags.get(k, "") for k in ("tourism", "historic", "leisure", "amenity", "shop") if tags.get(k)), "")
            place = _result("osm_" + str(item["type"]) + "_" + str(item["id"]), str(name), center["lat"], center["lon"], "", str(category))
            if place: results.append(place)
        except (KeyError, TypeError, ValueError):
            continue
    return deduplicate(results)


def place_details(place_id):
    return _place_details(place_id, int(time.monotonic() // 300))

@lru_cache(maxsize=128)
def _place_details(place_id, bucket):
    match = re.fullmatch(r"osm_(node|way|relation)_([0-9]{1,18})", place_id)
    if not match:
        raise ValueError("Invalid place ID")
    kind, number = match.groups()
    body = _request("GET", f"https://api.openstreetmap.org/api/0.6/{kind}/{number}.json")
    elements = body.get("elements", [])
    if not isinstance(elements, list) or len(elements) != 1:
        raise httpx.DecodingError("Invalid feature")
    feature = elements[0]
    if str(feature.get("id")) != number or feature.get("type") != kind:
        raise httpx.DecodingError("Mismatched feature")
    tags = feature.get("tags") or {}
    if not isinstance(tags, dict):
        raise httpx.DecodingError("Invalid tags")
    def clean(key):
        value = tags.get(key)
        return value.strip()[:300] if isinstance(value, str) and value.strip() else None
    return {"opening_hours": clean("opening_hours"), "fee": clean("fee"), "charge": clean("charge"), "source": f"https://www.openstreetmap.org/{kind}/{number}"}
