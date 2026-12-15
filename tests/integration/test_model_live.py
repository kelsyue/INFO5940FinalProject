import os, pytest
from backend.model.gateway import Gateway


@pytest.mark.skipif(os.getenv("BRR_LIVE_MODEL") != "yes", reason="Requires authorized local model")
def test_model():
    g = Gateway()
    g.probe()
    assert g.ready


def test_benchmark_preflight_rejects_infeasible_free_swap():
    from scripts.benchmark import prepare
    row = dict(city="DC", op="revision", start="2027-01-08", pace="Balanced", budget=9000)
    with pytest.raises(ValueError, match="no paid visit"):
        prepare(row)


def test_benchmark_requires_effective_change_and_successful_call():
    import time
    from scripts.benchmark import prepare, valid_result
    from backend.orchestration.planning import run

    req, base, oracle = prepare(dict(city="NYC", op="revision", start="2027-01-08",
                                     pace="Balanced", budget=9000))
    assert not req.count and base.trip.fuller_day and base.trip.arrival_instant
    result = run(oracle, Gateway(), time.monotonic()+10, lambda: False, base)
    result.update(mode="Local Qwen", tool_outcomes=[{"tool": "constraints", "status": "failed"}])
    assert not valid_result(result, base, oracle)
    result["tool_outcomes"][0]["status"] = "succeeded"
    assert valid_result(result, base, oracle)
    result["pending"] = True
    assert not valid_result(result, base, oracle)
    result.update(pending=False, plan=base)
    assert not valid_result(result, base, oracle)


def test_benchmark_keeps_missing_times_and_hard_failures():
    from scripts.benchmark import summarize
    rows = [dict(hit=True, hard=False, seconds=i) for i in range(1,20)]
    rows.append(dict(hit=False, hard=False, seconds=None, miss="failure"))
    summary = summarize(rows)
    assert summary["passed"] and summary["samples"] == 19
    assert summary["median"] == 10 and summary["p95"] == 19
    rows[-1]["hard"] = True
    assert not summarize(rows)["passed"]
