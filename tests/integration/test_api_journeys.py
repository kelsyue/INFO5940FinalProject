from tests.backend.api.test_sessions import client
from tests.backend.strategies import trip
import time


def test_journeys(tmp_path):
    c = client(tmp_path)
    for t in [trip(travel_origin="Ithaca"), trip(city="NYC", mode="Cornell", campus="West")]:
        ticket = c.post("planning-jobs", json=dict(trip=t.model_dump(mode="json")))
        assert ticket.status_code == 202
        key = ticket.json()["job"]
        for _ in range(100):
            result = c.get("jobs/" + key).json()["result"]
            if result:
                break
            time.sleep(0.01)
        payload = dict(job=key, confirm=result["confirm"], accept_partial=True)
        response = c.post("itineraries", json=payload)
        from backend.lifecycle.plans import SAFE_WARNINGS
        if result["plan"]["issues"] or any(not d["visits"] or any(i not in SAFE_WARNINGS for i in d["issues"]) for d in result["plan"]["days"]):
            assert response.status_code == 409
            continue
        assert response.status_code == 200
        receipt = response.json()
        assert c.post("itineraries", json=payload).json() == receipt
        path = "itineraries/" + receipt["id"]
        assert c.get(path).json()["version"] == 1
        assert (
            c.post(path + "/revision-jobs", json=dict(version=1, day=1, cheaper=True)).status_code
            == 202
        )
        assert c.delete(path + "?version=1").is_success
        assert c.get(path).status_code == 404


def test_expanded_scope(tmp_path):
    c = client(tmp_path)

    def result(url, body):
        ticket = c.post(url, json=body)
        assert ticket.status_code == 202
        for i in range(100):
            r = c.get("jobs/" + ticket.json()["job"]).json()
            if r["state"] == "succeeded":
                return r["result"]
            time.sleep(0.01)
        raise AssertionError()

    def save(x):
        return c.post(
            "itineraries", json=dict(job=x["job"], confirm=x["confirm"], accept_partial=True)
        )

    t = trip(days=3, travel_origin="Ithaca").model_dump(mode="json")
    base = result("planning-jobs", dict(trip=t))
    path = "itineraries/" + save(base).json()["id"]
    url = path + "/revision-jobs"
    req = dict(day=1, version=1, expanded=t | dict(arrival="12:00"))
    preview = result(url, req)
    assert preview["scope"] and save(preview).status_code == 409
    assert c.get(path).json()["plan"]["trip"]["arrival"] is None
    approved = req | dict(broader=True, proposal=preview["job"])
    assert c.post(url, json=approved | dict(expanded=t)).status_code == 409
    revised = result(url, approved)
    assert revised["changes"] and save(revised).json()["version"] == 2
    assert c.get(path).json()["plan"]["trip"]["arrival"] == "12:00"


def test_fuller_day_preview_save_and_reopen(tmp_path):
    c = client(tmp_path)
    def result(url, body):
        ticket = c.post(url, json=body)
        assert ticket.status_code == 202
        for _ in range(300):
            r = c.get("jobs/" + ticket.json()["job"]).json()
            if r["state"] == "succeeded": return r["result"]
            assert r["state"] not in ("failed", "expired")
            time.sleep(0.01)
        raise AssertionError("job did not complete")
    def save(x):
        return c.post("itineraries", json=dict(job=x["job"], confirm=x["confirm"], accept_partial=True))
    t=trip(days=2,travel_origin="Ithaca",first=("09:00","18:00"),last=("09:00","18:00"))
    initial=result("planning-jobs",dict(trip=t.model_dump(mode="json")))
    receipt=save(initial); assert receipt.status_code == 200
    path="itineraries/"+receipt.json()["id"]
    old=c.get(path).json()["plan"]
    revision=result(path+"/revision-jobs",dict(version=1,day=1,fill=True))
    assert revision["changes"] and not revision["pending"]
    assert c.get(path).json()["plan"] == old
    saved=save(revision); assert saved.status_code == 200
    reopened=c.get(path).json()["plan"]
    assert reopened["days"][1] == old["days"][1]
    assert reopened["days"][0]["coverage_version"] == 1


def test_draft_revision_uses_owned_confirmed_job(tmp_path):
    c = client(tmp_path)
    initial = c.post("planning-jobs", json={"trip": trip(days=1, travel_origin="Ithaca").model_dump(mode="json")})
    assert initial.status_code == 202
    job = initial.json()["job"]
    for _ in range(200):
        state = c.get("jobs/" + job).json()
        if state["state"] == "succeeded":
            break
        time.sleep(.01)
    draft = state["result"]
    assert draft and not draft["pending"]
    order = [v["venue"]["id"] for v in draft["plan"]["days"][0]["visits"]]
    assert order
    path = f"planning-jobs/{job}/revision-jobs"
    payload = {"version": 1, "day": 1, "order": order, "confirm": draft["confirm"]}
    assert c.post(path, json={**payload, "confirm": "incorrect"}).status_code == 409
    revised = c.post(path, json=payload)
    assert revised.status_code == 202
    for _ in range(200):
        result = c.get("jobs/" + revised.json()["job"]).json()
        if result["state"] in ("succeeded", "failed", "expired"):
            break
        time.sleep(.01)
    assert result["state"] == "succeeded"
    assert result["result"]["plan"]["trip"] == draft["plan"]["trip"]
    assert not result["result"]["pending"]
    saved = c.post("itineraries", json={"job": revised.json()["job"], "confirm": result["result"]["confirm"], "accept_partial": True})
    assert saved.status_code == 200
    c.app.state.context.jobs.jobs[job].expires = 0
    assert c.post(path, json=payload).status_code in (404, 409)


def test_draft_revision_rejects_another_session(tmp_path):
    from fastapi.testclient import TestClient
    from backend.identity.sessions import Principal
    from backend.runtime.settings import ORIGIN
    c = client(tmp_path)
    initial = c.post("planning-jobs", json={"trip": trip(days=1, travel_origin="Ithaca").model_dump(mode="json")})
    assert initial.status_code == 202
    job = initial.json()["job"]
    for _ in range(200):
        state = c.get("jobs/" + job).json()
        if state["state"] == "succeeded":
            break
        time.sleep(.01)
    draft = state["result"]
    assert draft and not draft["pending"]
    order = [v["venue"]["id"] for v in draft["plan"]["days"][0]["visits"]]
    auth = c.app.state.context.sessions
    now = auth.clock()
    other = Principal("me", "other-session", "other-csrf", now, now)
    auth.sessions[other.sid] = other
    other_client = TestClient(c.app, base_url=ORIGIN + "/api/v1/", headers={"origin": ORIGIN, "x-csrf": other.csrf}, cookies={"brr": other.sid})
    response = other_client.post(f"planning-jobs/{job}/revision-jobs", json={"version": 1, "day": 1, "order": order, "confirm": draft["confirm"]})
    assert response.status_code == 404
