"""Passive analysis: turn observations into findings + remediation.

Every check here is passive — it only reasons about data already collected
(headers, banners, ports). No payloads, no exploitation. Each finding ships
with a concrete remediation, which is what makes a report useful to a client.
"""
from __future__ import annotations

from reconforge.core.models import Host, Finding, Severity


def _missing_header(host: Host, header: str) -> bool:
    return header.lower() not in {k.lower() for k in host.headers}


def analyze_host(host: Host) -> list[Finding]:
    findings: list[Finding] = []
    if not host.alive:
        return findings

    h = {k.lower(): str(v) for k, v in host.headers.items()}

    if host.scheme == "https":
        if _missing_header(host, "strict-transport-security"):
            findings.append(Finding(
                title="Missing HSTS header",
                host=host.hostname,
                severity=Severity.LOW,
                description="The response over HTTPS does not set Strict-Transport-Security, "
                            "so browsers may still attempt insecure connections.",
                remediation="Add 'Strict-Transport-Security: max-age=31536000; includeSubDomains' "
                            "on all HTTPS responses.",
                evidence="HSTS header absent",
            ))

    if _missing_header(host, "content-security-policy"):
        findings.append(Finding(
            title="Missing Content-Security-Policy",
            host=host.hostname,
            severity=Severity.LOW,
            description="No CSP header was returned, reducing defence-in-depth against XSS "
                        "and content-injection attacks.",
            remediation="Define a restrictive Content-Security-Policy scoped to trusted origins.",
            evidence="CSP header absent",
        ))

    if _missing_header(host, "x-frame-options") and "content-security-policy" not in h:
        findings.append(Finding(
            title="Missing clickjacking protection",
            host=host.hostname,
            severity=Severity.INFO,
            description="Neither X-Frame-Options nor a CSP frame-ancestors directive is present.",
            remediation="Set 'X-Frame-Options: DENY' or a CSP 'frame-ancestors' directive.",
            evidence="X-Frame-Options header absent",
        ))

    server = h.get("server", "")
    if server and any(ch.isdigit() for ch in server):
        findings.append(Finding(
            title="Server version disclosure",
            host=host.hostname,
            severity=Severity.INFO,
            description=f"The Server header discloses software version details: '{server}'. "
                        "This aids attackers in matching known CVEs.",
            remediation="Suppress or genericise the Server banner in the web server config.",
            evidence=f"Server: {server}",
        ))

    risky_ports = {21: "FTP", 23: "Telnet", 3306: "MySQL", 3389: "RDP",
                   5432: "PostgreSQL", 6379: "Redis", 9200: "Elasticsearch"}
    for port in host.open_ports:
        if port in risky_ports:
            findings.append(Finding(
                title=f"Sensitive service exposed: {risky_ports[port]} (:{port})",
                host=host.hostname,
                severity=Severity.MEDIUM,
                description=f"Port {port} ({risky_ports[port]}) is reachable. Management and "
                            "datastore services should not be exposed to untrusted networks.",
                remediation="Restrict access with a firewall/allowlist or move behind a VPN; "
                            "verify authentication is enforced.",
                evidence=f"Open port {port}",
            ))

    return findings


def analyze(hosts: list[Host]) -> list[Finding]:
    findings: list[Finding] = []
    for host in hosts:
        findings.extend(analyze_host(host))
    findings.sort(key=lambda f: f.severity.rank, reverse=True)
    return findings
