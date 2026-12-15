# Integration and device checks

Run `python -m pytest -q tests/integration tests/backend/api tests/backend/storage tests/backend/lifecycle`. The isolated checks cover API journeys, a qualified local feed, release staging and deletion-safe recovery. They do not establish actual macOS security behavior. Follow `docs/operator-guide.md` on disposable resources to verify Keychain access, encrypted volume identity, audit append-only permissions, trusted HTTPS, launcher, restore and release switch. Verify keyboard, zoom, narrow layout, VoiceOver and setup on a second laptop. Record failures and outcomes without private data.


Run `python -m pytest -q tests/integration/test_api_journeys.py::test_fuller_day_preview_save_and_reopen` for the simulated API sequence. Run `npm test -- tests/frontend/Workspace.test.tsx` to exercise discard, fallback and explicit preference adoption with mocked responses. Neither performs a full browser journey. For that check, use the [operator guide](../../../docs/operator-guide.md) and [recording scenarios](../../../reports/recording-guide.md).


## Live model and temporary API workspace

The following standalone trial uses the real local model, FastAPI TestClient and temporary storage. Run in an activated Python environment from a built checkout with Ollama and qwen3:4b installed. The temporary database closes after the trial. The code exits on fallback or changed results. Record a failed run as observed. This check is separate from pytest totals and browser acceptance.

~~~sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD/src:$PWD" python - <<'PYTHON'
from pathlib import Path
from tempfile import TemporaryDirectory
import time
from backend.runtime.ollama import service
from backend.contracts.trip import Trip
from tests.backend.api.test_sessions import client

with TemporaryDirectory() as tmp, service() as model:
    assert model.ready
    c = client(Path(tmp))
    c.app.state.context.gateway = model

    def job(route, body):
        res = c.post(route, json=body)
        assert res.status_code == 202, res.status_code
        key = res.json()["job"]
        until = time.monotonic() + 155
        while time.monotonic() < until:
            reply = c.get("jobs/" + key).json()
            if reply["state"] == "succeeded":
                return reply["result"]
            assert reply["state"] in ("queued", "running"), reply["state"]
            time.sleep(0.2)
        raise TimeoutError()

    def confirm(result):
        response = c.post("itineraries", json=dict(job=result["job"], confirm=result["confirm"]))
        assert response.status_code == 200, response.status_code
        return response.json()["id"]

    t = Trip(city="DC", start="2026-12-15", days=1, fuller_day=True,
             interests=["architecture"], first=("09:00","18:00"), last=("09:00","18:00"))
    path = "itineraries/" + confirm(job("planning-jobs", dict(trip=t.model_dump(mode="json"))))
    original = c.get(path).json()
    start = time.monotonic()
    revision = job(path+"/revision-jobs", dict(day=1, version=original["version"],
                   text="Add the National Museum of Natural History to my day."))
    print(revision["mode"], revision["tool_outcomes"], revision["question"], round(time.monotonic()-start,2))
    assert c.get(path).json()["plan"] == original["plan"]
    assert revision["mode"] == "Local Qwen" and not revision["pending"]
    assert any(a == dict(tool="attractions",status="succeeded") for a in revision["tool_outcomes"])
    assert path == "itineraries/" + confirm(revision)
    reopened = c.get(path).json()
    assert reopened["plan"] == revision["plan"] and reopened["version"] == original["version"]+1
    def stops(r):
        return {v["venue"]["id"] for v in r["plan"]["days"][0]["visits"]}
    assert len(stops(original)) == 4 and stops(reopened) == stops(original) | {"natural"}
    print("Confirmed and reopened", reopened["version"], len(stops(reopened)))
    c.app.state.context.jobs.pool.shutdown()
    c.close()
PYTHON
~~~
