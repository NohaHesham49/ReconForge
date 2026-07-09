"""ReconForge server CLI - for running API and Web UI."""
from __future__ import annotations

import argparse
import subprocess
import sys
import time
import webbrowser


BANNER = r"""
  ___                    ___
 | _ \___ __ ___ _ _    | __|__ _ _ __ _ ___
 |   / -_) _/ _ \ ' \   | _/ _ \ '_/ _` / -_)
 |_|_\___\__\___/_||_|  |_|\___/_| \__, \___|
   authorized recon & reporting    |___/
"""


def main(argv: list[str] | None = None) -> int:
    """Launch ReconForge server (API + Web UI)."""
    parser = argparse.ArgumentParser(
        prog="reconforge-server",
        description="Run ReconForge Web Interface and API",
    )
    parser.add_argument(
        "--api-only",
        action="store_true",
        help="Run API only (no Web UI)",
    )
    parser.add_argument(
        "--web-only",
        action="store_true",
        help="Run Web UI only (requires separate API instance)",
    )
    parser.add_argument(
        "--api-port",
        type=int,
        default=5000,
        help="API port (default: 5000)",
    )
    parser.add_argument(
        "--web-port",
        type=int,
        default=8000,
        help="Web UI port (default: 8000)",
    )
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="Do not open browser automatically",
    )
    
    args = parser.parse_args(argv)
    
    if args.api_only and args.web_only:
        print("[!] Cannot use both --api-only and --web-only")
        return 1
    
    print(BANNER)
    
    processes = []
    
    try:
        if not args.web_only:
            print(f"[*] Starting API on http://localhost:{args.api_port}")
            api_process = subprocess.Popen([
                sys.executable, "-m", "reconforge.api",
            ], env={**dict(__import__("os").environ), "FLASK_PORT": str(args.api_port)})
            processes.append(api_process)
        
        if not args.api_only:
            # Wait for API to start
            time.sleep(2)
            print(f"[*] Starting Web UI on http://localhost:{args.web_port}")
            web_process = subprocess.Popen([
                sys.executable, "-c",
                f"""
from reconforge.web.app import create_web_app
app = create_web_app('http://localhost:{args.api_port}')
app.run(debug=False, host='0.0.0.0', port={args.web_port})
""",
            ])
            processes.append(web_process)
            
            if not args.no_browser:
                print(f"[*] Opening browser at http://localhost:{args.web_port}")
                time.sleep(1)
                webbrowser.open(f"http://localhost:{args.web_port}")
        
        print("\n[+] Services running. Press Ctrl+C to stop.\n")
        
        for process in processes:
            process.wait()
    
    except KeyboardInterrupt:
        print("\n[*] Shutting down...")
        for process in processes:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
