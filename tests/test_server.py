import json, threading, urllib.request, urllib.error
from http.server import HTTPServer
import pytest
from jobfeed.server import Handler

@pytest.fixture(scope="module")
def base():
    srv = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_port}"
    srv.shutdown()

def get(url):
    try:
        r = urllib.request.urlopen(url)
        return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, json.load(e)

@pytest.mark.parametrize("path", ["/jobs", "/api/jobs"])  # local path and Vercel's path
def test_jobs_endpoint(base, path):
    status, body = get(base + path + "?city=Pune&q=analyst")
    assert status == 200 and body and all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in body)

def test_unknown_path_is_404(base):
    assert get(base + "/nope")[0] == 404
