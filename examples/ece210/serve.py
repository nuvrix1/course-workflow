"""Serve the offline course on localhost, including byte ranges for video seeking."""
from argparse import ArgumentParser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import errno
import os
import re


class CourseHandler(SimpleHTTPRequestHandler):
    def guess_type(self, path):
        if Path(path).name in {"LICENSE", "LICENSE-content.txt"}:
            return "text/plain; charset=utf-8"
        return super().guess_type(path)

    def send_head(self):
        self.remaining = None
        path = Path(self.translate_path(self.path))
        # Only the static website and license notices are served.
        try:
            relative = path.resolve().relative_to(Path(self.directory).resolve())
        except ValueError:
            self.send_error(404)
            return None
        if relative.parts and relative.parts[0] not in {"index.html", "LICENSE", "LICENSE-content.txt", "pages", "assets", "media"}:
            self.send_error(404)
            return None
        if relative.parts and path.is_dir():
            self.send_error(404)
            return None
        requested = self.headers.get("Range", "")
        if path.suffix.lower() != ".mp4" or not requested or self.headers.get("If-Range"):
            return super().send_head()
        try:
            stream = path.open("rb")
        except OSError:
            self.send_error(404)
            return None

        size = os.fstat(stream.fileno()).st_size
        match = re.fullmatch(r"bytes=(\d{0,20})-(\d{0,20})", requested)
        if match and any(match.groups()):
            first, last = match.groups()
            start = int(first) if first else max(0, size - int(last))
            end = min(int(last), size - 1) if first and last else size - 1
            if 0 <= start <= end:
                stream.seek(start)
                self.remaining = end - start + 1
                self.send_response(206)
                self.send_header("Content-Type", "video/mp4")
                self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
                self.send_header("Content-Length", str(self.remaining))
                self.end_headers()
                return stream
        stream.close()
        self.send_response(416)
        self.send_header("Content-Range", f"bytes */{size}")
        self.send_header("Content-Length", "0")
        self.end_headers()
        return None

    def end_headers(self):
        if Path(self.translate_path(self.path)).suffix.lower() == ".mp4":
            self.send_header("Accept-Ranges", "bytes")
        super().end_headers()

    def copyfile(self, source, output):
        try:
            if self.remaining is None:
                return super().copyfile(source, output)
            while self.remaining:
                chunk = source.read(min(128 * 1024, self.remaining))
                if not chunk:
                    break
                output.write(chunk)
                self.remaining -= len(chunk)
        except (BrokenPipeError, ConnectionResetError):
            pass  # A browser seek can close an earlier transfer.


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, help="Use this port (default: 8776 or a free port)")
    args = parser.parse_args()
    if args.port is not None and not 0 <= args.port <= 65535:
        parser.error("port must be between 0 and 65535")
    handler = partial(CourseHandler, directory=str(Path(__file__).resolve().parent))
    try:
        server = ThreadingHTTPServer(("127.0.0.1", 8776 if args.port is None else args.port), handler)
    except OSError as error:
        if args.port is not None or error.errno != errno.EADDRINUSE:
            raise
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    with server:
        print(f"http://127.0.0.1:{server.server_port}/", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
