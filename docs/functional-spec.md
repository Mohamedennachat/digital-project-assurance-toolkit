# Functional Specification: digital-project-assurance-toolkit

## 1. Purpose

The tool helps a project owner answer one question: **is this digital project ready to go live?** It checks requirement quality, traceability from needs to tests, security-by-design coverage, and access control hygiene. It then produces a steering committee pack with RAG (red, amber, green) status.

All data in this repository is fictional and was created for demonstration.

## 2. Users

| User | Needs from the tool |
|---|---|
| Project owner / consultant | A quick view of readiness and the decisions still open |
| Business stakeholders | Clear feedback on which requirements are vague or untested |
| Security or audit reviewer | Evidence of access control checks and their results |

## 3. Scope

**In scope**
- Loading needs, requirements, tests, and user-role exports from CSV files
- Quality checks on requirements
- Traceability from needs to requirements to tests
- Security-by-design checks for requirements that handle sensitive data
- Access control checks: segregation of duties, excessive roles, stale or missing reviews, inactive users with active roles
- RAG status per need and an overall project status
- Findings register and steering committee pack

**Out of scope**
- Connections to live systems (Jira, ERP, identity providers)
- A web interface
- Dashboards (planned as a separate phase using Power BI)
- Cost estimation, scheduling, or resource planning
- Use of real client data

## 4. Inputs

All inputs are CSV files in `data/sample/`, except rules, which are in YAML in `config/`.

**needs.csv**
`need_id`, `title`, `stakeholder`, `business_owner`, `priority` (High / Medium / Low), `status`

**requirements.csv**
`req_id`, `need_id`, `description`, `acceptance_criteria`, `owner`, `priority` (High / Medium / Low), `status`, `data_type` (personal / financial / user_access / none), `security_note`

**tests.csv**
`test_id`, `req_id`, `description`, `result` (Pass / Fail / Not run), `tester`, `test_date`

**user_roles.csv**
`user_id`, `name`, `role`, `department`, `account_status` (Active / Inactive), `last_review_date`

**config/rules.yaml** holds the thresholds and lists used by the checks:
- `vague_terms`: words such as "fast", "user-friendly", "easy", "robust", "intuitive", "seamless"
- `min_acceptance_criteria_length`: minimum characters for an acceptance criterion to count as specific
- `sensitive_data_types`: data types that require a security note (personal, financial, user_access)
- `security_terms`: terms a security note must contain, matched at the start of a word (access control, log, encrypt)
- `sod_conflicts`: pairs of roles that should not be held by the same person (for example, "Create Vendor" and "Approve Payment")
- `max_roles_per_user`: threshold for excessive privilege
- `review_max_age_days`: maximum days since the last access review (90)
- `as_of_date`: the fixed reporting date used for the review-age check, so repeated runs give the same result

## 5. Processing Rules

**R1. Requirement quality**
- A requirement with no owner is a High finding.
- A requirement with an empty or short acceptance criterion is a Medium finding.
- A requirement whose description contains a vague term is a Low finding, and the finding quotes the term. Terms match whole words only, so "faster" does not match "fast".

**R2. Traceability**
- A need with no linked requirement is a High finding.
- A requirement with no linked test is a High finding if its priority is High, and Medium otherwise.
- A test with result "Fail" creates an open defect finding, with severity taken from the requirement's priority.

**R3. Security by design**
- A requirement whose `data_type` is personal, financial, or user_access must have a `security_note` that mentions access control, logging, or encryption. If it doesn't, the finding is High.
- Security terms match at the start of a word, so "log" matches "logged" and "logging" but not "catalog", and "encrypt" matches "encryption".

**R4. Access control**
- A user holding both roles in an `sod_conflicts` pair is a High finding.
- A user holding more roles than `max_roles_per_user` is a Medium finding.
- An account whose `last_review_date` is more than `review_max_age_days` before `as_of_date` is a Medium finding. A review exactly 90 days old is not flagged.
- An account with no `last_review_date` is a Medium finding.
- An Inactive account that still holds roles is a High finding.

**R5. RAG status**
- Each need is Red if it has any open High finding, Amber if it has only Medium findings, and Green otherwise.
- The overall project status is the worst RAG across all needs.

**R6. Steering decisions and test progress**
- High findings from the traceability and access control checks are listed as decisions needed. Other High findings are listed as open issues for the requirement owner.
- A test marked "Not run" is reported as test progress. It does not count as a traceability gap when its requirement already has a linked test.

## 6. Outputs

Written to `output/` on each run:

- **findings.csv:** `finding_id`, `check`, `need_id`, `object_id`, `severity`, `description`, `owner`, `suggested_action`. User-level access findings have `need_id` set to `n/a`.

- **traceability.csv:** one row per need, with linked requirements, test counts (passed, failed, not run), test pass rate, and RAG status
- **steering_pack.md:** generated from `templates/steering_pack.md.j2`, containing:
  - overall status and RAG per need
  - all open High findings
  - decisions needed (High findings from the traceability and access control checks)
  - test progress (passed, failed, not run)
  - a summary of access control results

The tool exits with code 1 if any High finding is open and 0 otherwise, so it can run in a pipeline.

## 7. Non-Functional Requirements

- Runs on Python 3.10 or newer, on Windows or Linux, with no network access.
- The same inputs always produce the same outputs.
- Every threshold and term list is set in `config/rules.yaml`, not hard-coded.
- Only synthetic data is committed to the repository.

## 8. Definition of Done

- The sample dataset contains deliberate gaps: at least one need without requirements, four requirements without tests, three vague descriptions, two sensitive requirements without security notes, and one SoD conflict.
- Each rule has a pytest test covering at least one passing case and one failing case.
- `python -m src.main` produces the three outputs above.
- The README opens with the problem statement and includes a before-and-after summary of the sample run.

## 9. Repository Layout

- `config/rules.yaml`: thresholds, term lists, SoD pairs, review age, as-of date
- `data/sample/`: fictional needs, requirements, tests, and user roles
- `docs/functional-spec.md`: this document
- `src/`: loader, one module per check, RAG logic, steering pack generator, and the entry point `main.py`
- `templates/`: Jinja2 template for the steering pack
- `tests/`: pytest suite, one file per module
- `output/`: generated files from the sample run