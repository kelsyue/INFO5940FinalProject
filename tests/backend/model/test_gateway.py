import time
import pytest
from tests.backend.strategies import trip
from backend.model.gateway import Gateway
from backend.tools.registry import Registry


def test_repair():
    steps = iter([
        {"message": {"tool_calls": [{"function": {"name": "constraints", "arguments": {}}}]}},
        {"message": {"content": "not json"}},
        {"message": {"content": '{"count":1,"target":null,"cheaper":false,"fill":false}'}},
    ])
    calls = []
    def transport(path, body, timeout):
        calls.append(body.copy())
        return next(steps)
    g = Gateway(transport)
    r = Registry(trip(), [], {}, lambda: {}, time.monotonic() + 5)
    p, count = g.interpret("Use the constraints tool. Reduce to one visit", r, lambda: False)
    assert p.trip == trip() and p.count == 1 and count == 1
    assert r.outcomes == [{"tool": "constraints", "status": "succeeded"}]
    assert "tools" in calls[0] and "format" not in calls[0]
    assert "format" in calls[1] and "tools" not in calls[1]
    assert not any(m.get("role") == "tool" for m in calls[1]["messages"])


def test_revision_does_not_accept_claimed_or_invalid_tool_calls():
    for message in (
        {"content": "I used the constraints tool"},
        {"tool_calls": [{"function": {"name": "unknown", "arguments": {}}}]},
        {"tool_calls": [{"function": {"name": "constraints", "arguments": {"bad": True}}}]},
    ):
        registry = Registry(trip(), [], {}, lambda: {}, time.monotonic() + 5)
        gateway = Gateway(lambda *args: {"message": message})
        with pytest.raises(ValueError):
            gateway.interpret("Use the constraints tool", registry, lambda: False)
        assert not any(x["status"] == "succeeded" for x in registry.outcomes)


def test_revision_rejects_truncated_and_injected_intent():
    for first in (
        {"done_reason": "length", "message": {"content": '{"count":1}'}},
        {"message": {"content": '{"count":1,"trip":{"budget":0}}'}},
    ):
        registry = Registry(trip(), [], {}, lambda: {}, time.monotonic() + 5)
        responses = iter([{"message": {"content": ""}}, first,
                          {"message": {"content": '{"count":2,"target":null,"cheaper":false,"fill":false}'}}])
        result, repairs = Gateway(lambda *args: next(responses)).interpret("Reduce visits", registry, lambda: False)
        assert result.count == 2 and result.trip == registry.t and repairs == 1


def test_revision_fails_closed_after_repeated_bad_intent_and_on_cancellation():
    registry = Registry(trip(), [], {}, lambda: {}, time.monotonic() + 5)
    gateway = Gateway(lambda *args: {"message": {"content": '{"count":true,"trip":{}}'}})
    with pytest.raises(ValueError):
        gateway.interpret("Reduce visits", registry, lambda: False)
    with pytest.raises(TimeoutError):
        gateway.interpret("Reduce visits", registry, lambda: True)


def test_revision_enforces_tool_budget_and_deadline():
    calls = [{"function": {"name": "constraints", "arguments": {}}}] * 7
    registry = Registry(trip(), [], {}, lambda: {}, time.monotonic() + 5)
    with pytest.raises(TimeoutError):
        Gateway(lambda *args: {"message": {"tool_calls": calls}}).interpret(
            "Use the constraints tool", registry, lambda: False)
    assert len(registry.calls) == 6
    expired = Registry(trip(), [], {}, lambda: {}, time.monotonic() - 1)
    with pytest.raises(TimeoutError):
        Gateway(lambda *args: pytest.fail("must not call model after deadline")).interpret(
            "Use the constraints tool", expired, lambda: False)


def test_compact_intent_strict_boundaries():
    from hypothesis import given, settings, strategies as st
    from backend.tools.schemas import RevisionIntent

    @settings(max_examples=30, deadline=None)
    @given(st.integers(min_value=-20, max_value=30))
    def check(value):
        payload = {"count": value, "target": None, "cheaper": False, "fill": False}
        if 1 <= value <= 6:
            assert RevisionIntent.model_validate(payload).count == value
        else:
            with pytest.raises(ValueError):
                RevisionIntent.model_validate(payload)
    check()


def test_probe_accepts_tool_call_index():
    from backend.model.gateway import Gateway

    def transport(path, body, timeout):
        if path == "/api/tags":
            return {"models": [{"name": "qwen3:4b"}]}
        return {
            "message": {"tool_calls": [{"function": {"index": 0, "name": "ping", "arguments": {}}}]}
        }

    gateway = Gateway(transport)
    gateway.probe()
    assert gateway.ready


def test_probe_retries_invalid_tool_call():
    calls = []
    def transport(path, body, timeout):
        if path == "/api/tags": return {"models": [{"name": "qwen3:4b"}]}
        calls.append(1)
        return {"message": {} if len(calls) == 1 else {"tool_calls": [{"function": {"name": "ping", "arguments": {}}}]}}
    gateway = Gateway(transport)
    gateway.probe()
    assert gateway.ready and len(calls) == 2


def test_preference_response_is_bounded_and_rejects_protected_fields():
    import pytest
    from backend.tools.schemas import PreferenceProposal
    r = Registry(trip(), [], {}, lambda: {}, time.monotonic() + 5)
    calls = []
    def transport(path, body, timeout):
        calls.append(body)
        return {"message": {"content": '{"pace":"Relaxed","interests":null,"ranking":null,"city":"NYC"}'}}
    g = Gateway(transport)
    with pytest.raises(ValueError):
        g.interpret_preferences("Relax pace", r, lambda: False)
    assert len(calls) == 2 and calls[0]["format"] == PreferenceProposal.model_json_schema()
    assert r.t.city == "DC" and r.t.pace == "Balanced"


def test_preference_rejects_truncated_first_response_and_repairs_once():
    r = Registry(trip(), [], {}, lambda: {}, time.monotonic() + 5)
    messages = iter([
        {"done_reason": "length", "message": {"content": '{"pace":"Relaxed","interests":null,"ranking":null}'}},
        {"done_reason": "stop", "message": {"content": '{"pace":"Relaxed","interests":null,"ranking":null}'}},
    ])
    proposal, repairs = Gateway(lambda *args: next(messages)).interpret_preferences("Relax", r, lambda: False)
    assert proposal.pace == "Relaxed" and repairs == 1
