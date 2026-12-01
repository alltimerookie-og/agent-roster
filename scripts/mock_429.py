"""Deterministic 429 provider for the fallback-recovery test.

Serves the minimum OpenAI-compatible surface OpenCode needs:
  GET  /v1/models
  POST /v1/chat/completions  -> always HTTP 429 with a rate-limit body

Nothing here is part of the skill; it exists only so a live fallback can be
forced on demand instead of waiting for the shared free quota to run out.
"""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 4123


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _json(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.rstrip("/").endswith("/models"):
            self._json(200, {"object": "list", "data": [
                {"id": "always-429", "object": "model", "owned_by": "mock"}
            ]})
        else:
            self._json(404, {"error": {"message": "not found"}})

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length:
            self.rfile.read(length)
        self._json(429, {"error": {
            "message": "rate limit exceeded: quota exceeded for this mock model",
            "type": "rate_limit_error",
            "code": "rate_limit_exceeded",
        }})

    def log_message(self, fmt, *args):
        print(f"{self.command} {self.path} -> {self.last_status if hasattr(self, 'last_status') else ''}", flush=True)


if __name__ == "__main__":
    print(f"mock 429 provider on http://127.0.0.1:{PORT}/v1", flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
