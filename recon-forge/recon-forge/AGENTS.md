# AI Agent Instructions for ReconForge

ReconForge is an **authorized reconnaissance & reporting toolkit** for security assessments. The codebase emphasizes modular design, responsible testing practices, and clean reporting.

## Quick Start

### Setup & Testing
```bash
# Install (no production dependencies required)
pip install -r requirements-dev.txt

# Run all tests
pytest tests/ -v

# Run specific module tests
pytest tests/test_scope.py -v

# Lint code
ruff check reconforge/
```

### Build & Run

#### CLI Mode (Command-line)
```bash
# Install the package
pip install -e .

# Run the scanner
python -m reconforge.cli example.com --scope scope.txt --authorized

# With ports and custom output format
python -m reconforge.cli example.com -s scope.txt --authorized --ports -o reports/
```

#### API + Web UI Mode
```bash
# Run both API and Web UI together
python -m reconforge.cli_server

# Or API only (default port 5000)
python -m reconforge.api

# Or Web UI only (requires separate API running)
python -m reconforge.cli_server --web-only
```

Open `http://localhost:8000` in your browser to use the Web UI.
python -m reconforge.cli example.com -s scope.txt --authorized --ports -f markdown,json -o reports/
```

## Project Structure

| Location | Purpose |
|----------|---------|
| [reconforge/cli.py](reconforge/cli.py) | Command-line entrypoint; argument parsing and flow control |
| [reconforge/api.py](reconforge/api.py) | **REST API** using Flask; scan orchestration via HTTP |
| [reconforge/cli_server.py](reconforge/cli_server.py) | Server launcher for API + Web UI |
| [reconforge/web/](reconforge/web/) | **Web UI**: Flask app with templates for form-based scanning |
| [reconforge/core/](reconforge/core/) | **Core pipeline logic**: `scope.py` (authorization guard), `models.py` (data classes), `runner.py` (orchestration) |
| [reconforge/modules/](reconforge/modules/) | **Reusable scanning modules**: subdomains, liveness probing, ports, fingerprinting |
| [reconforge/reporting/](reconforge/reporting/) | **Report generation**: findings analysis and multi-format writers (Markdown, HTML, JSON) |
| [tests/](tests/) | Unit tests organized by module (1:1 with reconforge/) |
| [API_WEB_GUIDE.md](API_WEB_GUIDE.md) | Complete REST API and Web UI documentation |

## Key Architecture Patterns

### 1. **Authorization-First Design**
- **Every CLI run requires `--authorized` flag** — this confirms written permission.
- Scope gating is enforced via [reconforge/core/scope.py](reconforge/core/scope.py); supports domains, subdomains, and CIDR ranges.
- This is not just a flag; it's a core architectural principle. Never bypass or weaken scope checks.

### 2. **Modular Pipeline**
The scanner runs a clean, repeatable pipeline:
```
target domain → [subdomains] → [liveness] → [fingerprint] → [ports?] → [analysis] → [report]
```
Each stage is a standalone module in [reconforge/modules/](reconforge/modules/), testable independently.

### 3. **Data Models**
Core models in [reconforge/core/models.py](reconforge/core/models.py):
- `Host`: Represents a discovered host with metadata (IP, status code, technologies, open ports).
- `Finding`: Security finding with severity (INFO/LOW/MEDIUM/HIGH/CRITICAL) and remediation guidance.
- `Severity` enum: Used for ranking and report prioritization.

### 4. **Graceful Degradation**
- Uses `subfinder` if available for richer subdomain data; falls back to `crt.sh` if not.
- All modules work with pure stdlib — no required external packages.

## Code Conventions

### Type Hints & Python Version
- **Python 3.9+** minimum (specified in [pyproject.toml](pyproject.toml)).
- **All functions should have type hints** (see existing modules for patterns).
- Use `from __future__ import annotations` for forward references.

### Dataclasses & Immutability
- Data models use `@dataclass` from stdlib; prefer immutable designs where possible.
- Use `field(default_factory=list)` for mutable defaults (e.g., technologies, open_ports).

### Testing Structure
- Tests mirror module structure: `tests/test_*.py` maps to `reconforge/*/module.py`.
- Use pytest fixtures for reusable test data.
- Example: [tests/test_scope.py](tests/test_scope.py) tests scope authorization logic.

### Linting & Code Style
- **Line length**: 100 characters (ruff configuration in [pyproject.toml](pyproject.toml)).
- **Target version**: Python 3.9+.
- Run `ruff check reconforge/` before committing.

## Common Development Tasks

### Adding a New Scanning Module
1. Create `reconforge/modules/new_module.py` with a single, testable function.
2. Add corresponding test in `tests/test_new_module.py`.
3. Update [reconforge/core/runner.py](reconforge/core/runner.py) to call the new module in the pipeline.
4. Add new findings to the analysis stage if applicable.

### Updating Report Formats
- Modify [reconforge/reporting/writers.py](reconforge/reporting/writers.py) to add/change output formats.
- Ensure all `Host` and `Finding` fields are represented consistently across formats.

### Modifying Scope Logic
- All scope validation is in [reconforge/core/scope.py](reconforge/core/scope.py).
- **Important**: Keep the scope-gating principle intact. Any changes should strengthen, never weaken, authorization checks.

### Adding CLI Options
- Update `build_parser()` in [reconforge/cli.py](reconforge/cli.py) for new arguments.
- Propagate changes through the pipeline via [reconforge/core/runner.py](reconforge/core/runner.py).

## Critical Principles

1. **Authorization Always**: Never trust input; always validate against scope. The `--authorized` flag is a requirement, not a convenience.
2. **Test Everything**: New modules get tests; use pytest and run the full suite before committing.
3. **Modular & Composable**: Keep modules small and independent so they're testable and reusable.
4. **Clean Reporting**: Findings must include actionable remediation, not just observations.
5. **Graceful Degradation**: Prefer stdlib; make external tools optional.

## See Also

- [README.md](README.md) — Project overview and usage examples.
- [config/scope.example.txt](config/scope.example.txt) — Example scope file format.
- [examples/sample_report.md](examples/sample_report.md) — Example output report.
