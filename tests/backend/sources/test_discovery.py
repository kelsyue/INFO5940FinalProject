import pytest
from backend.sources import discovery

class Response:
    def __init__(self, payload): self.payload = payload
    def raise_for_status(self): pass
    def json(self): return self.payload

def test_search_validates_results_and_reuses_cache(monkeypatch):
    discovery._search.cache_clear()
    calls = []
    def get(method, url, **kwargs):
        calls.append((url, kwargs))
        return ({"features": [
            {"properties": {"osm_type": "N", "osm_id": 11, "name": "Paris", "country": "France"}, "geometry": {"coordinates": [2.35, 48.85]}},
            {"properties": {"osm_type": "N", "osm_id": 12, "name": "Bad"}, "geometry": {"coordinates": [2, 999]}},
        ]})
    monkeypatch.setattr(discovery, "_request", get)
    found = discovery.search("Paris")
    assert len(found) == 1 and found[0]["name"] == "Paris"
    assert found[0]["id"] == "osm_node_11"
    assert found[0]["lat"] == 48.85 and found[0]["detail"] == "France"
    assert discovery.search("Paris") == found and len(calls) == 1
    with pytest.raises(ValueError): discovery.search("x")

def test_recommendations_constrain_queries_and_validate_coordinates(monkeypatch):
    discovery._recommendations.cache_clear()
    queries = []
    def post(method, url, **kwargs):
        queries.append(kwargs["data"]["data"])
        return ({"elements": [{"type": "node", "id": 1, "lat": 40.7, "lon": -74, "tags": {"name": "Museum", "tourism": "museum"}}]})
    monkeypatch.setattr(discovery, "_request", post)
    places = discovery.recommendations(40.7, -74, ("art",))
    assert places[0]["name"] == "Museum" and places[0]["id"] == "osm_node_1"
    assert 'around:5000' in queries[0] and 'museum' in queries[0]
    with pytest.raises(ValueError): discovery.recommendations(float("nan"), 0, ("art",))
    with pytest.raises(ValueError): discovery.recommendations(0, 0, ("invalid",))


def test_provider_response_size_and_json_are_bounded(monkeypatch):
    import httpx
    class Stream:
        def __init__(self, chunks): self.chunks = chunks
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def raise_for_status(self): pass
        def iter_bytes(self): return iter(self.chunks)
    monkeypatch.setattr(discovery.httpx, "stream", lambda *args, **kwargs: Stream([b"x" * (discovery.MAX_RESPONSE + 1)]))
    with pytest.raises(httpx.DecodingError): discovery._request("GET", discovery.PHOTON)
    monkeypatch.setattr(discovery.httpx, "stream", lambda *args, **kwargs: Stream([b"not json"]))
    with pytest.raises(httpx.DecodingError): discovery._request("GET", discovery.PHOTON)


def test_recommendations_fall_back_to_nearby_photon(monkeypatch):
    import httpx
    discovery._recommendations.cache_clear()
    def request(method, url, **kwargs):
        if method == "POST": raise httpx.ReadTimeout("offline")
        return {"features": [
            {"properties": {"osm_type": "N", "osm_id": 1, "name": "Nearby"}, "geometry": {"coordinates": [-73.985, 40.758]}},
            {"properties": {"osm_type": "N", "osm_id": 2, "name": "Far away"}, "geometry": {"coordinates": [2.35, 48.85]}},
        ]}
    monkeypatch.setattr(discovery, "_request", request)
    result = discovery.recommendations(40.758, -73.985, ("art",))
    assert [p["name"] for p in result] == ["Nearby"]
    assert result[0]["detail"] == "Limited search result"


def test_duplicate_attractions_keep_distinct_locations():
    records = [
        {"name": "High Line", "lat": 40.75, "lon": -74.0},
        {"name": "high-line", "lat": 40.7501, "lon": -74.0001},
        {"name": "High Line", "lat": 41.0, "lon": -74.0},
    ]
    assert len(discovery.deduplicate(records)) == 2


def test_place_details_validate_identity_and_return_tags(monkeypatch):
    import httpx
    discovery._place_details.cache_clear()
    monkeypatch.setattr(discovery, "_request", lambda *args, **kwargs: {"elements": [{"type": "way", "id": 99, "tags": {"opening_hours": "Mo-Su 07:00-19:00", "fee": "no", "charge": "0 USD"}}]})
    details = discovery.place_details("osm_way_99")
    assert details["fee"] == "no" and details["opening_hours"] == "Mo-Su 07:00-19:00"
    with pytest.raises(ValueError): discovery.place_details("osm_way_99/../../")
    with pytest.raises(httpx.DecodingError): discovery.place_details("osm_way_100")
