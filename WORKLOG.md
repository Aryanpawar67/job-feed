# Work log: what was done and how

A step-by-step record of how this repo went from the starter zip to the deployed API.
`NOTES.md` is the short version (the task caps it at 10 lines); this file has the detail.

**Links:** repo https://github.com/Aryanpawar67/job-feed · live https://job-feed-jade.vercel.app/
**Track chosen:** Backend (`search()` + `GET /jobs`), deployed on Vercel.
**Tools:** Claude Code (an AI coding agent in the terminal) did the coding, testing and debugging, with me directing it, reviewing results and making the calls. Also used: pytest, git + GitHub CLI, the Vercel CLI and dashboard, and Playwright for screenshots.

---

## 0. The assignment

A shortlisting task from Pehla Kadam (a fictional company made up for the task; all data is made up). The role is full-time, in person at their office in Baner, Pune.

### What the starter zip contained

`job-feed-starter.zip` was a small Python project, a "fresher job feed":

```
job-feed-starter/
├── README.md            one paragraph: what the repo is and how to run tests
├── ISSUE.md             the four things to do (below)
├── jobfeed/
│   ├── __init__.py      empty
│   └── feed.py          ~40 lines: load, normalize_city, min_years, is_fresher, dedupe, fresher_feed
├── tests/
│   └── test_feed.py     3 tests
└── data/
    └── jobs.json        325 fictional job posts
```

Each post has 7 fields: `id`, `title`, `company`, `city`, `experience`, `posted_on`, `url`. The data was deliberately messy: mixed-case and old city names, 10 different ways of writing experience, and duplicate posts.

**Starting state:** `pytest -q` → **3 failed**:
- `test_city_aliases_ignore_case`: `normalize_city("Bangalore")` should give `"Bengaluru"`.
- `test_min_years_takes_the_lowest_number`: `min_years("0-2 yrs")` should be `0`, and `min_years("1-3 years")` should be `1`.
- `test_dedupe_ignores_case_and_tracking_params`: the same post with a different title case and a `?utm_source=feed` URL should be removed as a duplicate.

### What was asked (`ISSUE.md` + the task brief)

1. **Fix the bug.** "Freshers are missing from the feed": "0-2 yrs" and "1-3 years" posts were judged on the wrong number, and city/duplicate cleaning was case-sensitive. Make all tests pass **without changing the tests**.
2. **Do ONE track:**
   - **Backend:** add `search(jobs, city=None, role_contains=None, fresher_only=True)` to `jobfeed/feed.py` and serve it as `GET /jobs?city=Pune&q=analyst` (any framework). Return JSON sorted newest first. Deploy if possible.
   - **Frontend:** one mobile-first page showing the fresher feed with a city filter and a search box, deployed (Vercel, Netlify, GitHub Pages…).
3. **Write `NOTES.md`:** what broke, what changed and what was thrown away, in **max 10 lines**.
4. **Push to a public GitHub repo** and **keep the function names as they are**, because they run their own **hidden tests** on the code.

### Submission and rules

- **Form:**
  - Deadline: Thursday 10 December 2026, 11:59 pm IST, via their form.
  - Answers: the GitHub link as the "answer sheet" and the live URL.
  - Written answers: what broke and what was thrown away, plus the prompts used.
  - Personal details: joining date, commute, 12-month goal and expected CTC.
- **Rules that shaped the decisions in this log:**
  - **"Any AI tool is allowed. Paste your prompts."** That's why this log says plainly what the AI did.
  - **"If shortlisted, you will change your own work live on a short call."** So the code is kept small and readable, without framework magic.
  - **"Honest limits score higher than polished claims. Say what you could not do."** Hence the limits section, and the judgment call is written down, not hidden.
  - **"Expected time: 60 to 90 minutes. Do not spend days on it."** Hence stopping at a docs page instead of building more.

### Reading the brief: constraints taken from it

- **Hidden tests** mean the function names and signatures can't change, the return types should stay plain (a list of dicts), and the code should survive inputs the visible tests don't cover.
- **"Do ONE track"** means no job-card UI, which would turn the backend track into the frontend track.
- **"Return JSON"** means `/jobs` stays JSON, even for browsers.

## 1. Understand before changing anything

