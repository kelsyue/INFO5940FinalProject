import sqlite3, time
from contextlib import closing
from backend.sources.catalog import for_trip, references, version, version_before_highline, load
from backend.sources.connections import legs
from backend.sources.service_time import NY
from backend.runtime.settings import DATA
from backend.domain.schedule import plan
from backend.domain.validation import validate
from backend.tools.registry import Registry
from .revisions import revise, changes as compare


def lookup(t, path=DATA / "sources/feed.sqlite"):
    refs = references(t)
    if not (t.mode == "Cornell" and t.city == "NYC" and t.terminal and path.is_file()):
        return refs
    try:
        m = load("tcat-stops")
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
            if db.execute("select hash from meta").fetchone() != (m["hash"],):
                return refs
            origins = m["origins"][t.campus]
            ends = m["terminals"][t.terminal]
            rows = sorted(
                (a, b, s.astimezone(NY), e.astimezone(NY), id, str(d))
                for a, b, s, e, id, d in legs(db, t.start, origins, ends)
            )
            if rows:
                rows.sort(key=lambda x: x[2])
                if t.board:
                    from backend.domain.inputs import local
                    from datetime import timedelta

                    cutoff = local(t.start, t.board) - timedelta(minutes=t.margin)
                    rows.sort(key=lambda x: (x[3] > cutoff, abs(x[3] - cutoff)))
                refs["connection"] = (
                    "TCAT · published schedule checked 2026-12-14 · direct examples only. "
                    + " / ".join(
                        f"{a} {s:%m-%d %H:%M %Z} → {b} {e:%m-%d %H:%M %Z} (trip {id}, service {d})"
                        for a, b, s, e, id, d in rows[:3]
                    )
                    + f". Terminal walk unknown. Allow ≥{t.margin} min before boarding. Connection unverified."
                )
                refs["feed"] = m["hash"]
    except (sqlite3.Error, OSError, KeyError, ValueError):
        pass
    return refs


def verify(p, *, legacy_snapshot=False):
    if p.version not in (version(), version_before_highline()) or p.evidence != lookup(p.trip):
        raise ValueError("Refresh sources")
    return validate(p, for_trip(p.trip), legacy_snapshot=legacy_snapshot)


def run(req, gateway, until, cancel, base=None):
    original_text = req.text
    t = base.trip if base else req.trip
    import re
    unverified_parts = [part.strip() for part in re.split(r"\s+(?:and|also|plus)\s+|[;\n]+", original_text, flags=re.I) if part.strip()]
    food_request = bool(not base and re.search(r"\b(food|restaurants?|meals?|dining|eat)\b", req.text, re.I) and not re.search(r"\b(no|without|avoid)\s+(?:any\s+)?(?:food|restaurants?|meals?|dining)\b", req.text, re.I))
    venues = for_trip(t)
    refs = lookup(t)
    v = version()
    p = base or plan(t, venues, refs, v, until, cancel)
    if food_request:
        from .meals import add_food
        t, missed_food = add_food(t, p)
        venues = for_trip(t)
        p = plan(t, venues, refs, v, until, cancel)
        scheduled = {visit.venue.id for day in p.days for visit in day.visits}
        missed_food = sorted(set(missed_food + [str(day) for ident, day in t.requested_meal_days.items() if ident not in scheduled]))
        if missed_food:
            p.issues.append("Could not schedule a sourced meal on " + ", ".join(missed_food) + ". Check food suggestions and venue hours, or adjust the schedule.")
    validate(p, venues)
    reg = Registry(t, venues, refs, lambda: dict(valid=bool(validate(p, venues))), until, request_text=req.text)
    mode = "Structured"
    question = ""
    changes = []
    repairs = 0
    evidence = None
    other_request = bool(food_request and re.search(r"\b(?:and|also|plus)\s+(?:please\s+)?(?:add|include|visit|avoid|remove|schedule|make|change)\b", req.text, re.I))
    addition_request = bool(re.search(
        r"\b(?:add|include)\b|\bvisit\s+(?!(?:fewer|less|only|zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|\d+)\b)[a-z]",
        req.text, re.I,
    ))
    if req.text and not getattr(req, "structured", False) and (not food_request or other_request):
        try:
            if not gateway.ready:
                raise OSError()
            if not base:
                reply, repairs = gateway.interpret_preferences(req.text, reg, cancel)
            elif addition_request:
                reply, repairs = gateway.interpret_addition(req.text, reg, cancel)
            else:
                reply, repairs = gateway.interpret(req.text, reg, cancel)
            mode = "Local Qwen"
            if base:
                if not reply.add and addition_request:
                    raise ValueError("No grounded place was proposed")
                if reply.add:
                    place = reg.grounded.get(reply.add)
                    if not place:
                        raise ValueError("Place was not returned by the attractions tool")
                    evidence = {"name": place["name"], "source": place["source"], "hours": place["hours"], "fee": place["fee"]}
                if reply.trip != t:
                    raise ValueError()
                req = req.model_copy(
                    update=dict(target=reply.target, cheaper=reply.cheaper, count=reply.count, add=reply.add, fill=reply.fill)
                )
            else:
                # Only explicitly returned, schema-validated preference fields can change.
                proposed = type(t).model_validate(t.model_dump() | reply.model_dump(exclude_none=True))
                venues = for_trip(proposed)
                p = plan(proposed, venues, lookup(proposed), v, until, cancel)
                changes = compare(plan(t, for_trip(t), refs, v), p)
                question = ("Apply the suggested preferences to the form or discard this preview. Create a new itinerary to review before saving. Other instructions may remain unresolved." if changes else "No supported changes were identified. Reword the request or use the trip options.")
        except Exception:
            evidence = None
            if gateway.ready:
                mode = "Could not interpret request · structured fallback"
                question = "The model could not verify that request. Try rewording it or use the trip options."
            else:
                mode = "Model unavailable · structured fallback"
                question = "The local model is unavailable. Review the trip options and retry."

    if food_request and not other_request and re.search(r"\b(?:and|also|plus)\b", req.text, re.I):
        question = "Food was considered. Review any other instructions in your note; they were not interpreted."

    if base and req.expanded:
        p = plan(req.expanded, venues, lookup(req.expanded), v, until, cancel)
        changes = compare(base, p)
        if not req.broader:
            question = "This would replan all dates. Confirm the exact wider scope to recompute, or discard to keep the original."
    elif base and not question:
        p, changes, question = revise(base, req, venues)
    validate(p, venues)
    if cancel() or time.monotonic() >= until:
        raise TimeoutError()
    return dict(
        scope=bool(base and req.expanded and not req.broader),
        plan=p,
        mode=mode,
        tools=reg.calls,
        tool_outcomes=reg.outcomes,
        grounded_place=evidence,
        repairs=repairs,
        changes=changes,
        question=question,
        instruction_review={"original": original_text, "effects": (["Food was considered; review the resulting itinerary and any unscheduled-day warnings."] if food_request else []) + changes, "unverified": "Review the full request: individual instructions have not been exhaustively accounted for.", "unverified_parts": unverified_parts} if original_text else None,
        pending=bool(question),
        food_suggestions=food_request,
        summary=f"{sum(len(d.visits) for d in p.days)} scheduled visits across {len(p.days)} day(s)" + (". Food places are scheduled where source hours and constraints allow." if food_request else "") + (". Review the diff; other instructions may not have been applied." if evidence or (base and req.text and req.fill) else ""),
    )
