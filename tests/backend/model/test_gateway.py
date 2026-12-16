import json, time
from pathlib import Path
from tests.backend.strategies import trip
from backend.model.gateway import Gateway
from backend.tools.registry import Registry


def test_repair():
    steps = json.loads(Path("tests/fixtures/model_steps.json").read_text()) + [
        dict(content=json.dumps(dict(trip=trip().model_dump(mode="json"))))
    ]
    g = Gateway(lambda *a: dict(message=steps.pop(0)))
    r = Registry(trip(), [], {}, lambda: {}, time.monotonic() + 5)
    p, count = g.interpret("art", r, lambda: False)
    assert p.trip == trip() and count == 1 and r.calls == ["attractions"]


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
