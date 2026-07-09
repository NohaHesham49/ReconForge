"""HTTP liveness probing.

Checks which hosts respond over HTTP(S), capturing status code, page title,
Server header and raw headers. Uses only the standard library so it runs
anywhere; concurrency keeps it fast on large host lists.
"""
from __future__ import annotations

import re
import socket
import ssl
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.request import urlopen, Request
from urllib.error import HTTPError, URLError

from reconforge.core.models import Host

_TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)


def _resolve(hostname: str) -> str | None:
    try:
        return socket.gethostbyname(hostname)
    except OSError:
        return None


def _probe_scheme(hostname: str, scheme: str, timeout: int) -> Host | None:
    url = f"{scheme}://{hostname}"
    req = Request(url, headers={"User-Agent": "ReconForge/1.0 (+authorized-testing)"})
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    try:
        with urlopen(req, timeout=timeout, context=ctx) as resp:
            body = resp.read(65536).decode("utf-8", errors="ignore")
            headers = {k.lower(): v for k, v in resp.headers.items()}
            status = resp.status
    except HTTPError as e:  # still alive, just an error status
        body = ""
        headers = {k.lower(): v for k, v in (e.headers.items() if e.headers else [])}
        status = e.code
    except (URLError, socket.timeout, ssl.SSLError, ConnectionError, OSError):
        return None

    title_match = _TITLE_RE.search(body)
    return Host(
        hostname=hostname,
        ip=_resolve(hostname),
        alive=True,
        scheme=scheme,
        status_code=status,
        title=title_match.group(1).strip()[:120] if title_match else None,
        server=headers.get("server"),
        headers=headers,
    )


def _probe_host(hostname: str, timeout: int) -> Host:
    for scheme in ("https", "http"):
        host = _probe_scheme(hostname, scheme, timeout)
        if host is not None:
            return host
    return Host(hostname=hostname, ip=_resolve(hostname), alive=False)


def probe_hosts(hostnames: list[str], timeout: int = 8, workers: int = 30) -> list[Host]:
    hosts: list[Host] = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(_probe_host, h, timeout): h for h in hostnames}
        for fut in as_completed(futures):
            hosts.append(fut.result())
    hosts.sort(key=lambda h: (not h.alive, h.hostname))
    return hosts
