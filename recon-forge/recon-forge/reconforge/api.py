"""REST API for ReconForge using Flask."""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from threading import Thread

from flask import Flask, request, jsonify
from flask_cors import CORS

from reconforge.core.scope import Scope, ScopeError
from reconforge.core.runner import run_pipeline
from reconforge.reporting.writers import write_reports


app = Flask(__name__)
CORS(app)

# In-memory store for scan jobs (in production, use a real database)
SCANS: dict = {}


def _run_scan_background(scan_id: str, target: str, scope_text: str, do_ports: bool) -> None:
    """Run a scan in the background and store results."""
    try:
        scope = Scope.from_text(scope_text)
        result = run_pipeline(target, scope, do_ports=do_ports, log=lambda x: None)
        
        # Store the result
        SCANS[scan_id]["status"] = "completed"
        SCANS[scan_id]["result"] = {
            "target": result.target,
            "started_at": result.started_at,
            "finished_at": result.finished_at,
            "hosts": [h.to_dict() for h in result.hosts],
            "findings": [
                {
                    "host": f.host,
                    "severity": f.severity.value,
                    "title": f.title,
                    "description": f.description,
                    "remediation": f.remediation,
                }
                for f in result.findings
            ],
        }
        SCANS[scan_id]["error"] = None
    except Exception as e:
        SCANS[scan_id]["status"] = "failed"
        SCANS[scan_id]["error"] = str(e)


@app.route("/api/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok", "version": "1.0.0"}), 200


@app.route("/api/scan", methods=["POST"])
def start_scan():
    """
    Start a new scan.
    
    Request body:
    {
        "target": "example.com",
        "scope": "example.com\\nexample.org",
        "ports": false
    }
    """
    data = request.get_json()
    
    if not data:
        return jsonify({"error": "No JSON body provided"}), 400
    
    target = data.get("target")
    scope_text = data.get("scope")
    do_ports = data.get("ports", False)
    
    if not target or not scope_text:
        return jsonify({"error": "Missing 'target' or 'scope'"}), 400
    
    # Validate scope
    try:
        scope = Scope.from_text(scope_text)
        scope.assert_domain(target)
    except ScopeError as e:
        return jsonify({"error": f"Scope error: {e}"}), 400
    
    # Create a new scan job
    scan_id = str(uuid.uuid4())
    SCANS[scan_id] = {
        "scan_id": scan_id,
        "target": target,
        "status": "running",
        "started_at": datetime.now(timezone.utc).isoformat(),
        "result": None,
        "error": None,
    }
    
    # Run scan in background
    thread = Thread(
        target=_run_scan_background,
        args=(scan_id, target, scope_text, do_ports),
        daemon=True,
    )
    thread.start()
    
    return jsonify({
        "scan_id": scan_id,
        "status": "running",
        "message": "Scan started in the background",
    }), 202


@app.route("/api/scan/<scan_id>", methods=["GET"])
def get_scan(scan_id: str):
    """Get the status and results of a scan."""
    scan = SCANS.get(scan_id)
    
    if not scan:
        return jsonify({"error": "Scan not found"}), 404
    
    return jsonify(scan), 200


@app.route("/api/scans", methods=["GET"])
def list_scans():
    """List all scans with their status."""
    scans = [
        {
            "scan_id": s["scan_id"],
            "target": s["target"],
            "status": s["status"],
            "started_at": s["started_at"],
        }
        for s in SCANS.values()
    ]
    return jsonify({"scans": scans, "total": len(scans)}), 200


@app.route("/api/scan/<scan_id>/results", methods=["GET"])
def get_scan_results(scan_id: str):
    """Get detailed results of a completed scan."""
    scan = SCANS.get(scan_id)
    
    if not scan:
        return jsonify({"error": "Scan not found"}), 404
    
    if scan["status"] == "running":
        return jsonify({"error": "Scan is still running"}), 202
    
    if scan["status"] == "failed":
        return jsonify({"error": scan["error"]}), 400
    
    return jsonify(scan["result"]), 200


@app.route("/api/scan/<scan_id>/findings", methods=["GET"])
def get_scan_findings(scan_id: str):
    """Get security findings from a scan."""
    scan = SCANS.get(scan_id)
    
    if not scan:
        return jsonify({"error": "Scan not found"}), 404
    
    if scan["status"] != "completed":
        return jsonify({"error": "Scan not completed"}), 400
    
    findings = scan["result"]["findings"]
    
    # Optional severity filter
    severity = request.args.get("severity")
    if severity:
        findings = [f for f in findings if f["severity"] == severity]
    
    return jsonify({"findings": findings, "total": len(findings)}), 200


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({"error": "Internal server error"}), 500


def create_app(debug: bool = False) -> Flask:
    """Factory function to create Flask app."""
    app.config["DEBUG"] = debug
    return app


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
