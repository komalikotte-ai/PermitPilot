@echo off
echo Starting local application...
if not exist backend\.venv py -m venv backend\.venv
call backend\.venv\Scripts\activate
pip install -r backend\requirements.txt
start "Backend API" cmd /k "cd backend && .venv\Scripts\activate && uvicorn app.main:app --reload --port 8000"
cd frontend
if not exist node_modules npm install
npm run dev
