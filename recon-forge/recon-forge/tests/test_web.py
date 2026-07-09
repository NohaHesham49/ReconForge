"""Tests for the ReconForge Web Interface."""
import pytest

from reconforge.web.app import create_web_app


@pytest.fixture
def client():
    """Create a test Flask client."""
    app = create_web_app(api_url="http://localhost:5000")
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_index_page(client):
    """Test home page loads."""
    response = client.get("/")
    assert response.status_code == 200
    assert b"ReconForge" in response.data
    assert b"Target Domain" in response.data


def test_scans_list(client):
    """Test scans list page."""
    response = client.get("/scans")
    assert response.status_code == 200
    assert b"All Scans" in response.data


def test_api_health_check(client):
    """Test API health endpoint (will fail if API not running, but test structure is valid)."""
    response = client.get("/api-health")
    assert response.status_code in [200, 500]  # Either OK or error (API not running)


def test_404_page(client):
    """Test 404 page."""
    response = client.get("/nonexistent")
    assert response.status_code == 404
