from tests.backend.api.test_sessions import client


def test_reset(isolated):
    c = client(isolated)
    assert c.get("itineraries?cursor=x").status_code == 409
    assert c.post("local-plans/reset", json=dict(confirmation="bad")).status_code == 409
    assert c.post(
        "local-plans/reset", json=dict(confirmation=c.get("health").json()["reset"])
    ).is_success
