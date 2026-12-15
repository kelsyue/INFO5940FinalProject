"""NFR-02. Preflight the frozen cases before making any local model calls."""
import argparse
import hashlib
import json
import math
import platform
import statistics
import sys
import time
from collections import Counter
from datetime import date, timedelta
from threading import RLock
from types import SimpleNamespace

from backend.contracts.operations import Generate, Revision
from backend.contracts.trip import Trip
from backend.jobs.coordinator import Jobs
from backend.model.gateway import Gateway
from backend.orchestration.planning import run, verify
from backend.runtime.settings import ROOT
from backend.sources.catalog import version

CASES = ROOT / "tests/fixtures/benchmark_cases.json"
OPERATIONS = ("generation", "revision")


def prepare(row):
    ny = row["city"] == "NYC"
    start = date.fromisoformat(row["start"])
    context = {}
    if ny:
        context = dict(mode="Cornell", campus="North", avoid=["nypl"],
                       arrival_instant=f"{start}T11:00:00-05:00",
                       departure_instant=f"{start+timedelta(days=2)}T14:30:00-05:00",
                       arrival_source="Trip Topology", departure_source="Trip Topology")
    # The anchors are test inputs, never sold as provider availability.
    trip = Trip(city=row["city"], start=start, days=3, budget=row["budget"],
                pace=row["pace"], fuller_day=True, first=("12:00","16:00"),
                last=("09:00","13:00"), interests=["architecture","nature","art"]
                if ny else ["history","art"], **context)
    if row["op"] == "generation":
        target = "Balanced" if trip.pace == "Relaxed" else "Relaxed"
        prompt = f"Use the constraints tool. Set the pace to {target} and keep every other input."
        req = Generate(trip=trip, text=prompt)
        oracle = Generate(trip=trip.model_copy(update={"pace": target}))
        return req, None, oracle
    base = run(Generate(trip=trip), Gateway(), time.monotonic()+150, lambda: False)["plan"]
    verify(base)
    middle = base.days[1]
    if len(middle.visits) < 2:
        raise ValueError("day two lacks two visits")
    if not ny and middle.known <= trip.food:
        raise ValueError("day two has no paid visit to replace")
    changes = dict(count=1, drop=True) if ny else dict(cheaper=True)
    prompt = ("Reduce day two to one visit. Optional removals are approved." if ny
              else "Make day two cheaper by swapping a visit. Keep the visit count.")
    oracle = Revision(version=1, day=2, protected=[middle.visits[0].venue.id], **changes)
    # Only the structured oracle gets the answer in advance.
    req = Revision(version=1, day=2, protected=oracle.protected, drop=ny,
                   text="Use the constraints tool. " + prompt + " Preserve the protected stop and all other dates.")
    return req, base, oracle


def matches(result, base, oracle):
    plan = result["plan"]
    if plan.issues or any(d.issues or not d.visits or not d.complete for d in plan.days):
        return False
    if plan.trip.mode == "Cornell" and not plan.evidence["links"]:
        return False
    if base is None:
        return plan.trip == oracle.trip
    old, new = base.days[1], plan.days[1]
    if (plan.trip != base.trip or plan.days[::2] != base.days[::2] or result["pending"]
            or not result["changes"] or not set(oracle.protected) <= {x.venue.id for x in new.visits}):
        return False
    if oracle.cheaper:
        return new.known < old.known and len(new.visits) == len(old.visits)
    return len(new.visits) == oracle.count


def valid_result(result, base, oracle):
    return bool(result and result.get("mode") == "Local Qwen"
                and any(t["status"] == "succeeded" for t in result.get("tool_outcomes", []))
                and result.get("changes") and matches(result, base, oracle))


def preflight(rows):
    counts = Counter((row["op"], row["city"]) for row in rows)
    if counts != Counter({(op, city): 10 for op in OPERATIONS for city in ("DC", "NYC")}):
        raise ValueError("Expected ten cases per mode and operation")
    prepared, blocked = [], []
    for index, row in enumerate(rows, 1):
        try:
            req, base, oracle = prepare(row)
            result = run(oracle, Gateway(), time.monotonic()+150, lambda: False, base)
            verify(result["plan"])
            if not matches(result, base, oracle):
                raise ValueError("structured baseline did not meet the case invariants")
            prepared.append((index, row["op"], req, base, oracle))
        except (ValueError, TimeoutError) as exc:
            blocked.append((index, str(exc) or type(exc).__name__))
    return prepared, blocked


def timed(case, gateway, queue):
    index, op, req, base, oracle = case
    principal = SimpleNamespace(sid="benchmark")
    start = time.monotonic()
    stats = {"case": index, "operation": op, "seconds": None, "hit": False, "hard": False}

    def work(until, cancelled):
        stats["queue_seconds"] = time.monotonic() - start
        result = run(req, gateway, until, cancelled, base)
        verify(result["plan"])
        return result

    try:
        key = queue.submit(principal, lambda: None, work)["job"]
        while (job := queue.poll(principal, key))["state"] in ("running", "queued"):
            time.sleep(0.01)
    except Exception as exc:
        return dict(stats, miss=type(exc).__name__, hard=time.monotonic()-start >= 150)
    elapsed = time.monotonic() - start
    result = job["result"]
    if job["state"] == "expired" or elapsed > 150:
        return dict(stats, hard=True, miss="deadline")
    if not result:
        return dict(stats, miss=job["state"])
    stats.update(seconds=elapsed, tools=result["tool_outcomes"], repairs=result["repairs"])
    if not valid_result(result, base, oracle):
        return dict(stats, miss="fallback or unmet case expectation")
    if elapsed > 120:
        return dict(stats, miss="late")
    return dict(stats, hit=True)


def summarize(records):
    durations = sorted(r["seconds"] for r in records if r["seconds"] is not None)
    n = len(durations)
    hits = sum(r["hit"] for r in records)
    return dict(hits=hits, samples=n, median=statistics.median(durations) if n else None,
                p95=durations[math.ceil(.95*n)-1] if n else None,
                misses=dict(Counter(r["miss"] for r in records if not r["hit"])),
                passed=len(records)==20 and hits>=19 and not any(r["hard"] for r in records))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    raw = CASES.read_bytes()
    print(json.dumps(dict(catalog=version(), cases=hashlib.sha256(raw).hexdigest(),
                          platform=platform.platform(), python=sys.version.split()[0])))
    cases, blocked = preflight(json.loads(raw))
    print(json.dumps(dict(feasible=len(cases), blocked=blocked)), flush=True)
    if blocked:
        sys.exit("BLOCKED before scoring. Resolve infeasible cases through design review.")
    if not args.live:
        return
    gateway = Gateway()
    gateway.probe()
    queue = Jobs(RLock())
    records = []
    try:
        for op in OPERATIONS:
            warm = timed(next(c for c in cases if c[1] == op), gateway, queue)
            print(json.dumps({"unscored_warmup": warm}), flush=True)
            if warm["hard"]:
                sys.exit("BLOCKED during warmup")
        for case in cases:
            record = timed(case, gateway, queue)
            records.append(record)
            print(json.dumps(record), flush=True)
    finally:
        queue.pool.shutdown()
    scores = {op: summarize([r for r in records if r["operation"] == op]) for op in OPERATIONS}
    print(json.dumps(scores))
    if not all(s["passed"] for s in scores.values()):
        sys.exit(1)


if __name__ == "__main__":
    main()
