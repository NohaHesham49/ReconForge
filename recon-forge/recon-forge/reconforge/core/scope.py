"""Authorization guard.

ReconForge refuses to touch any asset that is not explicitly listed in an
authorized scope file. This is the single most important part of running any
recon tooling responsibly: only test what you have written permission to test.
"""
from __future__ import annotations

import ipaddress
from pathlib import Path


class ScopeError(Exception):
    """Raised when a target falls outside the authorized scope."""


class Scope:
    def __init__(self, allowed_domains: list[str], allowed_cidrs: list[str] | None = None):
        self.allowed_domains = [d.lower().strip().lstrip("*.") for d in allowed_domains if d.strip()]
        self.allowed_cidrs = []
        for c in (allowed_cidrs or []):
            try:
                self.allowed_cidrs.append(ipaddress.ip_network(c, strict=False))
            except ValueError:
                pass

    @classmethod
    def from_file(cls, path: str | Path) -> "Scope":
        domains: list[str] = []
        cidrs: list[str] = []
        text = Path(path).read_text(encoding="utf-8")
        for raw in text.splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if "/" in line:
                try:
                    ipaddress.ip_network(line, strict=False)
                    cidrs.append(line)
                    continue
                except ValueError:
                    pass
            domains.append(line)
        if not domains and not cidrs:
            raise ScopeError(f"Scope file '{path}' is empty. Add at least one authorized asset.")
        return cls(domains, cidrs)

    @classmethod
    def from_text(cls, text: str) -> "Scope":
        """Parse scope from text (used by API)."""
        domains: list[str] = []
        cidrs: list[str] = []
        for raw in text.splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if "/" in line:
                try:
                    ipaddress.ip_network(line, strict=False)
                    cidrs.append(line)
                    continue
                except ValueError:
                    pass
            domains.append(line)
        if not domains and not cidrs:
            raise ScopeError("Scope text is empty. Add at least one authorized asset.")
        return cls(domains, cidrs)

    def is_domain_allowed(self, host: str) -> bool:
        host = host.lower().strip().strip(".")
        return any(host == d or host.endswith("." + d) for d in self.allowed_domains)

    def is_ip_allowed(self, ip: str) -> bool:
        try:
            addr = ipaddress.ip_address(ip)
        except ValueError:
            return False
        return any(addr in net for net in self.allowed_cidrs)

    def assert_domain(self, host: str) -> None:
        if not self.is_domain_allowed(host):
            raise ScopeError(
                f"'{host}' is not in the authorized scope. Refusing to scan.\n"
                f"Add it to your scope file only if you have written permission to test it."
            )

    def summary(self) -> str:
        return (
            f"{len(self.allowed_domains)} domain(s), "
            f"{len(self.allowed_cidrs)} network range(s) authorized"
        )
