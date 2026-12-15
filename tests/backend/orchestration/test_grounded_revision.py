import time
from backend.contracts.operations import Revision
from backend.domain.schedule import plan
from backend.model.gateway import Gateway
from backend.orchestration.planning import run
from backend.sources.catalog import catalog
from backend.tools.schemas import PlaceChoice
from tests.backend.strategies import trip


def exercise(monkeypatch, call, proposed):
    venues = [v.model_copy(update=dict(fee=0, tags=["art"], hours=("09:00", "18:00"), duration=30)) for v in catalog("DC")[:4]]
    t = trip(days=2, pace="Balanced")
    original = plan(t, venues[:2], {}, "v")
    monkeypatch.setattr("backend.orchestration.planning.for_trip", lambda _: venues)
    monkeypatch.setattr("backend.orchestration.planning.lookup", lambda _: {})
    monkeypatch.setattr("backend.orchestration.planning.version", lambda: "v")
    selected = venues[2].id if proposed == "returned" else proposed
    messages = []
    if call:
        messages.append({"tool_calls": [{"function": {"name": "attractions", "arguments": {}}}]})
    messages.append({"content": PlaceChoice(add=selected).model_dump_json()})
    responses = iter(messages)
    gateway = Gateway(lambda *a: {"message": next(responses)})
    gateway.ready = True
    result = run(Revision(version=1, day=1, text="add an art museum"), gateway, time.monotonic() + 10, lambda: False, original)
    return result, original, venues


def test_tool_result_grounds_reviewed_addition(monkeypatch):
    result, original, venues = exercise(monkeypatch, True, "returned")
    assert result["tool_outcomes"] == [{"tool": "attractions", "status": "succeeded"}]
    assert result["grounded_place"]["name"] == venues[2].name
    assert result["changes"] and result["plan"].days[1] == original.days[1]
    assert original.trip.must == [] and venues[2].id in result["plan"].trip.must


def test_ungrounded_id_and_missing_call_fall_back(monkeypatch):
    for call, proposed in [(False, "returned"), (True, "invented"), (False, None)]:
        result, original, _ = exercise(monkeypatch, call, proposed)
        assert "fallback" in result["mode"] and result["pending"]
        assert result["plan"] == original and not result["grounded_place"]
