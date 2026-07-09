"""Report writers for JSON, Markdown and HTML output."""
from __future__ import annotations

import html
import json
from pathlib import Path

from reconforge.core.models import ScanResult, Severity

_SEV_ORDER = [Severity.CRITICAL, Severity.HIGH, Severity.MEDIUM, Severity.LOW, Severity.INFO]
_SEV_COLOR = {
    "critical": "#b00020", "high": "#d84315", "medium": "#f9a825",
    "low": "#2e7d32", "info": "#546e7a",
}


def write_json(result: ScanResult, path: Path) -> None:
    path.write_text(json.dumps(result.to_dict(), indent=2), encoding="utf-8")


def _severity_counts(result: ScanResult) -> dict[str, int]:
    counts = {s.value: 0 for s in _SEV_ORDER}
    for f in result.findings:
        counts[f.severity.value] += 1
    return counts


def write_markdown(result: ScanResult, path: Path) -> None:
    counts = _severity_counts(result)
    lines = [
        f"# ReconForge Report — {result.target}",
        "",
        f"- **Started:** {result.started_at}",
        f"- **Finished:** {result.finished_at or 'n/a'}",
        f"- **Live hosts:** {len(result.alive_hosts)} / {len(result.hosts)}",
        f"- **Findings:** " + ", ".join(f"{k}: {v}" for k, v in counts.items() if v),
        "",
        "> Authorized testing only. This report covers assets explicitly in scope.",
        "",
        "## Findings",
        "",
    ]
    if result.findings:
        for f in result.findings:
            lines += [
                f"### [{f.severity.value.upper()}] {f.title}",
                f"- **Host:** {f.host}",
                f"- **Description:** {f.description}",
                f"- **Evidence:** {f.evidence}",
                f"- **Remediation:** {f.remediation}",
                "",
            ]
    else:
        lines += ["_No passive findings generated._", ""]

    lines += ["## Live Hosts", "", "| Host | IP | Status | Server | Technologies | Open Ports |",
              "|------|----|--------|--------|--------------|------------|"]
    for host in result.alive_hosts:
        lines.append(
            f"| {host.hostname} | {host.ip or ''} | {host.status_code or ''} | "
            f"{host.server or ''} | {', '.join(host.technologies)} | "
            f"{', '.join(map(str, host.open_ports))} |"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_html(result: ScanResult, path: Path) -> None:
    counts = _severity_counts(result)
    badges = "".join(
        f'<span class="badge" style="background:{_SEV_COLOR[k]}">{k}: {v}</span>'
        for k, v in counts.items() if v
    )
    finding_rows = ""
    for f in result.findings:
        finding_rows += f"""
        <div class="finding" style="border-left-color:{_SEV_COLOR[f.severity.value]}">
          <h3><span class="sev" style="color:{_SEV_COLOR[f.severity.value]}">
          {html.escape(f.severity.value.upper())}</span> {html.escape(f.title)}</h3>
          <p><b>Host:</b> {html.escape(f.host)}</p>
          <p>{html.escape(f.description)}</p>
          <p class="ev"><b>Evidence:</b> {html.escape(f.evidence)}</p>
          <p class="rem"><b>Remediation:</b> {html.escape(f.remediation)}</p>
        </div>"""

    host_rows = ""
    for host in result.alive_hosts:
        host_rows += (
            f"<tr><td>{html.escape(host.hostname)}</td><td>{host.ip or ''}</td>"
            f"<td>{host.status_code or ''}</td><td>{html.escape(host.server or '')}</td>"
            f"<td>{html.escape(', '.join(host.technologies))}</td>"
            f"<td>{', '.join(map(str, host.open_ports))}</td></tr>"
        )

    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ReconForge — {html.escape(result.target)}</title>
<style>
:root {{ font-family: -apple-system, Segoe UI, Roboto, sans-serif; }}
body {{ margin:0; background:#0f1115; color:#e6e6e6; }}
header {{ padding:28px 32px; background:#171a21; border-bottom:1px solid #262a33; }}
h1 {{ margin:0 0 6px; font-size:22px; }}
.meta {{ color:#9aa4b2; font-size:14px; }}
.badge {{ display:inline-block; padding:3px 10px; border-radius:12px; color:#fff;
  font-size:12px; margin-right:6px; }}
main {{ padding:24px 32px; max-width:960px; }}
.finding {{ background:#171a21; border-left:4px solid #444; border-radius:6px;
  padding:12px 16px; margin:12px 0; }}
.finding h3 {{ margin:4px 0 8px; font-size:16px; }}
.sev {{ font-weight:700; }}
.ev {{ color:#9aa4b2; font-size:13px; }}
.rem {{ color:#8fd19e; font-size:14px; }}
table {{ width:100%; border-collapse:collapse; margin-top:10px; font-size:13px; }}
th, td {{ text-align:left; padding:8px 10px; border-bottom:1px solid #262a33; }}
th {{ color:#9aa4b2; }}
.note {{ color:#f9a825; font-size:13px; margin-top:8px; }}
</style></head><body>
<header>
  <h1>ReconForge Report — {html.escape(result.target)}</h1>
  <div class="meta">Started {result.started_at} &middot; Finished {result.finished_at or 'n/a'}
   &middot; {len(result.alive_hosts)}/{len(result.hosts)} live hosts</div>
  <div style="margin-top:10px">{badges or '<span class="meta">No findings</span>'}</div>
  <div class="note">Authorized testing only — assets in scope.</div>
</header>
<main>
  <h2>Findings</h2>
  {finding_rows or '<p class="meta">No passive findings generated.</p>'}
  <h2>Live Hosts</h2>
  <table><thead><tr><th>Host</th><th>IP</th><th>Status</th><th>Server</th>
  <th>Technologies</th><th>Open Ports</th></tr></thead>
  <tbody>{host_rows}</tbody></table>
</main></body></html>"""
    path.write_text(doc, encoding="utf-8")


WRITERS = {"json": write_json, "markdown": write_markdown, "html": write_html}
EXTENSIONS = {"json": "json", "markdown": "md", "html": "html"}


def write_reports(result: ScanResult, out_dir: Path, formats: list[str]) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for fmt in formats:
        if fmt not in WRITERS:
            continue
        path = out_dir / f"report.{EXTENSIONS[fmt]}"
        WRITERS[fmt](result, path)
        written.append(path)
    return written
