"""HTTP interface for the calculator."""

import json
import math
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from src.calculator import add


def route(target):

    """Return an HTTP status and response data."""
    url = urlsplit(target)

    if url.path == "/health":
        return 200, {"status": "ok"}

    if url.path != "/add":
        return 404, {"error": "Not found"}

    query = parse_qs(url.query, keep_blank_values=True)

    try:
        if len(query.get("a", [])) != 1 or len(query.get("b", [])) != 1:
            raise ValueError("Supply one a and one b")

        a = float(query["a"][0])
        b = float(query["b"][0])
        result = add(a, b)

        if not all(math.isfinite(value) for value in (a, b, result)):
            raise ValueError("Numbers must be finite")

    except (ValueError, KeyError):
        return 400, {"error": "a and b must be finite numbers"}

    if result.is_integer():
        result = int(result)

    return 200, {"result": result}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, payload = route(self.path)
        body = json.dumps(payload).encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 8080), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
