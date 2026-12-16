import time
from tests.backend.strategies import trip
from backend.contracts.operations import Generate
from backend.orchestration.planning import run
from backend.model.gateway import Gateway


def test_outage():
    for t in [trip(), trip(city="NYC", mode="Cornell", campus="Central")]:
        for text in ["art", ""]:
            result = run(
                Generate(trip=t, text=text), Gateway(), time.monotonic() + 5, lambda: False
            )
            assert result["pending"] == bool(text)
            assert bool(result["plan"].evidence["links"]) == (t.mode == "Cornell")


def test_typed_model_both_cities():
    from backend.tools.schemas import PreferenceProposal

    for t in [trip(), trip(city="NYC", mode="Cornell", campus="Central")]:
        responses = iter(
            [
                {"tool_calls": [{"function": {"name": "validate", "arguments": {}}}]},
                {"content": PreferenceProposal(pace=None, interests=None, ranking=None).model_dump_json()},
            ]
        )
        g = Gateway(lambda *args: {"message": next(responses)})
        g.ready = True
        result = run(
            Generate(trip=t, text="Check my constraints"), g, time.monotonic() + 10, lambda: False
        )
        assert (
            result["pending"] and result["tools"] == ["validate"] and result["mode"] == "Local Qwen"
        )


def test_model_cannot_replace_destination():
    from backend.tools.schemas import Proposal
    original = trip()
    changed = original.model_copy(update={"city": "NYC" if original.city == "DC" else "DC"})
    g = Gateway(lambda *args: {"message": {"content": Proposal(trip=changed).model_dump_json()}})
    g.ready = True
    result = run(Generate(trip=original, text="change city"), g, time.monotonic() + 10, lambda: False)
    assert result["plan"].trip.city == original.city
    assert "fallback" in result["mode"]


def test_daily_food_request_enables_suggestions_without_claiming_model_use(monkeypatch):
    monkeypatch.setattr("backend.orchestration.meals.add_food", lambda t, p: (t.model_copy(update={"food_suggestions": True}), []))
    result = run(Generate(trip=trip(), text="food suggestions for every day"), Gateway(), time.monotonic() + 10, lambda: False)
    assert result["food_suggestions"] and result["mode"] == "Structured"
    assert not result["pending"]


def test_food_suggestions_without_daily_word_and_negation(monkeypatch):
    monkeypatch.setattr("backend.orchestration.meals.add_food", lambda t, p: (t.model_copy(update={"food_suggestions": True}), []))
    for text in ("food suggestions", "Find restaurants", "suggest a meal"):
        result = run(Generate(trip=trip(), text=text), Gateway(), time.monotonic() + 10, lambda: False)
        assert result["plan"].trip.food_suggestions
        assert not result["pending"]
    result = run(Generate(trip=trip(), text="no food suggestions"), Gateway(), time.monotonic() + 10, lambda: False)
    assert not result["plan"].trip.food_suggestions


def test_model_cannot_change_confirmed_inputs_in_a_preference_request():
    from datetime import timedelta
    from backend.tools.schemas import Proposal

    original = trip()
    for patch in (dict(budget=15000), dict(start=original.start + timedelta(days=1)),
                  dict(first=("06:00", "17:00")), dict(adults=2), dict(days=2), dict(after=90)):
        proposal = Proposal(trip=original.model_copy(update=patch))
        g = Gateway(lambda *args: {"message": {"content": proposal.model_dump_json()}})
        g.ready = True
        r = run(Generate(trip=original, text="Relax the pace"), g, time.monotonic()+10, lambda: False)
        assert "fallback" in r["mode"] and r["pending"]
        assert r["plan"].trip == original and not r["changes"]


def test_pace_proposal_remains_pending():
    from backend.tools.schemas import PreferenceProposal

    original = trip()
    proposal = PreferenceProposal(pace="Relaxed", interests=None, ranking=None)
    g = Gateway(lambda *args: {"message": {"content": proposal.model_dump_json()}})
    g.ready = True
    r = run(Generate(trip=original, text="Relax the pace"), g, time.monotonic()+10, lambda: False)
    assert r["plan"].trip.pace == "Relaxed" and r["pending"] and r["changes"]
    assert original.pace == "Balanced"

def test_compound_request_is_preserved_for_review_on_fallback():
    text = "Relax the pace and avoid stairs"
    result = run(Generate(trip=trip(), text=text), Gateway(), time.monotonic() + 10, lambda: False)
    review = result["instruction_review"]
    assert review["original"] == text
    assert review["effects"] == result["changes"]
    assert review["unverified_parts"] == ["Relax the pace", "avoid stairs"]
    assert "not been exhaustively accounted" in review["unverified"]
    assert result["pending"]


def test_compound_suggestion_does_not_claim_unverified_clause():
    from backend.tools.schemas import PreferenceProposal
    original = trip()
    proposed = PreferenceProposal(pace="Relaxed", interests=None, ranking=None)
    gateway = Gateway(lambda *args: {"message": {"content": proposed.model_dump_json()}})
    gateway.ready = True
    result = run(Generate(trip=original, text="Relax the pace and avoid stairs"), gateway, time.monotonic()+10, lambda: False)
    assert result["changes"] and result["pending"]
    assert result["instruction_review"]["unverified_parts"] == ["Relax the pace", "avoid stairs"]
    assert original.pace == "Balanced"

def test_food_and_other_request_remains_reviewable(monkeypatch):
    monkeypatch.setattr("backend.orchestration.meals.add_food", lambda t, p: (t.model_copy(update={"food_suggestions": True}), []))
    text = "Find food and avoid stairs"
    result = run(Generate(trip=trip(), text=text), Gateway(), time.monotonic() + 10, lambda: False)
    assert result["instruction_review"]["original"] == text
    assert result["instruction_review"]["unverified_parts"] == ["Find food", "avoid stairs"]
    assert "Food was considered" in result["instruction_review"]["effects"][0]
    assert result["pending"]
