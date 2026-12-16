import time
import pytest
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


def test_visit_the_met_uses_grounded_addition(monkeypatch):
    venues = catalog("NYC")
    t = trip(city="NYC", days=1, pace="Balanced")
    original = plan(t, [v for v in venues if v.id != "met"], {}, "v")
    monkeypatch.setattr("backend.orchestration.planning.for_trip", lambda _: venues)
    monkeypatch.setattr("backend.orchestration.planning.lookup", lambda _: {})
    monkeypatch.setattr("backend.orchestration.planning.version", lambda: "v")
    responses = iter([
        {"tool_calls": [{"function": {"name": "attractions", "arguments": {}}}]},
        {"content": PlaceChoice(add="met").model_dump_json()},
    ])
    gateway = Gateway(lambda *a: {"message": next(responses)})
    gateway.ready = True
    result = run(Revision(version=1, day=1, text="I want to visit the Met"), gateway,
                 time.monotonic() + 10, lambda: False, original)
    assert result["tool_outcomes"] == [{"tool": "attractions", "status": "succeeded"}]
    assert result["grounded_place"]["name"] == "The Met Fifth Avenue"
    assert result["mode"] == "Local Qwen"


def test_one_visit_uses_revision_not_addition(monkeypatch):
    from scripts.benchmark import prepare
    from backend.tools.schemas import Proposal
    row = dict(city="NYC", op="revision", start="2027-01-08", pace="Relaxed", budget=9000)
    req, original, oracle = prepare(row)
    class Stub:
        ready = True
        def interpret(self, text, registry, cancel):
            return Proposal(trip=registry.t, count=1), 0
        def interpret_addition(self, *args):
            raise AssertionError("removal was routed as an addition")
    result = run(req, Stub(), time.monotonic() + 10, lambda: False, original)
    assert result["mode"] == "Local Qwen" and not result["pending"]
    assert len(result["plan"].days[1].visits) == 1
    assert original.days[0] == result["plan"].days[0] and original.days[2] == result["plan"].days[2]
    assert oracle.protected[0] in [v.venue.id for v in result["plan"].days[1].visits]


@pytest.mark.parametrize("text", ["visit MoMA", "visit Central Park"])
def test_named_visit_routes_to_addition_and_requires_grounding(monkeypatch, text):
    venues = catalog("NYC")
    original = plan(trip(city="NYC", days=1, pace="Balanced"), venues, {}, "v")
    monkeypatch.setattr("backend.orchestration.planning.for_trip", lambda _: venues)
    monkeypatch.setattr("backend.orchestration.planning.lookup", lambda _: {})
    monkeypatch.setattr("backend.orchestration.planning.version", lambda: "v")
    class Stub:
        ready = True
        called = False
        def interpret_addition(self, text, registry, cancel):
            self.called = True
            return PlaceChoice(), 0
        def interpret(self, *args):
            raise AssertionError("named visit was routed as a revision")
    gateway = Stub()
    result = run(Revision(version=1, day=1, text=text), gateway,
                 time.monotonic() + 10, lambda: False, original)
    assert gateway.called
    assert "fallback" in result["mode"] and result["pending"]
    assert result["plan"] == original and not result["grounded_place"]


@pytest.mark.parametrize("text", [
    "Reduce day two to one visit",
    "visit fewer places on day two",
    "I only want to visit one place",
    "visit less on day two",
    "visit only one place",
    "visit 2 places",
])
def test_reduction_wording_routes_to_revision(monkeypatch, text):
    from backend.tools.schemas import Proposal
    venues = catalog("NYC")
    original = plan(trip(city="NYC", days=1, pace="Balanced"), venues, {}, "v")
    monkeypatch.setattr("backend.orchestration.planning.for_trip", lambda _: venues)
    monkeypatch.setattr("backend.orchestration.planning.lookup", lambda _: {})
    monkeypatch.setattr("backend.orchestration.planning.version", lambda: "v")
    class Stub:
        ready = True
        called = False
        def interpret(self, text, registry, cancel):
            self.called = True
            return Proposal(trip=registry.t), 0
        def interpret_addition(self, *args):
            raise AssertionError("reduction was routed as an addition")
    gateway = Stub()
    result = run(Revision(version=1, day=1, text=text), gateway,
                 time.monotonic() + 10, lambda: False, original)
    assert gateway.called and result["mode"] == "Local Qwen"


def test_compact_revision_calls_constraints_and_preserves_scope():
    from scripts.benchmark import prepare
    row = dict(city="NYC", op="revision", start="2027-01-08", pace="Relaxed", budget=9000)
    request, original, oracle = prepare(row)
    replies = iter([
        {"message": {"tool_calls": [{"function": {"name": "constraints", "arguments": {}}}]}},
        {"message": {"content": '{"count":1,"target":null,"cheaper":false,"fill":false}'}},
    ])
    gateway = Gateway(lambda *args: next(replies))
    gateway.ready = True
    result = run(request, gateway, time.monotonic() + 10, lambda: False, original)
    assert result["mode"] == "Local Qwen" and not result["pending"]
    assert result["tool_outcomes"] == [{"tool": "constraints", "status": "succeeded"}]
    assert result["plan"].trip == original.trip
    assert result["plan"].days[::2] == original.days[::2]
    assert len(result["plan"].days[1].visits) == 1
    assert oracle.protected[0] in [v.venue.id for v in result["plan"].days[1].visits]


def test_missing_constraints_call_falls_back_without_changing_plan():
    from scripts.benchmark import prepare
    row = dict(city="NYC", op="revision", start="2027-01-08", pace="Relaxed", budget=9000)
    request, original, _ = prepare(row)
    gateway = Gateway(lambda *args: {"message": {"content": "I used the tool"}})
    gateway.ready = True
    result = run(request, gateway, time.monotonic() + 10, lambda: False, original)
    assert "fallback" in result["mode"] and result["pending"]
    assert result["plan"] == original and not result["tool_outcomes"]
