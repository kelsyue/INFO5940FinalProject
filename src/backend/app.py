from fastapi import FastAPI, APIRouter, Depends, Request
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from types import SimpleNamespace
from backend.api import sessions, jobs, lookups, itineraries, boundary
from backend.api.errors import Conflict, IncompletePlan, Missing, Busy, error
from backend.runtime.settings import ROOT
from backend.identity.sessions import token
from backend.jobs.coordinator import Jobs
from backend.lifecycle.plans import Plans
from backend.orchestration.planning import verify


def create(store, identity, log, gateway, check):
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    plans = Plans(store, verify)
    c = SimpleNamespace(
        store=store,
        sessions=identity,
        log=log,
        gateway=gateway,
        check=check,
        plans=plans,
        lock=plans.lock,
        jobs=Jobs(plans.lock),
        reset=token(),
    )
    app.state.context = c
    boundary.install(app, identity, log)

    def protect(r: Request):
        if hasattr(r.state, "user"):
            c.check()
            if not log.healthy or identity.get(r.state.user.sid).owner != store.owner:
                raise PermissionError()

    router = APIRouter(prefix="/api/v1", dependencies=[Depends(protect)])
    for module in (sessions, lookups, jobs, itineraries):
        module.register(router, c)
    app.include_router(router)

    def handler(status, msg):
        async def respond(r, e):
            return error(status, msg)

        return respond

    safe_errors = {
        "Return travel date is before outbound date": "Return travel date must be on or after the outbound date.",
        "Outbound travel is after the itinerary": "Outbound travel date cannot be after the final itinerary day.",
        "Return travel is before the itinerary": "Return travel date cannot be before the itinerary starts.",
        "Confirmed arrival must precede departure": "Confirmed arrival must be before the confirmed return departure.",
        "Confirmed travel anchor needs source": "Confirm the source for each selected travel time.",
        "Food exceeds budget": "Food allowance cannot exceed the daily budget.",
        "Select a campus": "Select your Cornell campus area.",
        "Select a destination": "Select a destination from the search results.",
        "End must follow start": "The end time must be later than the start time for each activity window.",
        "Check confirmation date": "A verified venue date must fall within your trip dates.",
        "Ambiguous or nonexistent time. Choose an unambiguous Eastern time.": "A selected time is ambiguous or does not exist because of a clock change. Choose another time.",
        "Unknown venue": "A selected place is unavailable for this destination. Remove it and select it again.",
        "Conflicting visits": "A place cannot be both a must-see and avoided.",
    }
    async def value_error(r, e):
        return error(422, safe_errors.get(str(e), "A selection could not be validated. Review your trip details and try again."))

    async def validation_error(r, e):
        labels = {"start": "Start date", "days": "Number of days", "adults": "Travelers", "budget": "Daily budget", "food": "Food allowance", "interests": "Interests", "campus": "Campus area", "travel_date": "Travel date", "travel_earliest": "Earliest travel time", "first": "First-day window", "last": "Last-day window", "confirmed": "Verified venue hours", "city": "Destination", "places": "Selected places"}
        messages = []
        for issue in e.errors():
            loc = issue.get("loc", ())
            field = next((labels[x] for x in loc if isinstance(x, str) and x in labels), "Trip details")
            kind = issue.get("type", "")
            context = issue.get("ctx", {})
            if kind == "value_error":
                detail = safe_errors.get(str(context.get("error", "")), "Review this selection.")
            elif kind == "missing": detail = "This field is required."
            elif kind in ("greater_than_equal", "less_than_equal"):
                limit = context.get("ge", context.get("le"))
                if field in ("Daily budget", "Food allowance") and isinstance(limit, (int, float)): limit = f"${limit / 100:g}"
                detail = f"Must be {'at least' if kind == 'greater_than_equal' else 'at most'} {limit}."
            elif kind == "too_short": detail = "Choose at least one option."
            elif kind == "too_long": detail = "Too many selections."
            else: detail = "Enter a valid value."
            message = f"{field}: {detail}"
            if message not in messages: messages.append(message)
        return error(422, " ".join(messages[:8]) or "Review the trip details.")

    app.add_exception_handler(ValueError, value_error)
    app.add_exception_handler(RequestValidationError, validation_error)
    for exc, status, msg in [
        (IncompletePlan, 409, "Resolve incomplete itinerary issues or acknowledge the displayed cost and travel warnings before saving."),
        (Conflict, 409, "Refresh the current plan and try again"),
        (Missing, 404, "Plan or request unavailable"),
        (Busy, 429, "Busy. Retry shortly"),
        (PermissionError, 403, "Access denied"),
    ]:
        app.add_exception_handler(exc, handler(status, msg))
    if (ROOT / "dist/index.html").exists():
        app.mount("/", StaticFiles(directory=ROOT / "dist", html=True))
    return app
