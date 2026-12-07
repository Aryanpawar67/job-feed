# Notes
- **Broke 1:** `min_years` took the *last* number, so "0-2 yrs"/"1-3 years" read as 2/3 and freshers were dropped. Now takes `min()`.
- **Broke 2:** `normalize_city` looked up aliases case-sensitively ("bangalore" hit, "Bangalore" missed). Now lowercases + squashes whitespace first.
- **Broke 3:** `dedupe` keyed on raw strings, so "DATA ANALYST"/"pune" repeats (the `?utm_source=feed` copies) survived. Key is now casefolded company + title + *normalized* city.
- **Also:** `load()` defaults to a path relative to the package, so it works from any cwd.
- **Added:** `search(jobs, city=None, role_contains=None, fresher_only=True)`: case/alias-insensitive city, title substring, newest first (ties by id).
- **Added:** `app.py`, stdlib-only `GET /jobs?city=Pune&q=analyst[&fresher_only=false]`, CORS on, no deps. `tests/test_search.py` covers it.
- **Threw away:** URL-based dedupe (every URL dupe is already a company/title/city dupe), FastAPI (a dependency for one route), and
  fixing odd posts like "Senior Software Engineer / Fresher", which is the source data's problem, not the filter's.
