from backend.storage.repository import Store
from backend.domain.schedule import plan
from backend.sources.catalog import catalog, version
from tests.backend.strategies import trip


def fresh(root):
    for k in ("live", "control", "recovery"):
        (root / k).mkdir(exist_ok=True)
    return Store(root, "me", True), plan(trip(), catalog("DC"), {}, version())


def test_page(isolated):
    s, p = fresh(isolated)
    for i in range(21):
        s.put(p, str(i), "data")
    a = s.page()
    assert len(a["items"]) == 20 and len(s.page(a["next"])["items"]) == 1
    assert s.get(a["items"][0]["id"])["plan"] == p
