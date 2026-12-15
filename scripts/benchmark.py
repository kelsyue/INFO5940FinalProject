import time, json, sys
from backend.runtime.settings import ROOT
from backend.model.gateway import Gateway
from backend.contracts.operations import Generate, Revision
from backend.orchestration.planning import run, verify
from backend.jobs.coordinator import Jobs
from tests.backend.strategies import trip
from types import SimpleNamespace
from threading import RLock


def main():
    g = Gateway()
    if "--live" not in sys.argv:
        sys.exit("BLOCKED · authorize local model with --live")
    try:
        g.probe()
    except Exception:
        sys.exit("BLOCKED · local model unavailable")
    cases = json.loads((ROOT / "tests/fixtures/benchmark_cases.json").read_text())
    q = Jobs(RLock())
    p = SimpleNamespace(sid="benchmark")
    scores = dict(generation=0, revision=0)
    hard = False
    for row in cases:
        op = row.pop("op")
        ny = row["city"] == "NYC"
        t = trip(
            **row,
            interests=["art", "history", "nature", "architecture"],
            mode="Cornell" if ny else "General",
            campus="North" if ny else None,
        )
        base = (
            run(Generate(trip=t), g, time.monotonic() + 150, lambda: False)["plan"]
            if op == "revision"
            else None
        )
        req = (
            Revision(
                version=1,
                day=1,
                drop=True,
                text="Use the validation tool. Reduce day one to one activity, keeping other days unchanged.",
            )
            if base
            else Generate(
                trip=t, text="Keep these preferences and validate the plan with your tools"
            )
        )
        start = time.monotonic()
        stats = {}

        def work(until, cancel):
            stats["wait"] = time.monotonic() - start
            r = run(req, g, until, cancel, base)
            verify(r["plan"])
            return r

        key = q.submit(p, lambda: None, work)["job"]
        while (job := q.poll(p, key))["state"] in ("running", "queued"):
            time.sleep(0.02)
        elapsed = time.monotonic() - start
        r = job["result"] or {}
        valid = (
            r.get("mode") == "Local Qwen"
            and bool(r.get("plan"))
            and (not base or bool(r.get("changes")))
            and any(x != "rejected" for x in r.get("tools", []))
        )
        passed = valid and elapsed <= 120
        scores[op] += int(passed)
        hard |= elapsed > 150
        print(
            json.dumps(
                dict(
                    op=op,
                    seconds=elapsed,
                    tools=r.get("tools"),
                    repairs=r.get("repairs"),
                    validated=valid,
                    miss=None
                    if passed
                    else (
                        "late"
                        if elapsed > 120
                        else r.get("question") or job["state"] + " without valid tool result"
                    ),
                    **stats,
                )
            ),
            flush=True,
        )
    print(scores)
    if hard or min(scores.values()) < 19:
        sys.exit(1)


if __name__ == "__main__":
    main()
