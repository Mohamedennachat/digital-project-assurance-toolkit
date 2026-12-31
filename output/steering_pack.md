# Steering Committee Pack: Customer returns and supplier invoicing (sample)

**Reporting date:** 2026-12-31
**Overall project status:** Red

All data in this pack is synthetic and was created for demonstration.

## 1. Status by need

| Need | Title | RAG | Tests passed | Tests failed | Not run |
|---|---|---|---|---|---|
| N-01 | Self-service returns portal | Red | 4 of 6 | 2 | 0 |
| N-02 | Supplier invoice matching | Red | 2 of 2 | 0 | 0 |
| N-03 | Staff training on the new portal | Amber | 0 of 2 | 0 | 2 |
| N-04 | Loyalty points on customer dashboard | Green | 1 of 1 | 0 | 0 |
| N-05 | Warehouse returns tracking | Red | 0 of 0 | 0 | 0 |

## 2. Open High findings

- **REQ-009** (requirement_quality): Requirement has no owner. Owner: Unassigned.
- **REQ-005** (security_by_design): Sensitive (financial) requirement has no security note covering access control, logging or encryption. Owner: M. Saidi.
- **REQ-008** (security_by_design): Sensitive (financial) requirement has no security note covering access control, logging or encryption. Owner: P. Dubois.
- **N-05** (traceability): Need has no linked requirement. Owner: Operations Manager.
- **REQ-009** (traceability): Requirement has no linked test. Owner: Unassigned.
- **REQ-014** (traceability): Requirement has no linked test. Owner: P. Dubois.
- **T-004** (open_defect): Test failed against REQ-005. Owner: M. Saidi.
- **T-011** (open_defect): Test failed against REQ-013. Owner: L. Haddad.
- **U-003** (access_control): Holds conflicting roles: Create Vendor and Approve Payment. Owner: Access review owner.
- **U-007** (access_control): Inactive account still holds active roles. Owner: Access review owner.

## 3. Decisions needed

Items that need a sponsor's call, not only a fix by the owner.

- **N-05**: Need has no linked requirement. Suggested action: Write requirements that cover this need, or record that it is out of scope.
- **REQ-009**: Requirement has no linked test. Suggested action: Add a test that verifies this requirement's acceptance criteria.
- **REQ-014**: Requirement has no linked test. Suggested action: Add a test that verifies this requirement's acceptance criteria.
- **U-003**: Holds conflicting roles: Create Vendor and Approve Payment. Suggested action: Remove one of the conflicting roles or document a compensating control.
- **U-007**: Inactive account still holds active roles. Suggested action: Remove all roles from the account and record the change.

## 4. Test progress

11 tests across all needs: 7 passed, 2 failed, 2 not run.

## 5. Access control summary

2 High and 2 Medium access findings.
- **U-003** (High): Holds conflicting roles: Create Vendor and Approve Payment.
- **U-004** (Medium): Last access review was 138 days ago; the limit is 90.
- **U-006** (Medium): Holds 5 roles; the limit is 4.
- **U-007** (High): Inactive account still holds active roles.
