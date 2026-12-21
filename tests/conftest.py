import pytest


@pytest.fixture(autouse=True, scope="session")
def isolated_embedded_qdrant(tmp_path_factory):
    """Every test session uses its own embedded Qdrant directory."""
    # Use os.environ because pytest's monkeypatch fixture is function-scoped.
    import os
    path = tmp_path_factory.mktemp("fitgear-qdrant")
    previous = os.environ.get("QDRANT_PATH")
    os.environ["QDRANT_PATH"] = str(path)
    yield
    if previous is None:
        os.environ.pop("QDRANT_PATH", None)
    else:
        os.environ["QDRANT_PATH"] = previous
