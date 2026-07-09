import socket

from reconforge.modules.ports import scan_ports, COMMON_PORTS


def test_detects_a_real_listening_port():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.bind(("127.0.0.1", 0))
    srv.listen(1)
    port = srv.getsockname()[1]
    try:
        found = scan_ports("127.0.0.1", ports=[port], timeout=1.0)
        assert found == [port]
    finally:
        srv.close()


def test_closed_port_not_reported():
    # Port 1 is virtually never open for a normal user process.
    assert scan_ports("127.0.0.1", ports=[1], timeout=0.5) == []


def test_results_are_sorted():
    srv1 = socket.socket(); srv1.bind(("127.0.0.1", 0)); srv1.listen(1)
    srv2 = socket.socket(); srv2.bind(("127.0.0.1", 0)); srv2.listen(1)
    p1, p2 = srv1.getsockname()[1], srv2.getsockname()[1]
    try:
        found = scan_ports("127.0.0.1", ports=sorted([p1, p2], reverse=True), timeout=1.0)
        assert found == sorted(found)
    finally:
        srv1.close(); srv2.close()


def test_common_ports_list_nonempty():
    assert 443 in COMMON_PORTS and 80 in COMMON_PORTS
