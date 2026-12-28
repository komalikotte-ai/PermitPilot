# PermitPilot

Permit lifecycle management for construction and public events.

A locally runnable portfolio application with a React dashboard, FastAPI REST backend, SQLite persistence, searchable operational records, workflow transitions, audit history, CSV export/import, saved filters, comments, record timelines, bulk workflow updates, notification inbox API, demo data and automated tests.

## Run on Windows
1. Install Python 3.10+ and Node.js 18+.
2. Double-click `start.bat`, or follow the manual steps below.
3. Open http://localhost:5173. API docs: http://localhost:8000/docs.

### Manual start
Backend terminal:
```cmd
cd backend
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
Frontend terminal:
```cmd
cd frontend
npm install
npm run dev
```

No API keys or cloud services are required. Data is stored in `backend/data/permitpilot.db`.

## Included workflows

- Permit intake and completeness checks
- Document register and verification
- Zoning, safety and technical review queues
- Inspection scheduling and outcomes
- Decision workflow with audit trail
- Applicant and reviewer task tracking
- Overdue/SLA attention queue
- CSV export and import
- Saved filters and operational reporting

## Verification
```cmd
cd backend
.venv\Scripts\activate
pytest -q
```
In a second terminal, run `cd frontend && npm run build`.
