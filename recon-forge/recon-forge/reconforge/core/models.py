"""Core data models used across ReconForge."""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Optional


class Severity(str, Enum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

    @property
    def rank(self) -> int:
        order = {"info": 0, "low": 1, "medium": 2, "high": 3, "critical": 4}
        return order[self.value]


@dataclass
class Host:
    hostname: str
    ip: Optional[str] = None
    alive: bool = False
    scheme: Optional[str] = None
    status_code: Optional[int] = None
    title: Optional[str] = None
    server: Optional[str] = None
    technologies: list[str] = field(default_factory=list)
    open_ports: list[int] = field(default_factory=list)
    headers: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Finding:
    title: str
    host: str
    severity: Severity
    description: str
    remediation: str
    evidence: str = ""

    def to_dict(self) -> dict:
        d = asdict(self)
        d["severity"] = self.severity.value
        return d


@dataclass
class ScanResult:
    target: str
    started_at: str
    finished_at: Optional[str] = None
    hosts: list[Host] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "target": self.target,
            "started_at": self.started_at,
            "finished_at": self.finished_at,
            "hosts": [h.to_dict() for h in self.hosts],
            "findings": [f.to_dict() for f in self.findings],
        }

    @property
    def alive_hosts(self) -> list[Host]:
        return [h for h in self.hosts if h.alive]
