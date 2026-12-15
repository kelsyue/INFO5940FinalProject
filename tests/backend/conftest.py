import pytest


@pytest.fixture
def isolated(tmp_path):
    assert "BigRedRoutes" not in str(tmp_path.resolve())
    return tmp_path
