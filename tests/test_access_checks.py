import pandas as pd

from src.access_checks import check_access

RULES = {
    "sod_conflicts": [["Create Vendor", "Approve Payment"]],
    "max_roles_per_user": 4,
    "review_max_age_days": 90,
    "as_of_date": "2026-12-31",
}


def make_row(**overrides):
    row = {
        "user_id": "U-X",
        "name": "Test User",
        "role": "CS-Agent",
        "department": "Customer Service",
        "account_status": "Active",
        "last_review_date": "2026-11-15",
    }
    row.update(overrides)
    return row


def run(*rows):
    return check_access(pd.DataFrame(list(rows)), RULES)


def test_clean_user_has_no_findings():
    assert run(make_row()) == []


def test_conflicting_roles_are_high():
    findings = run(
        make_row(role="Create Vendor"),
        make_row(role="Approve Payment"),
    )
    assert [(f["severity"], f["object_id"]) for f in findings] == [("High", "U-X")]


def test_one_role_from_a_conflict_pair_is_not_flagged():
    assert run(make_row(role="Create Vendor")) == []


def test_four_roles_is_within_limit():
    rows = [make_row(role=f"Role {i}") for i in range(4)]
    assert run(*rows) == []


def test_five_roles_is_medium():
    rows = [make_row(role=f"Role {i}") for i in range(5)]
    findings = run(*rows)
    assert [f["severity"] for f in findings] == ["Medium"]


def test_review_exactly_90_days_old_is_not_flagged():
    assert run(make_row(last_review_date="2026-10-02")) == []


def test_review_91_days_old_is_medium():
    findings = run(make_row(last_review_date="2026-10-01"))
    assert [f["severity"] for f in findings] == ["Medium"]


def test_inactive_account_with_roles_is_high():
    findings = run(make_row(account_status="Inactive"))
    assert [f["severity"] for f in findings] == ["High"]


def test_missing_review_date_is_medium():
    findings = run(make_row(last_review_date=""))
    assert [f["severity"] for f in findings] == ["Medium"]