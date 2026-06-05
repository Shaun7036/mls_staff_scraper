from urllib.parse import parse_qs, urlparse

from mls_scraper.utils.links import build_linkedin_search_url, build_profile_search_url


def extract_query(url: str) -> str:
    parsed = urlparse(url)
    return parse_qs(parsed.query).get("q", [""])[0]


def test_build_profile_search_url_includes_name_team_and_profile():
    url = build_profile_search_url("Jane Doe", "Example FC")

    assert url.startswith("https://www.google.com/search?q=")
    assert extract_query(url) == '"Jane Doe" "Example FC" profile'


def test_build_linkedin_search_url_targets_linkedin_profiles():
    url = build_linkedin_search_url("Jane Doe", "Example FC")

    assert url.startswith("https://www.google.com/search?q=")
    assert extract_query(url) == 'site:linkedin.com/in "Jane Doe" "Example FC"'


def test_build_search_urls_return_blank_when_name_and_team_are_missing():
    assert build_profile_search_url("", "") == ""
    assert build_linkedin_search_url("", "") == ""
