from reconforge.core.models import Host, Finding, ScanResult, Severity


def test_severity_rank_order():
    assert Severity.CRITICAL.rank > Severity.HIGH.rank > Severity.INFO.rank


def test_host_to_dict_roundtrip():
    h = Host(hostname="a.example.com", ip="1.2.3.4", alive=True, technologies=["nginx"])
    d = h.to_dict()
    assert d["hostname"] == "a.example.com"
    assert d["technologies"] == ["nginx"]


def test_finding_to_dict_serializes_severity_as_string():
    f = Finding(title="t", host="h", severity=Severity.HIGH,
                description="d", remediation="r")
    assert f.to_dict()["severity"] == "high"


def test_scanresult_alive_hosts_filter():
    up = Host(hostname="up", alive=True)
    down = Host(hostname="down", alive=False)
    res = ScanResult(target="example.com", started_at="now", hosts=[up, down])
    assert res.alive_hosts == [up]


def test_scanresult_to_dict_structure():
    res = ScanResult(target="example.com", started_at="now")
    d = res.to_dict()
    assert set(d) == {"target", "started_at", "finished_at", "hosts", "findings"}
