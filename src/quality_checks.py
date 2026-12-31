import re

CHECK = "requirement_quality"


def _finding(req_id, severity, description, owner, action):
    return {
        "check": CHECK,
        "object_id": req_id,
        "severity": severity,
        "description": description,
        "owner": owner,
        "suggested_action": action,
    }


def check_requirement_quality(requirements, rules):
    """Return findings for missing owners, weak acceptance criteria and vague wording."""
    findings = []
    min_len = rules["min_acceptance_criteria_length"]

    for _, row in requirements.iterrows():
        req_id = row["req_id"].strip()
        owner = row["owner"].strip()
        criteria = row["acceptance_criteria"].strip()
        description = row["description"].lower()
        owner_label = owner or "Unassigned"

        if not owner:
            findings.append(_finding(
                req_id, "High", "Requirement has no owner.", owner_label,
                "Assign a named owner before the next steering committee.",
            ))

        if len(criteria) < min_len:
            findings.append(_finding(
                req_id, "Medium",
                f"Acceptance criteria are missing or too short "
                f"({len(criteria)} characters, minimum {min_len}).",
                owner_label,
                "Write a testable acceptance criterion with a measurable condition.",
            ))

        for term in rules["vague_terms"]:
            if re.search(r"\b" + re.escape(term.lower()) + r"\b", description):
                findings.append(_finding(
                    req_id, "Low", f'Description uses the vague term "{term}".',
                    owner_label,
                    "Replace the term with a measurable target.",
                ))

    return findings