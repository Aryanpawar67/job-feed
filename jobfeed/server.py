"""GET /jobs?city=Pune&q=analyst[&fresher_only=false] -> JSON, newest first. Stdlib only.

Local: python -m jobfeed.server  (PORT env var, default 8000)
Vercel: api/jobs.py re-exports Handler; vercel.json rewrites /jobs -> /api/jobs.
"""
import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

from jobfeed.feed import load, search

JOBS = load()

class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlparse(self.path)
        path = url.path.rstrip("/")
        if path in ("", "/api"):
            return self._send(200, {"try": "/jobs?city=Pune&q=analyst", "params": ["city", "q", "fresher_only"]})
        if path not in ("/jobs", "/api/jobs"):  # Vercel may hand us either form
            return self._send(404, {"error": "not found; try /jobs?city=Pune&q=analyst"})
        p = {k: v[0] for k, v in parse_qs(url.query).items()}
        fresher_only = p.get("fresher_only", "true").lower() not in ("false", "0", "no")
        self._send(200, search(JOBS, city=p.get("city"), role_contains=p.get("q"), fresher_only=fresher_only))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"listening on :{port}")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
