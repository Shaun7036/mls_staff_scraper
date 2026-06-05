from mls_scraper.utils.normalize import join_clean_text, normalize_text


def test_normalize_text_collapses_whitespace():
    assert normalize_text("  Senior \n Director\tof Analytics  ") == "Senior Director of Analytics"


def test_normalize_text_returns_blank_for_empty_input():
    assert normalize_text("") == ""
    assert normalize_text(None) == ""


def test_join_clean_text_skips_empty_values():
    parts = ["  Jane  ", None, "\nDoe", "", "Head Coach  "]
    assert join_clean_text(parts) == "Jane Doe Head Coach"
