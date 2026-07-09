import pytest

from reconforge.core.scope import Scope, ScopeError


def test_exact_and_subdomain_allowed():
    scope = Scope(["example.com"])
    assert scope.is_domain_allowed("example.com")
    assert scope.is_domain_allowed("www.example.com")
    assert scope.is_domain_allowed("a.b.example.com")


def test_unrelated_domain_denied():
    scope = Scope(["example.com"])
    assert not scope.is_domain_allowed("notexample.com")
    assert not scope.is_domain_allowed("example.com.evil.com")


def test_wildcard_prefix_normalized():
    scope = Scope(["*.example.com"])
    assert scope.is_domain_allowed("api.example.com")


def test_cidr_membership():
    scope = Scope([], ["203.0.113.0/24"])
    assert scope.is_ip_allowed("203.0.113.42")
    assert not scope.is_ip_allowed("203.0.114.1")
    assert not scope.is_ip_allowed("not-an-ip")


def test_assert_domain_raises_out_of_scope():
    scope = Scope(["example.com"])
    with pytest.raises(ScopeError):
        scope.assert_domain("evil.com")


def test_from_file_parses_domains_and_cidrs(tmp_path):
    f = tmp_path / "scope.txt"
    f.write_text("# comment\nexample.com\n\n203.0.113.0/24\n")
    scope = Scope.from_file(f)
    assert "example.com" in scope.allowed_domains
    assert len(scope.allowed_cidrs) == 1


def test_from_file_empty_raises(tmp_path):
    f = tmp_path / "empty.txt"
    f.write_text("# only comments\n")
    with pytest.raises(ScopeError):
        Scope.from_file(f)
