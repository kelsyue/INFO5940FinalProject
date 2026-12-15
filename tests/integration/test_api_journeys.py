from tests.backend.api.test_sessions import client
from tests.backend.strategies import trip
import time


def test_journeys(tmp_path):
    c = client(tmp_path)
    for t in [trip(), trip(city="NYC", mode="Cornell", campus="West")]:
        ticket = c.post("planning-jobs", json=dict(trip=t.model_dump(mode="json")))
        assert ticket.status_code == 202
        key = ticket.json()["job"]
        for _ in range(100):
            result = c.get("jobs/" + key).json()["result"]
            if result:
                break
            time.sleep(0.01)
        payload = dict(job=key, confirm=result["confirm"], accept_partial=True)
        receipt = c.post("itineraries", json=payload).json()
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

    t = trip(days=3).model_dump(mode="json")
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
    t=trip(days=2,first=("09:00","18:00"),last=("09:00","18:00"))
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
