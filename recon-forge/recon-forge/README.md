# 🔨 ReconForge

> Authorized reconnaissance & reporting toolkit for security assessments.

ReconForge takes a single in-scope domain and runs a clean, repeatable pipeline —
**subdomain enumeration → live-host probing → technology fingerprinting →
(optional) port checks → passive analysis** — then produces a professional
report in Markdown, HTML and JSON.

It is built around one rule: **it only touches assets you are explicitly
authorized to test.** Every run is gated by a scope file and an `--authorized`
confirmation flag.

---

## ✨ Why this project

Most recon tools stop at "here's a wall of hosts." ReconForge is opinionated
about the part that actually matters to a client: turning observations into
**findings with remediation**. It demonstrates:

- a modular scanning pipeline (each stage is an independent, testable module)
- responsible-testing controls (scope enforcement, opt-in confirmation)
- clean reporting with severity classification **and** fix guidance
- graceful degradation (uses `subfinder` if present, falls back to `crt.sh`;
  probing/port checks are pure standard-library so it runs on a bare machine)

## ⚠️ Legal & ethical use

Reconnaissance against systems you do not own or lack **written permission** to
test may be illegal. ReconForge refuses to scan anything outside the scope file
and will not run without `--authorized`. You are responsible for your usage.

## 📦 Installation

```bash
git clone https://github.com/<you>/recon-forge.git
cd recon-forge
pip install -r requirements.txt
```

Optional (recommended) external tool for richer subdomain data:
[`subfinder`](https://github.com/projectdiscovery/subfinder).

## 🚀 Usage

Create a scope file listing only the assets you're authorized to test:

```
# scope.txt
example.com
203.0.113.0/24
```

Run it:

```bash
python -m reconforge.cli example.com --scope scope.txt --authorized
```

With optional port check and custom output:

```bash
python -m reconforge.cli example.com -s scope.txt --authorized --ports -o reports/
```

### Options

| Flag | Description |
|------|-------------|
| `-s, --scope` | Path to authorized scope file (required) |
| `--authorized` | Confirms written permission to test (required) |
| `--ports` | Also run a common-port TCP connect check |
| `-f, --formats` | Report formats: `markdown,html,json` |
| `-o, --output` | Output directory (default `./output`) |

## 🧱 Project structure

```
recon-forge/
├── reconforge/
│   ├── cli.py               # command-line entrypoint
│   ├── core/
│   │   ├── models.py        # Host / Finding / ScanResult data models
│   │   ├── scope.py         # authorization guard
│   │   └── runner.py        # pipeline orchestration
│   ├── modules/
│   │   ├── subdomains.py    # enumeration (subfinder / crt.sh)
│   │   ├── liveness.py      # HTTP probing
│   │   ├── ports.py         # TCP connect check
│   │   └── fingerprint.py   # passive tech detection
│   └── reporting/
│       ├── analysis.py      # findings + remediation
│       └── writers.py       # JSON / Markdown / HTML output
├── config/scope.example.txt
├── examples/sample_report.md
└── requirements.txt
```

## 🧪 Tests & CI

The project ships with a unit test per module (31 tests) and a GitHub Actions
workflow that lints with `ruff` and runs the suite across Python 3.9–3.12.

```bash
pip install -r requirements-dev.txt
pytest -q          # run the test suite
ruff check .       # lint
```

Add a status badge to the top of this README once pushed:

```markdown
![CI](https://github.com/<you>/recon-forge/actions/workflows/ci.yml/badge.svg)
```

## 🗺️ Roadmap

- [ ] Plugin interface for custom checks
- [ ] Historical diffing between runs (new host / new port alerts)
- [ ] Optional integration with nmap for deeper service detection

## 📄 License

MIT — see [LICENSE](LICENSE).
