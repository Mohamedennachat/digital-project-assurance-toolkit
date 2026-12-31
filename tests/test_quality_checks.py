import pandas as pd

from src.quality_checks import check_requirement_quality

RULES = {
    "vague_terms": ["fast", "user-friendly", "easy"],
    "min_acceptance_criteria_length": 30,
}

GOOD_CRITERIA = "Customer submits a return in three clicks or fewer."


def make_req(**overrides):
    row = {
        "req_id": "REQ-X",
        "description": "The portal shall let customers start a return.",
        "acceptance_criteria": GOOD_CRITERIA,
        "owner": "L. Haddad",
    }
    row.update(overrides)
    return row


def run(*rows):
    return check_requirement_quality(pd.DataFrame(list(rows)), RULES)


def test_clean_requirement_has_no_findings():
    assert run(make_req()) == []


def test_missing_owner_is_high():
    findings = run(make_req(owner="  "))
    assert len(findings) == 1
    assert findings[0]["severity"] == "High"
    assert findings[0]["owner"] == "Unassigned"


def test_owner_present_is_not_flagged():
    assert all("owner" not in f["description"] for f in run(make_req(owner="M. Saidi")))


def test_short_criteria_is_medium():
    findings = run(make_req(acceptance_criteria="Quick"))
    assert [f["severity"] for f in findings] == ["Medium"]


def test_empty_criteria_is_medium():
    findings = run(make_req(acceptance_criteria=""))
    assert [f["severity"] for f in findings] == ["Medium"]


def test_vague_term_is_low_and_quotes_the_term():
    findings = run(make_req(description="The portal shall be fast for users."))
    assert len(findings) == 1
    assert findings[0]["severity"] == "Low"
    assert '"fast"' in findings[0]["description"]


def test_vague_term_matches_whole_words_only():
    assert run(make_req(description="The portal shall be faster for users.")) == []