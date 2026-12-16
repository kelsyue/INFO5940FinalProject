"""Optional local OpenTripPlanner adapter. Disabled without explicit feed coverage."""
import os
from datetime import date, datetime
import httpx
from pydantic import Field
from backend.contracts.trip import Record, Clock
from backend.domain.inputs import local
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

class TransitRequest(Record):
    from_lat: float = Field(ge=-90, le=90)
    from_lon: float = Field(ge=-180, le=180)
    to_lat: float = Field(ge=-90, le=90)
    to_lon: float = Field(ge=-180, le=180)
    departure_date: date
    departure_time: Clock
    timezone: str = Field(max_length=80)
    arrival_deadline: Clock | None = None

QUERY = """query Routes($origin: PlanLabeledLocationInput!, $destination: PlanLabeledLocationInput!, $dateTime: PlanDateTimeInput!) {
  planConnection(origin: $origin, destination: $destination, dateTime: $dateTime, first: 3) {
    edges { node { start end duration legs { mode startTime endTime transitLeg from { name } to { name } route { shortName longName } } } }
  }
}"""

def routes(req: TransitRequest):
    try:
        departure = local(req.departure_date, req.departure_time, ZoneInfo(req.timezone))
    except (ZoneInfoNotFoundError, ValueError):
        raise ValueError("Choose a valid unambiguous local time")
    start, end = os.getenv("BRR_OTP_FEED_START"), os.getenv("BRR_OTP_FEED_END")
    source = os.getenv("BRR_OTP_FEED_SOURCE", "")
    if not (start and end and source and os.getenv("BRR_OTP_ENABLED") == "yes"):
        return {"available": False, "reason": "In-app transit is not configured for this area."}
    try:
        if not date.fromisoformat(start) <= req.departure_date <= date.fromisoformat(end):
            return {"available": False, "reason": "Transit feed does not cover this date."}
    except ValueError:
        return {"available": False, "reason": "Transit feed coverage is invalid."}
    variables = {
        "origin": {"location": {"coordinate": {"latitude": req.from_lat, "longitude": req.from_lon}}},
        "destination": {"location": {"coordinate": {"latitude": req.to_lat, "longitude": req.to_lon}}},
        "dateTime": {"earliestDeparture": departure.isoformat()},
    }
    try:
        import json
        with httpx.stream("POST", "http://127.0.0.1:8080/otp/gtfs/v1", json={"query": QUERY, "variables": variables}, timeout=8, follow_redirects=False, trust_env=False) as response:
            response.raise_for_status()
            content = bytearray()
            for chunk in response.iter_bytes():
                if len(content) + len(chunk) > 1024 * 1024: raise ValueError("Response too large")
                content.extend(chunk)
        payload = json.loads(content)
        if payload.get("errors"): raise ValueError("Routing request failed")
        edges = payload["data"]["planConnection"]["edges"]
        choices = []
        for edge in edges[:3]:
            node = edge["node"]
            if len(node["legs"]) > 12: continue
            legs = []
            for leg in node["legs"]:
                route = leg.get("route") or {}
                legs.append(dict(mode=str(leg.get("mode") or "")[:30], origin=str((leg.get("from") or {}).get("name") or "")[:120], destination=str((leg.get("to") or {}).get("name") or "")[:120], route=str(route.get("shortName") or route.get("longName") or "")[:80], start=leg.get("startTime"), end=leg.get("endTime")))
            choice = dict(start=node["start"], end=node["end"], duration=node["duration"], legs=legs)
            from backend.domain.route_validation import check_route
            try:
                deadline = local(req.departure_date, req.arrival_deadline, ZoneInfo(req.timezone)) if req.arrival_deadline else None
            except ValueError:
                deadline = None
            choice["validation"] = check_route(choice, departure, deadline, source, [start, end], req.timezone)
            choices.append(choice)
        if not choices: return {"available": False, "reason": "No route found for this request."}
        return {"available": True, "source": source[:200], "coverage": [start, end], "realtime": "unknown", "routes": choices}
    except (httpx.HTTPError, ValueError, KeyError, TypeError):
        return {"available": False, "reason": "In-app transit is unavailable. Use directions instead."}