- Read `ISSUE.md`, `README.md`, `jobfeed/feed.py` and `tests/test_feed.py`.
- Ran `pytest -q`: **3 failed**, as described.
- **Profiled `data/jobs.json`** before touching code, to see the real mess and not just what the tests show:
  - 325 posts, all with the same 7 fields, no missing values.
  - 10 experience formats: `Fresher`, `Freshers welcome`, `Internship`, `0 to 1 year`, `0-1 years`, `0-2 yrs`, `1-3 years`, `2+ years`, `3-5 years`, `5+ years`.
  - 12 city spellings for 7 real cities: `bangalore`/`Bengaluru`, `Gurgaon`/`Gurugram`, `Delhi`/`New Delhi`, `PUNE`/`Pune`, `Navi Mumbai`/`Mumbai`, plus Hyderabad and Remote.
  - 25 posts are copies with `?utm_source=feed` on the URL, sometimes with the title in a different case.
  - All dates are ISO (`YYYY-MM-DD`), so sorting them as text gives date order.

## 2. Fix the three failing tests (without editing tests)

| Test | Root cause in `feed.py` | Fix |
|---|---|---|
| `test_city_aliases_ignore_case` | `normalize_city` looked up `CITY_ALIASES` with the raw string, so only exact-lowercase `bangalore` matched | Look up `c.lower()`, and squash extra whitespace first |
| `test_min_years_takes_the_lowest_number` | `min_years` used `nums[-1]` (the *last* number), so `0-2 yrs` → 2 and `1-3 years` → 3, and freshers were dropped | `min(int(n) for n in nums)` |
| `test_dedupe_ignores_case_and_tracking_params` | `dedupe` keyed on raw `(company, title, city)`, so `DATA ANALYST`/`pune` looked new | Key on casefolded company + title + **normalized** city (so `bangalore` and `Bengaluru` also match) |

Also made `load()` default to a path relative to the package, so it works from any working directory (it only worked from the repo root before).

## 3. Backend track: `search()` and `GET /jobs`

**`search(jobs, city=None, role_contains=None, fresher_only=True)`** in `jobfeed/feed.py`:
- `city`: compared after `normalize_city`, so `PUNE`, `pune` and `Pune` match, and so do `gurgaon` and `Gurugram`.
- `role_contains`: case-insensitive substring of the title.
- `fresher_only=False`: every deduped post, not just freshers.
- Sorted newest first by `posted_on`, with ties broken by `id` so the order is stable.
- Doesn't change the input; returns new dicts.

**`GET /jobs?city=Pune&q=analyst[&fresher_only=false]`** in `jobfeed/server.py`:
- Python standard library only (`http.server`), so nothing to install. FastAPI was considered and rejected: a framework dependency for one route.
- Returns JSON (a plain list, as ISSUE.md specifies), CORS enabled, 404 with a hint on unknown paths.
- Run locally: `python -m jobfeed.server`, then open `http://localhost:8000/jobs?city=Pune&q=analyst`.

## 4. "Check everything thoroughly": the second pass

Green tests weren't treated as proof. A deliberate verification pass found three more problems:

1. **Fresh clone + clean environment.** Cloned the public repo into an empty folder and ran tests in a new virtualenv. Also diffed `tests/test_feed.py` and `data/jobs.json` byte-for-byte against the original zip to prove they're untouched.
2. **Probing the inputs hidden tests might use.** The visible tests build tiny dicts (`company`, `title`, `city`, `url` only). Probing with the same kind of input showed:
   - `search()` **crashed with `KeyError: 'posted_on'`** on such dicts → now uses `.get()` for optional fields.
   - `normalize_city(None)` returned the string `'None'` → now returns `None`.
3. **The order bug that no test covers.** `fresher_feed` removed duplicates *before* filtering for freshers. 28 groups of posts share company + title + city but are different posts (different URL, date and experience). When a senior post came first in the file, it knocked out its fresher twin. Example: J024 `3-5 years` sat ahead of J005 `Fresher`, so J005 vanished. **12 real fresher posts were lost.** Fix: filter first, then dedupe. Feed went from 164 to **176**, with a regression test added.

### The judgment call: 164 vs 176 vs 206

| Approach | Feed size | Problem |
|---|---|---|
| Starter order (dedupe → filter) | 164 | Which post survives depends on file order; senior posts hide freshers |
| **Filter → dedupe on company+title+city (chosen)** | **176** | Still merges 30 different fresher posts that share a title at the same company and city |
| Dedupe on URL minus tracking params | 206 | Arguably most correct, but changes the duplicate rule the starter's docstring defines |

**Why 176:** it fixes a real bug under *any* definition of duplicate, and it matches ISSUE.md's headline ("freshers are missing from the feed"). It also keeps the company's written rule, which the hidden tests most likely follow. Switching to URL-based dedupe is a one-line change in `_key()`. I'd make it in production after confirming the definition with the product owner, and I flagged it in NOTES.md, not changing the spec silently.

## 5. Deploying to Vercel (and debugging the first failure)

