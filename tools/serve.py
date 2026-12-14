"""Serve videos/ on this computer only, with range requests so video seeking works."""
import os
import re
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "videos"


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        wanted = re.match(r"bytes=(\d+)-(\d*)", self.headers.get("Range", ""))
        path = Path(self.translate_path(self.path))
        if not wanted or not path.is_file():
            return super().do_GET()
        size = path.stat().st_size
        first = int(wanted[1])
        last = min(int(wanted[2] or size - 1), size - 1)
        if first > last:
            return self.send_error(416)
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(str(path)))
        self.send_header("Content-Range", f"bytes {first}-{last}/{size}")
        self.send_header("Content-Length", str(last - first + 1))
        self.send_header("Accept-Ranges", "bytes")
        self.end_headers()
        with path.open("rb") as f:
            f.seek(first)
            try:
                self.wfile.write(f.read(last - first + 1))
            except (BrokenPipeError, ConnectionError):
                pass  # the player moved on to another position


ThreadingHTTPServer(("127.0.0.1", int(os.environ.get("PORT", 8765))), partial(Handler, directory=str(ROOT))).serve_forever()
