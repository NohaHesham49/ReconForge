"""Lightweight TCP connect port check.

This is a *connect* scan of a small, common port set — not a stealth/SYN scan.
It only runs against hosts that have already passed the scope guard, and only
when the user explicitly opts in. For anything heavier, pipe hosts into a
dedicated scanner (nmap/naabu) instead.
"""
from __future__ import annotations

import socket
from concurrent.futures import ThreadPoolExecutor, as_completed

COMMON_PORTS = [21, 22, 25, 53, 80, 110, 143, 443, 445, 3306, 3389, 5432, 6379, 8080, 8443, 9200]


def _check_port(ip: str, port: int, timeout: float) -> int | None:
    try:
        with socket.create_connection((ip, port), timeout=timeout):
            return port
    except OSError:
        return None


def scan_ports(ip: str, ports: list[int] | None = None, timeout: float = 1.0,
               workers: int = 20) -> list[int]:
    ports = ports or COMMON_PORTS
    open_ports: list[int] = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(_check_port, ip, p, timeout): p for p in ports}
        for fut in as_completed(futures):
            result = fut.result()
            if result is not None:
                open_ports.append(result)
    return sorted(open_ports)