**Preparation:**
- Railway was tried first, but its CLI login had expired.
- Vercel's Python support may treat a root `app.py` as a Flask/FastAPI-style app, so the server moved to `jobfeed/server.py`.
- Added `api/jobs.py` (the Vercel function) and `vercel.json` (sends `/jobs` and `/` to it, and bundles `jobfeed/` and `data/`).

**First deploy failed:**
```
Error: [unused_function] The pattern "api/jobs.py" defined in `functions` doesn't match any Serverless Functions inside the `api` directory.
```

**How it was debugged:**
1. **Reproduced locally first** with the exact same CLI version (`npx vercel@68.6.0 build`) and got the identical error, so fixes could be tested before pushing.
2. **Hypothesis:** the Vercel Python builder only registers files that *define* a top-level `handler`/`app`. `api/jobs.py` only had `from jobfeed.server import Handler as handler`, an import alias it doesn't recognise.
3. **Fix 1:** an explicit `class handler(Handler): pass`. The function was now detected, and a second error appeared.
4. **Second error:** `vercel-runtime==0.26.0 depends on Python>=3.12`. The build had picked the local Python 3.11.
5. **Fix 2:** pinned `requires-python = ">=3.12"` in `pyproject.toml`. A `.python-version` file was deliberately avoided: pyenv reads that file and would break local `pytest` on machines without 3.12. pytest and pyenv ignore `pyproject.toml`.
6. **Verified the build output:** the bundle contains `api/jobs.py`, `jobfeed/*` and `data/jobs.json`; the routes point `/jobs` and `/` to the function; and the handler serves correct results under Python 3.12 when started from an unrelated folder.
7. Pushed. Vercel redeployed and the build passed.

**Verified live, not assumed:** 7 queries were sent to the live URL and compared with the local `search()` results. All were identical:

| Query | Results |
|---|---|
| `/jobs` | 176 |
| `?city=Pune&q=analyst` | 1 (J156) |
| `?city=bangalore` | 24 |
| `?q=INTERN` | 58 |
| `?city=gurgaon&q=data` | 4 |
| `?fresher_only=false` | 231 |
| `?city=Nowhere` | 0 |

## 6. Making it presentable (kept inside the backend track)

- **`/` is a readable docs page** (`jobfeed/index.html`). It has plain HTML and CSS, no JavaScript, and works on phones and in dark mode. A small form opens `/jobs` with your filters, and the city list comes from the cleaned data. The page has example links and a parameter table. Checked with screenshots at phone and desktop width.
- **JSON is pretty-printed** (`indent=2`), so it reads well in a browser. The data and its shape are identical.
- **Deliberately not done:**
  - A job-card UI with filters: that *is* the frontend track, and the task says do one.
  - Returning HTML from `/jobs` for browsers: the spec says JSON.
  - Wrapping results as `{count, results}`: it could break hidden tests that expect a list.

## 7. Final state

```
jobfeed/feed.py      cleaning, fresher filter, dedupe, search()   (all original function names kept)
jobfeed/server.py    stdlib HTTP handler: / (docs page) and /jobs (JSON)
jobfeed/index.html   docs page template
api/jobs.py          Vercel entry point (class handler)
vercel.json          routes + files bundled into the function
pyproject.toml       pins Python 3.12 for Vercel only
tests/test_feed.py   original tests, untouched
tests/test_search.py search + feed behaviour, incl. the order-bug regression test
tests/test_server.py HTTP handler: /jobs, /api/jobs, 404, docs page, pretty JSON
```

**14 tests pass** (`pip install pytest && pytest -q`).

**Commits, in order:**
1. `508c7f5` Fix the 3 bugs, add `search()` and the endpoint
2. `d5b3ef2` Filter before dedupe; handle missing fields (found in the verification pass)
3. `37dfc60` Make it Vercel-deployable
4. `43b508f` Fix the Vercel build (explicit handler class, Python 3.12 pin)
5. `05e9824` Add the live URL to the docs
6. `d17dafb` Readable docs page at `/`
7. `0e7a1b5` Pretty-printed JSON

## 8. Known limits (honest list)

- **Dedupe rule:** it still merges 30 genuinely different fresher posts (see the judgment call above).
- **Odd source rows** like "Senior Software Engineer" marked `Fresher` stay in the feed; the filter trusts the experience field.
- **`Navi Mumbai` → `Mumbai`** comes from the starter's alias table and was kept as given.
- **Data is loaded once** at startup from the JSON file. No database, caching or pagination; fine for 325 rows, not for 325k.
- **Vercel's own runtime wasn't tested locally:** its build was reproduced locally, and live behaviour was verified by comparing responses after deploy.
