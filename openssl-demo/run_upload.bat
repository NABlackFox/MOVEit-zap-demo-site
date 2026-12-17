@echo off
REM Starts the ShareBox UPLOAD edition on http://127.0.0.1:5002 (localhost only).
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  py -m venv .venv
  .venv\Scripts\pip install -q -r requirements.txt
)
.venv\Scripts\python upload_app.py
