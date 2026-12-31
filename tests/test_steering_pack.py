from src.steering_pack import build_context, render_steering_pack

ROW = {
    "need_id": "N-01", "title": "Self-service returns portal", "requirements": "REQ-001",
    "tests": 2, "tests_passed": 1, "tests_failed": 1, "tests_not_run": 0,
    "pass_rate": "50%", "rag": "Red",
}


def make_finding(**overrides):
    finding = {
        "check": "traceability", "object_id": "X", "severity": "High",
        "description": "Problem.", "owner": "Owner", "suggested_action": "Fix it.",
    }
    finding.update(overrides)
    return finding


def context(findings=()):
    return build_context("Test project", "2026-12-31", "Red", [ROW], list(findings))


def test_decisions_are_high_traceability_and_access_only():
    findings = [
        make_finding(check="traceability"),
        make_finding(check="access_control", object_id="U-1"),
        make_finding(check="requirement_quality"),
        make_finding(check="open_defect"),
        make_finding(check="traceability", severity="Medium"),
    ]
    decisions = context(findings)["decisions"]
    assert sorted(f["check"] for f in decisions) == ["access_control", "traceability"]


def test_totals_add_up_across_needs():
    ctx = build_context("P", "2026-12-31", "Red", [ROW, ROW], [])
    assert ctx["totals"]["tests"] == 4
    assert ctx["totals"]["tests_failed"] == 2


def test_access_summary_counts_by_severity():
    findings = [
        make_finding(check="access_control", severity="High"),
        make_finding(check="access_control", severity="Medium"),
        make_finding(check="access_control", severity="Medium"),
    ]
    assert context(findings)["access_summary"] == {"High": 1, "Medium": 2}


def test_render_shows_status_and_need_rows():
    text = render_steering_pack(context())
    assert "**Overall project status:** Red" in text
    assert "| N-01 | Self-service returns portal | Red |" in text


def test_render_says_none_when_no_high_findings():
    text = render_steering_pack(context())
    assert "## 2. Open High findings\n\nNone." in text