from reconforge.core.models import Host, Severity
from reconforge.reporting.analysis import analyze_host, analyze


def _base_https_host(**overrides):
    headers = overrides.pop("headers", {})
    return Host(hostname="app.example.com", ip="1.2.3.4", alive=True,
                scheme="https", status_code=200, headers=headers, **overrides)


def test_dead_host_produces_no_findings():
    h = Host(hostname="x", alive=False)
    assert analyze_host(h) == []


def test_missing_hsts_flagged_on_https():
    h = _base_https_host(headers={"Content-Type": "text/html"})
    titles = [f.title for f in analyze_host(h)]
    assert "Missing HSTS header" in titles


def test_hsts_present_not_flagged():
    h = _base_https_host(headers={"Strict-Transport-Security": "max-age=31536000",
                                   "Content-Security-Policy": "default-src 'self'"})
    titles = [f.title for f in analyze_host(h)]
    assert "Missing HSTS header" not in titles


def test_server_version_disclosure():
    h = _base_https_host(headers={"Server": "Apache/2.4.41"})
    titles = [f.title for f in analyze_host(h)]
    assert "Server version disclosure" in titles


def test_risky_open_port_flagged_medium():
    h = _base_https_host(headers={}, open_ports=[3306])
    findings = [f for f in analyze_host(h) if "MySQL" in f.title]
    assert findings and findings[0].severity == Severity.MEDIUM


def test_analyze_sorts_by_severity_desc():
    h = _base_https_host(headers={"Server": "nginx/1.0"}, open_ports=[6379])
    findings = analyze([h])
    ranks = [f.severity.rank for f in findings]
    assert ranks == sorted(ranks, reverse=True)
