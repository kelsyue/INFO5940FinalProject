from backend.contracts.operations import Generate
from tests.backend.strategies import trip
import pytest


def test_length():
    Generate(trip=trip(), text="雪" * 2000)
    with pytest.raises(ValueError):
        Generate(trip=trip(), text="雪" * 2001)
