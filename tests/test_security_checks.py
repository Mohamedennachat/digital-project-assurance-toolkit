import pandas as pd

from src.security_checks import check_security_by_design

RULES = {
    "sensitive_data_types": ["personal", "financial", "user_access"],
    "security_terms": ["access control", "log", "encrypt"],
}


def make_req(**overrides):
    row = {
        "req_id": "REQ-X",
        "data_type": "personal",
        "security_note": "Access control limits who can view the record.",
        "owner": "L. Haddad",
    }
    row.update(overrides)
    return row


def run(*rows):
    return check_security_by_design(pd.DataFrame(list(rows)), RULES)


def test_non_sensitive_requirement_is_not_checked():
    assert run(make_req(data_type="none", security_note="")) == []


def test_sensitive_with_access_control_note_passes():
    assert run(make_req()) == []


def test_logging_term_matches_logged_and_passes():
    assert run(make_req(security_note="Access attempts are logged.")) == []


def test_encryption_term_is_case_insensitive_and_passes():
    assert run(make_req(data_type="financial", security_note="Encryption in transit.")) == []


def test_sensitive_without_note_is_high():
    findings = run(make_req(data_type="financial", security_note=""))
    assert len(findings) == 1
    assert findings[0]["severity"] == "High"


def test_note_without_security_term_is_high():
    findings = run(make_req(security_note="The data is shown to the team."))
    assert [f["severity"] for f in findings] == ["High"]

def test_catalog_does_not_count_as_logging():
    findings = run(make_req(security_note="The catalog is shown to staff."))
    assert [f["severity"] for f in findings] == ["High"]