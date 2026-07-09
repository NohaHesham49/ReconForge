"""Flask web application for ReconForge."""
from __future__ import annotations

import os
from pathlib import Path

from flask import Flask, render_template, request, flash, redirect, url_for, jsonify
import requests

from reconforge.api import app as api_app
from reconforge.core.scope import ScopeError


def create_web_app(api_url: str = "http://localhost:5000") -> Flask:
    """Create and configure the Flask web app."""
    app = Flask(
        __name__,
        template_folder=str(Path(__file__).parent / "templates"),
        static_folder=str(Path(__file__).parent / "static"),
    )
    app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-key-change-in-production")
    app.config["API_URL"] = api_url

    @app.route("/", methods=["GET"])
    def index():
        """Home page - show scan form."""
        return render_template("index.html")

    @app.route("/scan", methods=["POST"])
    def start_scan():
        """Start a new scan via the API."""
        target = request.form.get("target", "").strip()
        scope = request.form.get("scope", "").strip()
        ports = request.form.get("ports") == "on"

        if not target or not scope:
            flash("Target and scope are required.", "error")
            return redirect(url_for("index"))

        try:
            # Call the API to start a scan
            response = requests.post(
                f"{app.config['API_URL']}/api/scan",
                json={
                    "target": target,
                    "scope": scope,
                    "ports": ports,
                },
                timeout=10,
            )
            
            if response.status_code in [202, 200]:
                data = response.json()
                scan_id = data.get("scan_id")
                flash(f"Scan started! ID: {scan_id}", "success")
                return redirect(url_for("view_scan", scan_id=scan_id))
            else:
                flash(f"Error: {response.json().get('error', 'Unknown error')}", "error")
                return redirect(url_for("index"))
        except requests.RequestException as e:
            flash(f"Failed to connect to API: {e}", "error")
            return redirect(url_for("index"))

    @app.route("/scan/<scan_id>", methods=["GET"])
    def view_scan(scan_id: str):
        """View results of a scan."""
        try:
            response = requests.get(
                f"{app.config['API_URL']}/api/scan/{scan_id}",
                timeout=10,
            )
            
            if response.status_code == 404:
                flash("Scan not found.", "error")
                return redirect(url_for("index"))
            
            data = response.json()
            return render_template("scan_detail.html", scan=data)
        except requests.RequestException as e:
            flash(f"Failed to fetch scan: {e}", "error")
            return redirect(url_for("index"))

    @app.route("/scans", methods=["GET"])
    def list_scans():
        """List all scans."""
        try:
            response = requests.get(
                f"{app.config['API_URL']}/api/scans",
                timeout=10,
            )
            data = response.json()
            return render_template("scans_list.html", scans=data.get("scans", []))
        except requests.RequestException as e:
            flash(f"Failed to fetch scans: {e}", "error")
            return render_template("scans_list.html", scans=[])

    @app.route("/api-health", methods=["GET"])
    def api_health():
        """Check API health status."""
        try:
            response = requests.get(
                f"{app.config['API_URL']}/api/health",
                timeout=5,
            )
            return jsonify({"status": "ok" if response.status_code == 200 else "error"}), 200
        except requests.RequestException:
            return jsonify({"status": "error"}), 500

    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 errors."""
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 errors."""
        return render_template("500.html"), 500

    return app


if __name__ == "__main__":
    web_app = create_web_app()
    web_app.run(debug=True, host="0.0.0.0", port=8000)
