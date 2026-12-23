#!/usr/bin/env python3
"""Serve the local borrower/reviewer explanation screen (standard library only)."""
from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from models.explain import build_explanation  # noqa: E402
from models.parser import parse_jsonl  # noqa: E402


class Handler(BaseHTTPRequestHandler):
    payload: bytes = b"{}"
    html: bytes = b""

    def do_GET(self):  # noqa: N802
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            body, content_type = self.html, "text/html; charset=utf-8"
        elif path == "/data.json":
            body, content_type = self.payload, "application/json; charset=utf-8"
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        print("[explanation-ui] " + fmt % args)


def main():
    ap = argparse.ArgumentParser(description="Run the Paycheque Finder explanation screen")
    ap.add_argument("--input", default=str(ROOT / "testcases" / "cases.jsonl"))
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8765)
    args = ap.parse_args()
    cases = parse_jsonl(args.input)
    records = [build_explanation(case) for case in cases]
    data = json.dumps(records, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    html_path = Path(__file__).with_name("app.html")
    Handler.payload = data
    Handler.html = html_path.read_bytes()
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"Paycheque Finder explanation screen: http://{args.host}:{args.port}")
    print(f"Loaded {len(records)} cases; truth blocks were not passed to the estimator.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping explanation screen.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
