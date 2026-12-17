"""Loopback serving of explicitly built course files, including audio byte ranges."""

import mimetypes
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from .checks import MANIFEST, inventory
from .common import inside


def byte_range(header, length):
    parts = re.fullmatch(r"bytes=(\d*)-(\d*)", header)
    if not parts or not any(parts.groups()):
        raise ValueError
    a, b = parts.groups()
    start = int(a) if a else max(0, length - int(b))
    end = min(int(b), length - 1) if a and b else length - 1
    if not 0 <= start <= end < length:
        raise ValueError
    return start, end


def server(root, port=8000):
    allowed = set(inventory(root)["files"]) | {MANIFEST}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_HEAD(self):
            self.respond(False)

        def do_GET(self):
            self.respond(True)

        def respond(self, body):
            name = urlsplit(self.path).path.removeprefix("/") or "index.html"
            if name not in allowed:
                self.send_error(404)
                return
            try:
                path = inside(root, name)
                size = path.stat().st_size
            except (OSError, ValueError):
                self.send_error(404)
                return
            header = self.headers.get("Range")
            try:
                a, b = byte_range(header, size) if header else (0, size - 1)
            except ValueError:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.end_headers()
                return
            self.send_response(206 if header else 200)
            mime = mimetypes.guess_type(name)[0] or "application/octet-stream"
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(b - a + 1))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Accept-Ranges", "bytes")
            if header:
                self.send_header("Content-Range", f"bytes {a}-{b}/{size}")
            self.end_headers()
            if body:
                try:
                    with path.open("rb") as f:
                        f.seek(a)
                        left = b - a + 1
                        while left:
                            chunk = f.read(min(left, 65536))
                            if not chunk:
                                break
                            self.wfile.write(chunk)
                            left -= len(chunk)
                except (ConnectionResetError, BrokenPipeError):
                    pass

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)
