import json

from reconforge.core.models import Host, ScanResult
from reconforge.reporting import analysis
from reconforge.reporting.writers import write_reports


def _sample_result():
    h = Host(hostname="www.example.com", ip="1.2.3.4", alive=True, scheme="https",
             status_code=200, server="nginx/1.25", headers={"Server": "nginx/1.25"},
             technologies=["nginx"], open_ports=[443, 3306])
    res = ScanResult(target="example.com", started_at="t0", finished_at="t1", hosts=[h])
    res.findings = analysis.analyze([h])
    return res


def test_writes_all_three_formats(tmp_path):
    paths = write_reports(_sample_result(), tmp_path, ["json", "markdown", "html"])
    names = {p.name for p in paths}
    assert names == {"report.json", "report.md", "report.html"}
    for p in paths:
        assert p.exists() and p.stat().st_size > 0


def test_json_is_valid_and_has_findings(tmp_path):
    write_reports(_sample_result(), tmp_path, ["json"])
    data = json.loads((tmp_path / "report.json").read_text())
    assert data["target"] == "example.com"
    assert len(data["findings"]) >= 1


def test_markdown_contains_host_and_authorized_note(tmp_path):
    write_reports(_sample_result(), tmp_path, ["markdown"])
    text = (tmp_path / "report.md").read_text()
    assert "www.example.com" in text
    assert "Authorized testing only" in text


def test_unknown_format_ignored(tmp_path):
    paths = write_reports(_sample_result(), tmp_path, ["pdf"])
    assert paths == []
