from urllib.parse import quote_plus

from mls_scraper.utils.normalize import normalize_text

GOOGLE_SEARCH_BASE = "https://www.google.com/search?q="


def build_profile_search_url(name: str, team: str) -> str:
    normalized_name = normalize_text(name)
    normalized_team = normalize_text(team)

    query_parts = []
    if normalized_name:
        query_parts.append(f'"{normalized_name}"')
    if normalized_team:
        query_parts.append(f'"{normalized_team}"')

    if not query_parts:
        return ""

    query_parts.append("profile")
    return GOOGLE_SEARCH_BASE + quote_plus(" ".join(query_parts))


def build_linkedin_search_url(name: str, team: str) -> str:
    normalized_name = normalize_text(name)
    normalized_team = normalize_text(team)

    query_parts = ["site:linkedin.com/in"]
    if normalized_name:
        query_parts.append(f'"{normalized_name}"')
    if normalized_team:
        query_parts.append(f'"{normalized_team}"')

    if len(query_parts) == 1:
        return ""

    return GOOGLE_SEARCH_BASE + quote_plus(" ".join(query_parts))
