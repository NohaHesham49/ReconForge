# ReconForge Report — example.com

- **Started:** 2026-07-06 10:00:00 UTC
- **Finished:** 2026-07-06 10:01:00 UTC
- **Live hosts:** 1 / 1
- **Findings:** medium: 1, low: 2, info: 2

> Authorized testing only. This report covers assets explicitly in scope.

## Findings

### [MEDIUM] Sensitive service exposed: MySQL (:3306)
- **Host:** www.example.com
- **Description:** Port 3306 (MySQL) is reachable. Management and datastore services should not be exposed to untrusted networks.
- **Evidence:** Open port 3306
- **Remediation:** Restrict access with a firewall/allowlist or move behind a VPN; verify authentication is enforced.

### [LOW] Missing HSTS header
- **Host:** www.example.com
- **Description:** The response over HTTPS does not set Strict-Transport-Security, so browsers may still attempt insecure connections.
- **Evidence:** HSTS header absent
- **Remediation:** Add 'Strict-Transport-Security: max-age=31536000; includeSubDomains' on all HTTPS responses.

### [LOW] Missing Content-Security-Policy
- **Host:** www.example.com
- **Description:** No CSP header was returned, reducing defence-in-depth against XSS and content-injection attacks.
- **Evidence:** CSP header absent
- **Remediation:** Define a restrictive Content-Security-Policy scoped to trusted origins.

### [INFO] Missing clickjacking protection
- **Host:** www.example.com
- **Description:** Neither X-Frame-Options nor a CSP frame-ancestors directive is present.
- **Evidence:** X-Frame-Options header absent
- **Remediation:** Set 'X-Frame-Options: DENY' or a CSP 'frame-ancestors' directive.

### [INFO] Server version disclosure
- **Host:** www.example.com
- **Description:** The Server header discloses software version details: 'ECS (nyb/1D2E)'. This aids attackers in matching known CVEs.
- **Evidence:** Server: ECS (nyb/1D2E)
- **Remediation:** Suppress or genericise the Server banner in the web server config.

## Live Hosts

| Host | IP | Status | Server | Technologies | Open Ports |
|------|----|--------|--------|--------------|------------|
| www.example.com | 93.184.216.34 | 200 | ECS (nyb/1D2E) |  | 80, 443, 3306 |
