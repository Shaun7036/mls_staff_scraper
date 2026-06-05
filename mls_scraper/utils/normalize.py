import re
from typing import Iterable, Optional

WHITESPACE_RE = re.compile(r"\s+")


def normalize_text(value: Optional[str]) -> str:
    """Collapse repeated whitespace and return a clean string."""

    if not value:
        return ""

    return WHITESPACE_RE.sub(" ", value).strip()


def join_clean_text(parts: Iterable[Optional[str]]) -> str:
    """Normalize text fragments and join the non-empty pieces."""

    cleaned_parts = [normalize_text(part) for part in parts]
    return " ".join(part for part in cleaned_parts if part)
