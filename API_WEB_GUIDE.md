# ReconForge Web Interface & REST API

ReconForge now includes a **REST API** and **Web UI** for easier interaction with the scanner.

## Quick Start

### Start Everything (API + Web UI)

```bash
# Simple: Run API + Web UI together
python -m reconforge.cli_server

# Or with custom ports
python -m reconforge.cli_server --api-port 5000 --web-port 8000 --no-browser
```

This will:
- Start the API on `http://localhost:5000`
- Start the Web UI on `http://localhost:8000`
- Automatically open your browser to the Web UI

### Run Only API

```bash
python -m reconforge.api
```

API will be available at `http://localhost:5000`

### Run Only Web UI (requires separate API)

```bash
python -m reconforge.cli_server --web-only --web-port 8000
```

---

## REST API Documentation

### Base URL
```
http://localhost:5000/api
```

### Endpoints

#### 1. **Health Check**
```
GET /api/health
```

Response:
```json
{
  "status": "ok",
  "version": "1.0.0"
}
```

#### 2. **Start a Scan**
```
POST /api/scan
Content-Type: application/json

{
  "target": "example.com",
  "scope": "example.com\nexample.org\n203.0.113.0/24",
  "ports": false
}
```

Response (202 Accepted):
```json
{
  "scan_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "running",
  "message": "Scan started in the background"
}
```

#### 3. **Get Scan Status**
```
GET /api/scan/{scan_id}
```

Response:
```json
{
  "scan_id": "550e8400-e29b-41d4-a716-446655440000",
  "target": "example.com",
  "status": "completed",
  "started_at": "2026-07-09T01:56:10.000000",
  "result": {...},
  "error": null
}
```

#### 4. **Get Scan Results**
```
GET /api/scan/{scan_id}/results
```

Response (when completed):
```json
{
  "target": "example.com",
  "started_at": "2026-07-09T01:56:10 UTC",
  "finished_at": "2026-07-09T01:56:15 UTC",
  "hosts": [
    {
      "hostname": "example.com",
      "ip": "104.20.23.154",
      "alive": true,
      "status_code": 200,
      "server": "cloudflare",
      "technologies": ["Cloudflare"],
      ...
    }
  ],
  "findings": [
    {
      "host": "example.com",
      "severity": "low",
      "title": "Missing HSTS header",
      "description": "The response over HTTPS does not set Strict-Transport-Security...",
      "remediation": "Add 'Strict-Transport-Security: max-age=31536000; includeSubDomains'..."
    }
  ]
}
```

#### 5. **Get Findings**
```
GET /api/scan/{scan_id}/findings?severity=high
```

Optional query parameters:
- `severity`: Filter by severity (critical, high, medium, low, info)

Response:
```json
{
  "findings": [...],
  "total": 3
}
```

#### 6. **List All Scans**
```
GET /api/scans
```

Response:
```json
{
  "scans": [
    {
      "scan_id": "550e8400-e29b-41d4-a716-446655440000",
      "target": "example.com",
      "status": "completed",
      "started_at": "2026-07-09T01:56:10.000000"
    }
  ],
  "total": 1
}
```

---

## Web UI

### Home Page
- Create new scans with a simple form
- Specify target domain and authorized scope
- Optional: Enable port checks

### Scan Results
- View scan status and progress (auto-refreshes if running)
- See all live hosts discovered
- Review security findings with severity levels
- Read detailed remediation guidance

### Scans List
- View history of all scans
- Quick access to previous results

---

## Example Usage

### Using curl

```bash
# Start a scan
curl -X POST http://localhost:5000/api/scan \
  -H "Content-Type: application/json" \
  -d '{
    "target": "example.com",
    "scope": "example.com",
    "ports": false
  }'

# Check status
curl http://localhost:5000/api/scan/550e8400-e29b-41d4-a716-446655440000

# Get findings
curl http://localhost:5000/api/scan/550e8400-e29b-41d4-a716-446655440000/findings
```

### Using Python requests

```python
import requests
import time

api_url = "http://localhost:5000/api"

# Start scan
response = requests.post(f"{api_url}/scan", json={
    "target": "example.com",
    "scope": "example.com",
    "ports": False
})
scan_id = response.json()["scan_id"]

# Wait for completion
while True:
    scan = requests.get(f"{api_url}/scan/{scan_id}").json()
    if scan["status"] != "running":
        break
    time.sleep(1)

# Get results
results = requests.get(f"{api_url}/scan/{scan_id}/results").json()
print(f"Found {len(results['findings'])} findings")
```

---

## Architecture

```
┌─────────────┐         ┌──────────────┐
│  Web UI     │◄──────► │   Flask API  │
│  (Port 8000)│         │  (Port 5000) │
└─────────────┘         └──────────────┘
                               ▲
                               │
                        ┌──────▼──────┐
                        │   Scan Jobs │
                        │   (In-Memory)│
                        └──────────────┘
```

The Web UI communicates with the REST API via HTTP. Each scan runs in a background thread, so the API remains responsive.

---

## Notes

- Scans run in **background threads** — the API returns immediately with a `scan_id`
- Results are stored **in-memory** — restarting the server clears results
- For production use, consider:
  - Storing results in a database
  - Using a task queue (Celery, Redis)
  - Adding authentication
  - Running API and Web on different servers

---

## Testing

```bash
# Run API tests
pytest tests/test_api.py -v

# Run Web UI tests
pytest tests/test_web.py -v

# Run all tests
pytest tests/ -v
```
