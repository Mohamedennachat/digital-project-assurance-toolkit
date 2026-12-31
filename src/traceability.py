CHECK = "traceability"
DEFECT_CHECK = "open_defect"


def _finding(check, object_id, severity, description, owner, action):
    return {
        "check": check,
        "object_id": object_id,
        "severity": severity,
        "description": description,
        "owner": owner,
        "suggested_action": action,
    }


def check_traceability(needs, requirements, tests):
    """Find needs with no requirements, requirements with no test, and failed tests."""
    findings = []

    reqs_by_need = {}
    req_info = {}
    for _, req in requirements.iterrows():
        req_id = req["req_id"].strip()
        reqs_by_need.setdefault(req["need_id"].strip(), []).append(req_id)
        req_info[req_id] = {
            "owner": req["owner"].strip() or "Unassigned",
            "priority": req["priority"].strip(),
        }

    tested_req_ids = {t["req_id"].strip() for _, t in tests.iterrows()}

    for _, need in needs.iterrows():
        need_id = need["need_id"].strip()
        if need_id not in reqs_by_need:
            findings.append(_finding(
                CHECK, need_id, "High",
                "Need has no linked requirement.",
                need["business_owner"].strip() or "Unassigned",
                "Write requirements that cover this need, or record that it is out of scope.",
            ))

    for req_id, info in req_info.items():
        if req_id in tested_req_ids:
            continue
        severity = "High" if info["priority"] == "High" else "Medium"
        findings.append(_finding(
            CHECK, req_id, severity,
            "Requirement has no linked test.",
            info["owner"],
            "Add a test that verifies this requirement's acceptance criteria.",
        ))

    for _, test in tests.iterrows():
        if test["result"].strip() != "Fail":
            continue
        req_id = test["req_id"].strip()
        info = req_info.get(req_id, {"owner": "Unassigned", "priority": "Medium"})
        findings.append(_finding(
            DEFECT_CHECK, test["test_id"].strip(), info["priority"],
            f"Test failed against {req_id}.",
            info["owner"],
            "Log a defect, fix it, and re-run the test before go-live.",
        ))

    return findings