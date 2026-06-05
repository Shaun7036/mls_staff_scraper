from mls_scraper.utils.classify import classify_executive, classify_soccer_background


def test_classify_executive_detects_listed_titles():
    assert classify_executive("Senior Vice President, Marketing") == "Yes"
    assert classify_executive("Head Coach") == "Yes"


def test_classify_executive_defaults_to_no():
    assert classify_executive("Coordinator, Ticketing") == "No"
    assert classify_executive("") == "No"


def test_classify_soccer_background_detects_pro():
    bio = "She played professionally in MLS before moving into front office roles."
    assert classify_soccer_background(bio) == "Pro"


def test_classify_soccer_background_detects_amateur():
    bio = "He played soccer at Stanford University and later joined the academy staff."
    assert classify_soccer_background(bio) == "Amateur"


def test_classify_soccer_background_detects_pro_from_mls_experience():
    bio = (
        "A 10-year veteran of MLS, he made 217 career MLS appearances after being "
        "drafted in the 2006 MLS SuperDraft."
    )
    assert classify_soccer_background(bio) == "Pro"


def test_classify_soccer_background_defaults_to_other():
    bio = "She spent ten years in sports partnerships and community outreach."
    assert classify_soccer_background(bio) == "Other"


def test_classify_soccer_background_prefers_pro_when_both_are_present():
    bio = (
        "He played soccer at Duke University and later played professionally in MLS "
        "before becoming a scout."
    )
    assert classify_soccer_background(bio) == "Pro"
