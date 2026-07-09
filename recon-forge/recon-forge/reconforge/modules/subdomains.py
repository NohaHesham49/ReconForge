"""Subdomain enumeration.

Prefers `subfinder` (ProjectDiscovery) if it is installed on PATH, because it
aggregates many passive sources. Falls back to a small built-in passive lookup
via crt.sh so the tool still produces useful output on a bare machine.
"""
from __future__ import annotations

import json
import shutil
import subprocess
from urllib.request import urlopen, Request


def _from_subfinder(domain: str, timeout: int = 120) -> set[str]:
    try:
        proc = subprocess.run(
            ["subfinder", "-silent", "-d", domain],
            capture_output=True, text=True, timeout=timeout,
        )
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return set()
    return {line.strip().lower() for line in proc.stdout.splitlines() if line.strip()}


def _from_crtsh(domain: str, timeout: int = 30) -> set[str]:
    url = f"https://crt.sh/?q=%25.{domain}&output=json"
    req = Request(url, headers={"User-Agent": "ReconForge"})
    found: set[str] = set()
    try:
        with urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="ignore"))
        for entry in data:
            for name in str(entry.get("name_value", "")).splitlines():
                name = name.strip().lower().lstrip("*.")
                if name.endswith(domain):
                    found.add(name)
    except Exception:
        pass
    return found


def enumerate_subdomains(domain: str) -> list[str]:
    """Return a sorted list of unique subdomains for `domain`."""
    results: set[str] = {domain}
    if shutil.which("subfinder"):
        results |= _from_subfinder(domain)
    results |= _from_crtsh(domain)
    return sorted(results)
