# PermitPilot

### Permit Lifecycle Management Platform

PermitPilot is a web-based permit lifecycle management application designed to simplify how permit records are created, managed, reviewed, and tracked. It provides a centralized workspace where users can manage permit information, monitor workflow progress, maintain activity records, and access important operational details.

## Overview

Managing permit records requires organized information, clear status tracking, and visibility into ongoing activities. PermitPilot addresses these needs through a dashboard-driven interface and a backend API that supports permit record management and workflow operations.

The application is built with React and FastAPI, with SQLite used for data persistence.

## Features

### 1. Dashboard
- Centralized overview of permit records.
- Summary of permit statuses and operational information.
- Quick access to important application sections.
- Recent activity visibility.

### 2. Permit Management
- Create new permit records.
- View individual permit details.
- Update existing record information.
- Search and filter permit records.
- Archive records when they are no longer active.

### 3. Workflow Management
- Manage permit lifecycle status.
- Support controlled status transitions.
- Validate workflow changes through backend business rules.
- Maintain visibility into the current status of each record.

### 4. Comments and Activity Tracking
- Add comments to permit records.
- View comments associated with individual records.
- Review record activity through a timeline.
- Track changes and updates.

### 5. Data Export
- Export permit information in CSV format.
- Support easier access to application data for reporting and analysis.

### 6. REST API
- FastAPI-powered backend.
- Structured API endpoints for application operations.
- Request validation and database integration.
- Interactive API documentation through Swagger UI.

## Technology Stack

**Frontend**
- React
- Vite
- JavaScript
- CSS

**Backend**
- Python
- FastAPI
- Uvicorn

**Database**
- SQLite

**Testing and Development**
- Pytest
- Git
- GitHub
- GitHub Actions
- npm

## System Architecture

PermitPilot follows a frontend-backend architecture.

1. The React frontend provides the user interface.
2. The frontend communicates with the backend through REST API requests.
3. The FastAPI backend processes requests and applies application business rules.
4. SQLite stores the application's permit records and related data.
5. The backend returns structured responses to the frontend.

## Project Structure

```text
PermitPilot/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── backend/
│   ├── app/
│   ├── tests/
│   ├── data/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
│
├── docs/
├── CONTRIBUTING.md
├── LICENSE
├── README.md
└── .gitignore
```

## Installation and Setup

### Prerequisites

Make sure the following tools are installed:

- Python 3.10 or later
- Node.js 18 or later
- npm
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/komalikotte-ai/PermitPilot.git
cd PermitPilot
```

### Step 2: Set Up the Backend

Navigate to the backend directory:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Start the backend server:

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

Backend URL:

`http://127.0.0.1:8001`

### Step 3: Set Up the Frontend

Open a separate terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install the frontend dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Frontend URL:

`http://localhost:5173`

Keep both servers running while using the application.

## API Documentation

PermitPilot provides interactive API documentation through FastAPI.

After starting the backend, open:

`http://127.0.0.1:8001/docs`

The Swagger interface allows developers to explore available API endpoints and test requests.

## Testing

### Backend Tests

Navigate to the backend directory and run:

```bash
python -m pytest -q
```

### Frontend Build

Navigate to the frontend directory and run:

```bash
npm run build
```

These commands help verify backend test behavior and frontend production-build compatibility.

## Continuous Integration

PermitPilot uses GitHub Actions for automated project checks.

The CI workflow is configured to:
- Install backend dependencies.
- Execute backend tests.
- Install frontend dependencies.
- Build the frontend application.

Automated checks help identify issues during development and when changes are submitted through pull requests.

## Future Enhancements

Potential improvements include:

- User authentication and role-based access control.
- Advanced permit reporting and analytics.
- Email and in-app notifications.
- More comprehensive workflow automation.
- Expanded integration and end-to-end testing.

## Contributing

Contributions and improvements are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Implement your changes.
4. Run the relevant tests.
5. Submit a pull request with a clear description of the changes.

Refer to `CONTRIBUTING.md` for additional guidelines.

## License

This project is licensed under the MIT License. See the `LICENSE` file for more information.

---

**PermitPilot — Simplifying permit lifecycle management through a centralized digital workspace.**
