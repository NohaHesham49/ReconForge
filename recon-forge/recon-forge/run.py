#!/usr/bin/env python
"""ReconForge launcher - starts both API and Web UI."""
from __future__ import annotations

import argparse
import subprocess
import time
import sys
from pathlib import Path


def main() -> int:
    """Launch ReconForge API and/or Web UI."""
    parser = argparse.ArgumentParser(
        description="Launch ReconForge API and/or Web UI"
    )
    parser.add_argument(
        "--api-only",
        action="store_true",
        help="Launch API only (default: False)"
    )
    parser.add_argument(
        "--web-only",
        action="store_true",
        help="Launch Web UI only (default: False)"
    )
    parser.add_argument(
        "--api-port",
        type=int,
        default=5000,
        help="API port (default: 5000)"
    )
    parser.add_argument(
        "--web-port",
        type=int,
        default=8000,
        help="Web port (default: 8000)"
    )
    
    args = parser.parse_args()
    
    if args.api_only and args.web_only:
        print("[!] Cannot use both --api-only and --web-only")
        return 1
    
    print(r"""
  ___                    ___
 | _ \___ __ ___ _ _    | __|__ _ _ __ _ ___
 |   / -_) _/ _ \ ' \   | _/ _ \ '_/ _` / -_)
 |_|_\___\__\___/_||_|  |_|\___/_| \__, \___|
   authorized recon & reporting    |___/
    """)
    
    processes = []
    
    if not args.web_only:
        print(f"[*] Starting API on http://localhost:{args.api_port}")
        api_cmd = [
            sys.executable,
            "-m",
            "reconforge.api",
            "--port",
            str(args.api_port),
        ]
        processes.append(subprocess.Popen(api_cmd))
    
    if not args.api_only:
        time.sleep(1)  # Wait for API to start
        print(f"[*] Starting Web UI on http://localhost:{args.web_port}")
        web_cmd = [
            sys.executable,
            "-c",
            f"from reconforge.web.app import create_web_app; "
            f"app = create_web_app('http://localhost:{args.api_port}'); "
            f"app.run(debug=True, host='0.0.0.0', port={args.web_port})",
        ]
        processes.append(subprocess.Popen(web_cmd))
    
    print("\n[+] Services running. Press Ctrl+C to stop.\n")
    
    try:
        for process in processes:
            process.wait()
    except KeyboardInterrupt:
        print("\n[*] Shutting down...")
        for process in processes:
            process.terminate()
        for process in processes:
            process.wait()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
