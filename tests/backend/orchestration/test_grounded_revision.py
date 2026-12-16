import time
from backend.contracts.operations import Revision
from backend.domain.schedule import plan
from backend.model.gateway import Gateway
from backend.orchestration.planning import run
from backend.sources.catalog import catalog
from backend.tools.schemas import PlaceChoice
from tests.backend.strategies import trip


def exercise(monkeypatch, call, proposed, text="add an art museum"):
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
    result = run(Revision(version=1, day=1, text=text), gateway, time.monotonic() + 10, lambda: False, original)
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


def test_explicit_name_reaches_bounded_lookup_without_faking_a_call():
    from backend.tools.registry import Registry

    places = catalog("NYC")
    assert places[12].id == "highline"
    reg = Registry(trip(city="NYC"), places, {}, None, time.monotonic()+5,
                   request_text="Please add the HIGH LINE!")
    assert not reg.calls and not reg.grounded
    reg.call("attractions", {})
    assert len(reg.grounded) == 12
    assert next(iter(reg.grounded)) == "highline"


def test_grounded_addition_keeps_other_instruction_unverified(monkeypatch):
    result, original, _ = exercise(monkeypatch, True, "returned", "add an art museum and avoid stairs")
    assert result["changes"]
    assert result["instruction_review"]["unverified_parts"] == ["add an art museum", "avoid stairs"]
    assert original.trip.must == []
