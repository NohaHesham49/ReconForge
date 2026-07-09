"""Pipeline orchestrator: scope -> subdomains -> liveness -> ports -> fingerprint -> analysis."""
from __future__ import annotations

from datetime import datetime, timezone

from reconforge.core.models import ScanResult
from reconforge.core.scope import Scope
from reconforge.modules import subdomains, liveness, ports, fingerprint
from reconforge.reporting import analysis


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def run_pipeline(target: str, scope: Scope, *, do_ports: bool = False,
                 log=print) -> ScanResult:
    scope.assert_domain(target)
    result = ScanResult(target=target, started_at=_now())

    log(f"[*] Enumerating subdomains for {target} ...")
    subs = subdomains.enumerate_subdomains(target)
    in_scope = [s for s in subs if scope.is_domain_allowed(s)]
    log(f"    found {len(subs)} subdomain(s), {len(in_scope)} in scope")

    log("[*] Probing for live hosts ...")
    hosts = liveness.probe_hosts(in_scope)
    alive = [h for h in hosts if h.alive]
    log(f"    {len(alive)} live host(s)")

    for host in alive:
        fingerprint.fingerprint(host)

    if do_ports:
        log("[*] Checking common ports on live hosts ...")
        for host in alive:
            if host.ip and (scope.is_domain_allowed(host.hostname) or scope.is_ip_allowed(host.ip)):
                host.open_ports = ports.scan_ports(host.ip)

    log("[*] Running passive analysis ...")
    result.hosts = hosts
    result.findings = analysis.analyze(hosts)
    result.finished_at = _now()
    log(f"    {len(result.findings)} finding(s) generated")
    return result
