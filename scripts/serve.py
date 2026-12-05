#!/usr/bin/env python3
"""Serve _site/ under the GitHub Pages repository subpath, for realistic local previews.

    python3 scripts/serve.py [--port 4321]
    → http://localhost:4321/claude-certification-hub/

Requests outside the subpath redirect to it; missing files return _site/404.html with
status 404, as GitHub Pages does.
"""
from __future__ import annotations

import argparse
import functools
import http.server
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "_site"
BASE = "/claude-certification-hub"


class SubpathHandler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path: str) -> str:
        if path.startswith(BASE):
            path = path[len(BASE):] or "/"
        return super().translate_path(path)

    def do_GET(self) -> None:  # noqa: N802
        if not self.path.startswith(BASE + "/") and self.path != BASE:
            self.send_response(302)
            self.send_header("Location", BASE + "/")
            self.end_headers()
            return
        local = Path(self.translate_path(self.path.split("?")[0].split("#")[0]))
        if not local.exists():
            # During a rebuild _site/ may be momentarily incomplete: never crash the server.
            page_404 = SITE / "404.html"
            body = page_404.read_bytes() if page_404.exists() else b"<h1>404</h1><p>Site is being rebuilt.</p>"
            self.send_response(404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def log_message(self, fmt: str, *args) -> None:  # quieter logs
        pass


class Server(http.server.ThreadingHTTPServer):
    # The default listen backlog (5) overflows when parallel browser tests open many
    # connections at once; dropped SYNs are retried only after 1 s, 3 s, 7 s…
    request_queue_size = 128


def serve(port: int = 4321) -> None:
    handler = functools.partial(SubpathHandler, directory=str(SITE))
    with Server(("127.0.0.1", port), handler) as httpd:
        print(f"Serving {SITE} at http://localhost:{port}{BASE}/  (Ctrl+C to stop)", flush=True)
        httpd.serve_forever()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=4321)
    serve(ap.parse_args().port)
