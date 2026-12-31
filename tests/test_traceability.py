import pandas as pd

from src.traceability import check_traceability


def make_need(**overrides):
    row = {"need_id": "N-X", "business_owner": "Finance Director"}
    row.update(overrides)
    return row


def make_req(**overrides):
    row = {"req_id": "REQ-X", "need_id": "N-X", "owner": "L. Haddad", "priority": "High"}
    row.update(overrides)
    return row


def make_test(**overrides):
    row = {"test_id": "T-X", "req_id": "REQ-X", "result": "Pass"}
    row.update(overrides)
    return row


def run(needs=(), reqs=(), tests=()):
    return check_traceability(
        pd.DataFrame(list(needs)),
        pd.DataFrame(list(reqs)),
        pd.DataFrame(list(tests)),
    )


def test_fully_traced_need_has_no_findings():
    assert run([make_need()], [make_req()], [make_test()]) == []


def test_need_without_requirement_is_high():
    findings = run([make_need()], [], [])
    assert [(f["object_id"], f["severity"]) for f in findings] == [("N-X", "High")]


def test_untested_high_priority_requirement_is_high():
    findings = run([make_need()], [make_req(priority="High")], [])
    assert [f["severity"] for f in findings] == ["High"]


def test_untested_medium_priority_requirement_is_medium():
    findings = run([make_need()], [make_req(priority="Medium")], [])
    assert [f["severity"] for f in findings] == ["Medium"]


def test_untested_low_priority_requirement_is_medium():
    findings = run([make_need()], [make_req(priority="Low")], [])
    assert [f["severity"] for f in findings] == ["Medium"]


def test_failed_test_creates_defect_with_requirement_priority():
    findings = run([make_need()], [make_req(priority="High")], [make_test(result="Fail")])
    assert len(findings) == 1
    assert findings[0]["check"] == "open_defect"
    assert findings[0]["object_id"] == "T-X"
    assert findings[0]["severity"] == "High"


def test_failed_test_on_low_priority_requirement_is_low():
    findings = run([make_need()], [make_req(priority="Low")], [make_test(result="Fail")])
    assert [f["severity"] for f in findings] == ["Low"]