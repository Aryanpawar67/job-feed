# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
Run the tests: `pip install pytest && pytest -q`. Three tests fail today. See `ISSUE.md`.

## API
`python app.py` then `curl 'localhost:8000/jobs?city=Pune&q=analyst'` (set `PORT` to change). Returns JSON, newest first.
