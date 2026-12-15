import json
from pathlib import Path
from hypothesis import strategies as st
from backend.contracts.trip import Trip


def trip(**kw):
    data = json.loads(Path("tests/fixtures/contract-cases.json").read_text())
    return Trip(**(data | kw))


trips = st.builds(
    trip,
    city=st.sampled_from(["NYC", "DC"]),
    days=st.integers(1, 5),
    adults=st.integers(1, 4),
    budget=st.integers(2500, 30000),
    ranking=st.sampled_from(["Travel", "Interests"]),
)
