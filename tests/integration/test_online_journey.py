import time
from tests.backend.api.test_sessions import client

def test_online_trip_unknown_cost_requires_acknowledgment(tmp_path):
    c = client(tmp_path)
    trip = dict(city="osm_N_123", destination_name="Paris, France", destination_lat=48.85, destination_lon=2.35, timezone="Europe/Paris", start="2027-05-02", days=1, interests=["art"], first=["09:00", "18:00"], last=["09:00", "18:00"], places=[dict(id="osm_node_456", name="Museum", lat=48.86, lon=2.34, category="museum", checked="2026-12-14")], must=["osm_node_456"], confirmed={"osm_node_456": ["2027-05-02", "10:00", "17:00"]})
    trip.update(travel_origin="Ithaca", budget=7500, adults=1)
    ticket = c.post("planning-jobs", json={"trip": trip})
    assert ticket.status_code == 202, ticket.text
    for _ in range(200):
        reply = c.get("jobs/" + ticket.json()["job"]).json()
        if reply["state"] == "succeeded": break
        if reply["state"] == "failed": raise AssertionError(reply)
        time.sleep(0.01)
    result = reply["result"]
    assert result["plan"]["days"][0]["visits"][0]["venue"]["name"] == "Museum"
    assert result["plan"]["days"][0]["complete"] is False
    payload = {"job": result["job"], "confirm": result["confirm"]}
    assert c.post("itineraries", json=payload).status_code == 409
    saved = c.post("itineraries", json={**payload, "accept_partial": True})
    assert saved.status_code == 200, saved.text
    reopened = c.get("itineraries/" + saved.json()["id"]).json()["plan"]
    assert reopened["trip"]["places"][0]["id"] == "osm_node_456"
