from jobfeed.feed import load, search, fresher_feed

JOBS = load()

def test_feed_has_no_seniors_or_duplicates():
    feed = fresher_feed(JOBS)
    assert all(j["experience"] not in ("2+ years", "3-5 years", "5+ years") for j in feed)
    keys = [(j["company"].lower(), j["title"].lower(), j["city"]) for j in feed]
    assert len(keys) == len(set(keys))

def test_search_city_alias_and_query_case_insensitive():
    res = search(JOBS, city="bangalore", role_contains="ANALYST")
    assert res and all(j["city"] == "Bengaluru" and "analyst" in j["title"].lower() for j in res)

def test_search_newest_first():
    dates = [j["posted_on"] for j in search(JOBS)]
    assert dates == sorted(dates, reverse=True)

def test_fresher_only_false_includes_more():
    assert len(search(JOBS, fresher_only=False)) > len(search(JOBS))
