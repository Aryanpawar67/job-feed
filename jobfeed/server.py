"""GET /jobs?city=Pune&q=analyst[&fresher_only=false] -> JSON, newest first. Stdlib only.

Local: python -m jobfeed.server  (PORT env var, default 8000)
Vercel: api/jobs.py re-exports Handler; vercel.json rewrites /jobs -> /api/jobs.
"""
import html, json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

from jobfeed.feed import load, search, fresher_feed

JOBS = load()

def _home_page():
    feed = fresher_feed(JOBS)
    cities = sorted({j["city"] for j in feed})
    options = "\n          ".join(f'<option value="{html.escape(c)}">{html.escape(c)}</option>' for c in cities)
    page = (Path(__file__).with_name("index.html")).read_text()
    return (page.replace("{{CITY_OPTIONS}}", options)
                .replace("{{FRESHERS}}", str(len(feed)))
                .replace("{{TOTAL}}", str(len(JOBS))))

HOME = _home_page().encode()

class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body):
        data = (json.dumps(body, indent=2, ensure_ascii=False) + "\n").encode()  # readable in a browser
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlparse(self.path)
        path = url.path.rstrip("/")
        if path in ("", "/api"):  # human-readable docs page
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(HOME)))
            self.end_headers()
            return self.wfile.write(HOME)
        if path not in ("/jobs", "/api/jobs"):  # Vercel may hand us either form
            return self._send(404, {"error": "not found; try /jobs?city=Pune&q=analyst"})
        p = {k: v[0] for k, v in parse_qs(url.query).items()}
        fresher_only = p.get("fresher_only", "true").lower() not in ("false", "0", "no")
        self._send(200, search(JOBS, city=p.get("city"), role_contains=p.get("q"), fresher_only=fresher_only))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"listening on :{port}")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
