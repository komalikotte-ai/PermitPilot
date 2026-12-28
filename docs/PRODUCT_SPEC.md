# PermitPilot Product specification

## Product goal
Permit lifecycle management for construction and public events.

## Main capabilities
- Multi-entity operations dashboard with live aggregates.
- Record creation, search, update, archive and workflow transitions.
- Audit activity feed with actor and timestamp.
- Due-date attention queue and CSV reporting.
- SQLite persistence and API validation.
- OpenAPI documentation and automated CI.

## Domain rules
- Approval requires all mandatory documents to be verified.
- An inspection needs an assigned inspector and scheduled date.
- Approval and rejection decisions must create an audit event.
- Overdue applications must appear in the attention queue.

## Roles to implement in the next iteration
- Administrator: workspace configuration and full access.
- Operator: create and update assigned records.
- Reviewer: approve or reject eligible workflow items.
- Read-only stakeholder: dashboards and reports.
