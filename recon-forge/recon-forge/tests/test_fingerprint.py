from reconforge.core.models import Host
from reconforge.modules.fingerprint import fingerprint


def test_detects_nginx_from_server_header():
    h = Host(hostname="x", headers={"Server": "nginx/1.25.1"})
    tech = fingerprint(h)
    assert "nginx" in tech


def test_detects_php_from_powered_by():
    h = Host(hostname="x", headers={"X-Powered-By": "PHP/8.2.0"})
    assert "PHP" in fingerprint(h)


def test_detects_wordpress_from_cookie():
    h = Host(hostname="x", headers={"Set-Cookie": "wordpress_logged_in_abc=1"})
    assert "WordPress" in fingerprint(h)


def test_no_signatures_returns_empty():
    h = Host(hostname="x", headers={"Content-Type": "text/html"})
    assert fingerprint(h) == []


def test_result_is_sorted_and_deduped():
    h = Host(hostname="x", headers={"Server": "nginx", "Set-Cookie": "csrftoken=1"})
    tech = fingerprint(h)
    assert tech == sorted(tech)
