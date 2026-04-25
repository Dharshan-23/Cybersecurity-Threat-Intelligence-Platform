from __future__ import annotations

import http.server
import socketserver
import urllib.error
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1] / "frontend" / "dist"
BACKEND = "http://127.0.0.1:8000"


class ProxyingHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_GET(self) -> None:
        if self.path.startswith("/api/"):
            self._proxy_request("GET")
            return
        if self.path == "/" or not Path(self.translate_path(self.path)).exists():
            self.path = "/index.html"
        super().do_GET()

    def do_POST(self) -> None:
        if self.path.startswith("/api/"):
            self._proxy_request("POST")
            return
        self.send_error(405, "Method not allowed")

    def _proxy_request(self, method: str) -> None:
        target = f"{BACKEND}{self.path[4:]}"
        body = None
        if method == "POST":
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(length)

        headers = {
            "Content-Type": self.headers.get("Content-Type", "application/json"),
        }
        request = urllib.request.Request(target, data=body, headers=headers, method=method)
        try:
            with urllib.request.urlopen(request) as response:
                payload = response.read()
                self.send_response(response.status)
                for key, value in response.headers.items():
                    if key.lower() in {"content-length", "connection", "server", "date"}:
                        continue
                    self.send_header(key, value)
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
        except urllib.error.HTTPError as exc:
            payload = exc.read()
            self.send_response(exc.code)
            self.send_header("Content-Type", exc.headers.get_content_type())
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
        except Exception as exc:  # pragma: no cover
            message = f'{{"error":"{type(exc).__name__}: {exc}"}}'.encode("utf-8")
            self.send_response(502)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(message)))
            self.end_headers()
            self.wfile.write(message)


if __name__ == "__main__":
    with socketserver.TCPServer(("127.0.0.1", 4173), ProxyingHandler) as server:
        print("Serving frontend on http://127.0.0.1:4173")
        server.serve_forever()
