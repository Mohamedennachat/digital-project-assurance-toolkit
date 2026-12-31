# digital-project-assurance-toolkit

Checks whether a digital project is ready to go live, with traceability and controls testing



\*\*Is this digital project ready to go live?\*\*



A Python tool that checks a digital project's needs, requirements, tests and user access, then produces a findings register, a traceability view and a steering committee pack with RAG (red, amber, green) status.



All data in this repository is fictional and was created for demonstration. No real client data is used.



\## The problem



Before go-live, a project owner needs to know:

\- Does every need have a requirement, and does every requirement have a test?

\- Are the requirements specific enough to test?

\- Do sensitive requirements state how access is controlled, logged or encrypted?

\- Do users hold conflicting roles, or keep access they no longer need?



Answering these by hand across spreadsheets is slow and easy to get wrong. This tool runs the same checks every time, with thresholds kept in a config file.



\## What it checks



| Check | Example finding | Severity |

|---|---|---|

| Requirement quality | No owner; acceptance criteria too short; vague wording such as "fast" | High / Medium / Low |

| Security by design | Sensitive requirement without an access control, logging or encryption note | High |

| Traceability | Need with no requirement; requirement with no test | High / Medium |

| Open defects | Test marked Fail | Priority of the requirement |

| Access control | Conflicting roles; more than 4 roles; inactive account with roles; review older than 90 days | High / Medium |



Each need gets a RAG status: Red if it has any open High finding, Amber if only Medium, Green otherwise. The project status is the worst need.



\## Sample run: before and after



| | Before (raw sample data) | After (`python -m src.main`) |

|---|---|---|

| Needs | 5 | 3 Red, 1 Amber, 1 Green |

| Requirements | 15, with no checks applied | 3 with a High finding in quality or security |

| Tests | 11: 7 Pass, 2 Fail, 2 Not run | 2 open defects raised from failed tests |

| Access records | 15 rows, 10 users | 4 findings: 2 High, 2 Medium |

| Visible gaps | Not reported | 19 findings: 10 High, 6 Medium, 3 Low |

| Steering decisions | None listed | 5 |

| Overall status | Not stated | Red |



The full output is in `output/`: `findings.csv`, `traceability.csv` and `steering\_pack.md`.



\## How to run



Requires Python 3.10 or newer.



```bash

python -m venv .venv

.venv\\Scripts\\activate          # Windows

pip install pandas pyyaml pytest jinja2

python -m pytest tests -v       # 41 tests

python -m src.main              # writes output/ and sets the exit code

```



Run the program from the project root, because the loader uses relative paths.



The exit code is `1` when any High finding is open and `0` otherwise, so the command can run in a CI pipeline.



\## Repository layout



```

config/rules.yaml          thresholds, vague terms, SoD pairs, review age

data/sample/               fictional needs, requirements, tests, user roles

docs/functional-spec.md    scope, inputs, rules, outputs

src/                       loader, checks, RAG logic, steering pack, entry point

templates/                 Jinja2 template for the steering pack

tests/                     pytest suite, one file per check

output/                    generated files from the sample run

```



\## Limitations



\- Security terms match as substrings, so "log" also matches "catalog". Whole-word matching is a planned change.

\- Access findings describe users, not needs, so they don't change any need's RAG status. Linking users to needs needs another input file.

\- Tests marked "Not run" are reported as progress, not counted as traceability gaps.

\- The tool reads CSV exports only. It doesn't connect to Jira, identity systems or other live sources.



\## Background



The rules follow common consulting and audit practice: requirements traceable to tests, segregation of duties, and access reviews. The project was built as a portfolio piece for IT consulting and audit roles, and it reflects a project owner's view of readiness for steering committees.

