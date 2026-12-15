"""Optional, user-initiated lookup of scheduled intercity journey patterns."""
import os, json, subprocess
from datetime import date, datetime
import httpx
from pydantic import Field
from backend.contracts.trip import Record, Clock

class JourneyQuery(Record):
    origin: str = Field(min_length=2, max_length=100)
    destination: str = Field(min_length=2, max_length=100)
    travel_date: date
    earliest: Clock

def provider_key():
    key = os.getenv("TRIP_TOPOLOGY_KEY", "")
    if key:
        return key
    try:
        result = subprocess.run(["/usr/bin/security", "find-generic-password", "-s", "BigRedRoutes.TripTopology", "-a", "access-token", "-w"], capture_output=True, text=True, timeout=8, check=True)
        return result.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""

def journeys(query: JourneyQuery):
    key = provider_key()
    if not key: return {"available": False, "reason": "Journey search is not configured. Use the provider links below."}
    params = {"from": query.origin, "to": query.destination, "date": query.travel_date.isoformat(), "depart_after": query.earliest, "limit": 5}
    try:
        with httpx.stream("GET", "https://api.triptopology.com/v1/journeys", params=params, headers={"Authorization": "Bearer " + key, "Accept": "application/json"}, timeout=20, follow_redirects=False) as response:
            if response.status_code == 409: return {"available": False, "reason": "The provider needs a more specific origin or destination."}
            response.raise_for_status()
            data = bytearray()
            for chunk in response.iter_bytes():
                if len(data) + len(chunk) > 512000: raise ValueError("Response too large")
                data.extend(chunk)
        payload = json.loads(data)
        entries = payload.get("data")
        if not isinstance(entries, list): raise ValueError("Invalid journey data")
        results = []
        for entry in entries[:5]:
            if not isinstance(entry, dict) or not isinstance(entry.get("legs"), list) or not 1 <= len(entry["legs"]) <= 12: continue
            departure = datetime.fromisoformat(entry["departure"].replace("Z", "+00:00"))
            arrival = datetime.fromisoformat(entry["arrival"].replace("Z", "+00:00"))
            if departure.utcoffset() is None or arrival.utcoffset() is None or arrival <= departure: continue
            segments = []
            for leg in entry["legs"]:
                if not isinstance(leg, dict): raise ValueError("Invalid segment")
                origin, destination = leg.get("from") or {}, leg.get("to") or {}
                if not isinstance(origin, dict) or not isinstance(destination, dict): raise ValueError("Invalid endpoints")
                segments.append({"mode": str(leg.get("mode") or "unknown")[:40], "label": str(leg.get("label") or "")[:120], "from": str(origin.get("name") or origin.get("place_id") or "Unknown")[:120], "to": str(destination.get("name") or destination.get("place_id") or "Unknown")[:120]})
            results.append({"departure": departure.isoformat(), "arrival": arrival.isoformat(), "legs": segments})
        return {"available": True, "results": results}
    except (httpx.HTTPError, ValueError, KeyError, TypeError, OverflowError):
        return {"available": False, "reason": "Journey search is unavailable. Try again or use the provider links."}
