from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

TEMPLATE_DIR = Path("templates")
TEMPLATE_NAME = "steering_pack.md.j2"
# High findings in these checks need a sponsor's decision, not only a fix by the owner.
DECISION_CHECKS = {"traceability", "access_control"}


def build_context(project_name, as_of_date, overall, traceability, findings):
    high = [f for f in findings if f["severity"] == "High"]
    access = [f for f in findings if f["check"] == "access_control"]
    totals = {
        key: sum(row[key] for row in traceability)
        for key in ("tests", "tests_passed", "tests_failed", "tests_not_run")
    }
    return {
        "project_name": project_name,
        "as_of_date": as_of_date,
        "overall": overall,
        "traceability": traceability,
        "high_findings": high,
        "decisions": [f for f in high if f["check"] in DECISION_CHECKS],
        "totals": totals,
        "access": access,
        "access_summary": {
            "High": sum(1 for f in access if f["severity"] == "High"),
            "Medium": sum(1 for f in access if f["severity"] == "Medium"),
        },
    }


def render_steering_pack(context, template_dir=TEMPLATE_DIR):
    env = Environment(
        loader=FileSystemLoader(str(template_dir)),
        trim_blocks=True,
        lstrip_blocks=True,
        undefined=StrictUndefined,
    )
    return env.get_template(TEMPLATE_NAME).render(**context)