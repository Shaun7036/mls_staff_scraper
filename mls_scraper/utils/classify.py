import re

from mls_scraper.utils.normalize import normalize_text

EXECUTIVE_PATTERNS = (
    re.compile(r"\bpresident\b"),
    re.compile(r"\bceo\b"),
    re.compile(r"\bchief\b"),
    re.compile(r"\bvp\b"),
    re.compile(r"\bvice president\b"),
    re.compile(r"\bdirector\b"),
    re.compile(r"\bhead coach\b"),
    re.compile(r"\bsporting director\b"),
    re.compile(r"\bgeneral manager\b"),
)

PRO_PATTERNS = (
    re.compile(r"\bplayed professionally\b"),
    re.compile(r"\bprofessional (soccer|football) career\b"),
    re.compile(r"\bformer professional (soccer|football) player\b"),
    re.compile(r"\bretired professional (soccer|football) player\b"),
    re.compile(r"\bplayed in (mls|major league soccer|usl|nwsl)\b"),
    re.compile(r"\b\d+\s*-\s*year veteran of (mls|major league soccer)\b"),
    re.compile(r"\bmade \d+ career mls appearances\b"),
    re.compile(r"\bmls superdraft\b"),
)

AMATEUR_PATTERNS = (
    re.compile(r"\bplayed (soccer )?at\b.*\b(college|university)\b"),
    re.compile(r"\bplayed in college\b.*\b(university|college)\b"),
    re.compile(r"\b(college|university)\b.*\b(playing career|soccer team|captain|all-american)\b"),
    re.compile(r"\bncaa\b.*\b(soccer|tournament|championship)\b"),
)


def classify_executive(title: str) -> str:
    """Return Yes or No based on the explicit title rules for v1."""

    normalized_title = normalize_text(title).lower()
    if not normalized_title:
        return "No"

    if any(pattern.search(normalized_title) for pattern in EXECUTIVE_PATTERNS):
        return "Yes"

    return "No"


def classify_soccer_background(bio_text: str) -> str:
    """Classify soccer background using only explicit public bio text."""

    normalized_bio = normalize_text(bio_text).lower()
    if not normalized_bio:
        return "Other"

    if any(pattern.search(normalized_bio) for pattern in PRO_PATTERNS):
        return "Pro"

    if any(pattern.search(normalized_bio) for pattern in AMATEUR_PATTERNS):
        return "Amateur"

    return "Other"
