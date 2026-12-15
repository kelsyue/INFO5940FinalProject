from datetime import date
from typing import Annotated
from fastapi import Query, HTTPException
import httpx
from backend.sources.discovery import search, recommendations, place_details
from backend.sources.transit_router import TransitRequest, routes
from backend.sources.intercity import JourneyQuery, journeys
from backend.contracts.trip import Trip, City, Tag
from backend.sources.catalog import catalog, references
from backend.orchestration.planning import lookup


def register(a, c):
    @a.get("/discovery/timezone")
    def discovery_timezone(lat: float = Query(ge=-90, le=90), lon: float = Query(ge=-180, le=180)):
        from timezonefinder import TimezoneFinder
        zone = TimezoneFinder().timezone_at(lng=lon, lat=lat)
        if not zone:
            raise HTTPException(status_code=503, detail="Could not determine the destination time zone.")
        return {"timezone": zone}

    @a.get("/discovery/search")
    def discovery_search(q: Annotated[str, Query(min_length=2, max_length=100)]):
        try:
            return search(q)
        except httpx.HTTPError:
            raise HTTPException(status_code=503, detail="Place search unavailable. Try again later.")

    @a.get("/discovery/place/{place_id}")
    def discovery_place(place_id: str):
        try:
            return place_details(place_id)
        except httpx.HTTPError:
            raise HTTPException(status_code=503, detail="Place details are unavailable.")

    @a.get("/discovery/recommendations")
    def discovery_recommendations(lat: float, lon: float, interest: list[Tag] = Query(min_length=1, max_length=4)):
        try:
            return recommendations(lat, lon, tuple(sorted(set(interest))))
        except httpx.HTTPError:
            raise HTTPException(status_code=503, detail="Recommendations unavailable. Try again later.")

    @a.post("/journeys/search")
    def intercity_journeys(request: JourneyQuery):
        return journeys(request)

    @a.post("/transit/route")
    def interstop_route(request: TransitRequest):
        return routes(request)

    @a.post("/attractions/availability")
    def availability(t: Trip):
        from datetime import timedelta
        from backend.sources.catalog import for_trip
        from backend.domain.schedule import opening
        from backend.domain.windows import window
        result = {}
        for venue in for_trip(t):
            unknown = False
            fits = False
            for i in range(t.days):
                day = t.start + timedelta(days=i)
                w = window(t, i)
                h = opening(venue, t, day)
                if h and w and min(h[1], w[1]) - max(h[0], w[0]) >= venue.duration:
                    fits = True
                if not h:
                    from backend.sources.catalog import closed
                    if not closed(venue, day): unknown = True
            result[venue.id] = "fits" if fits else "unknown" if unknown else "unavailable"
        return result

    @a.get("/attractions")
    def venues(city: City, interest: Tag | None = None):
        return [v for v in catalog(city) if not interest or interest in v.tags]

    @a.get("/academic-events")
    def events(start: date, end: date):
        return references(
            Trip(
                city="DC",
                mode="Cornell",
                campus="North",
                interests=["art"],
                start=start,
                days=(end - start).days + 1,
            )
        )["events"]

    @a.get("/transport-options")
    def transit(start: date, campus: str, city: City, terminal: str | None = None):
        t = Trip(
            city=city,
            mode="Cornell",
            campus=campus,
            interests=["art"],
            start=start,
            days=1,
            terminal=terminal,
        )
        if city != "NYC":
            raise ValueError()
        return lookup(t)
