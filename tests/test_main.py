from src.main import attach_need_ids


def test_findings_get_their_need_and_user_findings_get_na():
    need_map = {"N-01": "N-01", "REQ-001": "N-01", "T-001": "N-01"}
    findings = [
        {"object_id": "REQ-001"},
        {"object_id": "T-001"},
        {"object_id": "N-01"},
        {"object_id": "U-003"},
    ]
    result = attach_need_ids(findings, need_map)
    assert [f["need_id"] for f in result] == ["N-01", "N-01", "N-01", "n/a"]