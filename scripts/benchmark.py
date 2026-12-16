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
TARGETED_CASES = ROOT / "tests/fixtures/benchmark_cases.targeted-v2.json"
ORIGINAL_SHA256 = "8c5bffb0fc5d9fb839dde4b40f092d9cb75095d833f559e0c196cae64a7cdf4b"
TARGETED_SHA256 = "b260b97c8b563556b146f6da4098040bd717bca41c8ca861035e9f77a6f2ba3b"
TARGETED_CATALOG = "743bc2edcbd7c0215937dc4be09f746f508593c26aa77e3456b73676265598a0"
OPERATIONS = ("generation", "revision")


def baseline_hash(plan):
    raw = json.dumps(plan.model_dump(mode="json"), sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode()).hexdigest()


def workload_cases(workload):
    """The amended workload is opt-in and frozen; original remains the default."""
    if workload == "original":
        raw = CASES.read_bytes()
        return raw, json.loads(raw)
    if workload not in ("targeted-v2", "targeted-v3"):
        raise ValueError("Unknown workload")
    original = CASES.read_bytes()
    raw = TARGETED_CASES.read_bytes()
    if hashlib.sha256(original).hexdigest() != ORIGINAL_SHA256:
        raise ValueError("Original workload changed")
    if hashlib.sha256(raw).hexdigest() != TARGETED_SHA256:
        raise ValueError("Amended workload changed; review and freeze before running")
    if version() != TARGETED_CATALOG:
        raise ValueError("Catalog changed; review frozen baselines before running")
    old, new = json.loads(original), json.loads(raw)
    if len(old) != 40 or len(new) != 40:
        raise ValueError("Expected 40 frozen cases")
    for index, (before, after) in enumerate(zip(old, new), 1):
        targeted = before["city"] == "DC" and before["op"] == "revision"
        extra = {"scenario", "protected", "baseline_sha256"} if targeted else set()
        if set(after) != set(before) | extra or any(after[k] != v for k, v in before.items()):
            raise ValueError(f"Case {index} differs from the approved mapping")
        if targeted and after["scenario"] != "targeted-removal":
            raise ValueError(f"Case {index} has an unsupported scenario")
    return raw, new


def prepare(row, *, workload="original"):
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
        prompt = ("" if workload == "targeted-v3" else "Use the constraints tool. ") + f"Set the pace to {target} and keep every other input."
        req = Generate(trip=trip, text=prompt)
        oracle = Generate(trip=trip.model_copy(update={"pace": target}))
        return req, None, oracle
    base = run(Generate(trip=trip), Gateway(), time.monotonic()+150, lambda: False)["plan"]
    verify(base)
    middle = base.days[1]
    if len(middle.visits) < 2:
        raise ValueError("day two lacks two visits")
    targeted = not ny and row.get("scenario") == "targeted-removal"
    if targeted:
        if len(middle.visits) != 4 or middle.visits[0].venue.id != row["protected"]:
            raise ValueError("targeted case protected baseline changed")
        if baseline_hash(base) != row["baseline_sha256"]:
            raise ValueError("targeted case frozen baseline changed")
    if not ny and not targeted and middle.known <= trip.food:
        raise ValueError("day two has no paid visit to replace")
    changes = dict(count=1, drop=True) if ny else dict(count=3, drop=True) if targeted else dict(cheaper=True)
    prompt = ("Reduce day two to one visit. Optional removals are approved." if ny else
              "Reduce day two from four visits to three. Optional removals are approved." if targeted else
              "Make day two cheaper by swapping a visit. Keep the visit count.")
    oracle = Revision(version=1, day=2, protected=[middle.visits[0].venue.id], **changes)
    # Only the structured oracle gets the answer in advance.
    req = Revision(version=1, day=2, protected=oracle.protected, drop=ny or targeted,
                   text="Use the constraints tool. " + prompt + " Preserve the protected stop and all other dates.")
    return req, base, oracle


def matches(result, base, oracle, *, scenario=None):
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
    if len(new.visits) < len(old.visits) and not oracle.drop:
        return False
    if scenario == "targeted-removal" and not (
        oracle.drop and oracle.count == 3
        and {v.venue.id for v in new.visits} < {v.venue.id for v in old.visits}
    ):
        return False
    if oracle.cheaper:
        return new.known < old.known and len(new.visits) == len(old.visits)
    return len(new.visits) == oracle.count


def valid_result(result, base, oracle, *, scenario=None):
    return bool(result and result.get("mode") == "Local Qwen"
                and (scenario != "preference-v3" or (base is None and result.get("pending") and result.get("question")))
                and (scenario == "preference-v3" or any(t["status"] == "succeeded" for t in result.get("tool_outcomes", [])))
                and result.get("changes") and matches(result, base, oracle, scenario=scenario))


def preflight(rows, *, workload="original"):
    counts = Counter((row["op"], row["city"]) for row in rows)
    if counts != Counter({(op, city): 10 for op in OPERATIONS for city in ("DC", "NYC")}):
        raise ValueError("Expected ten cases per mode and operation")
    prepared, blocked = [], []
    for index, row in enumerate(rows, 1):
        try:
            req, base, oracle = prepare(row, workload=workload)
            result = run(oracle, Gateway(), time.monotonic()+150, lambda: False, base)
            verify(result["plan"])
            scenario = "preference-v3" if workload == "targeted-v3" and row["op"] == "generation" else row.get("scenario")
            if not matches(result, base, oracle, scenario=scenario):
                raise ValueError("structured baseline did not meet the case invariants")
            prepared.append((index, row["op"], req, base, oracle, scenario))
        except (ValueError, TimeoutError) as exc:
            blocked.append((index, str(exc) or type(exc).__name__))
    return prepared, blocked


def timed(case, gateway, queue):
    index, op, req, base, oracle, scenario = case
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
    if not valid_result(result, base, oracle, scenario=scenario):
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
    parser.add_argument("--workload", choices=("original", "targeted-v2", "targeted-v3"), default="original")
    args = parser.parse_args()
    raw, rows = workload_cases(args.workload)
    print(json.dumps(dict(workload=args.workload, catalog=version(), cases=hashlib.sha256(raw).hexdigest(),
                          platform=platform.platform(), python=sys.version.split()[0])))
    cases, blocked = preflight(rows, workload=args.workload)
    print(json.dumps(dict(workload=args.workload, feasible=len(cases), blocked=blocked)), flush=True)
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
            print(json.dumps({"workload": args.workload, "unscored_warmup": warm}), flush=True)
            if warm["hard"]:
                sys.exit("BLOCKED during warmup")
        for case in cases:
            record = timed(case, gateway, queue)
            records.append(record)
            print(json.dumps({"workload": args.workload, **record}), flush=True)
    finally:
        queue.pool.shutdown()
    scores = {op: summarize([r for r in records if r["operation"] == op]) for op in OPERATIONS}
    print(json.dumps({"workload": args.workload, "scores": scores}))
    if not all(s["passed"] for s in scores.values()):
        sys.exit(1)


if __name__ == "__main__":
    main()
