"""Passive technology fingerprinting from response headers.

Signature-based detection using only data already captured during the liveness
probe (headers + Server banner). Purely passive: no extra requests are sent.
"""
from __future__ import annotations

from reconforge.core.models import Host

# header -> (substring, technology label)
_HEADER_SIGNATURES = [
    ("server", "nginx", "nginx"),
    ("server", "apache", "Apache"),
    ("server", "microsoft-iis", "IIS"),
    ("server", "cloudflare", "Cloudflare"),
    ("server", "gws", "Google Web Server"),
    ("x-powered-by", "php", "PHP"),
    ("x-powered-by", "asp.net", "ASP.NET"),
    ("x-powered-by", "express", "Express.js"),
    ("x-aspnet-version", "", "ASP.NET"),
    ("x-drupal-cache", "", "Drupal"),
    ("x-generator", "wordpress", "WordPress"),
    ("x-shopify-stage", "", "Shopify"),
    ("via", "varnish", "Varnish"),
    ("set-cookie", "wordpress_", "WordPress"),
    ("set-cookie", "laravel_session", "Laravel"),
    ("set-cookie", "csrftoken", "Django"),
]


def fingerprint(host: Host) -> list[str]:
    tech: set[str] = set()
    headers = {k.lower(): str(v).lower() for k, v in host.headers.items()}
    for header, needle, label in _HEADER_SIGNATURES:
        value = headers.get(header)
        if value is None:
            continue
        if needle == "" or needle in value:
            tech.add(label)
    host.technologies = sorted(tech)
    return host.technologies
