# Notes
- **Broke 1:** `min_years` took the *last* number, so "0-2 yrs"/"1-3 years" read as 2/3 and freshers were dropped. Now takes `min()`.
- **Broke 2:** `normalize_city` looked up aliases case-sensitively ("bangalore" hit, "Bangalore" missed). Now lowercases + squashes whitespace first.
- **Broke 3:** `dedupe` keyed on raw strings, so "DATA ANALYST"/"pune" repeats (the 25 `?utm_source=feed` copies) survived. Key is now casefolded company + title + *normalized* city.
- **Broke 4 (not covered by tests):** `fresher_feed` deduped *before* filtering, so a senior post sharing company+title+city knocked out its fresher twin (28 such groups, 12 freshers lost). Now filters first: feed is 176 posts, not 164.
- **Added:** `search(jobs, city=None, role_contains=None, fresher_only=True)`, which ignores case and city aliases, matches a title substring and returns newest first. `jobfeed/server.py` serves `GET /jobs?city=Pune&q=analyst` (stdlib only, no dependencies); `api/jobs.py` + `vercel.json` run the same handler on Vercel. Also made `load()` cwd-independent and made the code handle missing fields.
- **Limit:** the company+title+city dedupe rule (kept from the starter docstring) still merges 30 genuinely different fresher posts (different URL/date). Deduping on URL minus tracking params gives 206; I didn't switch because it changes the spec'd rule.
- **Limit:** the Vercel route wasn't tested locally (no `vercel dev`); the handler itself is tested in-process on both `/jobs` and `/api/jobs`.
- **Threw away:** FastAPI (a dependency for one route), and "fixing" odd rows like "Senior Software Engineer / Fresher": that's bad source data, not a filter bug.
