import pandas as pd

CHECK = "access_control"
OWNER = "Access review owner"


def _finding(user_id, severity, description, action):
    return {
        "check": CHECK,
        "object_id": user_id,
        "severity": severity,
        "description": description,
        "owner": OWNER,
        "suggested_action": action,
    }


def check_access(user_roles, rules):
    """Check segregation of duties, role count, account status and review age per user."""
    findings = []
    as_of = pd.Timestamp(str(rules["as_of_date"]))
    max_age = rules["review_max_age_days"]
    max_roles = rules["max_roles_per_user"]
    conflicts = [list(pair) for pair in rules["sod_conflicts"]]

    users = {}
    for _, row in user_roles.iterrows():
        user_id = row["user_id"].strip()
        if user_id not in users:
            users[user_id] = {
                "roles": set(),
                "status": row["account_status"].strip(),
                "review": row["last_review_date"].strip(),
            }
        users[user_id]["roles"].add(row["role"].strip())

    for user_id, user in users.items():
        roles = user["roles"]

        for pair in conflicts:
            if set(pair) <= roles:
                findings.append(_finding(
                    user_id, "High",
                    f"Holds conflicting roles: {' and '.join(pair)}.",
                    "Remove one of the conflicting roles or document a compensating control.",
                ))

        if len(roles) > max_roles:
            findings.append(_finding(
                user_id, "Medium",
                f"Holds {len(roles)} roles; the limit is {max_roles}.",
                "Review whether every role is needed for the user's job.",
            ))

        if user["status"] == "Inactive" and roles:
            findings.append(_finding(
                user_id, "High",
                "Inactive account still holds active roles.",
                "Remove all roles from the account and record the change.",
            ))

        if not user["review"]:
            findings.append(_finding(
                user_id, "Medium",
                "No access review date recorded.",
                "Record the date of the last access review.",
            ))
        else:
            age = (as_of - pd.Timestamp(user["review"])).days
            if age > max_age:
                findings.append(_finding(
                    user_id, "Medium",
                    f"Last access review was {age} days ago; the limit is {max_age}.",
                    "Schedule an access review for this account.",
                ))

    return findings