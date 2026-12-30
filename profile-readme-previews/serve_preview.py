#!/usr/bin/env python3
"""Serve the README gallery with the animated series as the root page."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent


class PreviewHandler(SimpleHTTPRequestHandler):
    def _use_animated_root(self) -> None:
        if self.path in ("", "/"):
            self.path = "/readme-preview.html"

    def do_GET(self) -> None:
        self._use_animated_root()
        super().do_GET()

    def do_HEAD(self) -> None:
        self._use_animated_root()
        super().do_HEAD()

    def end_headers(self) -> None:
        # Hard-disable caching so regenerating assets is always visible.
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    handler = partial(PreviewHandler, directory=str(ROOT))
    server = ThreadingHTTPServer(("0.0.0.0", port), handler)
    print(f"README animated preview: http://0.0.0.0:{port}/ (serving commits.html)", flush=True)
    server.serve_forever()
