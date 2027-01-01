import sys
from pathlib import Path

import pandas as pd

from src.access_checks import check_access
from src.loader import load_csv, load_rules
from src.quality_checks import check_requirement_quality
from src.rag import need_rag, overall_rag
from src.security_checks import check_security_by_design
from src.steering_pack import build_context, render_steering_pack
from src.traceability import check_traceability

OUTPUT_DIR = Path("output")
PROJECT_NAME = "Customer returns and supplier invoicing (sample)"
FINDING_COLUMNS = [
    "finding_id", "check", "need_id", "object_id", "severity",
    "description", "owner", "suggested_action",
]
TRACE_COLUMNS = [
    "need_id", "title", "requirements", "tests", "tests_passed",
    "tests_failed", "tests_not_run", "pass_rate", "rag",
]


def collect_findings(needs, requirements, tests, user_roles, rules):
    findings = []
    findings += check_requirement_quality(requirements, rules)
    findings += check_security_by_design(requirements, rules)
    findings += check_traceability(needs, requirements, tests)
    findings += check_access(user_roles, rules)
    for number, finding in enumerate(findings, start=1):
        finding["finding_id"] = f"F-{number:03d}"
    return findings


def build_need_map(needs, requirements, tests):
    """Map each need, requirement and test ID to the need it belongs to."""
    need_map = {}
    for _, need in needs.iterrows():
        need_id = need["need_id"].strip()
        need_map[need_id] = need_id

    req_to_need = {}
    for _, req in requirements.iterrows():
        req_id = req["req_id"].strip()
        need_id = req["need_id"].strip()
        req_to_need[req_id] = need_id
        need_map[req_id] = need_id

    for _, test in tests.iterrows():
        need_id = req_to_need.get(test["req_id"].strip())
        if need_id:
            need_map[test["test_id"].strip()] = need_id

    return need_map


def attach_need_ids(findings, need_map):
    """Add the need each finding belongs to. User-level findings get 'n/a'."""
    for finding in findings:
        finding["need_id"] = need_map.get(finding["object_id"], "n/a")
    return findings


def build_traceability(needs, requirements, tests, findings, need_map):
    rows = []
    for _, need in needs.iterrows():
        need_id = need["need_id"].strip()
        mask = requirements["need_id"].str.strip() == need_id
        req_ids = [r.strip() for r in requirements.loc[mask, "req_id"]]

        linked = tests[tests["req_id"].str.strip().isin(req_ids)]
        results = linked["result"].str.strip()
        passed = int((results == "Pass").sum())
        total = len(linked)

        severities = [
            f["severity"] for f in findings
            if need_map.get(f["object_id"]) == need_id
        ]

        rows.append({
            "need_id": need_id,
            "title": need["title"].strip(),
            "requirements": "; ".join(req_ids),
            "tests": total,
            "tests_passed": passed,
            "tests_failed": int((results == "Fail").sum()),
            "tests_not_run": int((results == "Not run").sum()),
            "pass_rate": f"{passed / total:.0%}" if total else "n/a",
            "rag": need_rag(severities),
        })
    return rows


def main():
    needs = load_csv("needs.csv")
    requirements = load_csv("requirements.csv")
    tests = load_csv("tests.csv")
    user_roles = load_csv("user_roles.csv")
    rules = load_rules()

    findings = collect_findings(needs, requirements, tests, user_roles, rules)
    need_map = build_need_map(needs, requirements, tests)
    attach_need_ids(findings, need_map)
    traceability = build_traceability(needs, requirements, tests, findings, need_map)
    overall = overall_rag([r["rag"] for r in traceability])

    OUTPUT_DIR.mkdir(exist_ok=True)
    pd.DataFrame(findings, columns=FINDING_COLUMNS).to_csv(
        OUTPUT_DIR / "findings.csv", index=False
    )
    pd.DataFrame(traceability, columns=TRACE_COLUMNS).to_csv(
        OUTPUT_DIR / "traceability.csv", index=False
    )
    context = build_context(
        PROJECT_NAME, rules["as_of_date"], overall, traceability, findings
    )
    (OUTPUT_DIR / "steering_pack.md").write_text(
        render_steering_pack(context), encoding="utf-8"
    )

    counts = {s: sum(1 for f in findings if f["severity"] == s)
              for s in ("High", "Medium", "Low")}
    print(f"Findings: {len(findings)} "
          f"(High {counts['High']}, Medium {counts['Medium']}, Low {counts['Low']})")
    print(f"Overall project status: {overall}")
    for row in traceability:
        print(f"  {row['need_id']}  {row['rag']:<6} {row['title']}")
    print(f"Outputs written to {OUTPUT_DIR}/ "
          "(findings.csv, traceability.csv, steering_pack.md)")

    return 1 if counts["High"] else 0


if __name__ == "__main__":
    sys.exit(main())