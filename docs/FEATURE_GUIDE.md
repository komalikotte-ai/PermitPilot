# PermitPilot feature guide

## Included feature areas
- Permit intake and completeness checks
- Document register and verification
- Zoning, safety and technical review queues
- Inspection scheduling and outcomes
- Decision workflow with audit trail
- Applicant and reviewer task tracking
- Overdue/SLA attention queue
- CSV export and import
- Saved filters and operational reporting

## API examples
- `GET /api/dashboard` — operational summary and attention queue.
- `GET /api/records?entity_type=applications&q=sample` — search records.
- `POST /api/records` — create a validated record.
- `PATCH /api/records/{id}` — update record fields.
- `POST /api/records/{id}/transition` — validate and apply a workflow transition.
- `GET /api/records/{id}/timeline` — record-level audit history.
- `POST /api/records/{id}/comments` — add a collaboration note.
- `POST /api/records/bulk-status` — atomic bulk status update.
- `GET/POST/DELETE /api/saved-filters` — saved filter management.
- `GET /api/notifications` — notification inbox.
- `GET /api/reports/summary` — operational summary.
- `GET /api/reports/export.csv` — CSV export.
- `POST /api/reports/import.csv` — CSV import with row-level errors.
- `GET /docs` — interactive OpenAPI documentation.

## Data and security notes
This is a local demo application. It uses SQLite and has no authentication or multi-user security boundary. Do not expose it to the public internet without adding authentication, authorization, CSRF protections and production deployment hardening.
