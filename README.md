# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
Run the tests: `pip install pytest && pytest -q`. Three tests fail today. See `ISSUE.md`.

## API
**Live:** https://job-feed-jade.vercel.app/jobs?city=Pune&q=analyst

`GET /jobs?city=Pune&q=analyst[&fresher_only=false]` returns JSON, newest first. City ignores case and aliases (`bangalore` = Bengaluru); `q` is a case-insensitive title substring.

- Local: `python -m jobfeed.server`, then `curl 'localhost:8000/jobs?city=Pune&q=analyst'` (set `PORT` to change).
- Vercel: `api/jobs.py` wraps the same handler; `vercel.json` rewrites `/jobs` to it. No dependencies to install.

## How this was built
See [`WORKLOG.md`](WORKLOG.md) for the full step-by-step log (bugs, the dedupe judgment call, the Vercel debugging, verification) and [`NOTES.md`](NOTES.md) for the 10-line summary.
