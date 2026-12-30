\# Functional Specification: digital-project-assurance-toolkit



\## 1. Purpose



The tool helps a project owner answer one question: \*\*is this digital project ready to go live?\*\* It checks requirement quality, traceability from needs to tests, security-by-design coverage, and access control hygiene. It then produces a steering committee pack with RAG (red, amber, green) status.



All data in this repository is fictional and was created for demonstration.



\## 2. Users



| User | Needs from the tool |

|---|---|

| Project owner / consultant | A quick view of readiness and the decisions still open |

| Business stakeholders | Clear feedback on which requirements are vague or untested |

| Security or audit reviewer | Evidence of access control checks and their results |



\## 3. Scope



\*\*In scope\*\*

\- Loading needs, requirements, tests, and user-role exports from CSV files

\- Quality checks on requirements

\- Traceability from needs to requirements to tests

\- Security-by-design checks for requirements that handle sensitive data

\- Access control checks: segregation of duties, excessive roles, stale reviews, inactive users with active roles

\- RAG status per need and an overall project status

\- Findings register and steering committee pack



\*\*Out of scope\*\*

\- Connections to live systems (Jira, ERP, identity providers)

\- A web interface

\- Dashboards (planned as a separate phase using Power BI)

\- Cost estimation, scheduling, or resource planning

\- Use of real client data



\## 4. Inputs



All inputs are CSV files in `data/sample/`, except rules, which are in YAML in `config/`.



\*\*needs.csv\*\*

`need\_id`, `title`, `stakeholder`, `business\_owner`, `priority` (High / Medium / Low), `status`



\*\*requirements.csv\*\*

`req\_id`, `need\_id`, `description`, `acceptance\_criteria`, `owner`, `priority` (High / Medium / Low), `status`, `data\_type` (personal / financial / user\_access / none), `security\_note`



\*\*tests.csv\*\*

`test\_id`, `req\_id`, `description`, `result` (Pass / Fail / Not run), `tester`, `test\_date`



\*\*user\_roles.csv\*\*

`user\_id`, `name`, `role`, `department`, `account\_status` (Active / Inactive), `last\_review\_date`



\*\*config/rules.yaml\*\* holds the thresholds and lists used by the checks:

\- `vague\_terms`: words such as "fast", "user-friendly", "easy", "robust", "etc."

\- `min\_acceptance\_criteria\_length`: minimum characters for an acceptance criterion to count as specific

\- `sod\_conflicts`: pairs of roles that should not be held by the same person (for example, "create vendor" and "approve payment")

\- `max\_roles\_per\_user`: threshold for excessive privilege

\- `review\_max\_age\_days`: maximum days since the last access review (default 90)

\- `rag\_thresholds`: how many open findings of each severity move a need to red or amber



\## 5. Processing Rules



\*\*R1. Requirement quality\*\*

\- A requirement with no owner is a High finding.

\- A requirement with an empty or short acceptance criterion is a Medium finding.

\- A requirement whose description contains a vague term is a Low finding, and the finding quotes the term.



\*\*R2. Traceability\*\*

\- A need with no linked requirement is a High finding.

\- A requirement with no linked test is a High finding if its priority is High, and Medium otherwise.

\- A test with result "Fail" creates an open defect finding (severity taken from the requirement's priority).



\*\*R3. Security by design\*\*

\- A requirement whose `data\_type` is personal, financial, or user\_access must have a `security\_note` that mentions access control, logging, or encryption. If it doesn't, the finding is High.



\*\*R4. Access control\*\*

\- A user holding both roles in an `sod\_conflicts` pair is a High finding.

\- A user holding more roles than `max\_roles\_per\_user` is a Medium finding.

\- An account whose `last\_review\_date` is older than `review\_max\_age\_days` is a Medium finding.

\- An Inactive account that still holds roles is a High finding.



\*\*R5. RAG status\*\*

\- Each need is Red if it has any open High finding, Amber if it has only Medium findings, and Green otherwise.

\- The overall project status is the worst RAG across all needs.



\## 6. Outputs



Written to `output/` on each run:



\- \*\*findings.csv:\*\* `finding\_id`, `check`, `object\_id`, `severity`, `description`, `owner`, `suggested\_action`

\- \*\*traceability.csv:\*\* one row per need, with linked requirements, linked tests, test pass rate, and RAG status

\- \*\*steering\_pack.md:\*\* generated from `templates/steering\_pack.md.j2`, containing:

&#x20; - overall status and RAG per need

&#x20; - the top open High findings

&#x20; - decisions needed (High findings that need a sponsor's call)

&#x20; - test progress (passed, failed, not run)

&#x20; - a summary of access control results



The tool exits with a non-zero code if any High finding is open, so it can run in a pipeline.



\## 7. Non-Functional Requirements



\- Runs on Python 3.10 or newer, on Windows or Linux, with no network access.

\- The same inputs always produce the same outputs.

\- Every threshold and term list is set in `config/rules.yaml`, not hard-coded.

\- Only synthetic data is committed to the repository.



\## 8. Definition of Done



\- The sample dataset contains deliberate gaps: at least one need without requirements, four requirements without tests, three vague descriptions, two sensitive requirements without security notes, and one SoD conflict.

\- Each rule has a pytest test covering at least one passing case and one failing case.

\- `python -m src.main` produces the three outputs above.

\- The README opens with the problem statement and includes a before-and-after summary of the sample run.



\## 9. Repository Layout



The layout from the build plan, plus `src/main.py` as the entry point and `output/` for generated files.

