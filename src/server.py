import os
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import signal
import sys
import time
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

tasks = [
    {"id": 1, "title": "Learn Git", "completed": False},
    {"id": 2, "title": "Complete M1", "completed": True},
    {"id": 3, "title": "Study Docker", "completed": False}
]

greeting = os.environ.get("GREETING", "Hello")

# BLANK 1
REQUESTS = Counter(
    "http_requests_total",
    "Requests served, by method, route and status code.",
    ["method", "route", "code"]
)

# BLANK 2
DURATION = Histogram(
    "http_request_duration_seconds",
    "Time to answer a request, in seconds.",
    ["method", "route"]
)

# BLANK 3
ROUTES = {"/", "/healthz", "/tasks", "/metrics"}


class Handler(BaseHTTPRequestHandler):

    def do_GET(self):
        start = time.perf_counter()

        if self.path == "/":
            code, body, ctype = 200, f"{greeting} - Task Management API".encode(), "text/plain"

        elif self.path == "/healthz":
            code, body, ctype = 200, b"OK", "text/plain"

        elif self.path == "/tasks":
            code, body, ctype = 200, json.dumps(tasks).encode(), "application/json"

        elif self.path == "/metrics":
            code, body, ctype = 200, generate_latest(), CONTENT_TYPE_LATEST

        else:
            code, body, ctype = 404, b"not found", "text/plain"

        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

        seconds = time.perf_counter() - start
        route = self.path if self.path in ROUTES else "unmatched"

        REQUESTS.labels("GET", route, str(code)).inc()
        DURATION.labels("GET", route).observe(seconds)

        print(json.dumps({
            "level": "info",
            "msg": "request",
            "method": "GET",
            "route": route,
            "status": code,
            "duration_s": round(seconds, 4)
        }), flush=True)

    def log_message(self, *a):
        pass


def make_server(port):
    return HTTPServer(("0.0.0.0", port), Handler)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda signum, frame: sys.exit(0))
    server = make_server(int(os.environ.get("PORT", "8080")))
    host, port = server.server_address[:2]

    print(json.dumps({
        "level": "info",
        "msg": f"Task Management API listening on {host}:{port}"
    }), flush=True)

    server.serve_forever()
