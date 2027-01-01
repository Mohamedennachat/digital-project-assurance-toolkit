import re

CHECK = "security_by_design"


def _has_security_term(note, terms):
    """Match each term at the start of a word, so 'log' matches 'logged' but not 'catalog'."""
    return any(re.search(r"\b" + re.escape(term), note) for term in terms)


def check_security_by_design(requirements, rules):
    """Sensitive requirements must state access control, logging or encryption."""
    findings = []
    sensitive = set(rules["sensitive_data_types"])
    terms = [t.lower() for t in rules["security_terms"]]

    for _, row in requirements.iterrows():
        data_type = row["data_type"].strip().lower()
        if data_type not in sensitive:
            continue

        req_id = row["req_id"].strip()
        note = row["security_note"].strip().lower()
        if _has_security_term(note, terms):
            continue

        findings.append({
            "check": CHECK,
            "object_id": req_id,
            "severity": "High",
            "description": (
                f"Sensitive ({data_type}) requirement has no security note "
                "covering access control, logging or encryption."
            ),
            "owner": row["owner"].strip() or "Unassigned",
            "suggested_action": (
                "Add a security note stating how access is controlled, "
                "actions are logged, or data is encrypted."
            ),
        })

    return findings