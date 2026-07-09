"""Tests for the ReconForge REST API."""
import pytest
import json

from reconforge.api import create_app


@pytest.fixture
def client():
    """Create a test Flask client."""
    app = create_app(debug=True)
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_health_check(client):
    """Test the health check endpoint."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data["status"] == "ok"


def test_start_scan_missing_body(client):
    """Test starting a scan without JSON body."""
    response = client.post("/api/scan", json=None)
    # Flask returns 415 (Unsupported Media Type) when json=None
    assert response.status_code in [400, 415]


def test_start_scan_missing_target(client):
    """Test starting a scan without target."""
    response = client.post("/api/scan", json={
        "scope": "example.com"
    })
    assert response.status_code == 400


def test_start_scan_missing_scope(client):
    """Test starting a scan without scope."""
    response = client.post("/api/scan", json={
        "target": "example.com"
    })
    assert response.status_code == 400


def test_start_scan_out_of_scope(client):
    """Test starting a scan with target not in scope."""
    response = client.post("/api/scan", json={
        "target": "example.com",
        "scope": "other.com"
    })
    assert response.status_code == 400


def test_start_scan_success(client):
    """Test successfully starting a scan."""
    response = client.post("/api/scan", json={
        "target": "example.com",
        "scope": "example.com\nexample.org",
        "ports": False
    })
    assert response.status_code == 202
    data = json.loads(response.data)
    assert "scan_id" in data
    assert data["status"] == "running"


def test_get_scan_not_found(client):
    """Test getting a non-existent scan."""
    response = client.get("/api/scan/invalid-id")
    assert response.status_code == 404


def test_get_scan_running(client):
    """Test getting a running scan."""
    # Start a scan
    response = client.post("/api/scan", json={
        "target": "example.com",
        "scope": "example.com",
        "ports": False
    })
    scan_id = json.loads(response.data)["scan_id"]
    
    # Check status immediately
    response = client.get(f"/api/scan/{scan_id}")
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data["status"] in ["running", "completed", "failed"]


def test_list_scans(client):
    """Test listing all scans."""
    response = client.get("/api/scans")
    assert response.status_code == 200
    data = json.loads(response.data)
    assert "scans" in data
    assert "total" in data


def test_404_endpoint(client):
    """Test 404 error handling."""
    response = client.get("/api/nonexistent")
    assert response.status_code == 404
