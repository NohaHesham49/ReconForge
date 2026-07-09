"""ReconForge command-line interface."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from reconforge.core.scope import Scope, ScopeError
from reconforge.core.runner import run_pipeline
from reconforge.reporting.writers import write_reports

BANNER = r"""
  ___                    ___
 | _ \___ __ ___ _ _    | __|__ _ _ __ _ ___
 |   / -_) _/ _ \ ' \   | _/ _ \ '_/ _` / -_)
 |_|_\___\__\___/_||_|  |_|\___/_| \__, \___|
   authorized recon & reporting    |___/
"""


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="reconforge",
        description="Authorized recon and reporting for security assessments.",
    )
    p.add_argument("target", help="Root domain to assess (must be in scope file)")
    p.add_argument("-s", "--scope", required=True,
                   help="Path to authorized scope file (one domain/CIDR per line)")
    p.add_argument("-o", "--output", default="output",
                   help="Directory for report files (default: ./output)")
    p.add_argument("-f", "--formats", default="markdown,html,json",
                   help="Comma-separated report formats: markdown,html,json")
    p.add_argument("--ports", action="store_true",
                   help="Also run a common-port TCP connect check on live hosts")
    p.add_argument("--authorized", action="store_true",
                   help="Confirm you have written permission to test the target")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    print(BANNER)

    if not args.authorized:
        print("[!] Refusing to run without --authorized.")
        print("    Only scan assets you have written permission to test.")
        return 2

    try:
        scope = Scope.from_file(args.scope)
    except (FileNotFoundError, ScopeError) as e:
        print(f"[!] Scope error: {e}")
        return 2

    print(f"[i] Scope: {scope.summary()}")
    try:
        result = run_pipeline(args.target, scope, do_ports=args.ports)
    except ScopeError as e:
        print(f"[!] {e}")
        return 2

    formats = [f.strip() for f in args.formats.split(",") if f.strip()]
    written = write_reports(result, Path(args.output), formats)
    print("\n[+] Reports written:")
    for path in written:
        print(f"    {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
