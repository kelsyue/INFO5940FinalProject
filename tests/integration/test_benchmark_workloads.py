"""Qualification workload boundaries; these tests do not run a live model."""
import hashlib
import time
from copy import deepcopy
from collections import Counter

import pytest

from backend.model.gateway import Gateway
from backend.orchestration.planning import run
from scripts import benchmark


@pytest.fixture(scope="module")
def targeted():
    _, rows = benchmark.workload_cases("targeted-v2")
    cases, blocked = benchmark.preflight(rows)
    assert not blocked
    return rows, cases


@pytest.fixture(scope="module")
def valid_targeted_result(targeted):
    _, cases = targeted
    case = next(c for c in cases if c[0] == 4)
    _, _, _, base, oracle, scenario = case
    result = run(oracle, Gateway(), time.monotonic() + 30, lambda: False, base)
    result.update(mode="Local Qwen", tool_outcomes=[{"tool": "constraints", "status": "succeeded"}])
    assert benchmark.valid_result(result, base, oracle, scenario=scenario)
    return case, result


def test_original_is_unchanged_and_still_blocked():
    raw, rows = benchmark.workload_cases("original")
    assert hashlib.sha256(raw).hexdigest() == benchmark.ORIGINAL_SHA256
    cases, blocked = benchmark.preflight(rows)
    assert len(cases) == 30
    assert [case for case, _ in blocked] == list(range(4, 41, 4))
    assert all("no paid visit" in reason for _, reason in blocked)


def test_targeted_has_same_40_cases_with_only_reviewed_metadata(targeted):
    rows, cases = targeted
    _, original = benchmark.workload_cases("original")
    assert len(rows) == len(cases) == 40
    assert Counter((row["op"], row["city"]) for row in rows) == Counter(
        {(op, city): 10 for op in benchmark.OPERATIONS for city in ("DC", "NYC")}
    )
    for index, (old, new) in enumerate(zip(original, rows), 1):
        assert all(new[k] == v for k, v in old.items())
        if index in range(4, 41, 4):
            assert new["scenario"] == "targeted-removal"
            case = cases[index - 1]
            req, base, oracle = case[2:5]
            assert req.drop and oracle.drop and oracle.count == 3
            assert req.protected == oracle.protected == [new["protected"]]
            assert benchmark.baseline_hash(base) == new["baseline_sha256"]
        else:
            assert old == new


def test_changed_workload_catalog_or_frozen_baseline_is_rejected(monkeypatch, tmp_path, targeted):
    rows, _ = targeted
    altered = deepcopy(rows[3]); altered["baseline_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="frozen baseline changed"):
        benchmark.prepare(altered)
    altered = deepcopy(rows[3]); altered["protected"] = "unknown"
    with pytest.raises(ValueError, match="protected baseline changed"):
        benchmark.prepare(altered)
    altered_file = tmp_path / "altered.json"
    altered_file.write_bytes(benchmark.TARGETED_CASES.read_bytes() + b" ")
    with monkeypatch.context() as patch:
        patch.setattr(benchmark, "TARGETED_CASES", altered_file)
        with pytest.raises(ValueError, match="Amended workload changed"):
            benchmark.workload_cases("targeted-v2")
    with monkeypatch.context() as patch:
        patch.setattr(benchmark, "version", lambda: "different")
        with pytest.raises(ValueError, match="Catalog changed"):
            benchmark.workload_cases("targeted-v2")


def test_scoring_rejects_unauthorized_removal_and_unsuccessful_model(valid_targeted_result):
    case, valid = valid_targeted_result
    base, oracle, scenario = case[3:]
    assert not benchmark.matches(valid, base, oracle.model_copy(update={"drop": False}))
    for patch in (
        {"mode": "structured fallback"},
        {"tool_outcomes": []},
        {"tool_outcomes": [{"tool": "constraints", "status": "failed"}]},
        {"pending": True},
        {"changes": []},
    ):
        assert not benchmark.valid_result({**valid, **patch}, base, oracle, scenario=scenario)


def test_scoring_rejects_missing_protected_stop_changed_other_day_and_partial(valid_targeted_result):
    case, valid = valid_targeted_result
    base, oracle, scenario = case[3:]
    for mutation in ("protected", "other_day", "partial", "trip", "unrequested_swap"):
        result = deepcopy(valid)
        plan = result["plan"]
        if mutation == "protected":
            plan.days[1].visits = [v for v in plan.days[1].visits if v.venue.id not in oracle.protected]
        elif mutation == "other_day":
            plan.days[0].known += 1
        elif mutation == "partial":
            plan.issues.append("Incomplete")
        elif mutation == "trip":
            plan.trip.budget += 1
        else:
            replacement = next(v.venue for day in base.days[::2] for v in day.visits
                               if v.venue.id not in {x.venue.id for x in base.days[1].visits})
            index = next(i for i, v in enumerate(plan.days[1].visits) if v.venue.id not in oracle.protected)
            plan.days[1].visits[index] = plan.days[1].visits[index].model_copy(update={"venue": replacement})
        assert not benchmark.valid_result(result, base, oracle, scenario=scenario)


@pytest.mark.parametrize("elapsed,state,reason,hard", [(120.0,"succeeded",None,False), (120.1,"succeeded","late",False), (150.1,"succeeded","deadline",True), (10,"expired","deadline",True)])
def test_timing_does_not_retry_or_hide_late_or_expired(monkeypatch, valid_targeted_result, elapsed, state, reason, hard):
    case, result = valid_targeted_result
    times = iter([0.0, elapsed])
    monkeypatch.setattr(benchmark.time, "monotonic", lambda: next(times))
    class Queue:
        submissions = 0
        def submit(self, *args, **kwargs):
            self.submissions += 1
            return {"job": "synthetic"}
        def poll(self, *args):
            return {"state": state, "result": result}
    queue = Queue()
    measured = benchmark.timed(case, None, queue)
    assert queue.submissions == 1
    assert measured["hard"] is hard
    assert measured.get("miss") == reason
    assert measured["hit"] is (reason is None)


def test_pass_mark_requires_19_of_20_and_no_hard_failure():
    hits = [{"hit": True, "hard": False, "seconds": 120} for _ in range(19)]
    miss = {"hit": False, "hard": False, "seconds": 121, "miss": "late"}
    assert benchmark.summarize(hits + [miss])["passed"]
    assert not benchmark.summarize(hits[:18] + [miss, miss])["passed"]
    assert not benchmark.summarize(hits + [{**miss, "hard": True}])["passed"]


def test_v3_preference_allows_model_result_without_tool_but_not_fallback():
    _, rows = benchmark.workload_cases("targeted-v3")
    req, base, oracle = benchmark.prepare(rows[0], workload="targeted-v3")
    assert "constraints tool" not in req.text
    assert "constraints tool" in benchmark.prepare(rows[0], workload="targeted-v2")[0].text
    result = run(oracle, Gateway(), time.monotonic() + 10, lambda: False)
    result.update(mode="Local Qwen", tool_outcomes=[], changes=["pace"], pending=True, question="Review")
    assert benchmark.valid_result(result, base, oracle, scenario="preference-v3")
    assert not benchmark.valid_result(result, base, oracle)
    for patch in ({"mode": "structured fallback"}, {"pending": False}, {"question": ""}, {"changes": []}):
        assert not benchmark.valid_result({**result, **patch}, base, oracle, scenario="preference-v3")
    altered = deepcopy(result)
    altered["plan"].trip.budget += 1
    assert not benchmark.valid_result(altered, base, oracle, scenario="preference-v3")
