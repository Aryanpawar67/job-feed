"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from pathlib import Path

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"

def load(path=DEFAULT_PATH):
    with open(path) as f:
        return json.load(f)

def _squash(s):
    return " ".join(str(s).split())

def normalize_city(city):
    if not city:
        return city
    c = _squash(city)
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1

def _key(job):
    return (_squash(job["company"]).casefold(), _squash(job["title"]).casefold(),
            (normalize_city(job.get("city")) or "").casefold())

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city, ignoring case/aliases)."""
    seen, out = set(), []
    for j in jobs:
        k = _key(j)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    # Filter first, then dedupe: otherwise a senior post that shares company+title+city
    # with a fresher post (and comes first) silently knocks the fresher post out.
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe([j for j in jobs if is_fresher(j)])]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter by city (case/alias-insensitive) and title substring; newest first."""
    pool = fresher_feed(jobs) if fresher_only else [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if city and city.strip():
        want = normalize_city(city).casefold()
        pool = [j for j in pool if j["city"].casefold() == want]
    if role_contains and role_contains.strip():
        q = _squash(role_contains).casefold()
        pool = [j for j in pool if q in _squash(j["title"]).casefold()]
    return sorted(pool, key=lambda j: (j.get("posted_on") or "", str(j.get("id") or "")), reverse=True)
