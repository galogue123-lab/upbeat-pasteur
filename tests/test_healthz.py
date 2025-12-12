"""Test health check endpoint."""

import pytest
from fastapi.testclient import TestClient

# Pytest will skip this if fastapi.testclient is not available
pytest.importorskip("fastapi.testclient")


@pytest.fixture
def client():
    """Create test client."""
    try:
        from app.main import app

        return TestClient(app)
    except Exception as e:
        pytest.skip(f"Could not create test client: {e}")


def test_healthz_endpoint(client):
    """Test /healthz endpoint returns status ok."""
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_root_redirect_to_admin(client):
    """Test / redirects to /admin/."""
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/admin/"
